#!/usr/bin/env python3
"""Scores the human-annotation sheets written by run_experiments.py.

  score_annotations.py [results/annotation_sheet.csv]      explainability: tactic precision, evidence precision, kappa, coverage, agreement
  score_annotations.py --recall results/tactic_recall_sheet.csv [--key results/tactic_recall_key.csv]
                                                            tactic recall of the engine against what annotators found independently
  score_annotations.py --language results/language_validation_sheet.csv
                                                            accuracy and confusion matrix of detectLanguage()
"""
import csv, sys, os
for _s in (sys.stdout, sys.stderr):                       # never crash on Devanagari when the console is cp1252
    try: _s.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass
from collections import Counter, defaultdict

def read(p):
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import csvio
    return csvio.read_rows(p)
def kappa(pairs):
    n = len(pairs)
    if n == 0: return float('nan')
    po = sum(a == b for a, b in pairs) / n
    cats = {c for p in pairs for c in p}
    ca, cb = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    pe = sum(ca[c] * cb[c] for c in cats) / n ** 2
    return 1.0 if pe == 1 else (po - pe) / (1 - pe)

def explain(path):
    rows = read(path); N = len(rows)
    for k, name in (('tactic_present', 'tactic present'), ('evidence_supports_tactic', 'evidence supports tactic')):
        ans = {a: [r[f'a{a}_{k}(1/0)'].strip() for r in rows] for a in (1, 2)}
        print(f'\n{name}  ({N} rows)')
        for a in (1, 2):
            v = [x for x in ans[a] if x in ('0', '1')]
            print(f'  annotator {a}: coverage {len(v)}/{N}; "yes" rate {sum(map(int, v))}/{len(v)}' + (f' = {sum(map(int, v)) / len(v):.2f}' if v else ''))
        both = [(x, y) for x, y in zip(ans[1], ans[2]) if x in ('0', '1') and y in ('0', '1')]
        agree = sum(x == y for x, y in both)
        print(f'  both answered: {len(both)}/{N}; agreed on {agree}/{len(both)}' + (f' ({agree / len(both):.0%}); Cohen kappa {kappa(both):.2f}' if both else ''))
        if both:   # engine precision using only rows where the annotators agree, and the disputed rows separately
            yes = sum(1 for x, y in both if x == y == '1'); no = sum(1 for x, y in both if x == y == '0')
            print(f'  agreed-yes {yes}, agreed-no {no}, disputed {len(both) - agree}  -> precision on agreed rows {yes / max(1, yes + no):.2f} (disputed rows excluded; adjudicate them)')

def recall(path, key):
    rows = read(path); sysmap = {r['id']: set(filter(None, r['system_tactics'].split(';'))) for r in read(key)}
    parse = lambda s: {t.strip() for t in s.replace(',', ';').split(';') if t.strip()}
    done = [r for r in rows if r['a1_tactics_present'].strip() or r['a2_tactics_present'].strip()]
    both = [r for r in rows if r['a1_tactics_present'].strip() and r['a2_tactics_present'].strip()]
    print(f'{len(rows)} rows; annotator 1 {sum(bool(r["a1_tactics_present"].strip()) for r in rows)}, annotator 2 {sum(bool(r["a2_tactics_present"].strip()) for r in rows)}, both {len(both)}.')
    print('Write "none" for a message with no tactic.')
    def ann(r, a): return parse(r[f'a{a}_tactics_present']) - {'none'}
    for name, truth in (('annotator 1', lambda r: ann(r, 1)), ('annotator 2', lambda r: ann(r, 2)), ('consensus (both listed it)', lambda r: ann(r, 1) & ann(r, 2))):
        pool = both if name.startswith('cons') else [r for r in rows if r[f'a{name[-1]}_tactics_present'].strip()] if name[-1] in '12' else both
        tp = fn = fp = 0; miss = defaultdict(int)
        for r in pool:
            t, s = truth(r), sysmap[r['id']]
            tp += len(t & s); fn += len(t - s); fp += len(s - t)
            for m in t - s: miss[m] += 1
        print(f'{name}: tactic recall {tp}/{tp + fn} = {tp / max(1, tp + fn):.2f}; tactic precision {tp}/{tp + fp} = {tp / max(1, tp + fp):.2f}; most-missed: {dict(sorted(miss.items(), key=lambda x: -x[1])[:5])}')
    pairs = [(frozenset(ann(r, 1)), frozenset(ann(r, 2))) for r in both]
    print(f'annotators agree exactly on the full tactic set for {sum(a == b for a, b in pairs)}/{len(pairs)} messages')

def language(path):
    rows = [r for r in read(path) if r['true_language(en|hi|ne|hinglish|ne-roman|mixed|other)'].strip()]
    if not rows: print('no true_language answers yet'); return
    pairs = [(r['predicted_language'], r['true_language(en|hi|ne|hinglish|ne-roman|mixed|other)'].strip()) for r in rows]
    print(f'{len(pairs)} labelled; accuracy {sum(a == b for a, b in pairs) / len(pairs):.2f}')
    labs = sorted({x for p in pairs for x in p}); c = Counter(pairs)
    print('rows = predicted, columns = true'); print(' ' * 12 + ''.join(f'{l[:9]:>10}' for l in labs))
    for a in labs: print(f'{a[:11]:<12}' + ''.join(f'{c[(a, b)]:>10}' for b in labs))

if __name__ == '__main__':
    a = sys.argv[1:]
    if a[:1] == ['--recall']:
        key = a[a.index('--key') + 1] if '--key' in a else os.path.join(os.path.dirname(a[1]), 'tactic_recall_key.csv'); recall(a[1], key)
    elif a[:1] == ['--language']: language(a[1])
    else: explain(a[0] if a else 'results/annotation_sheet.csv')
