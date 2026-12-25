#!/usr/bin/env python3
"""Score the returned second-annotator sheet against annotator 1 (the pilot-B labels). Run only after BOTH sets of labels exist.
    python3 validation/tools/score_annotator2.py RETURNED.csv --key annotator2_KEY_do_not_send.csv [--ann1 pilot_B_50_links_removed.csv] [--out DIR]
Checks the raw return (each id once, text unchanged, labels exactly scam|ok|unsure; blanks and invalid values are reported, never fixed),
then reports raw agreement and Cohen's kappa two ways (scam/ok where neither said unsure; three-class including unsure), unsure counts,
agreement per language, and writes disagreements.csv for the adjudicator (texts and both labels, with ids mapped back).
Annotator 1's labels are the pilot file's `label` column (`ham` is read as `ok`). Provenance is not touched: this scores human content labels only."""
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
OK = ('scam', 'ok', 'unsure')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('returned'); ap.add_argument('--key', required=True)
    ap.add_argument('--ann1', default=os.path.join(C.ROOT, 'validation', 'pilot', 'external', 'pilot_B_50_links_removed.csv')); ap.add_argument('--out', default='.'); a = ap.parse_args()
    ret = C.read_csv(a.returned); key = {r['opaque_id'].strip(): r['original_id'].strip() for r in C.read_csv(a.key)}
    a1 = {r['id'].strip(): r for r in C.read_csv(a.ann1)}; errs = []
    seen = collections.Counter(r['id'].strip() for r in ret)
    for k in key:
        if seen[k] != 1: errs.append(f'id {k}: appears {seen[k]} times (expected once)')
    for k in seen:
        if k not in key: errs.append(f'id {k}: not in the key')
    lab2 = {}
    for r in ret:
        k = r['id'].strip(); l = (r.get('annotator_2_label') or '').strip()
        if k not in key: continue
        if l not in OK: errs.append(f'id {k}: label "{l}" is not scam|ok|unsure (blank or invalid; fix with the annotator, not silently)')
        if r['text'].strip() != a1[key[k]]['text'].strip(): errs.append(f'id {k}: text differs from the original (edited?)')
        lab2[k] = l
    if errs: print('\n'.join(errs[:40])); sys.exit(1)
    rows = []
    for k, o in key.items():
        l1 = 'ok' if a1[o]['label'].strip() in ('ham', 'ok') else a1[o]['label'].strip(); rows.append(dict(opaque=k, original=o, l1=l1, l2=lab2[k], lang=a1[o]['language'], text=a1[o]['text']))
    def rep(name, rs):
        n = len(rs); ag = sum(r['l1'] == r['l2'] for r in rs)
        print(f'{name}: n={n}, raw agreement {ag}/{n} = {ag / max(1, n):.0%}, Cohen kappa {C.kappa([r["l1"] for r in rs], [r["l2"] for r in rs]):.2f}')
    two = [r for r in rows if r['l2'] in ('scam', 'ok')]
    rep('Primary (scam/ok, annotator 2 not unsure)', two); rep('Sensitivity (three-class, unsure as a class)', rows)
    print(f'annotator 2 unsure on {sum(r["l2"] == "unsure" for r in rows)} of {len(rows)}; annotator 1 has no unsure labels in the pilot file')
    for lg in sorted({r['lang'] for r in rows}): rep(f'  {lg}', [r for r in two if r['lang'] == lg])
    dis = [dict(original_id=r['original'], text=r['text'], language=r['lang'], label_1=r['l1'], label_2=r['l2'], label_final='', rationale='') for r in rows if r['l1'] != r['l2']]
    os.makedirs(a.out, exist_ok=True); C.write_csv(os.path.join(a.out, 'disagreements.csv'), dis, ['original_id', 'text', 'language', 'label_1', 'label_2', 'label_final', 'rationale'])
    print(f'{len(dis)} disagreements (incl. unsure) written to {os.path.join(a.out, "disagreements.csv")} for the adjudicator (not the developer if possible; disclose who adjudicated).')
    print('Reminder: annotator 1 is a single labeller of unverified origin for part of this file; this is a pilot agreement figure, not a test result.')
if __name__ == '__main__': main()
