#!/usr/bin/env python3
"""Builds the sheets for native-speaker validation (priority 2). Two Nepali speakers (and ideally one Hindi speaker for Devanagari rules)
fill them in independently, without seeing each other's answers or the engine's verdicts.

    python3 validation/tools/make_native_review.py     ->  validation/review/nepali_messages_review.csv, patterns_review.csv
    python3 validation/tools/score_native_review.py validation/review/nepali_messages_review.csv validation/review/patterns_review.csv --key validation/review/nepali_messages_ANSWER_KEY_do_not_send.csv
"""
import json, os, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    rows, _, _, _ = C.R.load_data([]); rs = C.R.score_rules([r['text'] for r in rows]); out = []
    for i, (r, e) in enumerate(zip(rows, rs)):
        if e['language'] in ('ne', 'ne-roman', 'devanagari') or r['source'] == 'nepali':
            out.append(dict(id=f'n{i}', source=r['source'], text=r['text'], current_label='scam' if r['y'] else 'ok'))
    cols = ['id', 'text'] + [f'r{k}_{c}' for k in (1, 2) for c in ('label(scam|ok|unsure)', 'natural(1-5)', 'language(ne|ne-roman|hi|other)', 'notes')]
    C.write_csv(os.path.join(C.VAL, 'review', 'nepali_messages_review.csv'), out, cols)             # blind: no source, no current label
    C.write_csv(os.path.join(C.VAL, 'review', 'nepali_messages_ANSWER_KEY_do_not_send.csv'), out, ['id', 'source', 'text', 'current_label'])
    pats = json.loads(subprocess.run(['node', os.path.join(C.HERE, 'dump_patterns.js')], capture_output=True, text=True, encoding='utf-8', check=True).stdout)
    for p in pats: p['script'] = 'devanagari' if any('ऀ' <= ch <= 'ॿ' for ch in p['source']) else 'latin'
    pc = ['tactic', 'label', 'idx', 'script', 'source'] + [f'r{k}_{c}' for k in (1, 2) for c in ('wrong_meaning(1/0)', 'unnatural(1/0)', 'false_alarm_example', 'missing_variants')]
    C.write_csv(os.path.join(C.VAL, 'review', 'patterns_review.csv'), pats, pc)
    print(f'{len(out)} messages and {len(pats)} patterns written to validation/review/ (the message sheet is blind; send reviewers only the *_review.csv files. The current labels are in nepali_messages_ANSWER_KEY_do_not_send.csv, which score_native_review.py reads with --key).')
if __name__ == '__main__': main()
