#!/usr/bin/env python3
"""Final evaluation on the sealed test set. Runs ONCE.

    python3 validation/tools/final_eval.py --dry-run [--with-transformers]   # rehearsal on development data; always safe
    python3 validation/tools/final_eval.py [--with-transformers]             # the real thing

The real run (1) checks every frozen file and the sealed test file against validation/FREEZE.json and aborts on any change,
(2) refuses if the test set was already opened (pass --reopen "reason" to override; the reason and the count go into the report),
(3) writes the opening into validation/FINAL_LOG.json BEFORE evaluating, so a crash cannot hide a look at the test set,
(4) trains the learned methods on validation/data/train.csv + val.csv (+ the 180 development messages unless --no-dev) and tests them
once. Language, label, campaign and stress tags come from the human-checked file; the engine's own language guess is scored against the human one.
Always rehearse with --dry-run first (and with --with-transformers if you will use them) so a bug cannot burn the test set."""
import argparse, datetime, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
R = C.R
SELECT = ['rules', 'rules_v4_1', 'nb', 'tfidf_lr', 'tfidf_svm', 'word_lr', 'rules_or_nb', 'rules_or_lr', 'rules_and_lr', 'fused_lr']
TRANSFORMERS = {'mbert': 'bert-base-multilingual-cased', 'xlmr': 'xlm-roberta-base', 'muril': 'google/muril-base-cased'}

def dev_rows():
    out = []
    for s in R.SOURCES:
        for l in open(os.path.join(C.ROOT, 'eval', s + '.tsv'), encoding='utf-8').read().strip().splitlines():
            lab, t = l.split('\t')[:2]; out.append((t, int(lab == 'scam')))
    return out

def predict_all(tr_t, tr_y, te_t, with_tf):
    P = R.fit_predict(tr_t, tr_y, te_t); note = ''
    if with_tf:                                                  # no try/except: a failure must stop the run, never skip the models silently
        import transformer_baseline as T
        for k, name in TRANSFORMERS.items():
            X = T.embed(name, list(tr_t) + list(te_t), revision=T.REVISIONS.get(k)); P[k] = R.lr().fit(X[:len(tr_t)], np.asarray(tr_y)).predict(X[len(tr_t):]).astype(bool)
    return P, note

def unpinned():
    import transformer_baseline as T
    return [k for k in TRANSFORMERS if not T.REVISIONS.get(k)]

def preflight_transformers(require_pins):
    """Load both models and embed one text. Called BEFORE anything is logged, so a missing package or a failed download aborts
    without opening the test set."""
    try:
        import transformer_baseline as T
        if require_pins and unpinned(): sys.exit(f'ABORT: model revisions are not pinned for {unpinned()}. Fill experiments/model_revisions.json (see its _comment), re-run release_check, then freeze. Nothing was logged and the test set was not opened.')
        for k, name in TRANSFORMERS.items(): T.embed(name, ['preflight'], revision=T.REVISIONS.get(k))
    except Exception as e:
        sys.exit(f'ABORT: --with-transformers was requested but the transformer models cannot be used here ({type(e).__name__}: {e}). '
                 'Nothing was logged and the test set was not opened. Install torch and transformers and make sure the models can be downloaded, or run without --with-transformers (and then do not report transformer results).')

def evaluate(tr_t, tr_y, te_t, y, lang, camp, title, with_tf, extra_notes, stress=None):
    y = np.asarray(y); P, tnote = predict_all(tr_t, tr_y, te_t, with_tf)
    names = [m for m in SELECT + list(TRANSFORMERS) if m in P]
    md = [f'# {title}', '', *extra_notes, '', f'Test set: {len(y)} messages ({int(y.sum())} scam, {int((1 - y).sum())} honest), {len(set(camp))} campaigns. '
          f'Training: {len(tr_t)} messages.', tnote, '']
    txt, res = R.table_block('Overall (95% bootstrap CI over messages)', P, y, names, R.SEED + 1); md += [txt]
    # cluster bootstrap over campaigns
    ucl = sorted(set(camp)); cs = {c: np.where(np.asarray(camp) == c)[0] for c in ucl}; rng = np.random.default_rng(R.SEED + 2)
    draws = [np.concatenate([cs[c] for c in rng.choice(ucl, len(ucl))]) for _ in range(1000)]
    md += [f'**Campaign-level bootstrap (resamples the {len(ucl)} campaigns).**', '', '| Method | Recall | FPR | F1 |', '|---|---|---|---|']
    for m in names:
        v = {k: np.array([R.point(P[m][ix], y[ix])[k] for ix in draws]) for k in ('recall', 'fpr', 'f1')}; pt = R.point(P[m], y)
        md.append(f'| {m} | ' + ' | '.join(R.fmt(pt[k], *R.ci(v[k])) for k in ('recall', 'fpr', 'f1')) + ' |')
    # language-ID check and per-language with Wilson intervals
    eng = [r['language'] for r in R.score_rules(list(te_t))]; lang = np.asarray(lang)
    md += ['', f'**Engine language guess vs human label:** accuracy {np.mean(np.asarray(eng) == lang):.2f} ({int(np.sum(np.asarray(eng) == lang))}/{len(lang)}). '
           'Per-language rows below use the HUMAN label.', '', '| Language | Scam / honest | ' + ' | '.join(f'{m} recall (Wilson) | {m} FPR (Wilson)' for m in ('rules', 'tfidf_lr', 'fused_lr')) + ' |',
           '|---|---|' + '---|---|' * 3]
    for l in C.LANGS:
        mk = lang == l; ns, no = int((y[mk] == 1).sum()), int((y[mk] == 0).sum())
        if ns + no == 0: continue
        cells = []
        for m in ('rules', 'tfidf_lr', 'fused_lr'):
            tp = int((P[m][mk] & (y[mk] == 1)).sum()); fp = int((P[m][mk] & (y[mk] == 0)).sum())
            r = C.wilson(tp, ns); f = C.wilson(fp, no)
            cells += [f'{tp / ns:.2f} [{r[0]:.2f}–{r[1]:.2f}]' if ns else 'n/a', f'{fp / no:.2f} [{f[0]:.2f}–{f[1]:.2f}]' if no else 'n/a']
        md.append(f'| {l}{"†" if ns < 30 or no < 30 else ""} | {ns} / {no} | ' + ' | '.join(cells) + ' |')
    md += ['', '† fewer than 30 messages in a class: do not interpret.', '']
    # false-alarm stress test: honest messages tagged `stress:<category>` in the notes column
    if stress is not None and any(stress):
        st = np.asarray(stress); md += ['**False-alarm stress test** (honest messages that contain suspicious-looking content; tag them `stress:<category>` in `notes`). False-alarm rate with Wilson 95% interval.', '',
              '| Category | Honest messages | ' + ' | '.join(f'{m}' for m in ('rules', 'rules_v4_1', 'tfidf_lr', 'fused_lr')) + ' |', '|---|---|' + '---|' * 4]
        for cat in sorted({s for s in stress if s}):
            mk = (st == cat) & (y == 0); n = int(mk.sum())
            md.append(f'| {cat}{"†" if n < 30 else ""} | {n} | ' + ' | '.join(f'{int(P[m][mk].sum())}/{n} = {P[m][mk].mean():.2f} [{C.wilson(int(P[m][mk].sum()), n)[0]:.2f}–{C.wilson(int(P[m][mk].sum()), n)[1]:.2f}]' for m in ('rules', 'rules_v4_1', 'tfidf_lr', 'fused_lr')) + ' |')
        md += ['', '† fewer than 30 messages.', '']
    # paired tests
    pairs = [(a, b) for a, b in [('rules', 'rules_v4_1'), ('tfidf_lr', 'rules'), ('fused_lr', 'rules'), ('rules_or_nb', 'rules'), ('rules_or_lr', 'rules'), ('mbert', 'rules'), ('xlmr', 'rules'), ('muril', 'rules'), ('xlmr', 'tfidf_lr'), ('muril', 'tfidf_lr'), ('muril', 'xlmr')] if a in P and b in P]
    sig = [(a, b) + R.mcnemar(P[a], P[b], y) for a, b in pairs]; adj = R.holm(np.array([s[4] for s in sig]))
    md += ['**Paired exact McNemar tests (Holm-adjusted).**', '', '| A | B | Only A right | Only B right | p | Holm p |', '|---|---|---|---|---|---|'] + \
          [f'| {a} | {b} | {oa} | {ob} | {p:.3f} | {pa:.3f} |' for (a, b, oa, ob, p), pa in zip(sig, adj)] + ['']
    # prevalence
    md += ['**Precision at lower scam prevalence (calculated from this test set\'s recall and FPR).**', '', '| Method | 50% | 10% | 1% |', '|---|---|---|---|']
    bi = R.boot_idx(len(y), R.SEED + 3)
    for m in ('rules', 'tfidf_lr', 'fused_lr') + tuple(k for k in TRANSFORMERS if k in P):
        bt = R.boot(P[m], y, bi); pt = R.point(P[m], y); cells = []
        for rho in (.5, .1, .01):
            with np.errstate(all='ignore'): pr = rho * bt['recall'] / (rho * bt['recall'] + (1 - rho) * bt['fpr'])
            v = rho * pt['recall'] / (rho * pt['recall'] + (1 - rho) * pt['fpr']); lo, hi = R.ci(np.where(np.isfinite(pr), pr, np.nan)); cells.append(R.fmt(v, lo, hi))
        md.append(f'| {m} | ' + ' | '.join(cells) + ' |')
    md += ['', '## Errors (rules) — for the paper\'s error analysis only. Changing the system after reading these makes this test set a development set.', '']
    for i in range(len(y)):
        if y[i] == 1 and not P['rules'][i]: md.append(f'- missed [{lang[i]}]: {te_t[i][:160]}')
        if y[i] == 0 and P['rules'][i]: md.append(f'- false alarm [{lang[i]}]: {te_t[i][:160]}')
    return '\n'.join(md) + '\n', res, P

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--dry-run', action='store_true'); ap.add_argument('--with-transformers', action='store_true')
    ap.add_argument('--no-dev', action='store_true'); ap.add_argument('--reopen', default=''); a = ap.parse_args()
    out = os.path.join(C.ROOT, 'results'); os.makedirs(out, exist_ok=True)
    if a.with_transformers: preflight_transformers(require_pins=not a.dry_run)
    if a.dry_run:
        dev = dev_rows(); src = [s for s in R.SOURCES for _ in open(os.path.join(C.ROOT, 'eval', s + '.tsv'), encoding='utf-8').read().strip().splitlines()]
        te = [i for i, s in enumerate(src) if s == 'nepali']; tr = [i for i, s in enumerate(src) if s != 'nepali']
        te_t = [dev[i][0] for i in te]; lang = [r['language'] for r in R.score_rules(te_t)]
        md, _, _ = evaluate([dev[i][0] for i in tr], [dev[i][1] for i in tr], te_t, [dev[i][1] for i in te], lang, ['nepali'] * len(te), 'DRY RUN (development data; not a result)', a.with_transformers,
                            ['**This is a rehearsal on development data (test = `nepali.tsv`, train = the other sources). It proves the pipeline runs. Do not report these numbers.**'])
        open(os.path.join(out, 'final_eval_DRYRUN.md'), 'w', encoding='utf-8').write(md); print('dry run OK -> results/final_eval_DRYRUN.md'); return
    fz_p, log_p = os.path.join(C.VAL, 'FREEZE.json'), os.path.join(C.VAL, 'FINAL_LOG.json')
    if not os.path.exists(fz_p): sys.exit('no FREEZE.json: run freeze.py first')
    fz = json.load(open(fz_p)); bad = [f for f, h in fz['files'].items() if not os.path.exists(os.path.join(C.ROOT, f)) or C.sha256_file(os.path.join(C.ROOT, f)) != h]
    tp = os.path.join(C.ROOT, fz['sealed']['file'])
    if C.sha256_file(tp) != fz['sealed']['sha256']: bad.append(fz['sealed']['file'] + ' (TEST FILE)')
    if bad: sys.exit('ABORT: these files differ from the frozen versions:\n  ' + '\n  '.join(bad) + '\nUndo the change, or re-freeze and report that the system changed.')
    pre_te = C.read_csv(tp); probs = []
    if C.ineligible_rows(pre_te): probs.append(f'{len(C.ineligible_rows(pre_te))} test row(s) have a source_type that is not eligible ({list(C.TEST_ELIGIBLE)})')
    if any(r.get('label_final') not in ('scam', 'ok') for r in pre_te): probs.append('some test rows have no final scam/ok label')
    if any(not (r.get('campaign') or '').strip() for r in pre_te): probs.append('some test rows have no campaign id')
    if probs: sys.exit('ABORT before opening the test set: ' + '; '.join(probs) + '. Nothing was logged.')
    log = json.load(open(log_p)) if os.path.exists(log_p) else []
    if log and not a.reopen: sys.exit(f'ABORT: the test set was already opened {len(log)} time(s), first on {log[0]["time"]}. Pass --reopen "reason" to override; it is reported.')
    log.append(dict(time=datetime.datetime.now(datetime.timezone.utc).isoformat(), freeze_sha256=C.sha256_file(fz_p), with_transformers=a.with_transformers, reason=a.reopen or 'first opening'))
    json.dump(log, open(log_p, 'w'), indent=1)                      # logged BEFORE evaluating
    tr = C.read_csv(os.path.join(C.VAL, 'data', 'train.csv')) + C.read_csv(os.path.join(C.VAL, 'data', 'val.csv')); te = C.read_csv(tp)
    tr_t = [r['text'] for r in tr]; tr_y = [int(r['label_final'] == 'scam') for r in tr]
    if not a.no_dev: d = dev_rows(); tr_t += [t for t, _ in d]; tr_y += [y for _, y in d]
    te_t = [r['text'] for r in te]; y = [int(r['label_final'] == 'scam') for r in te]
    import transformer_baseline as _T
    revs = ('Transformer revisions: ' + ', '.join(f'{m}={_T.REVISIONS.get(m, "UNPINNED")}' for m in TRANSFORMERS)) if a.with_transformers else 'No transformer baselines in this run.'
    notes = [revs, f'Frozen at {fz["created"]}; test file sha256 `{fz["sealed"]["sha256"][:16]}…`. **The test set has been opened {len(log)} time(s)**' + (f' (this time: {a.reopen})' if a.reopen else '') + '.']
    import re as _re
    stress = [(_re.search(r'stress:([\w-]+)', r['notes']) or [None, ''])[1] for r in te]
    md, res, P = evaluate(tr_t, tr_y, te_t, y, [r['language'] for r in te], [r['campaign'] for r in te], 'Final evaluation on the sealed test set', a.with_transformers, notes, stress)
    open(os.path.join(out, 'final_eval.md'), 'w', encoding='utf-8').write(md); json.dump(res, open(os.path.join(out, 'final_eval.json'), 'w'), indent=1, default=str)
    # Message-level predictions are exported without message text so pre-specified hypothesis
    # checks can use campaign clusters and paired methods without exposing the sealed corpus.
    pred_rows=[]
    for i,r in enumerate(te):
        row={'id':r['id'],'campaign':r['campaign'],'language':r['language'],'label_final':r['label_final']}
        for method, values in P.items(): row[method + '_pred']='1' if bool(values[i]) else '0'
        pred_rows.append(row)
    C.write_csv(os.path.join(out,'final_predictions.csv'),pred_rows,list(pred_rows[0].keys()) if pred_rows else ['id','campaign','language','label_final'])
    print('done -> results/final_eval.md, results/final_predictions.csv')
if __name__ == '__main__': main()
