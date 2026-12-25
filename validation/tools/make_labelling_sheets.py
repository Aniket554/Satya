#!/usr/bin/env python3
"""Blind labelling sheets for two independent labellers.

    python3 validation/tools/make_labelling_sheets.py validation/pilot/collect.csv --out validation/pilot

collect.csv has the columns id,text,campaign,source_type,language (no labels; extra columns are ignored). Writes labeller1.csv and
labeller2.csv with only id, text, label, notes. The two sheets list the messages in different random orders (seeded), carry no
campaign, source or language hints, and no label from anyone else, so the labellers cannot copy each other or be nudged by metadata.
Give each labeller only their own sheet. After both are filled: merge_labels.py."""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--out', required=True); ap.add_argument('--seed', type=int, default=2027); a = ap.parse_args()
    rows = C.read_csv(a.csv); need = {'id', 'text', 'campaign', 'language'}
    if not rows or need - set(rows[0]): sys.exit(f'{a.csv} needs columns {sorted(need)}')
    ids = [r['id'].strip() for r in rows]
    if len(set(ids)) != len(ids) or '' in ids: sys.exit('ids must be unique and non-empty')
    os.makedirs(a.out, exist_ok=True)
    for k in (1, 2):
        order = list(rows); random.Random(f'{a.seed}-{k}').shuffle(order)
        C.write_csv(os.path.join(a.out, f'labeller{k}.csv'), [dict(id=r['id'].strip(), text=r['text'], label='', notes='') for r in order], ['id', 'text', 'label', 'notes'])
    print(f'{len(rows)} messages -> labeller1.csv and labeller2.csv in {a.out}. Label values: scam | ok | unsure. Give each person only their own file.')
if __name__ == '__main__': main()
