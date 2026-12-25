# Build and evidence status of this completion package

Prepared: 2026-12-23

## Source project inspected

- Input source archive: SATYA v5.5.1 (VERSION file says 5.5.1).
- Uploaded manuscript filename: `Satya_paper_v1.7.docx`.
- The DOCX title page in the input file still identifies the manuscript as v1.6 and the system as v5.5.0. The project README also refers to v5.5.0 despite `VERSION` reading 5.5.1. The public working copy's README has been corrected; the original user files remain archived unchanged.
- Existing source audit records zero verified headline-test rows in the public candidates at the time of that audit. Candidate Nepal items were incomplete fragments, development-contaminated, or had unresolved campaigns/licensing.
- Existing pilot results in the manuscript are retained as pilot evidence only; no new labels or unseen-test results are asserted.

## Verification boundaries

The SATYA v5.5.1 implementation-status file reports: JavaScript tests 35 passed, Node build passed, development dry run passed, targeted Python tests passed; full Python suite and full release check were not fully verified in the earlier build environment. This package did not relabel those checks as passing.

The new benchmark script is an additional CPU-only public-label evaluation utility. It does not use the SATYA sealed-evaluation freeze gate, does not generate independent labels and does not validate human explanations.

## Release warning

The included `SATYA_v5.5.1_project/` is a sanitized share candidate, not a legally cleared public release. Review every included file, bundled third-party notice and dataset term before uploading to GitHub or a journal repository.

## Additional verification performed for this completion package (23 December 2026)

- Re-ran `node --test test/*.test.js`: **35 passed, 0 failed**.
- Re-ran `node build.js`: completed successfully.
- Ran the new CPU-only public benchmark runner on the bundled UCI SMS Spam Collection. The corrected line-oriented TSV parser included all 5,574 rows (747 spam, 4,827 ham). At fixed score threshold >=3: TP=49, FN=698, FP=17, TN=4,810; precision=0.7424; recall=0.0656; F1=0.1205; FPR=0.00352. See `PUBLIC_BENCHMARK_RESULTS.md` and the JSON output for Wilson intervals and hashes.
- An exact NFKC + case-fold + whitespace-normalised comparison of the 5,574 UCI messages with the 180 messages in the SATYA development TSVs found zero exact overlaps. This does not rule out near-duplicate or semantic overlap.
- Attempted `python validation/tools/release_check.py`. Its engine tests and build passed, but the process timed out while running the validation-kit suite. The full release check remains **NOT VERIFIED**; do not call it passed.
- The full confirmatory sealed-test evaluation remains **NOT RUN** because the required independent labels/tactic annotations and freeze gate are not completed.

## Additional share-candidate sanitisation

Removed private answer-key files and the associated populated blind-pack copies, the prior pilot tracking workbook, unverified raw candidate-message CSV, and internal language/pattern reviewer sheets. The new completion tracker at the package root replaces the prior pilot workbook. Development examples and clearly attributed auxiliary benchmark files remain where needed for reproducibility; they are not evidence of independent human review.
