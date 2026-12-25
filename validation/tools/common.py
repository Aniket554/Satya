"""Shared helpers for the validation kit."""
import csv, hashlib, math, os, sys, unicodedata, re, json
for _s in (sys.stdout, sys.stderr):                       # Windows consoles/redirects may be cp1252; never crash on Devanagari
    try: _s.reconfigure(encoding="utf-8", errors="replace")
    except Exception: pass
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
VAL = os.path.join(ROOT, 'validation')
sys.path.insert(0, os.path.join(ROOT, 'experiments'))
import run_experiments as R            # the same harness the development results came from

LANGS = ['en', 'hi', 'ne', 'hinglish', 'ne-roman', 'mixed', 'other']
COLUMNS = ['id', 'text', 'campaign', 'source_type', 'language', 'label_1', 'label_2', 'label_final', 'notes']
TEST_ELIGIBLE = ('real_received', 'public_verbatim')     # only these source types can carry an independent-test claim
TEST_FRACTION = 0.30                                     # default share of campaigns split.py puts in the sealed test
FREEZE_GLOBS = ['VERSION', 'build.js', 'src/*.js', 'src/page.html', 'experiments/*.py', 'experiments/*.js', 'experiments/*.json', 'docs/TAXONOMY.md', 'docs/DATASET_SCHEMA.md', 'docs/ANNOTATION_PROTOCOL.md', 'docs/V5_4_SPEC_FINAL.md', 'docs/V1_4_RESEARCH_DESIGN.md', 'docs/V1_5_RESEARCH_DESIGN.md', 'validation/data/test_tactics.csv', 'validation/pilot/external/*.csv', 'experiments/legacy/*.js',
                'validation/tools/*.py', 'validation/tools/*.js', 'validation/tools/*.sh', 'validation/tests/*.py', 'validation/GUIDELINES.md', 'validation/RUNBOOK.md', 'paper/PREREGISTRATION.md', 'test/*.js']
def ineligible_rows(rows):
    """Rows whose source_type cannot carry an independent-test claim."""
    return [r for r in rows if (r.get('source_type') or '').strip() not in TEST_ELIGIBLE]
def freeze_files():
    """Every code, configuration, guideline and test file that can influence the final result (relative paths with forward slashes on every OS, sorted)."""
    import glob
    return sorted({os.path.relpath(p, ROOT).replace(os.sep, '/') for g in FREEZE_GLOBS for p in glob.glob(os.path.join(ROOT, g))})

def sha256_file(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()
def read_csv(path):
    import csvio                                      # tolerant reader (BOM, UTF-16, ; or tab separators, quoted line breaks)
    return csvio.read_rows(path)
def write_csv(path, rows, cols):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:     # BOM so Excel shows Devanagari correctly
        w = csv.DictWriter(f, fieldnames=cols, extrasaction='ignore'); w.writeheader(); w.writerows(rows)
def norm_key(t):
    return re.sub(r'\s+', ' ', unicodedata.normalize('NFC', t).lower()).strip()
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'), float('nan'))
    p = k / n; d = 1 + z * z / n; c = p + z * z / (2 * n); h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return (max(0.0, (c - h) / d), min(1.0, (c + h) / d))
def kappa(a, b):
    pairs = [(x, y) for x, y in zip(a, b) if x and y]; n = len(pairs)
    if not n: return float('nan')
    po = sum(x == y for x, y in pairs) / n; cats = {c for p in pairs for c in p}
    ca = {c: sum(x == c for x, _ in pairs) for c in cats}; cb = {c: sum(y == c for _, y in pairs) for c in cats}
    pe = sum(ca[c] * cb[c] for c in cats) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)
def near_dup_pairs(texts_a, texts_b=None, thr=0.85):
    """Pairs (i, j) with char-n-gram TF-IDF cosine >= thr; within texts_a if texts_b is None, else a x b."""
    import numpy as np
    v = R.char_vec(); allt = list(texts_a) + list(texts_b or []); M = v.fit_transform(allt)
    A = M[:len(texts_a)]; B = A if texts_b is None else M[len(texts_a):]
    S = (A @ B.T).toarray()
    if texts_b is None: S = np.triu(S, 1)
    ii, jj = np.where(S >= thr)
    return [(int(i), int(j), float(S[i, j])) for i, j in zip(ii, jj)]
