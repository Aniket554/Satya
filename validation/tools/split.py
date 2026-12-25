#!/usr/bin/env python3
"""Split a cleaned data file into train / validation / sealed test, by CAMPAIGN (all messages of a campaign go to one split,
so the test set contains scam campaigns the models and rules never saw).

    python3 validation/tools/split.py validation/data/clean.csv --seed 2027 [--try-seeds 200]

The assignment depends only on the seed and the campaign id, never on message text or any model output. Messages are never moved
between splits or campaigns by hand.
Diagnostics: counts and campaign counts for every language x class cell in every split, with warnings for thin cells.
Fallback when cells are too thin (in this order): (1) collect more messages for that cell; (2) --try-seeds N, which tries seeds
seed..seed+N-1 and keeps the one with the largest smallest-test-cell (decided from language, label and campaign metadata only; the
choice and the number of seeds tried are recorded); (3) report that cell as exploratory. Writes train.csv, val.csv, test_SEALED.csv and
records the test file's SHA-256 in validation/SEALED.json. It prints counts only. Do not open test_SEALED.csv."""
import argparse, collections, datetime, hashlib, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
MIN_MSG, MIN_CAMP = 30, 5
MIN_TRAIN_CLASS, MIN_VAL_CLASS = 20, 5          # a split that cannot train or validate both classes is refused, not just warned about

def bucket(seed, campaign):
    return int(hashlib.sha256(f'{seed}:{campaign}'.encode()).hexdigest()[:8], 16) / 0xffffffff

def assign(rows, seed, test, val):
    out = {'train': [], 'val': [], 'test': []}
    for r in rows:
        b = bucket(seed, r['campaign']); out['test' if b < test else 'val' if b < test + val else 'train'].append(r)
    return out

def cells(rs):
    return collections.Counter((r['language'], r['label_final']) for r in rs)

def min_test_cell(rows, out):
    present = {(r['language'], r['label_final']) for r in rows}; c = cells(out['test'])
    return min(c[k] for k in present)

def coverage_problems(rows, out):
    """Train must contain both classes (>= MIN_TRAIN_CLASS each) and every language/class cell present in the data; val both classes (>= MIN_VAL_CLASS)."""
    probs = []; labels = sorted({r['label_final'] for r in rows}); present = sorted({(r['language'], r['label_final']) for r in rows})
    ct, cv = cells(out['train']), cells(out['val'])
    for lab in labels:
        n = sum(v for (l, y), v in ct.items() if y == lab)
        if n < MIN_TRAIN_CLASS: probs.append(f'train has only {n} "{lab}" messages (< {MIN_TRAIN_CLASS})')
        n = sum(v for (l, y), v in cv.items() if y == lab)
        if n < MIN_VAL_CLASS: probs.append(f'val has only {n} "{lab}" messages (< {MIN_VAL_CLASS})')
    probs += [f'train has no {l}/{y} messages' for l, y in present if ct[(l, y)] == 0]
    return probs

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--seed', type=int, default=2027); ap.add_argument('--try-seeds', type=int, default=1)
    ap.add_argument('--test', type=float, default=0.30); ap.add_argument('--val', type=float, default=0.10); a = ap.parse_args()
    sealed = os.path.join(C.VAL, 'SEALED.json')
    rows = C.read_csv(a.csv); seed = a.seed
    bad = C.ineligible_rows(rows)
    if bad: sys.exit(f'REFUSED: {len(bad)} row(s) have a source_type that cannot be in an independent test file (allowed: {list(C.TEST_ELIGIBLE)}), e.g. ids {[r["id"] for r in bad[:5]]}. Run check_data.py with --for-test and remove or relabel them; use such rows only as development data outside this file.')
    open_labels = [r['id'] for r in rows if r.get('label_final') not in ('scam', 'ok')]
    if open_labels: sys.exit(f'REFUSED: {len(open_labels)} row(s) without a final scam/ok label, e.g. {open_labels[:5]}')
    if os.path.exists(sealed): sys.exit('SEALED.json exists: a test set is already sealed. Starting over would invalidate every earlier claim; delete it by hand only if you accept that.')
    if a.try_seeds > 1:
        scored = [(min_test_cell(rows, assign(rows, s, a.test, a.val)) if not coverage_problems(rows, assign(rows, s, a.test, a.val)) else -1, -s) for s in range(a.seed, a.seed + a.try_seeds)]
        best = max(scored); seed = -best[1]
        if best[0] < 0: sys.exit('no tried seed gives a train and validation split with both classes and every language/class cell present: collect more messages')
        print(f'tried {a.try_seeds} seeds ({a.seed}..{a.seed + a.try_seeds - 1}); chosen seed {seed}, smallest test cell {best[0]} (seed {a.seed} alone: {scored[0][0]})')
    out = assign(rows, seed, a.test, a.val)
    probs = coverage_problems(rows, out)
    if probs: sys.exit('REFUSED, nothing written or sealed: ' + '; '.join(probs) + '. Try --try-seeds N, or collect more messages for the thin classes.')
    present = sorted({(r['language'], r['label_final']) for r in rows})
    print(f'{len(rows)} messages, {len({r["campaign"] for r in rows})} campaigns, seed {seed}')
    for name, rs in out.items():
        c = cells(rs); camps = collections.defaultdict(set)
        for r in rs: camps[(r['language'], r['label_final'])].add(r['campaign'])
        print(f'\n{name}: {len(rs)} messages, {len({r["campaign"] for r in rs})} campaigns   (cell: messages / campaigns)')
        for l in C.LANGS:
            if not any(k[0] == l for k in present): continue
            print(f'  {l:<10} scam {c[(l, "scam")]:>4} / {len(camps[(l, "scam")]):<3}  ok {c[(l, "ok")]:>4} / {len(camps[(l, "ok")]):<3}')
        for k in present:
            if name != 'val' and c[k] == 0: print(f'  WARN {name}: cell {k[0]}/{k[1]} is EMPTY (present in the data overall)')
            elif name != 'val' and (c[k] < MIN_MSG or len(camps[k]) < MIN_CAMP): print(f'  WARN {name}: cell {k[0]}/{k[1]} has {c[k]} messages from {len(camps[k])} campaigns (< {MIN_MSG} / {MIN_CAMP}): report it as exploratory')
    d = os.path.join(C.VAL, 'data')
    C.write_csv(os.path.join(d, 'train.csv'), out['train'], C.COLUMNS); C.write_csv(os.path.join(d, 'val.csv'), out['val'], C.COLUMNS)
    tp = os.path.join(d, 'test_SEALED.csv'); C.write_csv(tp, out['test'], C.COLUMNS)
    json.dump(dict(file='validation/data/test_SEALED.csv', sha256=C.sha256_file(tp), n=len(out['test']), seed=seed, requested_seed=a.seed, seeds_tried=a.try_seeds,
                   created=datetime.datetime.now(datetime.timezone.utc).isoformat()), open(sealed, 'w'), indent=1)
    print('\nSealed. Next: develop on train/val only, then python3 validation/tools/freeze.py')
if __name__ == '__main__': main()
