#!/usr/bin/env python3
"""Merge two blind labelling sheets into the collection file and prepare adjudication.

    python3 validation/tools/merge_labels.py validation/pilot/collect.csv validation/pilot/labeller1.csv validation/pilot/labeller2.csv --out validation/pilot/collected.csv
    # a third person fills label_final in disagreements.csv (written next to --out), then:
    python3 validation/tools/merge_labels.py ... --adjudicated validation/pilot/disagreements.csv --out validation/pilot/collected.csv

Reports raw agreement and Cohen's kappa (for the pilot: kappa below 0.60 means the guidelines need fixing before labelling more),
lists the messages the labellers disagreed on, and lists 'unsure' counts. Refuses missing, unknown or invalid labels."""
import argparse, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
OK = ('scam', 'ok', 'unsure')
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('collect'); ap.add_argument('l1'); ap.add_argument('l2'); ap.add_argument('--out', required=True); ap.add_argument('--adjudicated'); a = ap.parse_args()
    base = C.read_csv(a.collect); lab = {}
    for k, p in ((1, a.l1), (2, a.l2)):
        lab[k] = {r['id'].strip(): r for r in C.read_csv(p)}
    ids = [r['id'].strip() for r in base]; errors = []
    for k in (1, 2):
        for i in ids:
            r = lab[k].get(i)
            if r is None: errors.append(f'labeller {k}: id {i} missing')
            elif r['label'].strip() not in OK: errors.append(f'labeller {k}: id {i} has label "{r["label"].strip()}" (use scam|ok|unsure)')
        extra = set(lab[k]) - set(ids)
        if extra: errors.append(f'labeller {k}: {len(extra)} ids not in the collection file, e.g. {sorted(extra)[:3]}')
        for i in ids:
            if i in lab[k] and lab[k][i]['text'].strip() != next(b['text'] for b in base if b['id'].strip() == i).strip(): errors.append(f'labeller {k}: text of id {i} was edited')
    if errors: print('\n'.join(errors[:30])); sys.exit(1)
    adj = {r['id'].strip(): r['label_final'].strip() for r in C.read_csv(a.adjudicated)} if a.adjudicated else {}
    out, dis, pairs = [], [], []
    for b in base:
        i = b['id'].strip(); l1, l2 = lab[1][i]['label'].strip(), lab[2][i]['label'].strip(); final = ''
        both = l1 in ('scam', 'ok') and l2 in ('scam', 'ok')
        if both: pairs.append((l1, l2))
        if both and l1 != l2:
            final = adj.get(i, ''); dis.append(dict(id=i, text=b['text'], label_1=l1, label_2=l2, label_final=final, notes=(lab[1][i]['notes'] + ' | ' + lab[2][i]['notes']).strip(' |')))
            if final and final not in ('scam', 'ok'): sys.exit(f'adjudicated label for {i} must be scam or ok')
        out.append(dict(b, id=i, label_1=l1, label_2=l2, label_final=final, notes=b.get('notes', '')))
    cols = list(C.COLUMNS); C.write_csv(a.out, out, cols)
    pend = [d for d in dis if not d['label_final']]
    C.write_csv(os.path.join(os.path.dirname(os.path.abspath(a.out)), 'disagreements.csv'), dis, ['id', 'text', 'label_1', 'label_2', 'label_final', 'notes'])
    agree = sum(x == y for x, y in pairs); unsure = sum(1 for i in ids if 'unsure' in (lab[1][i]['label'].strip(), lab[2][i]['label'].strip()))
    print(f'{len(ids)} messages; both labelled scam/ok on {len(pairs)}; raw agreement {agree}/{len(pairs)} = {agree / max(1, len(pairs)):.0%}; Cohen kappa {C.kappa([x for x, _ in pairs], [y for _, y in pairs]):.2f}')
    both3 = [(lab[1][i]['label'].strip(), lab[2][i]['label'].strip()) for i in ids]
    k3 = C.kappa([x for x, _ in both3], [y for _, y in both3]); n_agree3 = sum(x == y for x, y in both3)
    print(f'Three-class (scam/ok/unsure) on all {len(ids)}: raw agreement {n_agree3}/{len(ids)} = {n_agree3 / max(1, len(ids)):.0%}; Cohen kappa {k3:.2f}')
    for k in (1, 2): print(f'  labeller {k}: unsure on {sum(lab[k][i]["label"].strip() == "unsure" for i in ids)} messages')
    print(f'{len(dis)} disagreements ({len(pend)} still need an adjudicated label in disagreements.csv); {unsure} messages marked unsure by at least one labeller')
    if C.kappa([x for x, _ in pairs], [y for _, y in pairs]) < 0.6: print('WARN kappa < 0.60: discuss the disagreements, tighten GUIDELINES.md section 5, and relabel before collecting more.')
    print('wrote', a.out)
if __name__ == '__main__': main()
