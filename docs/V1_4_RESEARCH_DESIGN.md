# Satya v1.4 research design (scientific revision)

This revision changes the study design and documents, not the detector. No experiment described here has been run on independent data, and no result is given. It answers the review point that the original annotation (one scam/ok label per message) could not measure RQ1 (tactic detection) or RQ4 (explanations).

## 1. Research questions, restated so that each one is measurable

| RQ | Question | What is measured | Human labels needed |
|---|---|---|---|
| RQ1a | Does Satya separate scam from honest messages in each language variety? | Recall and false-alarm rate with Wilson / cluster-bootstrap intervals on the sealed test | `label_1`, `label_2`, `label_final` |
| RQ1b | Does Satya name the right tactics? | Per-tactic precision, recall, F1 against human tactic labels (`tactics_final`); agreement between annotators per tactic (kappa) | `tactics_1`, `tactics_2`, `tactics_final` |
| RQ2 | Does the clean-up help on disguised input? | Paired recall with and without clean-up, on real disguised messages and on seeded perturbations (reported separately) | none beyond RQ1a |
| RQ3 | Does the Naive Bayes second opinion change anything? | Rate at which the hybrid verdict differs from rules alone; paired McNemar on those messages | none beyond RQ1a |
| RQ4 | Do the highlighted words match what people say supports the tactic? | Character-level overlap F1 and any-overlap hit rate between Satya spans and human evidence spans (`spans_final`); two-reviewer rubric on a sample | `spans_final`, rubric sheets |

Tactic labels and spans are never produced by the detector or shown with its output. Annotators label tactics only on messages they have already labelled scam.

## 2. Revised annotation design
- Every scam row gets `tactics_1`, `tactics_2` (independent, blind) and `tactics_final` (agreed or adjudicated; use `none` if no tactic applies).
- Evidence spans (`spans_final`) are quotes copied from the message, written `tactic=quote` and separated by ` || `. A scorer check rejects a quote that is not found in the text. Spans are produced for the adjudicated tactics. A random 20% of scam rows (at least 150 in total) are also span-marked by both annotators so that span agreement (character F1 between annotators) can be reported as the ceiling for Satya.
- Agreement is computed before adjudication: Cohen's kappa for scam/ok (two- and three-class) and per-tactic kappa for presence.
- Tooling: `validation/tools/check_data.py` validates the new columns; `validation/tools/score_tactics.py` scores them and refuses to run until the tactic labels are complete.

## 3. What the Naive Bayes second opinion is and is not
The rules decide. The character-n-gram Naive Bayes model can only add a cautionary note; it never lowers a verdict. Because of that, the paper claims nothing about NB beyond what the ablation measures: (a) NB alone vs rules alone vs hybrid on the same partitions, (b) how often the hybrid verdict differs from rules alone, and (c) whether those differences are correct. The NB model is trained on 60 development messages, so any independent gain is not expected and is not assumed (H8).

## 4. Hypotheses (directional, stated so they can fail)
- H1 Rules recall on independent real messages is lower than on development data.
- H2 Rules false-alarm rate on real honest messages is higher than 0.01.
- H3 Romanised Nepali has the lowest recall of the five varieties.
- H4 The clean-up improves recall on disguised messages but not on typo or dropped-vowel messages.
- H5 The hybrid does not beat rules alone.
- H6 Tactic-level recall is uneven: payment, link and urgency are recalled better than kyc, parcel and newnumber, which depend on channel scripts.
- H7 Character-level overlap between Satya's highlights and human evidence spans is below the overlap between two human annotators.
- H8 The Naive Bayes second opinion changes fewer than 5% of verdicts and does not improve paired recall on the sealed test.
None is assumed true. H6 to H8 are added in this revision and must be dated before the sealed test is opened.

## 5. Statistical analysis plan
- Unit of analysis: the campaign. Intervals use Wilson for single proportions and a campaign-level cluster bootstrap for all reported metrics; design effect from `validation/tools/sample_size.py --deff`.
- Scam/ok: floors of 141 scams and 82 honest messages per language in the sealed test (about 30% of campaigns), which needs about 470 and 274 collected per language. A language below its floor is descriptive only.
- Tactic level: pooled across languages (not per language). A tactic is reported with an interval only if it has at least 20 human-positive messages in the test; otherwise it is listed as descriptive. With about 2,350 collected scams, a tactic with 5% prevalence gives about 35 positives in the test.
- Comparisons: exact McNemar on discordant pairs, Holm correction across the pre-declared family (rules vs NB vs hybrid vs each frozen-embedding baseline); no other comparisons are confirmatory.
- Agreement: report kappa with a bootstrap interval before adjudication; if scam/ok kappa is below 0.6 for a language, that language's labels are treated as unreliable and the result is flagged.
- Multiple outcomes: RQ1a per-language results are descriptive within the family; the confirmatory tests are H1, H2 and H5 only. H3, H4 and H6 to H8 are reported as pre-specified secondary analyses.
- Missing or failed runs are reported, not dropped.

## 6. Reviewer-response checklist (tick only when true and evidenced)
| Reviewer concern | Where it is addressed | State |
|---|---|---|
| No independent evaluation | Sealed test protocol, `final_eval.py` | not run |
| Annotation cannot measure RQ1/RQ4 | Section 2; `tactics_*`, `spans_final`; `score_tactics.py` | design and tooling done; data not collected |
| NB contribution unclear | Section 3; H8; ablation | ablation specified, not built |
| Hypotheses undefined | Section 4 | defined; not yet dated and archived |
| Sample size unjustified | Section 5; `sample_size.py` | done |
| Annotators not independent | `ANNOTATION_PROTOCOL.md`; blind packs | no second annotator yet |
| Native-speaker validation | Native review sheets | not done |
| Real consented data | Collection protocol | not collected |
| Ethics approval | Paper section 10 | decision not stated; do not claim approval |
| References | `references.bib` | some author fields flagged "check" |
| Reproducibility | `run_all.py`, `release_check.py` | passing at v5.4.9 |
