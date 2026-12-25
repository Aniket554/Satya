#!/usr/bin/env python3
"""Builds the explainability annotation sheets (priority 4) for a cleaned data file, using the CURRENT (frozen) engine.

    python3 validation/tools/make_sheets.py validation/data/test_SEALED.csv --out validation/review/test --n-explain 60 --n-recall 80

Do this AFTER the final evaluation for the test set (annotators then read test messages, which is fine because the system is frozen
and no longer changes). Writes annotation_sheet.csv, tactic_recall_sheet.csv and tactic_recall_key.csv (keep the key from annotators;
the recall sheet deliberately omits the engine's output and the labels). Score with experiments/score_annotations.py."""
import argparse, os, random, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--out', required=True); ap.add_argument('--n-explain', type=int, default=60)
    ap.add_argument('--n-recall', type=int, default=80); ap.add_argument('--seed', type=int, default=2027); a = ap.parse_args()
    rows = C.read_csv(a.csv); texts = [r['text'] for r in rows]; rs = C.R.score_rules(texts); rng = random.Random(a.seed); os.makedirs(a.out, exist_ok=True)
    flagged = [i for i in range(len(rows)) if rs[i]['score'] >= 3]; pick = sorted(rng.sample(flagged, min(a.n_explain, len(flagged))))
    ec = ['id', 'language_label', 'message', 'tactic', 'evidence_quoted_by_engine', 'a1_tactic_present(1/0)', 'a1_evidence_supports_tactic(1/0)', 'a1_explanation_sufficient(1/0)', 'a2_tactic_present(1/0)', 'a2_evidence_supports_tactic(1/0)', 'a2_explanation_sufficient(1/0)', 'reviewer_notes']
    C.write_csv(os.path.join(a.out, 'annotation_sheet.csv'), [dict(id=rows[i]['id'], language_label=rows[i]['language'], message=texts[i], tactic=t, evidence_quoted_by_engine=' | '.join(ev)) for i in pick for t, ev in rs[i]['evidence'].items()], ec)
    with open(os.path.join(a.out, 'EXPLANATION_REVIEW_INSTRUCTIONS.md'), 'w', encoding='utf-8') as f:
        f.write('# Explanation review instructions\n\nTwo reviewers independently complete the six binary fields. Use 1=yes and 0=no; do not leave blank.\n\n1. `tactic_present`: Is the named tactic actually used as a social-engineering manipulation in this message?\n2. `evidence_supports_tactic`: Does the highlighted wording directly support that tactic?\n3. `explanation_sufficient`: Is the wording and accompanying explanation sufficient and understandable for a non-expert to see why the tactic was flagged?\n\nJudge the evidence, not whether you agree with the detector verdict. Do not confer with the other reviewer. Add any reason in `reviewer_notes`.\n')
    rp = sorted(rng.sample(range(len(rows)), min(a.n_recall, len(rows))))
    C.write_csv(os.path.join(a.out, 'tactic_recall_sheet.csv'), [dict(id=rows[i]['id'], message=texts[i]) for i in rp], ['id', 'message', 'a1_tactics_present', 'a2_tactics_present'])
    C.write_csv(os.path.join(a.out, 'tactic_recall_key.csv'), [dict(id=rows[i]['id'], system_tactics=';'.join(rs[i]['tactics'])) for i in rp], ['id', 'system_tactics'])
    print(f'wrote sheets to {a.out}: {len(pick)} flagged messages for the explanation check, {len(rp)} random messages for tactic recall')
if __name__ == '__main__': main()
