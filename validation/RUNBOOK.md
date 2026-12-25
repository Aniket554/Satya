# SATYA v5.5 independent-evaluation runbook

This workflow distinguishes implementation from human tasks. The tools can validate formats and hashes; they cannot create consent, ethics approval, independent messages, qualified annotators or true labels.

## A. Collect and label messages

1. Check institutional ethics requirements before recruiting contributors or annotators. Collect only messages with documented consent or public material whose reuse is allowed. Redact personal data before annotation.
2. Build `validation/data/collected.csv` using the schema in `docs/DATASET_SCHEMA.md`. Record provenance (`source_type`, `ref:`, `licence:`, `consent:yes receipt:yes`, and `pii-reviewed` as applicable).
3. Create blind scam/ok sheets and label independently:

   `python validation/tools/make_labelling_sheets.py validation/data/collected.csv --out validation/annotation`

   `python validation/tools/merge_labels.py validation/data/collected.csv validation/annotation/labeller1.csv validation/annotation/labeller2.csv --out validation/annotation/labels_draft.csv`

   Have a third person adjudicate disagreements and rerun with `--adjudicated`. Preserve original labels. Report two-class and three-class agreement.
4. Check provenance, duplication, personal data, label agreement and class/language balance:

   `python validation/tools/check_data.py validation/annotation/collected_labelled.csv --for-test --out validation/data/clean.csv`

   Only `real_received` and `public_verbatim` can enter the independent-test dataset. `--for-test` is mandatory.

## B. Native-language validation and campaign split

5. Make blind native-speaker sheets with `make_native_review.py`. Send the message and pattern sheets separately; do not send the answer key. Score with `score_native_review.py`. Fix any wrong/unnatural patterns on development data, not on the sealed test.
6. Split by campaign:

   `python validation/tools/split.py validation/data/clean.csv --try-seeds 200`

   This writes `train.csv`, `val.csv`, `test_SEALED.csv`, and `SEALED.json`. Do not manually move messages or campaigns.

## C. Independent tactic and evidence annotation (required before freeze)

7. Generate two paired blind sheets:

   `python validation/tools/make_tactic_annotation.py validation/data/test_SEALED.csv --out validation/review/tactics`

   Give `annotator_A.csv` and `annotator_B.csv` separately to two annotators. They label every row (scam and honest) with all present manipulative tactics or `none`. They do not see scam/ok labels, campaigns, provenance, detector output or each other's answers. Evidence spans are completed only on `span_reviewed=yes` rows: 25% of all messages (minimum 150 where available), sampled by language only and independently of scam/ok labels.

8. Merge and adjudicate:

   `python validation/tools/merge_tactic_annotations.py validation/data/test_SEALED.csv validation/review/tactics/annotator_A.csv validation/review/tactics/annotator_B.csv --out validation/data/test_tactics_draft.csv`

   A third person fills disagreements in `validation/review/tactics/tactic_adjudication.csv`. Then run:

   `python validation/tools/merge_tactic_annotations.py validation/data/test_SEALED.csv validation/review/tactics/annotator_A.csv validation/review/tactics/annotator_B.csv --adjudicated validation/review/tactics/tactic_adjudication.csv --out validation/data/test_tactics.csv`

   Validate the merged file against the sealed base:

   `python validation/tools/validate_tactic_annotations.py validation/data/test_tactics.csv --base validation/data/test_SEALED.csv`

   Do not send the private span-sampling key to annotators. `freeze.py` refuses to proceed until the completed `test_tactics.csv` is present and valid.

## D. Freeze and run the model evaluation

9. Complete `paper/PREREGISTRATION.md`: fill date and detector version; confirm the proposed H5a recall margin and H5b FPR guardrail (2 percentage-point recall gain and 1 percentage-point FPR guardrail); pin exact transformer model revisions if those baselines are requested; record the actual institutional ethics status. Do not invent any of these fields.
10. Rehearse the pipeline and all tests:

   `python validation/tools/release_check.py`

   If transformer baselines are requested, also run `python validation/tools/final_eval.py --dry-run --with-transformers`. A failed transformer preflight must abort without opening the test.
11. Freeze the complete system, protocol and test annotations:

   `python validation/tools/freeze.py`

   Archive `validation/FREEZE.json` with an independent timestamp before evaluating. It hashes the system, test tooling, protocol and `test_tactics.csv`.
12. Run the final test once:

   `python validation/tools/final_eval.py --with-transformers`

   Omit `--with-transformers` only if those baselines are not being reported. Output includes `results/final_eval.md`, `.json` and `results/final_predictions.csv`. The latter stores IDs, campaign/language/labels and row-level model predictions, not message text.
13. Score tactic and evidence results against the already frozen human annotations:

   `python validation/tools/score_tactics.py validation/data/test_tactics.csv`

   This reports per-tactic performance on all messages, per-tactic false tactic rates on human-negative honest messages, end-to-end span F1, conditional span F1 and human-human span overlap.
14. Evaluate confirmatory hypotheses:

   `python validation/tools/hypothesis_analysis.py results/final_predictions.csv`

   H1/H2/H5a/H5b use campaign-cluster bootstrap. The H5 margins must have been agreed and frozen before opening the test. Report H3/H4/H6/H7/H8 as specified in `docs/V1_5_RESEARCH_DESIGN.md`.

## E. Explanation rubric and manuscript

15. Generate the separate system-explanation reviewer sheet after the detector is frozen and the result is run:

   `python validation/tools/make_sheets.py validation/data/test_SEALED.csv --out validation/review/test`

   Two reviewers independently fill tactic-present, evidence-supports-tactic and explanation-sufficient (0/1). Score with:

   `python validation/tools/score_explanation_rubric.py validation/review/test/annotation_sheet.csv`

16. Populate manuscript results only from the measured output files. Keep failed runs, low scores and protocol deviations. Update H1-H8 decisions; do not copy demonstration numbers or infer equivalence from a non-significant p-value.

## What the tooling does not do

A passing release check does not prove messages are representative, labels are correct, annotators are independent, consent is valid, or ethics approval has been granted. It cannot pin models on your behalf or provide the independent timestamp. Do not change the detector after examining sealed-test errors and keep calling that same test independent; collect a new campaign-separated test or reclassify the opened set as development data.
