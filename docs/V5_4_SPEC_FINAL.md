# Satya v5.4.0 specification (final)

v5.4.0 changes **no detector code** (`src/engine.js`, `classifier.js`, `hybrid.js`, `eval/train.tsv` are byte-identical to v5.1.2). It adds data-intake checks, annotation reporting, a faithfulness experiment and documentation. It produces no new evidence about generalisation: that needs data and people.

## Corrections made to the earlier draft spec
1. **Sample-size arithmetic (corrected again in v5.4.1).** The floors are requirements for the sealed test, not for the collection: with a 30% test share, 200/200 collected per language gives about 60/60 in the test. See `DATASET_SCHEMA.md`.
1b. **Earlier correction.** `check_data.py` printed "380 honest per language" while the preregistration said 82 (and 432 for +-0.01). Both numbers belong to different claims. One rule now: floors 141 scams / 82 honest, target 200 / 200, computed from `sample_size.py`, shown per language by `check_data.py`.
2. **Eligibility was not enforced.** Constructed, translated and unknown rows only produced a warning. `--for-test` now makes them errors; the report shows all vs eligible counts.
3. **Schema gaps.** `script` and `tactics` were not defined or validated; collection date, consent form and redaction log are still not columns (stated in `DATASET_SCHEMA.md`).
4. **Leakage check ignored the pilots**, although the pilot files were read during development. They are now part of the near-duplicate check.
5. **Agreement reporting.** Two-class kappa only; three-class kappa and per-annotator `unsure` counts added.

## Modules and status
| Module | Content | Status |
|---|---|---|
| A Dataset infrastructure | schema, provenance, campaign, duplicate/leakage checks, ineligible sources | done and tested (test 13, 14) |
| B Human annotation | two blind annotators, adjudicator, 2- and 3-class kappa, native checks, tactics | tooling and protocol done; no annotators yet |
| C Experiments | faithfulness (done), ablation (not built), campaign split (done), transformer baselines (script exists, never run), pinned revisions (done) | partial |
| D Documentation | preregistration (blanks remain), dataset schema, annotation protocol (done); dataset card and annotation report need real data | partial |

## Faithfulness (built)
`node experiments/faithfulness.js`: deletes a tactic's highlighted spans and re-runs the engine; control deletes equal-length unrelated whole words. Development data (83 unique scams, 164 findings): tactic disappears 164/164 vs 0/164; risk level falls 72.6% vs 0%. Partly true by construction for a rule engine; it does not show humans find the highlights correct. Re-run on the sealed test.

## Ablation (not built)
Rules on raw text; rules + `normalise()`; NB only; rules + NB; full. Use a scorer copy, never edit `engine.js`. To be built before the sealed run.

## Order of work
v5.4 collect, label, adjudicate, clean; v5.5 fill prereg blanks, split, freeze, run `final_eval.py` once; v5.6 baselines, robustness, ablation on the same partitions; v5.7 explanation study; v6.0 freeze and write. The detector changes only after the sealed run, and then as a new version evaluated on new data.

## Done when
`check_data.py --for-test` passes; two blind annotations merged with both kappas reported; every reported language meets the floors or is labelled descriptive.
