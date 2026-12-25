#!/usr/bin/env python3
"""Create blind, paired tactic/evidence-span annotation packs.

Usage:
  python validation/tools/make_tactic_annotation.py validation/data/test_SEALED.csv --out validation/review/tactics

Annotators receive every eligible scam/ok message, without gold class, campaign,
source provenance, or detector output. They label all 14 tactics for every row.
Evidence spans are requested on one label-blind subset: 25% of all rows (minimum
150 when available), stratified by language only. The sampling rate is identical for scam
and honest messages so the span-review flag does not leak the scam/ok label.
"""
import argparse, math, os, random, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

TACT = "urgency threat authority secret isolation payment lure link newnumber mistake invest kyc parcel remote".split()


def allocate_stratified(rows, target, seed):
    """Select target rows proportionally across language strata, deterministically."""
    if target <= 0 or not rows:
        return set()
    target = min(target, len(rows))
    groups = defaultdict(list)
    for r in rows:
        groups[(r.get('language', 'unknown') or 'unknown')].append(r)
    total = len(rows)
    quotas = {k: target * len(v) / total for k, v in groups.items()}
    counts = {k: min(len(groups[k]), int(math.floor(q))) for k, q in quotas.items()}
    left = target - sum(counts.values())
    order = sorted(groups, key=lambda k: (-(quotas[k] - counts[k]), str(k)))
    for k in order:
        if left <= 0:
            break
        if counts[k] < len(groups[k]):
            counts[k] += 1
            left -= 1
    picked = set()
    for k, rs in groups.items():
        rs = list(rs)
        random.Random(f'{seed}-{k}').shuffle(rs)
        picked.update(r['id'] for r in rs[:counts[k]])
    return picked


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv')
    ap.add_argument('--out', required=True)
    ap.add_argument('--seed', type=int, default=20261220)
    ap.add_argument('--span-fraction', type=float, default=0.25)
    ap.add_argument('--span-min', type=int, default=150)
    a = ap.parse_args()
    if not (0 < a.span_fraction <= 1) or a.span_min < 0:
        sys.exit('span fraction must be in (0,1] and span minimum must be non-negative')
    rows = C.read_csv(a.csv)
    required = {'id', 'text', 'language', 'label_final'}
    if not rows or required - set(rows[0]):
        sys.exit(f'input must contain columns: {sorted(required)}')
    ids = [r['id'].strip() for r in rows]
    if '' in ids or len(ids) != len(set(ids)):
        sys.exit('message ids must be unique and non-empty')
    bad = [r['id'] for r in rows if r.get('label_final') not in ('scam', 'ok')]
    if bad:
        sys.exit(f'input has {len(bad)} rows without adjudicated scam/ok labels (first: {bad[:5]})')
    scams = [r for r in rows if r['label_final'] == 'scam']
    honest = [r for r in rows if r['label_final'] == 'ok']
    # IMPORTANT: sample without using the gold class. Class-dependent sampling
    # rates would leak scam/ok information through the visible span_reviewed flag.
    target_n = min(len(rows), max(a.span_min, math.ceil(len(rows) * a.span_fraction)))
    selected = allocate_stratified(rows, target_n, f'{a.seed}-all')
    os.makedirs(a.out, exist_ok=True)
    for annotator in ('A', 'B'):
        order = list(rows)
        random.Random(f'{a.seed}-{annotator}').shuffle(order)
        sheet = []
        for r in order:
            sheet.append({
                'id': r['id'].strip(),
                'language_hint': r.get('language', ''),
                'message': r['text'],
                'tactics_present': '',  # semicolon-separated ids; write none if no tactic applies
                'span_reviewed': 'yes' if r['id'] in selected else 'no',
                'evidence_spans': '' if r['id'] not in selected else '',
                'notes': ''
            })
        C.write_csv(os.path.join(a.out, f'annotator_{annotator}.csv'), sheet,
                    ['id', 'language_hint', 'message', 'tactics_present', 'span_reviewed', 'evidence_spans', 'notes'])
    # Private key maps sample membership only; it contains no class labels or detector answers.
    C.write_csv(os.path.join(a.out, 'span_sampling_KEY_DO_NOT_SEND.csv'),
                [dict(id=r['id'], label_final=r['label_final'], span_reviewed='yes' if r['id'] in selected else 'no') for r in rows],
                ['id', 'label_final', 'span_reviewed'])
    glossary = os.path.join(C.ROOT, 'docs', 'TAXONOMY.md')
    guide = '''# SATYA independent tactic annotation instructions\n\nYou are one of two independent annotators. Work alone. Do not search for messages, consult the SATYA detector, or discuss labels with the other annotator. You will receive only your own CSV. The `language_hint` column is a rough guide and may be wrong.\n\n## What to fill\n- `tactics_present`: all tactic IDs that the wording uses as a social-engineering manipulation tactic. Separate multiple IDs with semicolons. Enter `none` when none apply. Never leave this field blank.\n- `span_reviewed=yes`: quote the shortest complete wording that supports each tactic in `evidence_spans`, using `tactic_id=exact quote`. Separate multiple items with ` || `. Copy the quote exactly, including original script. If no tactic applies, enter `none`.\n- `span_reviewed=no`: leave `evidence_spans` blank.\n- `notes`: optional uncertainty or an unfamiliar expression.\n\n## Important distinction\nLabel the use of a tactic to deceive or manipulate the recipient, not merely a word appearing in the message. A legitimate bank safety warning saying “never share your OTP” is not a request for secrets or isolation. A genuine account notice is not automatically a scam-style KYC tactic. Judge the message wording and context, not what you think the sender's identity is. Multiple tactics may apply.\n\n## Tactic IDs\n'''
    if os.path.exists(glossary):
        guide += '\n' + open(glossary, encoding='utf-8').read()
    guide += '\n\nDo not add new columns or change IDs/messages. Return only your completed CSV.\n'
    with open(os.path.join(a.out, 'INSTRUCTIONS_FOR_ANNOTATORS.md'), 'w', encoding='utf-8') as f:
        f.write(guide)
    print(f'Wrote two blind sheets for {len(rows)} messages ({len(scams)} scam, {len(honest)} honest).')
    print(f'Span review: {len(selected)} messages total; selection was stratified by language, never by gold class.')
    print('Give annotator_A.csv and annotator_B.csv separately. NEVER send span_sampling_KEY_DO_NOT_SEND.csv.')

if __name__ == '__main__':
    main()
