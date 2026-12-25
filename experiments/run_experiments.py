#!/usr/bin/env python3
"""Satya experiment harness.

Runs: baseline comparison, hybrid evaluation, per-language evaluation, ablation, robustness, leakage diagnostics,
and exports an annotation sheet for the explainability study.  Everything is seeded; outputs go to results/.

    python3 experiments/run_experiments.py                       # uses the labelled files in eval/
    python3 experiments/run_experiments.py --extra my_data.tsv   # add your own file (label<TAB>text, label scam|ok);
                                                                 # it becomes its own "source" for leave-one-source-out
Needs: Python 3.9+, numpy, scipy, scikit-learn, and Node 18+ (the real rule engine is called through Node).
"""
import argparse, collections, hashlib, json, math, os, random, re, subprocess, sys, unicodedata
import numpy as np
import scipy, sklearn
from scipy import sparse
from scipy.stats import binomtest
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.svm import LinearSVC
from sklearn.model_selection import RepeatedStratifiedKFold

SEED = 2027
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EVAL = os.path.join(ROOT, 'eval')
OUT = os.path.join(ROOT, 'results')
TACTICS = ['urgency', 'threat', 'authority', 'secret', 'isolation', 'payment', 'lure', 'link',
           'newnumber', 'mistake', 'invest', 'remote', 'kyc', 'parcel']
SOURCES = ['train', 'samples', 'test_v2', 'rewrites', 'sach_templates', 'nepali']
N_BOOT, N_REPEATS = 2000, 10

# ----------------------------------------------------------------------------- data
def norm_key(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t).lower()).strip()

def load_data(extra):
    rows, seen, dups, conflicts = [], {}, [], []
    files = [(s, os.path.join(EVAL, s + '.tsv')) for s in SOURCES] + [(os.path.splitext(os.path.basename(p))[0], p) for p in extra]
    for src, path in files:
        for line in open(path, encoding='utf-8').read().strip().splitlines():
            parts = line.split('\t')
            label, text = parts[0], parts[1]
            cluster = parts[2].strip() if len(parts) > 2 and parts[2].strip() else src   # optional 3rd column: campaign id
            assert label in ('scam', 'ok'), (path, label)
            k = norm_key(text)
            if k in seen:
                (conflicts if seen[k][0] != label else dups).append((src, seen[k][1], text))
                continue
            seen[k] = (label, src)
            rows.append(dict(text=text, y=int(label == 'scam'), source=src, cluster=src + ':' + cluster if cluster != src else src))
    return rows, dups, conflicts, files

def sha256(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()

# ----------------------------------------------------------------------------- rule engine (real one, via Node)
_rule_cache = {}
LEGACY_ENGINE = os.path.join(ROOT, 'experiments', 'legacy', 'engine_v4.1.js')   # the engine before the v4.2 text clean-up
def score_rules(texts, engine='current'):
    todo = [t for t in dict.fromkeys(texts) if (engine, t) not in _rule_cache]
    if todo:
        env = dict(os.environ, **({'SATYA_ENGINE': LEGACY_ENGINE} if engine == 'v4.1' else {}))
        p = subprocess.run(['node', os.path.join(ROOT, 'experiments', 'rules_scorer.js')], input=json.dumps(todo),
                           capture_output=True, text=True, encoding='utf-8', check=True, env=env)
        for t, r in zip(todo, json.loads(p.stdout)):
            _rule_cache[(engine, t)] = r
    return [_rule_cache[(engine, t)] for t in texts]

def rule_features(texts):
    """[score/10, one indicator per tactic] for each text."""
    X = np.zeros((len(texts), 1 + len(TACTICS)))
    for i, r in enumerate(score_rules(texts)):
        X[i, 0] = r['score'] / 10
        for j, t in enumerate(TACTICS):
            X[i, 1 + j] = 1.0 if t in r['tactics'] else 0.0
    return X

def rules_flag(texts, threshold=3, engine='current'):
    return np.array([r['score'] >= threshold for r in score_rules(texts, engine)])

# ----------------------------------------------------------------------------- Naive Bayes (same maths as src/classifier.js)
def nb_grams(text):
    s = unicodedata.normalize('NFC', str(text)).lower()
    s = re.sub(r'[0-9]+', '0', s)
    s = ' ' + re.sub(r'\s+', ' ', s).strip() + ' '
    return {s[i:i + n] for n in (3, 4, 5) for i in range(len(s) - n + 1)}

class NaiveBayes:
    def fit(self, texts, y):
        self.c = {1: collections.Counter(), 0: collections.Counter()}
        self.docs = {1: 0, 0: 0}
        self.vocab = set()
        for t, l in zip(texts, y):
            self.docs[int(l)] += 1
            for g in nb_grams(t):
                self.c[int(l)][g] += 1
                self.vocab.add(g)
        self.tot = {k: sum(v.values()) for k, v in self.c.items()}
        return self
    def logodds(self, texts):
        V = len(self.vocab)
        out = []
        for t in texts:
            o = math.log(self.docs[1] / self.docs[0])
            for g in nb_grams(t):
                if g in self.vocab:
                    o += (math.log(self.c[1][g] + 1) - math.log(self.tot[1] + V)
                          - math.log(self.c[0][g] + 1) + math.log(self.tot[0] + V))
            out.append(o)
        return np.array(out)

# ----------------------------------------------------------------------------- trained models
def prep(s):
    return re.sub(r'[0-9]+', '0', unicodedata.normalize('NFC', s).lower())

TOKEN = r"[^\s।,.!?;:'\"()\-/]+"   # keeps Devanagari combining marks inside tokens

def char_vec():
    return TfidfVectorizer(analyzer='char_wb', ngram_range=(3, 5), preprocessor=prep, sublinear_tf=True)
def word_vec():
    return TfidfVectorizer(analyzer='word', ngram_range=(1, 2), preprocessor=prep, token_pattern=TOKEN, sublinear_tf=True)

METHODS = ['rules', 'rules_v4_1', 'nb', 'tfidf_lr', 'tfidf_svm', 'word_lr', 'rulefeat_lr',
           'rules_or_nb', 'rules_or_lr', 'rules_and_lr', 'fused_lr']
# hyper-parameters are fixed in advance (never tuned on the evaluation data)
def lr(C=10): return LogisticRegression(C=C, solver='liblinear', class_weight='balanced', random_state=SEED)

def fit_predict(train_texts, train_y, test_texts):
    """Train every learned method on the training texts; return {method: bool array} for the test texts."""
    train_y = np.asarray(train_y)
    Rtr, Rte = rule_features(train_texts), rule_features(test_texts)
    flag = Rte[:, 0] * 10 >= 3
    P = {'rules': flag, 'rules_v4_1': rules_flag(test_texts, engine='v4.1')}
    nb = NaiveBayes().fit(train_texts, train_y)
    lo = nb.logodds(test_texts)
    P['nb'] = lo > 0
    cv = char_vec(); Ctr = cv.fit_transform(train_texts); Cte = cv.transform(test_texts)
    m = lr().fit(Ctr, train_y); P['tfidf_lr'] = m.predict(Cte).astype(bool)
    P['tfidf_svm'] = LinearSVC(C=1, class_weight='balanced', random_state=SEED).fit(Ctr, train_y).predict(Cte).astype(bool)
    wv = word_vec(); Wtr = wv.fit_transform(train_texts)
    P['word_lr'] = lr().fit(Wtr, train_y).predict(wv.transform(test_texts)).astype(bool)
    P['rulefeat_lr'] = lr(1).fit(Rtr, train_y).predict(Rte).astype(bool)
    P['rules_or_nb'] = flag | (lo >= 6)                  # v4.0 "raise" mode (margin 6)
    P['rules_or_lr'] = flag | P['tfidf_lr']
    P['rules_and_lr'] = flag & P['tfidf_lr']
    F = lr().fit(sparse.hstack([Ctr, sparse.csr_matrix(Rtr)]).tocsr(), train_y)
    P['fused_lr'] = F.predict(sparse.hstack([Cte, sparse.csr_matrix(Rte)]).tocsr()).astype(bool)
    return P

# ----------------------------------------------------------------------------- metrics
def counts(p, y):
    p, y = np.asarray(p, bool), np.asarray(y, bool)
    return (p & y).sum(-1), (p & ~y).sum(-1), (~p & ~y).sum(-1), (~p & y).sum(-1)

def metrics_from_counts(tp, fp, tn, fn):
    with np.errstate(all='ignore'):
        prec = tp / (tp + fp); rec = tp / (tp + fn); f1 = 2 * prec * rec / (prec + rec)
        fpr = fp / (fp + tn)
    return dict(precision=prec, recall=rec, f1=np.nan_to_num(f1, nan=0.0) if np.ndim(f1) == 0 else f1, fpr=fpr)

def point(P, y):
    """P: (R, n) or (n,) bool predictions. Returns metrics averaged over repeats."""
    P = np.atleast_2d(P)
    m = metrics_from_counts(*counts(P, y))
    return {k: float(np.nanmean(v)) for k, v in m.items()}

def boot_idx(n, seed):
    rng = np.random.default_rng(seed)
    return rng.integers(0, n, size=(N_BOOT, n))

def boot(P, y, idx):
    """Bootstrap over messages; each draw averages the metric over the R repeats. Returns {metric: (B,)}."""
    P = np.atleast_2d(P); y = np.asarray(y, bool)
    Pb = P[:, idx]; yb = y[idx]                       # (R,B,n), (B,n)
    tp = (Pb & yb).sum(-1); fp = (Pb & ~yb).sum(-1); tn = (~Pb & ~yb).sum(-1); fn = (~Pb & yb).sum(-1)
    m = metrics_from_counts(tp, fp, tn, fn)
    return {k: np.nanmean(v, axis=0) for k, v in m.items()}

def ci(arr):
    a = arr[~np.isnan(arr)]
    return (float(np.percentile(a, 2.5)), float(np.percentile(a, 97.5))) if len(a) else (float('nan'), float('nan'))

def fmt(v, lo=None, hi=None):
    if v is None or (isinstance(v, float) and math.isnan(v)): return 'n/a'
    return f'{v:.2f}' if lo is None else f'{v:.2f} [{lo:.2f}–{hi:.2f}]'

def table_block(title, P, y, names, seed, note=''):
    idx = boot_idx(len(y), seed)
    lines = [f'**{title}**' + (f' — {note}' if note else ''), '',
             '| Method | Precision | Recall | F1 | False-positive rate |', '|---|---|---|---|---|']
    res = {}
    for n in names:
        pt, bt = point(P[n], y), boot(P[n], y, idx)
        res[n] = {k: dict(value=pt[k], ci=ci(bt[k])) for k in pt}
        lines.append(f'| {n} | ' + ' | '.join(fmt(pt[k], *ci(bt[k])) for k in ('precision', 'recall', 'f1', 'fpr')) + ' |')
    return '\n'.join(lines) + '\n', res

def holm(pvals):
    order = np.argsort(pvals); m = len(pvals); adj = np.empty(m); run = 0.0
    for rank, i in enumerate(order):
        run = max(run, (m - rank) * pvals[i]); adj[i] = min(1.0, run)
    return adj

def mcnemar(a, b, y):
    ca, cb = np.asarray(a) == np.asarray(y, bool), np.asarray(b) == np.asarray(y, bool)
    only_a, only_b = int((ca & ~cb).sum()), int((~ca & cb).sum())
    p = 1.0 if only_a + only_b == 0 else binomtest(only_a, only_a + only_b, 0.5).pvalue
    return only_a, only_b, p

# ----------------------------------------------------------------------------- protocols
def protocol_A(texts, y):
    """Repeated stratified 5-fold CV. Out-of-fold predictions per repeat -> {method: (R, n)}."""
    rskf = RepeatedStratifiedKFold(n_splits=5, n_repeats=N_REPEATS, random_state=SEED)
    P = {m: np.zeros((N_REPEATS, len(y)), bool) for m in METHODS}
    nn_hits = []
    for k, (tr, te) in enumerate(rskf.split(texts, y)):
        r = k // 5
        out = fit_predict([texts[i] for i in tr], y[tr], [texts[i] for i in te])
        for m in METHODS: P[m][r, te] = out[m]
        if r == 0: nn_hits.append(nn_sim([texts[i] for i in tr], [texts[i] for i in te]))
    return P, np.concatenate(nn_hits)

def protocol_B(texts, y, source):
    """Leave-one-source-out: train on every other source, test on the held-out one."""
    P = {m: np.zeros(len(y), bool) for m in METHODS}
    nn = np.zeros(len(y))
    for s in dict.fromkeys(source):
        te = np.where(source == s)[0]; tr = np.where(source != s)[0]
        out = fit_predict([texts[i] for i in tr], y[tr], [texts[i] for i in te])
        for m in METHODS: P[m][te] = out[m]
        nn[te] = nn_sim([texts[i] for i in tr], [texts[i] for i in te])
    return P, nn

def protocol_C(texts, y, source):
    """README protocol: train on train.tsv only, test on all the other sources pooled."""
    tr = np.where(source == 'train')[0]; te = np.where(source != 'train')[0]
    out = fit_predict([texts[i] for i in tr], y[tr], [texts[i] for i in te])
    return out, te

def nn_sim(train_texts, test_texts):
    """Cosine similarity of each test message to its most similar training message (char 3-5-gram TF-IDF)."""
    v = char_vec(); A = v.fit_transform(train_texts); B = v.transform(test_texts)
    return np.asarray((B @ A.T).max(axis=1).todense()).ravel()

# ----------------------------------------------------------------------------- robustness perturbations
BENIGN_TAIL = ' Hope you are doing well. Let me know when you are free to talk.'
def perturb(text, kind, rng):
    def words(fn):
        return re.sub(r'[A-Za-z]{4,}', lambda m: fn(m.group(0)), text)
    if kind == 'uppercase': return text.upper()
    if kind == 'padding': return text + BENIGN_TAIL
    if kind.startswith('typo'):
        rate = 0.15 if kind == 'typo15' else 0.30
        def f(w):
            if rng.random() > rate: return w
            i = rng.randrange(1, len(w) - 1); op = rng.choice(['del', 'swap', 'dup'])
            return w[:i] + w[i + 1:] if op == 'del' else (w[:i] + w[i + 1] + w[i] + w[i + 2:] if op == 'swap' else w[:i] + w[i] + w[i:])
        return words(f)
    if kind == 'split':
        def f(w): return w if rng.random() > 0.3 else (lambda i: w[:i] + rng.choice(['.', '-', ' ']) + w[i:])(rng.randrange(1, len(w)))
        return words(f)
    if kind == 'homoglyph':
        table = {'a': 'а', 'e': 'е', 'o': 'о', 'p': 'р', 'c': 'с', 'x': 'х', 'y': 'у'}
        return ''.join(table[c] if c in table and rng.random() < 0.5 else c for c in text)
    if kind == 'zerowidth':
        return words(lambda w: w if rng.random() > 0.3 else (lambda i: w[:i] + '\u200b' + w[i:])(rng.randrange(1, len(w))))
    if kind == 'accent':
        table = {'a': 'á', 'e': 'é', 'i': 'í', 'o': 'ó', 'u': 'ú'}
        return ''.join(table[c] if c in table and rng.random() < 0.3 else c for c in text)
    if kind == 'vowel_drop':
        return re.sub(r'[A-Za-z]{5,}', lambda m: m.group(0) if rng.random() > 0.3 else m.group(0)[0] + re.sub('[aeiouAEIOU]', '', m.group(0)[1:-1]) + m.group(0)[-1], text)
    if kind == 'leet':
        table = {'a': '@', 'o': '0', 'i': '1', 'e': '3'}
        return ''.join(table[c] if c in table and rng.random() < 0.3 else c for c in text) if re.search('[A-Za-z]', text) else text
    raise ValueError(kind)
PERTURBATIONS = ['uppercase', 'typo15', 'typo30', 'split', 'leet', 'padding', 'homoglyph', 'zerowidth', 'accent', 'vowel_drop']
# The clean-up was written to undo: split (punctuation/letters), leet, homoglyph, zerowidth, accent (accents added after a first look at the results).
# typo and vowel_drop are the honest test of what it does not fix.
DESIGNED_FOR = {'split', 'leet', 'homoglyph', 'zerowidth', 'accent'}

def robustness(texts, y, source):
    """Leave-one-source-out training on clean text; test on perturbed held-out text. Reports recall on scams that
    the perturbation actually changed, clean vs perturbed (paired), plus false alarms on changed honest messages."""
    rows = []
    for kind in PERTURBATIONS:
        rng = random.Random(f'{SEED}-{kind}')
        pert = [perturb(t, kind, rng) for t in texts]
        changed = np.array([a != b for a, b in zip(texts, pert)])
        clean = {m: np.zeros(len(y), bool) for m in METHODS}; dirty = {m: np.zeros(len(y), bool) for m in METHODS}
        for s in dict.fromkeys(source):
            te = np.where(source == s)[0]; tr = np.where(source != s)[0]
            trt = [texts[i] for i in tr]
            both = fit_predict(trt, y[tr], [texts[i] for i in te] + [pert[i] for i in te])
            for m in METHODS:
                clean[m][te] = both[m][:len(te)]; dirty[m][te] = both[m][len(te):]
        for m in METHODS:
            sc = changed & (y == 1); ok = changed & (y == 0)
            rows.append(dict(perturbation=kind, method=m, n_scam_changed=int(sc.sum()), n_ok_changed=int(ok.sum()),
                             recall_clean=float(clean[m][sc].mean()) if sc.any() else float('nan'),
                             recall_perturbed=float(dirty[m][sc].mean()) if sc.any() else float('nan'),
                             fpr_clean=float(clean[m][ok].mean()) if ok.any() else float('nan'),
                             fpr_perturbed=float(dirty[m][ok].mean()) if ok.any() else float('nan')))
    return rows

# ----------------------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--extra', nargs='*', default=[])
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    random.seed(SEED); np.random.seed(SEED)
    rows, dups, conflicts, files = load_data(args.extra)
    texts = [r['text'] for r in rows]; y = np.array([r['y'] for r in rows]); source = np.array([r['source'] for r in rows])
    cluster = np.array([r['cluster'] for r in rows])
    rs = score_rules(texts); lang = np.array([r['language'] for r in rs])
    md = ['# Satya experiment results', '',
          f'Generated by `experiments/run_experiments.py` (seed {SEED}; numpy {np.__version__}, scikit-learn {sklearn.__version__}, scipy {scipy.__version__}).', '',
          '> **Read this first.** Every message here is a *development* message: the rules were written after reading `samples`, `test_v2`, '
          '`rewrites`, `sach_templates` and (for the Nepali patterns) `nepali`. The rule engine is never trained, so it cannot be cross-validated; '
          'its numbers below show how well the patterns cover this data, **not** how they generalise. The trained models are evaluated '
          'out-of-sample, but on a few hundred short, partly templated messages, so every interval is wide. '
          'The numbers can only support a generalisation claim once messages collected and labelled by other people are added with `--extra`.', '']

    # ---- dataset
    manifest = dict(n=len(y), n_scam=int(y.sum()), n_ok=int((1 - y).sum()), duplicates_dropped=len(dups), label_conflicts=len(conflicts),
                    files={s: dict(path=os.path.relpath(pth, ROOT) if pth.startswith(ROOT) else pth, sha256=sha256(pth), n=int((source == s).sum()),
                                  scam=int(y[source == s].sum()), clusters=int(len(set(cluster[source == s])))) for s, pth in files},
                    code_sha256={f: sha256(os.path.join(ROOT, 'src', f)) for f in ('engine.js', 'classifier.js', 'hybrid.js')},
                    n_clusters=int(len(set(cluster))), languages={})
    for l in sorted(set(lang)):
        manifest['languages'][l] = dict(scam=int(((lang == l) & (y == 1)).sum()), ok=int(((lang == l) & (y == 0)).sum()))
    md += ['## 1. Dataset', '', f'{len(y)} unique labelled messages ({int(y.sum())} scam, {int((1 - y).sum())} honest); '
           f'{len(dups)} exact duplicates dropped, {len(conflicts)} label conflicts.', '',
           '| Source | Messages | Scam | Honest |', '|---|---|---|---|']
    for s in dict.fromkeys(source): md.append(f'| {s} | {(source == s).sum()} | {y[source == s].sum()} | {(1 - y[source == s]).sum()} |')
    md += ['', 'Language labels come from `detectLanguage()` in `src/engine.js` (a heuristic, itself unvalidated):', '',
           '| Language label | Scam | Honest |', '|---|---|---|'] + [f'| {l} | {v["scam"]} | {v["ok"]} |' for l, v in manifest['languages'].items()]
    if conflicts: md += ['', 'Label conflicts (same text, different label — fix these):'] + [f'- {c}' for c in conflicts]
    md.append('')

    # ---- sanity: Python Naive Bayes == src/classifier.js
    tr = [(('scam' if r['y'] else 'ok'), r['text']) for r in rows if r['source'] == 'train']
    js = json.loads(subprocess.run(['node', os.path.join(ROOT, 'experiments', 'nb_scorer.js')], input=json.dumps(dict(train=tr, test=texts)),
                                   capture_output=True, text=True, encoding='utf-8', check=True).stdout)
    py = NaiveBayes().fit([t for _, t in tr], [int(l == 'scam') for l, _ in tr]).logodds(texts)
    nb_diff = float(np.max(np.abs(np.array(js) - py)))
    nb_agree = float(np.mean((np.array(js) > 0) == (py > 0)))
    md += [f'Sanity check: the Python Naive Bayes matches `src/classifier.js` (max |log-odds difference| {nb_diff:.2g}; same verdict on {nb_agree:.1%} of messages).', '']
    if nb_agree < 1: md[-2] += ' **Not identical — investigate before trusting the NB rows.**'

    results = dict(manifest=manifest, nb_check=dict(max_abs_diff=nb_diff, verdict_agreement=nb_agree))

    # ---- Protocol A / B / C
    PA, nnA = protocol_A(texts, y)
    PB, nnB = protocol_B(texts, y, source)
    PC, teC = protocol_C(texts, y, source)
    md += ['## 2. Baseline comparison and hybrid evaluation (Experiments 1–2)', '',
           'Learned methods use fixed hyper-parameters (never tuned on these data). `rules` is the real engine, flag = score ≥ 3 (caution or high). '
           '`rules_or_nb` is the v4.0 hybrid with raising switched on; `fused_lr` is a logistic regression over TF-IDF *plus* the rule features (score and 14 tactic indicators).', '']
    blocks = {}
    for key, title, P, yy, note in [
        ('B', 'Protocol B — leave-one-source-out (hardest; the test source is unseen in training)', PB, y, f'n = {len(y)}, 95% bootstrap CIs over messages'),
        ('A', 'Protocol A — repeated stratified 5-fold CV (optimistic: templated messages leak across folds)', PA, y, f'n = {len(y)}, {N_REPEATS} repeats, bootstrap CIs over messages'),
        ('C', 'Protocol C — the README protocol: train on `train.tsv` (60), test on every other source', PC, y[teC], f'n = {len(teC)}')]:
        txt, res = table_block(title, P, yy, METHODS, SEED + ord(key), note)
        md += [txt]; blocks[key] = res
    results['baselines'] = blocks

    # leakage diagnostics
    md += ['**Near-duplicate leakage.** Share of test messages whose most similar training message has char-n-gram TF-IDF cosine ≥ 0.6 / ≥ 0.8:', '',
           '| Protocol | ≥ 0.6 | ≥ 0.8 |', '|---|---|---|',
           f'| A (repeat 0) | {(nnA >= .6).mean():.0%} | {(nnA >= .8).mean():.0%} |', f'| B | {(nnB >= .6).mean():.0%} | {(nnB >= .8).mean():.0%} |', '']
    results['leakage'] = dict(A=dict(ge06=float((nnA >= .6).mean()), ge08=float((nnA >= .8).mean())), B=dict(ge06=float((nnB >= .6).mean()), ge08=float((nnB >= .8).mean())))

    # significance
    pairs = [('rules', 'rules_v4_1'), ('rules_or_lr', 'rules'), ('rules_or_nb', 'rules'), ('fused_lr', 'rules'), ('tfidf_lr', 'rules'), ('tfidf_svm', 'tfidf_lr'), ('fused_lr', 'tfidf_lr')]
    sig = []
    for a, b in pairs:
        oa, ob, p = mcnemar(PB[a], PB[b], y); sig.append((a, b, oa, ob, p))
    adj = holm(np.array([s[4] for s in sig]))
    md += ['**Paired comparison (exact McNemar test on per-message correctness, Protocol B, Holm-adjusted over these 7 pairs).** '
           '"Only A right" counts messages where A is correct and B wrong.', '',
           '| A | B | Only A right | Only B right | p | Holm-adj. p |', '|---|---|---|---|---|---|']
    for (a, b, oa, ob, p), pa in zip(sig, adj): md.append(f'| {a} | {b} | {oa} | {ob} | {p:.3f} | {pa:.3f} |')
    md.append('')
    results['mcnemar_B'] = [dict(a=a, b=b, only_a=oa, only_b=ob, p=p, p_holm=float(pa)) for (a, b, oa, ob, p), pa in zip(sig, adj)]

    # per-source breakdown (shows where the rules were and were not written against the data)
    md += ['**Per source (Protocol B).** `train` is the set the README used to train the classifier; the rules were written after reading the others.', '',
           '| Source | Scam / Honest | rules recall | rules FPR | tfidf_lr recall | tfidf_lr FPR | fused_lr recall | fused_lr FPR |', '|---|---|---|---|---|---|---|---|']
    for s_ in dict.fromkeys(source):
        msk = source == s_; r = {m: point(PB[m][msk], y[msk]) for m in ('rules', 'tfidf_lr', 'fused_lr')}
        md.append(f'| {s_} | {int((y[msk] == 1).sum())} / {int((y[msk] == 0).sum())} | ' + ' | '.join(f'{fmt(r[m]["recall"])} | {fmt(r[m]["fpr"])}' for m in r) + ' |')
    md.append('')

    # cluster-aware uncertainty
    ucl = sorted(set(cluster)); csets = {c: np.where(cluster == c)[0] for c in ucl}
    md += ['**Cluster-aware intervals (Protocol B).** Messages from one source or campaign are correlated, so these resample whole clusters '
           '(cluster = source, or `source:campaign` when your file has a third column) instead of single messages. '
           f'There are **{len(ucl)} clusters**' + (' — far too few for a reliable interval; the ranges below are only a warning of how wide the uncertainty really is.' if len(ucl) < 20 else '.'), '',
           '| Method | Recall | False-positive rate | F1 |', '|---|---|---|---|']
    crng = np.random.default_rng(SEED + 99); draws = [np.concatenate([csets[c] for c in crng.choice(ucl, len(ucl))]) for _ in range(1000)]
    clus = {}
    for m in ('rules', 'tfidf_lr', 'fused_lr', 'rules_or_lr'):
        vals = {k: np.array([point(PB[m][ix], y[ix])[k] for ix in draws]) for k in ('recall', 'fpr', 'f1')}
        clus[m] = {k: dict(value=point(PB[m], y)[k], ci=ci(vals[k])) for k in vals}
        md.append(f'| {m} | ' + ' | '.join(fmt(clus[m][k]['value'], *clus[m][k]['ci']) for k in ('recall', 'fpr', 'f1')) + ' |')
    md.append(''); results['cluster_bootstrap_B'] = clus

    # ---- per-language (Experiment 3)
    md += ['## 3. Per-language evaluation (Experiment 3)', '',
           'Protocol B predictions, split by the engine\'s language label. Cells with fewer than 10 scams or 10 honest messages are marked † and should not be interpreted.', '',
           '| Language | Scam / Honest | rules recall | rules FPR | tfidf_lr recall | tfidf_lr FPR | fused_lr recall | fused_lr FPR |', '|---|---|---|---|---|---|---|---|']
    perlang = {}
    for l in sorted(set(lang)):
        msk = lang == l; ns, no = int((y[msk] == 1).sum()), int((y[msk] == 0).sum())
        flag = '†' if ns < 10 or no < 10 else ''
        r = {m: point(PB[m][msk], y[msk]) for m in ('rules', 'tfidf_lr', 'fused_lr')}
        perlang[l] = dict(scam=ns, ok=no, **{m: r[m] for m in r})
        md.append(f'| {l}{flag} | {ns} / {no} | ' + ' | '.join(f'{fmt(r[m]["recall"])} | {fmt(r[m]["fpr"])}' for m in r) + ' |')
    md.append('')
    results['per_language_B'] = perlang

    # ---- prevalence-sensitive precision
    md += ['## 3b. Precision at realistic scam prevalence', '',
           'The datasets are about half scams. In real traffic scams are rare, and precision = ρ·recall / (ρ·recall + (1−ρ)·FPR). '
           'Recall and FPR are the Protocol B estimates with their bootstrap uncertainty; these are calculations, not measured deployment results, '
           'and a false-positive rate estimated from this few honest messages (87) cannot be trusted below about 1 in 87.', '',
           '| Method | Recall | FPR | Precision at 50% | at 10% | at 1% | at 0.1% |', '|---|---|---|---|---|---|---|']
    pidx = boot_idx(len(y), SEED + 11); prev = {}
    for m in ('rules_v4_1', 'rules', 'tfidf_lr', 'fused_lr', 'rules_or_lr'):
        bt = boot(PB[m], y, pidx); pt = point(PB[m], y); R, F = bt['recall'], bt['fpr']; cells = []
        prev[m] = {}
        for rho in (.5, .1, .01, .001):
            with np.errstate(all='ignore'): pr = rho * R / (rho * R + (1 - rho) * F)
            v = rho * pt['recall'] / (rho * pt['recall'] + (1 - rho) * pt['fpr']) if pt['fpr'] > 0 or pt['recall'] > 0 else float('nan')
            lo, hi = ci(np.where(np.isfinite(pr), pr, np.nan)); prev[m][rho] = dict(value=float(v), ci=(lo, hi)); cells.append(fmt(v, lo, hi) if np.isfinite(v) else 'n/a')
        md.append(f'| {m} | {pt["recall"]:.2f} | {pt["fpr"]:.2f} | ' + ' | '.join(cells) + ' |')
    md += ['', 'A method with FPR 0.00 here has an *unknown* precision at low prevalence, not a perfect one: 0 false alarms in 87 is compatible with a true rate up to about 3.4% (rule of three), which would give precision under 3% at 0.1% prevalence.', '']
    results['prevalence_B'] = prev

    # ---- cross-language / cross-script
    md += ['## 3c. Cross-language and cross-script transfer', '',
           'Train on the listed languages (all sources), test on the other language. Language labels are the unvalidated heuristic. '
           '**Caution:** if the Devanagari and Roman Nepali messages are translations or transliterations of the same scams, a cross-script score is inflated by content overlap that character n-grams cannot detect; check how the messages were written before reading anything into these rows. Rules are never trained, so they are shown for reference only.', '',
           '| Train on → test on | Train n | Test scam / honest | rules recall / FPR | nb | tfidf_lr | fused_lr |', '|---|---|---|---|---|---|---|']
    exps = [(['en', 'hinglish', 'hi', 'ne-roman'], 'ne'), (['en', 'ne'], 'ne-roman'), (['ne'], 'ne-roman'), (['ne-roman'], 'ne'), (['en'], 'ne'), (['en'], 'ne-roman'),
            (['hinglish', 'hi', 'ne', 'ne-roman'], 'en'), (['en', 'hi', 'ne', 'ne-roman'], 'hinglish')]
    xl = []
    for trn, tst in exps:
        tr = np.where(np.isin(lang, trn))[0]; te = np.where(lang == tst)[0]
        out = fit_predict([texts[i] for i in tr], y[tr], [texts[i] for i in te])
        cell = lambda m: (lambda q: f'{q["recall"]:.2f} / {q["fpr"]:.2f}')(point(out[m], y[te]))
        xl.append(dict(train=trn, test=tst, n_train=len(tr), n_test=len(te), **{m: point(out[m], y[te]) for m in ('rules', 'nb', 'tfidf_lr', 'fused_lr')}))
        md.append(f'| {" + ".join(trn)} → {tst} | {len(tr)} | {int(y[te].sum())} / {int((1 - y[te]).sum())} | {cell("rules")} | {cell("nb")} | {cell("tfidf_lr")} | {cell("fused_lr")} |')
    md += ['', 'Cells are recall / false-positive rate. All test groups here have fewer than 50 messages; treat the differences as anecdotes.', '']
    results['cross_language'] = xl

    # ---- ablation
    md += ['## 4. Ablation (Experiment 6)', '',
           '**4a. Rule engine, leave one tactic out** (all messages; no training involved). The score is recomputed from the tactic weights with that tactic removed; '
           'Δ is relative to the full engine, with paired-bootstrap 95% CIs. Cross-tactic interactions inside the engine (e.g. the OTP/isolation rule) are not re-run.', '',
           '| Tactic removed | Weight | Scams caught | Honest flagged | ΔRecall | ΔFPR | ΔF1 |', '|---|---|---|---|---|---|---|']
    W = {}
    for r in rs:
        for t, w in r['tactics'].items(): W[t] = w
    full = np.array([r['score'] >= 3 for r in rs]); idx = boot_idx(len(y), SEED + 7); bf = boot(full, y, idx)
    abl = {}
    for t in TACTICS:
        p = np.array([(r['score'] - r['tactics'].get(t, 0)) >= 3 for r in rs]); b = boot(p, y, idx)
        d = {k: b[k] - bf[k] for k in ('recall', 'fpr', 'f1')}
        abl[t] = dict(weight=W.get(t), scams_caught=int((p & (y == 1)).sum()), honest_flagged=int((p & (y == 0)).sum()),
                      **{k: dict(value=float(np.nanmean(point(p, y)[k] - point(full, y)[k])), ci=ci(d[k])) for k in d})
        md.append(f'| {t} | {W.get(t, "?")} | {abl[t]["scams_caught"]}/{int(y.sum())} | {abl[t]["honest_flagged"]}/{int((1 - y).sum())} | '
                  + ' | '.join(f'{abl[t][k]["value"]:+.3f} [{abl[t][k]["ci"][0]:+.3f}, {abl[t][k]["ci"][1]:+.3f}]' for k in ('recall', 'fpr', 'f1')) + ' |')
    pf = point(full, y)
    md += [f'| *(full engine)* | | {int((full & (y == 1)).sum())}/{int(y.sum())} | {int((full & (y == 0)).sum())}/{int((1 - y).sum())} | recall {pf["recall"]:.3f} | FPR {pf["fpr"]:.3f} | F1 {pf["f1"]:.3f} |', '',
           'Threshold sensitivity (full engine): ' + '; '.join(f'score ≥ {th}: recall {point(rules_flag(texts, th), y)["recall"]:.2f}, FPR {point(rules_flag(texts, th), y)["fpr"]:.2f}' for th in (2, 3, 4, 6)) + '.', '']
    results['ablation_rules'] = abl
    md += ['**4b. Hybrid components** — does adding a component help? (Protocol B, from section 2.) Compare `rules` → `rules_or_nb` / `rules_or_lr` / `fused_lr`, '
           'and `tfidf_lr` / `rulefeat_lr` (the two halves of `fused_lr`) against `fused_lr`. A component is only worth keeping if the paired test in section 2 supports it.', '']

    # ---- robustness
    md += ['## 5. Robustness (Experiment 5)', '',
           'Models trained on clean text (leave-one-source-out); the held-out source is perturbed. Recall is computed **only on scams the perturbation actually changed**, '
           'clean vs perturbed on the same messages. Character perturbations only touch Latin-script words (Devanagari messages are unchanged by them). '
           'This is synthetic noise; it is not a substitute for human paraphrases or an adaptive attacker.', '']
    rob = robustness(texts, y, source)
    results['robustness_B'] = rob
    show = ['rules_v4_1', 'rules', 'tfidf_lr', 'fused_lr', 'rules_or_lr']
    md += ['| Perturbation | Scams changed | ' + ' | '.join(f'{m} recall clean → perturbed' for m in show) + ' |', '|---|---|' + '---|' * len(show)]
    for k in PERTURBATIONS:
        rr = {r['method']: r for r in rob if r['perturbation'] == k}
        k = k + (' *' if k in DESIGNED_FOR else '')
        md.append(f'| {k} | {rr["rules"]["n_scam_changed"]} | ' + ' | '.join(f'{fmt(rr[m]["recall_clean"])} → {fmt(rr[m]["recall_perturbed"])}' for m in show) + ' |')
    md += ['', '| Perturbation | Honest changed | ' + ' | '.join(f'{m} FPR clean → perturbed' for m in show) + ' |', '|---|---|' + '---|' * len(show)]
    for k in PERTURBATIONS:
        rr = {r['method']: r for r in rob if r['perturbation'] == k}
        k = k + (' *' if k in DESIGNED_FOR else '')
        md.append(f'| {k} | {rr["rules"]["n_ok_changed"]} | ' + ' | '.join(f'{fmt(rr[m]["fpr_clean"])} → {fmt(rr[m]["fpr_perturbed"])}' for m in show) + ' |')
    md += ['', '\\* the v4.2 text clean-up was written to undo this kind of disguise, after these perturbations were chosen, so those rows are a development result, not an independent one. '
           'Unstarred rows (typos, dropped vowels, upper case, padding) are not addressed by the clean-up.', '']

    # ---- error analysis (rules, tfidf_lr on protocol B)
    md += ['## 6. Where the methods fail (Protocol B)', '']
    for m in ('rules', 'fused_lr'):
        fn = [i for i in range(len(y)) if y[i] == 1 and not PB[m][i]]; fp = [i for i in range(len(y)) if y[i] == 0 and PB[m][i]]
        md += [f'**{m}** — {len(fn)} missed scams, {len(fp)} false alarms.', '']
        md += [f'- missed [{source[i]}/{lang[i]}]: {texts[i][:140]}' for i in fn[:12]] + [f'- false alarm [{source[i]}/{lang[i]}]: {texts[i][:140]}' for i in fp[:12]] + ['']

    # ---- annotation sheet for Experiment 4
    rng = random.Random(SEED)
    flagged = [i for i in range(len(y)) if rs[i]['score'] >= 3]
    pick = sorted(rng.sample(flagged, min(60, len(flagged))))
    import csv
    with open(os.path.join(OUT, 'annotation_sheet.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['id', 'language_label', 'message', 'tactic', 'evidence_quoted_by_engine',
                                       'a1_tactic_present(1/0)', 'a1_evidence_supports_tactic(1/0)', 'a2_tactic_present(1/0)', 'a2_evidence_supports_tactic(1/0)'])
        for i in pick:
            for t, ev in rs[i]['evidence'].items():
                w.writerow([i, lang[i], texts[i], t, ' | '.join(ev), '', '', '', ''])
    with open(os.path.join(OUT, 'tactic_recall_sheet.csv'), 'w', newline='', encoding='utf-8-sig') as f:     # annotators must NOT see the system's output
        w = csv.writer(f); w.writerow(['id', 'message', 'a1_tactics_present', 'a2_tactics_present'])
        rsamp = sorted(rng.sample(range(len(y)), min(80, len(y))))
        for i in rsamp: w.writerow([i, texts[i], '', ''])
    with open(os.path.join(OUT, 'tactic_recall_key.csv'), 'w', newline='', encoding='utf-8-sig') as f:         # keep this away from annotators
        w = csv.writer(f); w.writerow(['id', 'system_tactics'])
        for i in rsamp: w.writerow([i, ';'.join(rs[i]['tactics'])])
    with open(os.path.join(OUT, 'language_validation_sheet.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f); w.writerow(['id', 'message', 'predicted_language', 'true_language(en|hi|ne|hinglish|ne-roman|mixed|other)'])
        for l in sorted(set(lang)):
            members = [i for i in range(len(y)) if lang[i] == l]
            for i in sorted(rng.sample(members, min(20, len(members)))): w.writerow([i, texts[i], l, ''])
    md += ['## 7. Explainability (Experiment 4) — needs human annotators', '',
           'Not computed here. `results/annotation_sheet.csv` lists every tactic the engine reported on a random sample of 60 flagged messages, with the quoted evidence. '
           'Have two independent annotators (native speakers for Hindi/Nepali rows) fill the four 1/0 columns *without seeing each other\'s answers*, then run '
           '`python3 experiments/score_annotations.py results/annotation_sheet.csv` for tactic precision, evidence precision and Cohen\'s κ. '
           '**Tactic recall:** `results/tactic_recall_sheet.csv` has 80 random messages *without* the engine\'s output; the two annotators independently list the tactics present '
           '(' + ', '.join(TACTICS) + '; separated by `;`, or `none`). `tactic_recall_key.csv` holds the engine\'s tactics and is joined by the scorer: `python3 experiments/score_annotations.py --recall results/tactic_recall_sheet.csv`.', '',
           '## 7b. Language identification — needs a native-speaker check', '',
           '`results/language_validation_sheet.csv` samples up to 20 messages per predicted label. A reader fills `true_language`; `python3 experiments/score_annotations.py --language results/language_validation_sheet.csv` reports accuracy and the confusion matrix. Until then the per-language rows in section 3 are labelled by an unvalidated heuristic.', '']

    md += ['## 8. Reproduce', '', '```', 'python3 experiments/run_experiments.py', '```', '',
           '`results/results.json` (`manifest`) records the SHA-256, size, class counts and cluster count of **every** data file, including `--extra` files, '
           'plus the SHA-256 of `src/engine.js`, `classifier.js` and `hybrid.js`. To freeze the system before a final test, record these hashes first and check they are unchanged afterwards.', '']
    open(os.path.join(OUT, 'results.md'), 'w', encoding='utf-8').write('\n'.join(md))
    json.dump(results, open(os.path.join(OUT, 'results.json'), 'w', encoding='utf-8'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    print('wrote', os.path.join(OUT, 'results.md'))

if __name__ == '__main__':
    main()
