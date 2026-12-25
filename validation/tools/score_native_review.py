#!/usr/bin/env python3
"""Summarises the filled native-speaker sheets: label agreement with the current labels and between reviewers (Cohen's kappa),
naturalness ratings, language-label checks, and which patterns a reviewer flagged."""
import collections, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    args = [a for a in sys.argv[1:] if a != '--key']; keyp = sys.argv[sys.argv.index('--key') + 1] if '--key' in sys.argv else None
    if keyp: args.remove(keyp)
    m = C.read_csv(args[0]); N = len(m)
    if keyp:                                                  # blind sheets carry no current_label; take it from the answer key
        key = {r['id']: r['current_label'] for r in C.read_csv(keyp)}
        for r in m: r['current_label'] = key.get(r['id'], '')
    elif 'current_label' not in m[0]: sys.exit('this sheet is blind: pass --key validation/review/nepali_messages_ANSWER_KEY_do_not_send.csv')
    for k in (1, 2):
        lab = [r[f'r{k}_label(scam|ok|unsure)'].strip() for r in m]; nat = [int(r[f'r{k}_natural(1-5)']) for r in m if r[f'r{k}_natural(1-5)'].strip().isdigit()]
        done = [l for l in lab if l]
        dis = [r for r, l in zip(m, lab) if l in ('scam', 'ok') and l != r['current_label']]
        print(f'reviewer {k}: labelled {len(done)}/{N}; disagrees with current label on {len(dis)}; mean naturalness {sum(nat) / len(nat):.2f} (n={len(nat)})' if nat else f'reviewer {k}: labelled {len(done)}/{N}; disagrees with current label on {len(dis)}')
        for r in dis[:10]: print(f'   current {r["current_label"]}: {r["text"][:90]}')
    a = [r['r1_label(scam|ok|unsure)'].strip() for r in m]; b = [r['r2_label(scam|ok|unsure)'].strip() for r in m]
    print(f'reviewer agreement kappa {C.kappa(a, b):.2f} on {sum(1 for x, y in zip(a, b) if x and y)} messages')
    for k in (1, 2):
        c = collections.Counter(r[f'r{k}_language(ne|ne-roman|hi|other)'].strip() for r in m if r[f'r{k}_language(ne|ne-roman|hi|other)'].strip()); print(f'reviewer {k} language labels: {dict(c)}')
    if len(args) > 1:
        p = C.read_csv(args[1]); flagged = collections.defaultdict(list)
        for r in p:
            for k in (1, 2):
                if r[f'r{k}_wrong_meaning(1/0)'].strip() == '1' or r[f'r{k}_unnatural(1/0)'].strip() == '1': flagged[(r['tactic'], r['idx'])].append(k)
        print(f'\n{len(flagged)}/{len(p)} patterns flagged as wrong or unnatural by at least one reviewer; both: {sum(1 for v in flagged.values() if len(v) == 2)}')
        for (t, i), v in flagged.items(): print(f'   {t}#{i} flagged by reviewer(s) {v}')
if __name__ == '__main__': main()
