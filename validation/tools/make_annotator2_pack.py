#!/usr/bin/env python3
"""Build a BLIND second-annotator pack from the pilot-B sheet: rows shuffled (seeded) and given opaque ids, so neither row order nor id order
reveals the class (the source sheet lists all scams first, then all ordinary messages). Writes, in --out:
  annotator2_blind.csv / .xlsx   send these (xlsx has a scam/ok/unsure dropdown)
  annotator2_KEY_do_not_send.csv  opaque id -> original id (keep private)
    python3 validation/tools/make_annotator2_pack.py --out validation/pilot/annotator2_pack [--seed 2027]"""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--src', default=os.path.join(C.ROOT, 'validation', 'pilot', 'external', 'pilot_B_50_links_removed.csv'))
    ap.add_argument('--out', required=True); ap.add_argument('--seed', type=int, default=2027); a = ap.parse_args()
    rows = C.read_csv(a.src); rnd = random.Random(a.seed); order = list(range(len(rows))); rnd.shuffle(order)
    codes = rnd.sample(range(100, 1000), len(rows)); os.makedirs(a.out, exist_ok=True)
    blind, key = [], []
    for pos, i in enumerate(order):
        r = rows[i]; oid = f'P{codes[pos]}'
        blind.append(dict(id=oid, text=r['text'], language=r['language'], annotator_2_label='', notes='')); key.append(dict(opaque_id=oid, original_id=r['id']))
    C.write_csv(os.path.join(a.out, 'annotator2_blind.csv'), blind, ['id', 'text', 'language', 'annotator_2_label', 'notes'])
    C.write_csv(os.path.join(a.out, 'annotator2_KEY_do_not_send.csv'), key, ['opaque_id', 'original_id'])
    try:
        import openpyxl
        from openpyxl.worksheet.datavalidation import DataValidation
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'labels'; ws.append(['id', 'text', 'language', 'annotator_2_label', 'notes'])
        for r in blind: ws.append([r['id'], r['text'], r['language'], '', ''])
        dv = DataValidation(type='list', formula1='"scam,ok,unsure"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'D2:D{len(blind) + 1}')
        ws.column_dimensions['B'].width = 90; ws.column_dimensions['D'].width = 18
        for row in ws.iter_rows(min_row=2):
            row[1].alignment = openpyxl.styles.Alignment(wrap_text=True, vertical='top')
        wb.save(os.path.join(a.out, 'annotator2_blind.xlsx'))
    except ImportError:
        print('openpyxl is not installed: wrote the CSV only (pip install openpyxl to also get the Excel copy)')
    print(f'wrote {len(blind)} shuffled rows with opaque ids to {a.out}; the key is annotator2_KEY_do_not_send.csv (never send it).')
if __name__ == '__main__': main()
