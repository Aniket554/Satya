# Satya: explainable detection of social-engineering tactics in multilingual messages

*Working draft for v5.5.0. Everything marked **PENDING** has not been done. Numbers come from `results/results.md` (seed 2027) and are development results unless stated otherwise.*

*The paper draft built from this document is `paper/PAPER_DRAFT.md`; the evaluation plan to freeze before the test is `paper/PREREGISTRATION.md`.*

## 1. Abstract
Satya is a lightweight, browser-based detector that finds social-engineering tactics (urgency, threats, authority claims, requests for secrets or money, rewards, links, and others) in English, Hindi, Nepali (Devanagari and Roman script) and Hinglish messages, highlights the wording and explains the reasons. It combines weighted rules with a character n-gram classifier. On 180 development messages the rules reach F1 0.94 (false-positive rate 0.01) and the classifier baselines F1 0.89–0.92 with 14–23% false alarms. The rules were written after reading these messages, so these figures show coverage, not generalisation. A text clean-up added in v4.2 restores rule recall under leetspeak, look-alike letters, zero-width characters and accents (for example 0.31 → 0.91 for leetspeak) but not under typos or dropped vowels. No independent test set, human validation or transformer comparison exists yet. **PENDING: rewrite once the independent evaluation is done.**

## 2. Introduction
**PENDING (text).** Problem: scam messages in South Asian languages mix scripts and languages, and users need the reason a message is suspicious, not only a score.

**Research questions** (each is answered only by the independent evaluation; current status in brackets):
- **RQ1.** How effectively can rule-based and machine-learning approaches detect social-engineering tactics in multilingual and cross-script South Asian messages? *[development data only; not answered]*
- **RQ2.** Does character-level text normalisation improve robustness against Unicode obfuscation, leetspeak and spelling variation? *[synthetic development evidence for leetspeak, look-alike letters, zero-width characters, accents and split words; not shown on real messages; typos and dropped vowels are not fixed]*
- **RQ3.** Does combining explainable rules with a learned model improve detection without increasing false alarms? *[no improvement shown; on development data the model only added false alarms]*
- **RQ4.** How accurately do Satya's explanations identify the real manipulation tactics and the wording that supports them? *[not evaluated; needs two annotators]*

Intended contributions, to be claimed only if the evidence supports them: (1) a tactic-level, explainable detector for Nepali, Romanised Nepali and code-mixed messages; (2) an independently annotated cross-script dataset; (3) a robustness evaluation under spelling disguise. A title that names "robust", "cross-script" and "low-resource" should be used only if the final experiments establish those properties; until then the working title above is the accurate one.

## 3. Related work
*(Tactic taxonomy: `docs/TAXONOMY.md`.)*
**PARTLY DONE (v5.2).** A verification pass was run on 2026-12-10 to 2026-12-12; its full output, with a status tag on every item, is `docs/related_work.md`. It is not a systematic review: parts were cut short by tool limits and many entries are tagged SEEN-IN-SEARCH or UNVERIFIED and must be opened before citing. What the pass suggests (each a negative from limited searching, not proof of absence):
- no public Nepali or Romanised Nepali scam or spam dataset was found, and no tactic-labelled scam dataset in any South Asian language;
- none of the explainable-detection papers opened scores its explanations against human-annotated evidence spans, which is the strongest gap for Satya's explanation study;
- evidence that a character n-gram Naive Bayes baseline matches transformers on Romanised text is weak, so this must be tested here (E-series comparison), not assumed;
- the one confirmed SMS leakage study found template leakage immaterial after exact de-duplication, so report the random-versus-campaign split gap as a measurement and do not assert that random splits inflate results.
A bounded contribution claim is therefore: a transparent, multi-script, tactic-level detector with an evidence-span explanation study and a strict evaluation protocol. **Do not claim "first multilingual scam detector" or "first Nepali scam detector".** `docs/related_work_todo.md` is the older, partly superseded checklist.

## 4. System architecture
- **Rules (`src/engine.js`).** Fourteen tactics, each with weighted regular expressions in English, Hindi, Nepali and Roman scripts. Negation ("never share your OTP") and everyday context (a school fee) are handled. Score ≥ 3 is a warning, ≥ 6 high.
- **Text clean-up (v4.2).** Rules also run on a cleaned copy (digits/symbols inside words, spread-out letters, stretched letters, look-alike letters, accents on Latin letters, zero-width characters). A position map keeps highlights on the original text. Devanagari is untouched.
- **Classifier (`src/classifier.js`).** Naive Bayes over character 3–5-grams, trained on 60 messages.
- **Hybrid decision (`src/hybrid.js`).** The rules decide. The classifier is reported as a second opinion; letting it raise verdicts added false alarms and caught no extra scams on the development data.
- **Explanations.** A sentence per message plus the exact wording behind each tactic.

**Evidence categories used in this draft.** *Category 1, development experiments:* the 180-message set, the rules-versus-ML comparison, v4.1 versus v4.2 robustness, low-prevalence precision, cross-script transfer. These are preliminary and labelled as such. *Category 2, independent evaluation:* independently collected data, native-speaker validation, transformer comparison, human explanation evaluation, ablation and the campaign-separated frozen test. Category 2 does not exist yet; every table below is Category 1.

**Architecture note.** The implemented pipeline is: input → text clean-up → rules (14 tactics, evidence spans) → character n-gram classifier as second opinion → rules-led decision → explanation. A transformer branch (mBERT, XLM-R) exists only as a baseline script that has never been run, and an "evidence-aware fusion" stage is a proposed extension, not implemented. Do not draw either as part of the system until they are built and evaluated.

## 5. Dataset construction
| Source | Messages | Scam | Honest | How it was made |
|---|---|---|---|---|
| train | 60 | 30 | 30 | written for training the classifier |
| samples | 20 | 10 | 10 | written during development |
| test_v2 | 20 | 10 | 10 | written during development |
| rewrites | 20 | 10 | 10 | reworded scams and look-alikes |
| sach_templates | 30 | 18 | 12 | one message per template of a generated baseline |
| nepali | 30 | 15 | 15 | written by an AI assistant, not checked by a native speaker |

180 messages, six sources, none collected from real senders, none labelled independently. Language labels come from a heuristic (Devanagari/Latin script plus marker words): en 87, hinglish 25, ne 22, ne-roman 21, hi 12, other 13. **PENDING:** independent collection with consent and anonymisation, two labellers, campaign IDs, de-duplication, a frozen untouched test set. The procedure and tooling are in `validation/GUIDELINES.md`, `validation/RUNBOOK.md` and `validation/tools/`; none of it has been run on real data.

## 6. Methodology
Rules are never trained, so they cannot be cross-validated; their scores measure coverage of the development messages. Learned methods are evaluated three ways: **A** repeated stratified 5-fold CV (optimistic, templated messages leak), **B** leave-one-source-out (primary), **C** train on `train.tsv` and test on everything else. Hyper-parameters are fixed in advance. Intervals are 95% bootstrap over messages, with a cluster bootstrap over sources (only 6 clusters, so unreliable). Paired comparisons use exact McNemar tests with Holm correction.

## 7. Experimental setup
Methods: rules (v4.1 and v4.2), Naive Bayes, TF-IDF + logistic regression, TF-IDF + linear SVM, word TF-IDF + LR, logistic regression on rule features, rules OR/AND classifier, and a fused LR over TF-IDF plus rule features. Further experiments: per-language results, leave-one-tactic-out ablation, ten synthetic perturbations, precision at low prevalence, cross-language transfer. Planned ablations: **E1** full Satya (measured on development data); **E2** without text clean-up (`rules_v4_1` versus `rules`; development data measured, independent PENDING); **E3** without multilingual rules (not implemented: needs per-language rule switches); **E4** without the classifier (the rules alone; measured on development data); **E5** without the hybrid decision (`rules_or_nb`, `rules_or_lr`, `fused_lr` versus `rules`; development data measured); **E6** without evidence extraction (does not change detection; evaluated by the explanation study, PENDING). Reproduce with `python3 experiments/run_experiments.py`. Data hashes and code hashes are in `results/results.json`. **PENDING:** mBERT and XLM-R (`experiments/transformer_baseline.py` is written but has never been run); human-annotation studies (`results/*_sheet.csv`).

## 8. Results (development data, Protocol B)
| Method | Precision | Recall | F1 | False-positive rate |
|---|---|---|---|---|
| rules (v4.1 = v4.2 on clean text) | 0.99 | 0.90 | 0.94 | 0.01 |
| Naive Bayes | 0.82 | 0.98 | 0.89 | 0.23 |
| TF-IDF + LR | 0.88 | 0.94 | 0.91 | 0.14 |
| TF-IDF + SVM | 0.88 | 0.94 | 0.91 | 0.14 |
| rules OR LR | 0.88 | 0.99 | 0.93 | 0.15 |
| fused LR | 0.98 | 0.90 | 0.94 | 0.02 |

No hybrid differs significantly from the rules (every Holm-adjusted p = 1.0). That is absence of evidence, not evidence of equivalence. The rules miss 27% of `train.tsv` scams (recall 0.73) but nearly none elsewhere, consistent with the rules having been written against the other sources.

**Robustness (rules, recall on scams each perturbation changed, v4.1 → v4.2).** Leetspeak 0.31 → 0.91; look-alike letters 0.16 → 0.91; zero-width 0.66 → 0.91; split words 0.63 → 0.83; accents 0.36 → 0.91 (the clean-up was built for these five; accent handling was added after the first results, so it is a development result too). Not addressed: typos at 30% 0.64, dropped vowels 0.65. The n-gram classifier degrades less on these two. Honest-message false alarms under every perturbation stayed within 0.00–0.09 for the rules (results.md §5).

**Precision at low prevalence (calculation).** With recall 0.90 and FPR 0.01 the rules would have precision about 0.90 at 10% scam prevalence and 0.44 at 1%; TF-IDF + LR about 0.43 and 0.06. A false-positive rate measured on 87 honest messages cannot be trusted below roughly 1 in 87.

**Cross-script transfer.** Reported in `results/results.md` §3c; test groups have 21–22 messages each and the Roman and Devanagari Nepali messages may be paired versions of the same scams, so no conclusion is drawn.

### 8.1 External pilots (v5.2; development-stage, not a test result)
Two 50-message pilots were scored with the frozen rules (`python validation/tools/score_pilot.py` -> `results/pilot_results.md`). Pilot A: 7 public excerpts, 6 paraphrases and 12 translations of public alerts plus 25 constructed benign controls. Pilot B: 30 scams (12 with unverified "real-world" claims) and 20 ordinary messages of unconfirmed origin; links replaced by `[link removed]`. Single labeller, no second annotator yet. Result: 28 of 55 scams flagged (95% Wilson 0.38 to 0.64) and 0 of 45 benign messages flagged (0.00 to 0.08). Weak spots seen: account-locked or suspended messages with no urgency or payment wording, a fake "suspicious transaction, reply YES", polite shop and job lures, and Romanised Nepali (3 of 10 in pilot B). Redacting URLs lowered the score on three scams, so the detector leans on seeing a link; the final test must use one fixed redaction rule. These are hypotheses about weak spots, not proof of overfitting; the constructed benign messages say nothing about real-world false alarms. The misses are held for the next detector version, after the sealed test.

## 9. Discussion
What the evidence supports: on this small development set the rules cover the written scam wording well; simple clean-up helps against specific disguises; the character n-gram classifiers give more false alarms and degrade less under noise. What it does not support: any claim of accuracy on real messages, improvement from the hybrid, validated Nepali or Hindi support, or accurate explanations.

## 10. Limitations
- 180 messages, six sources, authored by the developer and an AI assistant; rules written after reading the evaluation messages.
- Nepali rules and messages not checked by a native speaker; language labels unvalidated.
- Explanations (tactic present, wording supports it, annotator agreement, tactic recall) not evaluated by humans.
- No transformer comparison. Typos and dropped vowels are not handled (they need a dictionary or fuzzy matching, which risks false alarms). Synthetic perturbations are not human paraphrases or an adaptive attacker.
- Balanced classes; real-world precision unknown.
- The two external pilots (section 8.1) have one labeller, partly unverified provenance and constructed benign messages; they are not independent evidence.

## 11. Conclusion
**PENDING.** Satya is a reasonable prototype and a reproducible experiment framework. A publishable claim needs the independent evaluation listed in section 5, native-speaker validation, the two-annotator explanation study and the transformer comparison, run on a frozen system.

## Reproducibility and authorship
Seed 2027; versions in `results/results.md`. First version, harness and v4.2 written with an AI assistant (Claude); disclose this as the venue requires and verify every claim yourself.


## v5.5.0 update
The current scientific design is `docs/V1_5_RESEARCH_DESIGN.md`; the current manuscript draft is `paper/PAPER_v1.5.md`. The v5.5.0 code adds blind tactic/evidence annotation, adjudication and validation, benign tactic false-positive measurement, end-to-end evidence-span scoring, a reviewer rubric, hypothesis analysis and the freeze gate for adjudicated tactic labels. These are implementation changes only. They do not add human annotation, ethics approval, independent samples or model results.
