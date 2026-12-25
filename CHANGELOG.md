# Satya development log (current version: see `VERSION`)

Historical notes, kept as written at the time. Every score in this file is a development score on messages the rules were written after reading; none of it measures generalisation. For the current state read `docs/RESEARCH.md`.

## Version 3: evaluation
Rules only, before and after the version 3 update:

| Set | v2 scams caught | v3 scams caught | v2 honest flagged | v3 honest flagged |
|---|---|---|---|---|
| `samples.tsv` | 9 of 10 | 10 of 10 | 1 of 10 | 1 of 10 |
| `test_v2.tsv` | 8 of 10 | 9 of 10 | 0 of 10 | 0 of 10 |
| `sach_templates.tsv` (30 messages, one per template) | not run | 18 of 18 | not run | 0 of 12 |
| SACH's 300 generated messages (all, not in this repo) | 80 of 180 | 180 of 180 | 0 of 120 | 0 of 120 |

The classifier is unchanged (still trained on 40 messages) and still flags 3 to 4 honest messages in each set, so the verdict still comes from the rules.

These numbers are development scores, not accuracy. Version 3 rules were written after reading every
template in `sach_templates.tsv`, so catching all of it says the rules cover those wordings, not that
they will catch new ones. `samples.tsv` and `test_v2.tsv` were also seen while writing the rules
(`test_v2.sha256` still matches the file, which was not edited). The one honest message still flagged
is "Please send the money for dinner when you can", which looks like a request for money.
A fair test needs messages collected and labelled by other people.

## What changed in version 3
Found by comparing Satya with the SACH project's text baseline (its generated messages in English, Hindi and Hinglish):
- Hinglish payment wording (`fee/amount/deposit ... bhejo, jama karo`), and English fees (`release`, `processing`, `joining`, `starter deposit`, `pay GST`).
- Urgency and threats in Hinglish and English (`abhi`, `warna ... band`, `access may stop`, `case registered against you`, `parcel on hold`).
- Rewards and groups: cash rewards, instant loans, work-from-home and daily earning, private trading groups, market tips, portfolio guides.
- A new tactic, `kyc`: "claiming a problem with your account" (KYC, identity or profile verification).
- Secrecy: "keep this matter private".
- Fewer false alarms: a payment already made or promised ("Thanks for the transfer of Rs 500", "I will send it tomorrow") is not a request.
- Three new unit tests (13 in all).

## Version 3.1
- Fixed: in version 3, words such as "thank you", "received", "tomorrow", "kal" or "I will" anywhere in a clause hid a payment request.
  Only wording directly around the request now counts. Scores on the three sets in this repo are unchanged. One unit test added (14 in all).
- The 300-message figures above were measured on version 3 and have not been rerun on 3.1.
- Known false alarms: "Please send the fee for the school trip by Friday", "Parcel counter is on hold for lunch".

## Version 3.2
- Fixed the three false alarms found so far: "Please send the fee for the school trip by Friday", "Parcel counter is on hold for lunch" and "pay the tuition fee ... via the school portal". A fee next to everyday words (school, tuition, rent, EMI, society, portal, official app, bills) no longer counts on its own, and a parcel being on hold is now a weaker tactic (`parcel`, score 2) so it only matters with a fee, a rush or a threat.
- Better on reworded scams: moving money "to this new/personal/safe account", "settle/remit the amount", "the requested/required/pending sum", "sent in error", "will be restricted", "face further action".
- Three unit tests added (17 in all).
- Results (rules only): `rewrites.tsv` 10 of 10 scams caught, 0 of 10 honest flagged. v3.1 caught 2 of 10 of those scams. SACH's 300 messages (not in this repo) are unchanged at 180 of 180 and 0 of 120. `samples.tsv` and `test_v2.tsv` are unchanged (10 of 10 and 9 of 10 caught; 1 and 0 honest flagged).
- `rewrites.tsv` is a development set: the rules were written after reading it, so 10 of 10 shows the patterns cover those sentences, not that new rewordings will be caught. Rewording by a person trying to avoid the rules will still work.
- Still flagged by mistake: "Please send the money for dinner when you can".
- Correction to the version 3.2 notes: they said the everyday-words rule lowered "Pay your electricity bill immediately or it will be disconnected" from "high" to "caution". That was wrong. Versions 3.1 and 3.2 both rate it "caution", because no payment pattern covers a bill; the rush and the threat make the score.

## Version 3.3
Fixes from an outside review of version 3.2. Each was reproduced first.
- **Everyday words no longer hide a scam.** "Your school account will be blocked unless you transfer ₹500 to this new personal account immediately" lost its payment finding because "school" was in the clause. The everyday-words rule now applies only when the clause has no scam cue (a new or personal account, a threat such as "blocked", a rush such as "immediately" or "unless", a UPI handle or a link).
- **Highlights are correct after "İ" and similar characters.** `toLowerCase()` turned "İ" into two characters, so every highlight after it moved one place and the urgency word itself was missed. Lowercasing is now done one character at a time and never changes the text's length.
- **No network request for fonts.** The page used to load Google Fonts, which contradicted "runs entirely in the browser". It now uses the fonts already on the device.
- **`node eval/run.js` now prints precision, recall, F1, false-positive rate and the TP/FP/TN/FN counts** for each method.
- Three unit tests added (20 in all).

Not done from that review: a larger labelled dataset, comparing the classifier with TF-IDF and logistic regression, screenshot input, Nepali, and letting the classifier change the verdict. They need real data, and a fusion layer needs a held-out set to tune it, which this repo does not have. The next useful step is collecting messages from other people.

## Version 4.0: Nepali, explanations and a hybrid decision
**Nepali.** Rules for Nepali in Devanagari and in English letters ("khata band hunchha, ahile nai paisa pathaunus") for all fourteen tactics, with Nepali negation handled ("कसैलाई ओटीपी नदिनुहोस्" is advice, not a request). The page has Nepali samples and Nepal reporting advice: the Nepal Police Cyber Bureau's Integrated Anti-Cyber Scam Response Centre, which per the [Kathmandu Post (6 Nov 2026)](https://kathmandupost.com/money/2026/11/06/nepal-sets-up-round-the-clock-centre-to-combat-online-financial-scams) takes reports through a hotline, the Nepal Police App, the Nagarik App and an online portal. The article gives no phone number, so none is shown.
- **The Nepali here was written by an AI assistant, not a native speaker.** Have a native Nepali speaker check the patterns in `src/engine.js`, the sentences in `eval/nepali.tsv` and the 20 Nepali lines added to `eval/train.tsv` before you rely on them.
- **First run, before any rule was changed:** `nepali.tsv` 13 of 15 scams caught, 0 of 15 honest flagged. Both misses were the "new number, send money" story. After fixing that pattern it is 15 of 15 and 0 of 15, which is a development score. The classifier also gets 15 of 15, but its Nepali training lines use wording close to the test file.

**Explanations.** Each result now has a sentence ("This message creates urgency, threatens consequences ... and asks you to send money."), and every tactic lists the exact wording that triggered it. `explain()` in `src/engine.js` makes them. A language label (English, Hindi, Nepali, Hinglish, Nepali in English letters, mixed) comes from `detectLanguage()`. It is a guess from the script and a few marker words; Hindi and Nepali share Devanagari, so short messages can be labelled "Hindi or Nepali". The rules do not depend on it.

**Hybrid decision (`src/hybrid.js`).** The rules decide. The trained model is a second opinion whose agreement or disagreement is shown explicitly, and it cannot lower a verdict. I tested whether it should be allowed to raise "no strong warning signs" to "be careful" on all 120 messages in `eval/`:

| Model allowed to raise at log-odds of | Scams caught | Honest flagged |
|---|---|---|
| never (the default) | 62 of 63 | 1 of 57 |
| 10 | 62 of 63 | 7 of 57 |
| 6 | 62 of 63 | 8 of 57 |
| 0 | 62 of 63 | 11 of 57 |

It caught no scam the rules had missed and added false alarms, so the default is that it does not change the verdict. `assess(analysis, logOdds, { raise: true })` turns raising on. The model's log-odds are not calibrated probabilities, and 60 training messages are far too few to calibrate them. Fusing the two properly needs a held-out set from other people, which this repo does not have.

**Also fixed:** "Share your OTP and do not tell anyone" is now flagged as isolation as well. Before, any OTP word in the clause cancelled it.
**Tests:** 27 (7 new).

**Not done:** screenshot input (OCR needs a library or service and is a large change), a larger labelled dataset, TF-IDF with logistic regression, and checking against real messages. The roadmap order I would follow: native-speaker review of the Nepali, then messages collected from other people, then a held-out test.


## Experiments
`python3 experiments/run_experiments.py` runs baselines (TF-IDF + logistic regression, linear SVM), hybrids, per-language results, an ablation and a robustness test, with confidence intervals. See `experiments/README.md` and `results/results.md`. All current data are development data, so these numbers do not establish generalisation.

## Version 4.2: text clean-up and a fuller experiment suite
**Text clean-up (`normalise()` in `src/engine.js`).** The rules now also run on a cleaned copy of the message that undoes disguises: digits and symbols inside words ("bl0cked", "f33", "p@ssw0rd"), letters spread apart ("U.R.G.E.N.T", "o t p"), stretched letters ("uuurgent"), look-alike Cyrillic/Greek letters, fullwidth forms and zero-width characters. Every cleaned character remembers its position in the original, so highlights still cover the original wording; a finding that appears only after cleaning is marked `viaCleanup` and the page says that wording was disguised. Numbers, amounts, codes, links and e-mail addresses are left alone, Devanagari is untouched, and `analyse(text, { clean: false })` gives exactly the version 4.1 verdict (tested on all 180 labelled messages). On those messages clean-up changes no verdict on any honest message and loses no finding.
- **Robustness (synthetic, rules only, recall on the scams each perturbation changed):** leetspeak 0.31 → 0.91, look-alike letters 0.16 → 0.91, zero-width characters 0.66 → 0.91, split words 0.63 → 0.83. These four were chosen before the clean-up was written but the clean-up was built to undo them, so they are development results.
- **Not fixed:** typos or deleted letters (0.64 at 30% typos), accents ("á" for "a": 0.36) and dropped vowels ("urgnt": 0.65). The character-n-gram classifier degrades less on these. Accent stripping would be an easy fix; it was left out so these rows stay an honest test.
- Clean-text results are unchanged (`rules` and `rules_v4_1` give the same verdict on all 180 messages).
**Experiment suite additions** (`experiments/`, `results/results.md`): v4.1 rules as a method, precision at 50%, 10%, 1% and 0.1% scam prevalence, cross-language and cross-script transfer, four more perturbations, and `transformer_baseline.py` (mBERT and XLM-R embeddings; **written but not run** because the build environment had no PyTorch or network).
**Unchanged:** the dataset is the same 180 development messages, the classifier is not a measurable improvement over the rules, and nothing here validates Nepali, language labels or the explanations. Those need other people's data and annotators (see `experiments/README.md`). `docs/related_work_todo.md` lists papers to verify before any novelty claim.
**Tests:** 33 (6 new).

## Version 4.2.1: accents
`normalise()` now strips accents from Latin letters (`imméd­iately` → `immediately`; Devanagari untouched; highlights stay on the original text). Rules recall on accent-perturbed scams 0.36 → 0.91; clean-text results and honest-message false alarms unchanged. Accents were added after the first robustness results showed the gap, so the accent row is a development result. Typos and dropped vowels remain unfixed. 34 tests.

## Validation kit (research-validation release preparation)
No change to detection. Added `validation/`: guidelines for collection and annotation, `check_data.py` (duplicates, personal data, similarity to development data, labeller kappa, balance), `split.py` (campaign-level train/validation/sealed test), `freeze.py` (hashes of code and data), `final_eval.py` (runs once, refuses on any changed file, logs the opening before evaluating, dry-run mode), `make_native_review.py` / `score_native_review.py`, `make_sheets.py`, `sample_size.py`, and `RUNBOOK.md`. All gates were tested on synthetic data. Priorities 1–5 themselves (data, native speakers, transformers, annotators, final run) are not done.

## Version 5.3.1: protocol consistency fix (no other change)
`paper/PREREGISTRATION.md` no longer mentions a fine-tuning recipe in its frozen items; it now says the same thing as S1, the transformer script and the paper (frozen embeddings plus logistic regression, no fine-tuning). Found by an outside review.

## Version 5.3.0: validation hardening, interface, paper alignment (no detection change)
Detector files (`src/*.js` except `page.html`, `eval/train.tsv`) are byte-identical to v4.2.1. Changes follow an outside review; each was checked against the code and covered by a test that fails when the fix is removed.
- `check_data.py`: provenance is now blocking: `source_type` must be real_received / public_verbatim / public_paraphrase / translation / constructed / unknown; real_received needs `consent:yes` and `receipt:yes` in notes; public and translated rows need `ref:`; possible personal data is an error unless the row says `pii-reviewed`; the source mix is printed.
- `make_native_review.py`: reviewers now get a blind sheet (no source, no current label); the labels go to `nepali_messages_ANSWER_KEY_do_not_send.csv`, which `score_native_review.py --key` reads.
- `split.py`: refuses (writes and seals nothing) when train or validation lack a class or a language/class cell; the seed search skips such seeds.
- `freeze.py` / `common.py`: `paper/PREREGISTRATION.md` is part of the frozen files and a protocol with blank fields (`____`) cannot be frozen.
- `transformer_baseline.py`: adds MuRIL, `--models`, `--revision` pins, and records library versions; the protocol and paper now describe the same experiment (frozen embeddings + logistic regression, no fine-tuning).
- Workbook: file paths corrected to `validation/pilot/external/...`; new `Source_Files` sheet with SHA-256 of the pilot files.
- App (`src/page.html`): risk card with score, one card per tactic, language support and "heuristic" note, Paste/Clear/character count, spellcheck off, more example messages, trained-model opinion moved into a collapsed section.
- Paper: shorter title, architecture figure, tactic taxonomy table (`docs/TAXONOMY.md`), confusion counts, "pre-specified" wording until the protocol is dated, hashed and timestamped.
- Kit tests: 13 (new test 13 covers provenance, PII and split coverage; tests 04 and 09 updated).

## Version 5.2.1: paper draft and pre-registration (no detection change)
- `paper/PAPER_DRAFT.md`: full paper draft (abstract, related work, system, development and pilot results, protocol), with every unmeasured section marked PENDING; `paper/PREREGISTRATION.md`: questions, metrics, hypotheses H1-H5 and success criterion, to be dated and frozen before the sealed test; `paper/references.bib`: confirmed references only.
- `docs/related_work.md`: addendum with three more opened references (Agarwal et al. IMC 2025, Timko and Rahman, Artstein and Poesio) and the leads that stayed unverified.

## Version 5.2.0: pilots, related work and protocol pack (no detection change)
The detector files (`src/*.js`, `eval/train.tsv`) are byte-identical to v4.2.1. Frozen on purpose: independent data does not exist yet, and changing rules after seeing the pilot misses would turn the pilots into development data.
- `validation/pilot/external/`: the two 50-message pilots (as received, links removed, blank second-annotator sheet) and `validation/pilot/SATYA_Evaluation_Tracking_Workbook.xlsx` (provenance, detector results, annotation, adjudication, experiment log, the 12 unverified IDs, 25 benign-replacement slots, collection targets).
- `validation/tools/score_pilot.py` writes `results/pilot_results.md` (reproducible; rules only).
- `docs/related_work.md`: verification pass with status tags; `docs/protocol/`: evaluation protocol and forms (annotator instructions, consent, provenance, intake, adjudication, results template, ethics template) and an external execution audit.
- `docs/RESEARCH.md`: related-work section filled with what was verified (and what was not), new section 8.1 on the pilots, limitations updated.

## Version 5.1.4: more Windows fixes (no detection change)
- Freeze file lists now use forward slashes on every OS (Windows produced `validation\\tools\\split.py`, so the freeze coverage and tamper tests failed).
- `release_check.py` forces UTF-8 output (a failing node step printing check marks crashed a cp1252 console and hid the real error); the step-override variable is now a JSON list (Windows paths broke shell-style splitting); the test shows full output on failure.

## Version 5.1.3: Windows portability (no detection change)
Found by running the kit on Windows (Python 3.14): the tests, not the detector, were at fault.
- `release_check.sh` logic moved to `validation/tools/release_check.py` (no `sh` needed); the `.sh` file is a thin wrapper.
- Kit tests no longer run Python in isolated mode (`-I`), which hid user-site packages such as numpy; import order fixed; warnings silenced.
- Console output is forced to UTF-8 so Devanagari text no longer crashes on cp1252 consoles; a test now covers it.

## Version 5.1: validation-tooling hardening (no detection change)
Version 5.0 (the validation kit above) is now listed here as the kit's first release; v5.1 fixes the weaknesses found when reviewing it.
- Freeze now hashes every code, test, guideline and configuration file that can influence the result (`freeze_files()` in `validation/tools/common.py`), not a short list.
- `--with-transformers` is strict: the models are loaded in a preflight check before anything is logged; a failure aborts with the test set unopened; there is no silent skipping any more.
- `split.py` prints messages and campaigns per language × class cell for every split, warns about empty or thin cells, and has a documented, recorded, content-independent `--try-seeds` fallback. Nothing is ever moved by hand.
- Automated tests for the kit (`validation/tests/test_kit.py`, 9 tests; checked by disabling the tamper and one-shot checks and confirming the tests fail) and `validation/tools/release_check.sh`.
- One version everywhere: `VERSION`, shown in the app, README, research draft, changelog, with a test that keeps them consistent.
- Final report: false-alarm stress test by `stress:<category>` tags, and `rules_v4_1` documented as the "no text clean-up" ablation.
- `docs/RESEARCH.md`: research questions, development-versus-independent evidence categories, planned ablations E1–E6, architecture caution (transformer branch and evidence-aware fusion are not implemented).
Not done, deliberately: further engine changes (fuzzy matching, evidence verification, score calibration). The review's own warning applies: fuzzy matching risks false alarms in genuine Nepali and Hindi messages, and tuning on the 180 development messages would not tell us otherwise.

### Version 5.1.2: pilot workflow and messy-file handling (no detection change)
- `make_labelling_sheets.py` and `merge_labels.py`: blind sheets for two independent labellers (text only, different random orders, no metadata or other labels), merge with agreement and Cohen's kappa, disagreement file for the adjudicator, refusal of missing ids, invalid labels and edited texts.
- Tolerant CSV reading (`experiments/csvio.py`): UTF-8 with or without BOM, UTF-16 (Excel "Unicode text"), comma, semicolon or tab separators, CRLF, line breaks inside quoted cells; Devanagari round-trips; any other encoding is refused with instructions rather than guessed. All sheets the tools write now carry a BOM so Excel shows Devanagari correctly.
- Kit tests 12 (two new, both confirmed to fail when the code is sabotaged). Still synthetic and small-scale: real collected files may reveal further problems.

### Version 5.1.1: release check fixed (no detection change)
`validation/tools/release_check.sh` could report "release check passed" while the kit tests had failed: test output was piped through `tail`, which hid the failing exit status. Each step's own exit status now decides, logs are kept and the last lines of a failing step are printed, there is a `--fast` mode (skips the 15 s experiment run and says it is not a release check), and `test_10` in the kit tests checks that a failing step fails the whole check. The slowest step is the kit tests (about 26 s); a full check takes about 45 s.


## Version 5.4.0: data-and-annotation tooling (detector unchanged)
- `check_data.py`: `--for-test` makes constructed, translation, public_paraphrase and unknown rows errors (only `real_received` and `public_verbatim` can carry an independent-test claim); per-language table shows all/eligible counts and marks languages below the floors; validates optional `script` and `tactics` columns; warns when a campaign mixes scam and ok rows; also rejects messages near-duplicating the external pilot files; keeps optional columns in the cleaned output. The old on-screen guide (">=380 honest") disagreed with the sample-size table; it now points at the floors in `sample_size.py`.
- `merge_labels.py`: also reports three-class (scam/ok/unsure) agreement and kappa, and unsure count per labeller.
- `experiments/faithfulness.js`: deletion-faithfulness check (highlighted evidence vs equal-length unrelated words).
- New docs: `docs/V5_4_SPEC_FINAL.md`, `docs/DATASET_SCHEMA.md`, `docs/ANNOTATION_PROTOCOL.md`. Test 14 added (14 kit tests).
- No change to `src/engine.js`, `src/classifier.js`, `src/hybrid.js`, `eval/train.tsv`.

## Version 5.4.1: corrective release (detector unchanged)
- **Sample-size arithmetic.** The floors (141 scams, 82 honest per language) are for the sealed test, which gets about 30% of the campaigns; collection targets are floor / 0.30 (about 470 and 274). `sample_size.py --test-fraction --deff`, `check_data.py` and the preregistration, schema, runbook and paper say so. The earlier "200 per class" target would have left about 60 per class in the test.
- `--for-test` is now in the documented workflow; `split.py` refuses ineligible or unlabelled rows; `final_eval.py` re-checks eligibility, labels and campaign ids before it logs the opening.
- Freeze coverage: `experiments/*.json`, protocol documents in `docs/`, external pilot CSVs.
- Transformers: `experiments/model_revisions.json` (hashes must be filled before a real run; none are invented here), MuRIL added to `final_eval.py` and the paired tests, revisions recorded in the report.
- `faithfulness.js` reads CSV (`text` plus `label_final` or `label`).
- Manuscript v1.1 (paper/PAPER_v1.1.md).

## Version 5.4.2: blind second-annotator pack (detector unchanged)
- Found that the second-annotator sheet listed all 30 scams first and the 20 ordinary messages last, so row and id order revealed the class. `make_annotator2_pack.py` writes a seeded shuffle with opaque ids (`P###`), a CSV and an XLSX with a scam/ok/unsure dropdown, and a private key.
- `score_annotator2.py` validates the returned file (each id once, text unchanged, labels exactly scam|ok|unsure) and reports two-class and three-class agreement and kappa, unsure counts, per-language agreement, and a disagreements file for the adjudicator. Test 16.

## Version 5.4.3: annotator recruitment kit (detector unchanged)
- `docs/recruitment/` (kit, log template); `make_screening_pack.py` and `score_screening.py` (blind qualification sheet, 82 items, private key); the cross-language campaign rule is written into the dataset schema; the annotation protocol gains a recruitment and qualification section. Test 17.

## Version 5.4.4: portability fix (detector unchanged)
- `make_annotator2_pack.py` and `make_screening_pack.py` no longer require openpyxl: without it they write the CSV and say so (found on a Windows machine without openpyxl; the kit tests 16 and 17 failed there). Tests now pass with or without openpyxl.

## Version 5.4.5: interface redesign (detector unchanged)
- `src/page.html` only: pine-ink and mist palette with a marigold marker for the flagged words, serif headline, verdict strip with a shape icon (not colour alone), tactic reasons as ruled rows, a separate help band (India 1930 / Nepal reporting), plain-language copy, offline system fonts, light and dark themes, phone layout. Engine, classifier, hybrid and training data untouched.

## Version 5.4.9
- Scientific revision (detector unchanged): RQ1 split into RQ1a/RQ1b, per-annotator tactic labels and evidence spans (`tactics_1`, `tactics_2`, `tactics_final`, `spans_final`), `validation/tools/score_tactics.py`, hypotheses H6 to H8, statistical analysis plan and reviewer-response checklist in `docs/V1_4_RESEARCH_DESIGN.md`, paper manuscript v1.4. Kit tests: 19.

## Version 5.4.8
- Merged the external public-data audit of 2026-12-20 (docs only; detector unchanged): source register, UCI deduplicated results (37/642 spam, 15/4517 ham) with per-row predictions, Nepal excerpt source URLs, paper evidence supplement v1.2. Numbers independently re-derived from the predictions file.

## Version 5.4.7
- Added public-source assessment (`docs/PUBLIC_SOURCES_ASSESSMENT.md`), UCI exploratory benchmark (`validation/auxiliary/uci/`), constructed-Hinglish smoke test (`validation/auxiliary/bolewara/`) and public-alert candidates (`validation/data/public_verbatim_candidates.csv`). Detector unchanged.

## Version 5.4.6: auxiliary public-data benchmark (detector unchanged)
- `docs/AUXILIARY_BENCHMARK_PROTOCOL.md` (rules fixed before scoring); `import_candidates.py` converts public-data candidates (publisher labels, aggregator provenance) to our schema as `source_type=unknown`, labels blank, publisher labels in a private file; `score_auxiliary.py` scores the frozen detector once, only after two humans and an adjudicator have labelled, and reports publisher-versus-human disagreement. The set is refused by check_data --for-test, split.py and final_eval.py. 51 candidate rows imported to `validation/auxiliary/` (labels blank). Test 18.


## Version 5.5.3
- Fix: `experiments/public_benchmark.py` failed on Windows (cp1252 UnicodeEncodeError when piping text to node); input is now sent as ASCII-escaped JSON and output decoded as UTF-8. Added the benchmark to `run_all.py`. Detector unchanged.

## Version 5.5.2
- Merged the public-benchmark completion package: `experiments/public_benchmark.py`, UCI benchmark results (reproduced here; 49/747 spam and 17/4827 ham flagged), source register, claim ledger, CPU plan, venue shortlist, ethics inquiry draft. Paper manuscript v1.9. Detector unchanged.

## Version 5.5.1
- Paper manuscript v1.7 (editorial audit applied: narrowed novelty, corrected bibliography metadata) and results shell v1.1; editorial audit stored in `docs/`. Detector and tools unchanged.

## Version 5.5.0: integrated scientific validation workflow (detector unchanged)
- Paired blind tactic annotation workflow for scam and honest messages, adjudication merge, exact-quote validation and sealed-file validation. Span sampling is blind to scam/ok class to prevent leakage through the visible `span_reviewed` flag.
- Tactic scorer now covers per-tactic precision/recall/F1, per-tactic kappa, honest-message false-tactic rates, end-to-end and conditional span metrics, and human-human span overlap.
- Added two-reviewer explanation-rubric scoring and campaign-bootstrap analysis for confirmatory hypotheses. Corrected H8 conjunction logic and surfaced the H5 FPR guardrail separately.
- Sample-size script adds exact iid-binomial power approximations and states that the 141/82 per-language floors are precision targets, not power guarantees.
- Final evaluation exports `rules_or_nb` predictions and includes a paired comparison for the raise-only NB research ablation.
- Freeze requires complete `test_tactics.csv`; expanded kit tests exercise the end-to-end annotation pipeline.
- Detector implementation is intentionally unchanged. Independent data, human annotations, ethics decisions, pinned model revisions and a timestamped freeze remain author responsibilities.
