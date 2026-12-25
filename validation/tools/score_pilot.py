#!/usr/bin/env python3
"""Score the external pilot files with the frozen rules detector and write results/pilot_results.md.

    python validation/tools/score_pilot.py

These are DEVELOPMENT-STAGE pilots (single labeller, partly unverified provenance, constructed benign messages). Nothing here is a test result.
Flagged = level caution or high. Reads validation/pilot/external/*.csv (column `message_text` or `text`; label `scam`, otherwise treated as ok)."""
import glob, json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
NODE = ("const e=require('./src/engine.js');const r=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "console.log(JSON.stringify(r.map(t=>{const a=e.analyse(t);return [a.level,a.score]})))")
FILES = [('A', 'pilot_A_external_50.csv'), ('B', 'pilot_B_50_links_removed.csv')]

def score(texts):
    p = subprocess.run(['node', '-e', NODE], input=json.dumps(texts), capture_output=True, text=True, encoding='utf-8', cwd=C.ROOT)
    if p.returncode: sys.exit(p.stderr)
    return json.loads(p.stdout)

def row(name, rs):
    sc = [x for g, x, _ in rs if g == 'scam']; ok = [x for g, x, _ in rs if g != 'scam']
    tp = sum(x != 'low' for x in sc); fp = sum(x != 'low' for x in ok)
    f = lambda k, n: '%d/%d (%.2f, 95%% Wilson %.2f-%.2f)' % ((k, n, k / n) + C.wilson(k, n)) if n else '-'
    return f'| {name} | {f(tp, len(sc))} | {f(fp, len(ok))} |'

def main():
    out = ['# Pilot results (development-stage; not a test result)', '',
           'Frozen rules detector, `VERSION` ' + open(os.path.join(C.ROOT, 'VERSION')).read().strip() + '. Flagged = caution or high. Single labeller; benign messages are constructed or unverified; '
           'pilot B uses the link-removed text (the same text a second annotator sees).', '', '| Group | Scams flagged | Benign messages flagged |', '|---|---|---|']
    allrows = []; missed = []
    for tag, fn in FILES:
        path = os.path.join(C.ROOT, 'validation', 'pilot', 'external', fn)
        rows = C.read_csv(path); texts = [r.get('message_text') or r.get('text') for r in rows]; res = score(texts)
        rs = [(r['label'], x[0], r.get('language', '')) for r, x in zip(rows, res)]
        out.append(row(f'Pilot {tag} (all)', rs)); allrows += rs
        for lang in sorted({l for _, _, l in rs}): out.append(row(f'Pilot {tag}, {lang}', [t for t in rs if t[2] == lang]))
        missed += [(tag, r.get('message_id') or r.get('id'), t[:60]) for r, t, x in zip(rows, texts, res) if r['label'] == 'scam' and x[0] == 'low']
    out.insert(6, row('Both pilots (all)', allrows))
    out += ['', '## Scams the rules did not flag (development evidence for a later version, not for the frozen one)', ''] + [f'- Pilot {t} {i}: {s}' for t, i, s in missed]
    os.makedirs(os.path.join(C.ROOT, 'results'), exist_ok=True)
    open(os.path.join(C.ROOT, 'results', 'pilot_results.md'), 'w', encoding='utf-8').write('\n'.join(out) + '\n'); print('\n'.join(out[:12]))
main()
