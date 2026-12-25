# Annotation protocol (v5.5)

## Roles
- **Scam/ok annotators A and B:** label scam, ok or unsure independently, without seeing each other's labels or SATYA output.
- **Tactic annotators A and B:** independently label all 14 tactics on every sealed message (scam and honest), without seeing the scam/ok gold label, source type, campaign, detector output or each other's sheet. These may be the same people only if they complete distinct blind tasks without access to the earlier labels; ideally use separate qualified annotators.
- **Adjudicator:** a third person resolves scam/ok disagreements and tactic/span disagreements. The adjudicator must not be annotator A or B.
- **Native-language reviewers:** validate Hindi and Nepali naturalness and rule meanings from blind sheets.
- **Explanation reviewers:** two reviewers score the system's generated tactic/evidence explanations after the model is frozen. This is a separate study.

## Recruitment and qualification
Use `docs/recruitment/RECRUITMENT_KIT.md`. Record annotator languages and experience. Qualify Nepali Devanagari, Romanised Nepali, Hindi and Hinglish capability separately where applicable. Obtain consent/confidentiality commitments and verify local institutional ethics requirements before data collection. A pilot is used to clarify instructions; pilot items are not silently mixed into the sealed test.

## Stage A — scam/ok annotation
1. Create blind sheets with `make_labelling_sheets.py`. Sheets contain message ID and text only, shuffled independently.
2. Annotators label `scam`, `ok` or `unsure` based on the message as received. `scam` means an attempt to deceive the recipient into giving money, secrets, access or personal data, or doing something that benefits the sender at the recipient's cost. `ok` includes legitimate service messages, advertising and personal messages, even if urgent.
3. Merge with `merge_labels.py`; report raw agreement, two-class kappa (excluding unsure) and three-class kappa (including unsure) before adjudication. A third adjudicator resolves disagreement. Preserve both original labels.
4. Kappa below 0.60 triggers review of the instructions and a fresh calibration round; do not hide low agreement.

## Stage B — independent tactic and evidence annotation
1. After the sealed split is fixed, run `make_tactic_annotation.py` against `validation/data/test_SEALED.csv`. Both blind sheets contain every message, including honest messages, but not its scam/ok label or detector output.
2. Fill `tactics_present` with all manipulative tactic IDs separated by semicolons; use `none` when no tactic applies. Never leave it blank. A legitimate bank warning or OTP-safety message is not automatically a tactic.
3. `span_reviewed=yes` means the row is selected for span review. For each tactic the annotator marked, copy a shortest complete exact quote; if the phrase occurs more than once, include enough surrounding words to make the quote unique as `tactic_id=quote`, joined with ` || `. Enter `none` if no tactic applies. `span_reviewed=no` means `evidence_spans` stays blank.
4. The default span subset is 25% of all messages (minimum 150 where available), sampled by language only and independently of scam/ok labels, stratified by language. Both annotators receive the same IDs but independently shuffled orders.
5. Merge with `merge_tactic_annotations.py`. Exact agreements are merged automatically; a third adjudicator resolves tactic-set and span disagreements in `tactic_adjudication.csv`. Run again with `--adjudicated` to create `validation/data/test_tactics.csv`.
6. Run `validate_tactic_annotations.py` to confirm all labels/spans are complete, quotes are present verbatim, the annotation file matches the sealed base and the span sample meets its planned minimum.
7. Report per-tactic kappa before adjudication, tactic metrics on scam and honest rows, and benign false tactic rates. Tactics with fewer than 20 human-positive examples are descriptive only.

## Stage C — explanation rubric
After the frozen model has produced the final test predictions and explanations, use `make_sheets.py`. Two reviewers independently score each selected system finding: (1) named tactic present, (2) highlighted evidence supports the tactic, (3) explanation sufficient and understandable. Use 1=yes and 0=no. Score with `score_explanation_rubric.py`; report coverage, raw agreement, kappa and agreed-yes share for each criterion.

## Data integrity
Never send private answer keys or adjudicated masters to blind annotators. Keep original annotation files unchanged. Do not use system outputs to adjudicate human labels. Any change to the detector after opening the sealed test invalidates that test as an independent estimate; collect a new campaign-separated test or clearly reclassify the old set as development data.
