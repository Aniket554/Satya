#!/usr/bin/env python3
"""Build a BLIND qualification (screening) sheet for annotator candidates. It is NOT research data: items come from the pilot-A file (public alerts,
translations, constructed controls) plus a few Hinglish development messages, with reference labels set by the developer; candidates label only
the rows in the language(s) they claim. Shuffled, opaque ids (Q###), private key.
    python3 validation/tools/make_screening_pack.py --out validation/pilot/screening_pack [--seed 2027]"""
import argparse, collections, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--out', required=True); ap.add_argument('--seed', type=int, default=2027); a = ap.parse_args()
    items = []
    for r in C.read_csv(os.path.join(C.ROOT, 'validation', 'pilot', 'external', 'pilot_A_external_50.csv')):
        items.append(dict(text=r['message_text'], language=r['language'], ref='scam' if r['label'].strip() == 'scam' else 'ok', origin='pilot_A:' + r['message_id']))
    import subprocess, json
    import subprocess, json
    pool = []
    for f in ('sach_templates', 'nepali'):
        for l in open(os.path.join(C.ROOT, 'eval', f + '.tsv'), encoding='utf-8').read().strip().splitlines():
            lab, t = l.split('\t')[:2]; pool.append((lab, t, f))
    js = subprocess.run(['node', '-e', "const e=require(process.argv[1]);const t=JSON.parse(require('fs').readFileSync(0,'utf8'));console.log(JSON.stringify(t.map(x=>e.analyse(x).language)))", os.path.join(C.ROOT, 'src', 'engine.js')],
                        input=json.dumps([t for _, t, _ in pool]), capture_output=True, text=True, encoding='utf-8').stdout
    langs = json.loads(js); cap = {'hinglish': ('Hinglish', 5), 'ne-roman': ('Romanised Nepali', 6), 'ne': ('Nepali', 5)}; picked = collections.Counter()
    for (lab, t, f), lg in zip(pool, langs):
        if lg in cap and picked[(lg, lab)] < cap[lg][1]: picked[(lg, lab)] += 1; items.append(dict(text=t, language=cap[lg][0], ref=lab, origin=f + ' (development, constructed)'))
    rnd = random.Random(a.seed); rnd.shuffle(items); codes = rnd.sample(range(100, 1000), len(items)); os.makedirs(a.out, exist_ok=True)
    blind = [dict(id=f'Q{c}', text=i['text'], language=i['language'], label='', notes='') for c, i in zip(codes, items)]
    C.write_csv(os.path.join(a.out, 'screening_blind.csv'), blind, ['id', 'text', 'language', 'label', 'notes'])
    C.write_csv(os.path.join(a.out, 'screening_KEY_do_not_send.csv'), [dict(id=b['id'], language=b['language'], reference=i['ref'], origin=i['origin']) for b, i in zip(blind, items)], ['id', 'language', 'reference', 'origin'])
    try:
        import openpyxl
        from openpyxl.worksheet.datavalidation import DataValidation
        wb = openpyxl.Workbook(); ws = wb.active; ws.title = 'screening'; ws.append(['id', 'text', 'language', 'label', 'notes'])
        for b in blind: ws.append([b['id'], b['text'], b['language'], '', ''])
        dv = DataValidation(type='list', formula1='"scam,ok,unsure"', allow_blank=True); ws.add_data_validation(dv); dv.add(f'D2:D{len(blind) + 1}')
        ws.column_dimensions['B'].width = 90; ws.column_dimensions['D'].width = 14
        wb.save(os.path.join(a.out, 'screening_blind.xlsx'))
    except ImportError:
        print('openpyxl is not installed: wrote the CSV only (pip install openpyxl to also get the Excel copy)')
    print(f'wrote {len(blind)} screening items to {a.out}:', dict(collections.Counter(b['language'] for b in blind)))
if __name__ == '__main__': main()
