#!/usr/bin/env python3
"""Score one candidate's returned screening sheet against the private key, only on the language(s) they claim.
    python3 validation/tools/score_screening.py RETURNED.csv --key screening_KEY_do_not_send.csv --languages "Romanised Nepali" Hindi [--pass-rate 0.90]
A row counts as correct only if the label equals the reference; `unsure` and blanks count as not correct and are shown. The rule is a screening
aid: look at every miss before rejecting anyone (the reference labels are the developer's and may be wrong or ambiguous). Exit 0 = meets the rate."""
import argparse, collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('returned'); ap.add_argument('--key', required=True); ap.add_argument('--languages', nargs='+', required=True)
    ap.add_argument('--pass-rate', type=float, default=0.90); a = ap.parse_args()
    key = {r['id'].strip(): r for r in C.read_csv(a.key)}; ret = {r['id'].strip(): (r.get('label') or '').strip() for r in C.read_csv(a.returned)}
    bad = [k for k in ret if k not in key]
    if bad: sys.exit(f'ids not in the key: {bad[:5]}')
    ok = True
    for lg in a.languages:
        ids = [k for k, r in key.items() if r['language'] == lg]
        if not ids: print(f'{lg}: no screening items for this language'); ok = False; continue
        c = sum(ret.get(k) == key[k]['reference'] for k in ids); u = sum(ret.get(k, '') in ('', 'unsure') for k in ids)
        lo, hi = C.wilson(c, len(ids)); rate = c / len(ids); ok &= rate >= a.pass_rate
        print(f'{lg}: {c}/{len(ids)} = {rate:.0%} (Wilson {lo:.2f}-{hi:.2f}); unsure or blank {u}; misses: {[k for k in ids if ret.get(k) != key[k]["reference"]]}')
    print('MEETS the screening rate' if ok else 'BELOW the screening rate or no items: review the misses before deciding'); sys.exit(0 if ok else 1)
if __name__ == '__main__': main()
