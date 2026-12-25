# SATYA Phase II execution audit

**Audit date:** 9 December 2026  
**Source archive inspected:** `satya_v5.1.2.zip`  
**Source version:** `5.1.2`

## Executive status

This audit completed code and file inspection, regression checks, a development-only dry run, native-speaker review-sheet generation, dataset inventory, and related-work verification. It did **not** complete human recruitment, source confirmation, real-message collection, independent annotation, the sealed split, freeze, final test, or paper results. Those require human data and consent and must not be simulated.

## 1. Exact files and dataset distinctions

Two different 50-message files exist and must not be conflated:

### `satya_external_pilot_50.csv` (earlier pilot)

- 50 messages: 25 scam and 25 benign.
- All 25 benign messages are explicitly marked `constructed_benign_control`; they are not real-world benign observations.
- Scam provenance: 7 public exact excerpts, 6 public-alert paraphrases, 12 translated public alerts.
- This is the file that requires 25 real, consented benign replacements if the goal is a real-message pilot. Keep the original immutable; replacements should be a new version.

### `eval50_b_final.csv` (second pilot / evaluation B)

- 50 messages: 30 scam and 20 ham. It is **30 scam / 20 ham**, not 25/25.
- Languages: Hindi, Nepali and Romanised Nepali; no English rows.
- 12 scam rows are explicitly labelled “Claimed real-world; unverified”; IDs: 2, 5, 8, 11, 14, 15, 16, 23, 26, 28, 29, 30. These must remain unverified until the recipient confirms actual receipt and permission. Otherwise relabel source as constructed.
- The 20 `ham` rows have “Ordinary …” source-type descriptions, but those descriptions do not prove they were actually received. Confirm provenance before calling them real benign messages.

### Blinded annotator sheet

- `eval50_b_annotator2_blank_nolinks.csv` has 50 rows and its IDs, texts and language fields match `eval50_b_final.csv` exactly and in the same order.
- All 50 `annotator_2_label` and `notes` fields are blank. It is suitable to send to the second annotator.
- Do not send the labelled master file to the annotator.

## 2. Code and validation checks performed

| Check | Result | Interpretation |
|---|---|---|
| Node engine tests | 35/35 passed | Unit tests passed on the inspected v5.1.2 archive. |
| `node build.js` | Exit 0 | Build completed. |
| `validation/tests/test_kit.py` | 12/12 passed | Manual direct invocation passed; resource warnings were emitted. |
| `final_eval.py --dry-run` | Passed | Development-only rehearsal; not a test result and did not open a sealed test set. |
| `make_native_review.py` | Generated 49 Nepali/Romanised Nepali messages and 97 patterns | Review sheets prepared; no human review has occurred. Blinded copies in this pack hide the engine's current labels. |
| `transformer_baseline.py` | Blocked | `torch` is installed but `transformers` is not (`ModuleNotFoundError`). This environment has no network access for model downloads. No mBERT/XLM-R result exists. |
| `release_check.sh --fast` | Not verified end-to-end | Invocation timed out during its validation-kit step in this environment, although direct kit tests passed. Do not call this a passed release check. |

## 3. Commands deliberately NOT run

- `check_data.py`: the two pilot files do not meet its required schema (`id,text,campaign,source_type,language,label_1,label_2,label_final,notes`) and lack two independent labels/adjudication.
- `split.py`: no clean independent dataset exists; running it would create a misleading sealed test.
- `freeze.py`: do not freeze this v5.1.2 archive as the claimed v5.1.4 detector. Obtain the exact v5.1.4 source archive and finish all data/protocol changes first.
- `final_eval.py` (real test): no sealed dataset exists. The only run was `--dry-run` on development data.
- `make_sheets.py` for explainability: the runbook requires this after the final test, using the sealed test data. A blank rubric template is included; no test-set explanation study has been performed.

## 4. Version control warning

The available archive is v5.1.2. Earlier conversation context refers to a v5.1.4 frozen detector run, but the actual v5.1.4 archive was not present in the files inspected for this audit. Therefore the tests above describe v5.1.2 only. Do not merge v5.1.2 validation results with v5.1.4 pilot predictions without verifying identical source files, configuration and hashes.

## 5. Sample-size interpretation

The project's own `sample_size.py` gives the following Wilson 95% interval half-width targets, assuming independent messages:

- Recall near 0.90: 141 scam messages **per language** for approximately ±0.05.
- False-alarm rate near 0.05: 82 honest messages **per language** for approximately ±0.05.
- False-alarm rate near 0.01: 432 honest messages **per language** for approximately ±0.01.

Thus 140 scams per language is a sensible approximate target for recall precision. About 430 honest messages total is not enough to claim ±0.01 FPR precision separately in each language. Campaign clustering reduces effective sample size, so collect many independent campaigns and report cluster-bootstrap intervals as well.

## 6. Paper status

`docs/RESEARCH.md` remains a working draft with PENDING sections. Do not fill independent-test results, human-validation results, transformer comparisons, or ethics approval statements until those activities have actually occurred. The related-work TODO has several papers marked unverified; this pack adds verified candidates and narrows the possible contribution, but a systematic search and full-text reading remain necessary.

## 7. Immediate human actions

1. Send the existing blinded second-annotator CSV plus the protocol and consent form.
2. For the 12 unverified IDs, obtain recipient confirmation, non-identifying source notes, and permission; otherwise mark constructed.
3. Verify whether the 20 ordinary-message controls in `eval50_b_final.csv` were actually received.
4. Replace the 25 constructed benign controls in `satya_external_pilot_50.csv` with 25 genuinely received, consented and redacted messages; do not edit the original pilot.
5. Ask two Nepali reviewers to complete their separate message and pattern sheets.
6. Obtain the exact v5.1.4 source archive before attempting a v5.1.4 freeze or claiming reproducibility.
7. Only after the above, build a fresh independent collection with campaign IDs and two independent labels.
