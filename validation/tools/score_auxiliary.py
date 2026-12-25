#!/usr/bin/env python3
"""Score the frozen rules detector on the AUXILIARY set, once, after two humans have labelled it and label_final is complete.
    python3 validation/tools/score_auxiliary.py validation/auxiliary/aux_collect.csv [--publisher validation/auxiliary/publisher_labels_PRIVATE.csv]
Refuses to run while any label_final is blank or not scam|ok, or while label_1/label_2 are missing (no human labels, no scoring: this prevents peeking).
Writes results/auxiliary_results.md, headed as auxiliary, not headline. The publisher labels are used only to measure how often they disagree with the human labels."""
import argparse, collections, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
NODE = ("const e=require('./src/engine.js');const r=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(r.map(t=>e.analyse(t).level)))")
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--publisher'); a = ap.parse_args()
    rows = C.read_csv(a.csv)
    bad = [r['id'] for r in rows if r.get('label_final', '').strip() not in ('scam', 'ok') or r.get('label_1', '').strip() not in ('scam', 'ok', 'unsure') or r.get('label_2', '').strip() not in ('scam', 'ok', 'unsure')]
    if bad: sys.exit(f'REFUSED: {len(bad)} row(s) lack human labels (label_1, label_2) or an adjudicated label_final of scam|ok, e.g. {bad[:5]}. Nothing was scored.')
    p = subprocess.run(['node', '-e', NODE], input=json.dumps([r['text'] for r in rows]), capture_output=True, text=True, encoding='utf-8', cwd=C.ROOT)
    if p.returncode: sys.exit(p.stderr)
    lv = json.loads(p.stdout); f = lambda k, n: '%d/%d (%.2f, 95%% Wilson %.2f-%.2f)' % ((k, n, k / n) + C.wilson(k, n)) if n else '-'
    out = ['# Auxiliary benchmark results (public data; NOT headline results)', '', 'Frozen rules detector, `VERSION` ' + open(os.path.join(C.ROOT, 'VERSION')).read().strip() + '. Flagged = caution or high. '
           'Provenance is aggregator-level only and every row is `unknown`; labels are human (two labellers, adjudicated) under Satya\'s definition, not the publisher\'s.', '',
           '| Language | Scams flagged | Honest flagged |', '|---|---|---|']
    for lg in sorted({r['language'] for r in rows}) + ['all']:
        rs = [(r['label_final'], x) for r, x in zip(rows, lv) if lg == 'all' or r['language'] == lg]
        sc = [x for g, x in rs if g == 'scam']; ok = [x for g, x in rs if g == 'ok']
        out.append(f'| {lg} | {f(sum(x != "low" for x in sc), len(sc))} | {f(sum(x != "low" for x in ok), len(ok))} |')
    if a.publisher:
        pub = {r['id']: r['publisher_is_scam_label'].strip() for r in C.read_csv(a.publisher)}; both = [(pub[r['id']], r['label_final']) for r in rows if r['id'] in pub]
        dis = sum((x == '1') != (y == 'scam') for x, y in both); out += ['', f'Publisher label disagrees with the adjudicated human label on {dis} of {len(both)} messages ({dis / max(1, len(both)):.0%}).']
    os.makedirs(os.path.join(C.ROOT, 'results'), exist_ok=True); open(os.path.join(C.ROOT, 'results', 'auxiliary_results.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out))
if __name__ == '__main__': main()
