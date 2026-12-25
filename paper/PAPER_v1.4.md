# Satya: Explainable Detection of Social-Engineering Tactics in Multilingual South Asian Messages

*A rule-based prototype and a pre-specified protocol for independent evaluation*

Aniket Jha · manuscript v1.4 for Satya v5.4.9 · December 2026

> **STATUS: complete except for the independent results.** Sections 1 to 6 and 8 to 11 are final for the work done so far. Section 7A is a results shell: every `[ ]` must be filled from a measured run of the frozen protocol, no number may be copied from an example, and the banner and the status table in section 7 are deleted when it is filled. Until then this is a prototype-and-protocol paper and should be submitted only to venues that accept that (see the cover note), not as a detection-performance paper.

## Abstract
Scam messages in South Asia mix English, Hindi, Nepali (Devanagari and Roman script) and Hinglish, and users need to know *why* a message is suspicious, not only a score. We present Satya, a browser-based, offline detector that finds fourteen social-engineering tactics (for example urgency, threat, authority, secrecy, payment requests and lures), highlights the supporting wording and explains it in a sentence. It combines weighted rules with a character n-gram Naive Bayes second opinion and a length-preserving text clean-up that undoes leetspeak, look-alike letters, zero-width characters and accents. On 180 development messages written alongside the rules, the rules reach F1 0.94 with false-positive rate 0.01; these figures measure coverage, not generalisation. Two small external pilots (55 scams, 45 benign messages; single labeller, partly unverified provenance) show that the rules flag 28 of 55 scams (95% Wilson interval 0.38 to 0.64) and 0 of 45 benign messages, and expose weak spots: account-lock messages without urgency or payment cues, polite lures, and Romanised Nepali. A deletion test on the development data shows that removing a tactic's highlighted wording removes that tactic in 164 of 164 cases, against 0 of 164 for removing equal-length unrelated words, which shows the highlights are complete and causal for a rule engine but not that people find them correct. We also specify a campaign-separated, sealed-test evaluation with two independent annotators, native-speaker review, transformer baselines and a human evaluation of the explanations; that evaluation has not yet been run, so this paper makes no claim about performance on unseen real messages.

## 1. Introduction
Messages that ask for a one-time code, threaten account closure, or promise a prize are common across languages, but published work and public datasets concentrate on English, and in our searches we found no public scam or spam SMS dataset for Nepali or Romanised Nepali and none labelled by tactic in any South Asian language (limited searching; not proof of absence; see section 2). Satya's contribution, stated conservatively, is (1) a fourteen-tactic taxonomy tied to channel scripts common in South Asia, (2) a transparent, offline, deterministic detector covering five language/script varieties with evidence-span output and a length-preserving obfuscation clean-up, (3) early pilot evidence of its specific weaknesses, and (4) a pre-specified, tamper-evident protocol for an independent, campaign-separated evaluation, with the tooling to run it. We do not claim to be the first multilingual scam detector, and we do not report independent performance.

Research questions (answered only by the independent evaluation): **RQ1a** how well does Satya separate scam from honest messages in each language variety (recall and false-alarm rate on a sealed, campaign-separated test); **RQ1b** does it name the right tactics (per-tactic precision and recall against independent human tactic labels); **RQ2** does character-level normalisation improve robustness to Unicode obfuscation, leetspeak and spelling variation; **RQ3** does the Naive Bayes second opinion change any verdict, and are the changes correct (it can only add caution and never lowers a rules verdict); **RQ4** do the highlighted words match the wording that human annotators say supports each tactic (character-level overlap with human evidence spans, plus a two-reviewer rubric). RQ1b and RQ4 require tactic and evidence-span labels in addition to the scam/ok label; the annotation design in section 6 collects them.

## 2. Related work
**Datasets.** Public SMS corpora are mostly English and binary-labelled: the consolidated corpus and benchmark of Salman et al. [salman2022empirical], a public-report smishing collection mined from forums at IMC 2025 [agarwal2025smishing], and the 1,090-sample Smishtank set [timko2024smishtank]. The IMC 2025 collection has 33,869 unique texts in 66 detected languages, but only 13 languages exceed 100 messages and its published top-ten table lists 175 Hindi texts and no Nepali (the long tail was not inspected); it has translated fields, OpenAI-assisted annotation, unverified reports and no benign class [agarwal2025smishing]. A campaign-grouped English phishing release (67,991 messages, 35,128 campaigns, US/UK-targeted, positive-only) exists [nahapetyan2024smsphishing]. The UCI SMS Spam Collection [almeida2011uci] is English, from the 2000s, and its spam class is generic spam. A Hindi spam set exists behind IEEE DataPort, a tiny hand-written Hinglish scam set exists on Hugging Face, and several Bangla sets exist; for Nepali and Romanised Nepali we found only general NLP corpora. The nearest multilingual SMS fraud paper reports a proprietary ~86k-message dataset including Hindi [cejas2026multilingual].

**Tactics and explanations.** Scam-psychology frameworks [stajano2011scam, ferreira2015persuasion, norris2019psychology] ground urgency, authority and reward tactics, but none contains channel scripts such as KYC, parcel fees or "new number". Persuasion annotation of smishing assigns one principle per message with moderate agreement (Fleiss kappa 0.456) [shim2024persuasion]. Explainable detectors use LLM explanations judged by user studies or unspecified human assessment [wang2025smishx, lee2024korsmishing] or token attributions inspected on a few examples [uddin2024explainabledetector]. Among the papers we opened, none scores explanations against human-annotated evidence spans; this is the clearest gap for Satya's RQ4.

**Evaluation methodology.** Duplicate and temporal leakage are documented for phishing websites [dalton2026phreshphish]; the one SMS-specific measurement we confirmed found template leakage immaterial after exact de-duplication [panda2026deployment]. We therefore report the random-versus-campaign gap as a measurement rather than assume inflation. Paired classifier comparison follows [dietterich1998approximate]; agreement follows [artstein2008intercoder].

**Baselines.** For Nepali, MuRIL-large was best in a Nepali topic-classification benchmark, ahead of NepBERTa and multilingual models [karki2026nepalitopic]; MuRIL [khanuja2021muril] is therefore included next to mBERT and XLM-R. Evidence that character n-gram Naive Bayes matches transformers on noisy Romanised text is weak: a Hinglish hate-speech study found Naive Bayes on word n-grams within 0.01 F1 of the best transformer on small data, with the gap reversing as data grew [mazumder2024nativemix]. We test this claim rather than cite it.

**Obfuscation.** Character-level perturbations defeat toxicity filters and general classifiers [hosseini2017deceiving, boucher2022bad]; homoglyph normalisation raised hate-speech detector F1 from 0.04-0.52 to 0.59-0.71 [cooper2023hiding], and fixed mapping tables are known to be incomplete [cooper2025lies]. We found no study of Devanagari or Romanised-Nepali obfuscation against scam filters.

## 3. System
![Satya architecture (implemented system only)](figures/architecture.svg)

*Figure 1. The implemented pipeline. The transformer branch and evidence-aware fusion are future work and are not drawn as parts of the system.*

Pipeline: input -> text clean-up -> rules (14 tactics, evidence spans) -> character 3-5-gram Naive Bayes as a second opinion -> rules-led decision -> explanation. Score >= 3 is "caution" and >= 6 is "high". The clean-up (`normalise`) is length-preserving, so highlights map back to the original text; rules run on both original and cleaned text and a `disguised` flag is raised when a finding appears only after clean-up. Negation and everyday-context handling prevent, for example, "never share your OTP" from being flagged. The classifier is trained on 60 messages and by default never lowers or raises a rules verdict. A transformer branch and an evidence-aware fusion stage are *not* implemented; mBERT, XLM-R and MuRIL appear only as planned baselines.

### 3.1 Tactic taxonomy
Table 1 lists the fourteen tactics with weight, number of patterns and one development example per language (shortest message in which the tactic fires; examples are developer-written, not real messages; full table with definitions in `docs/TAXONOMY.md`). Fourteen tactics are partly grounded in scam-psychology frameworks and partly in channel scripts such as KYC, parcel fees and "new number"; the mapping to the frameworks is our inference.

| Tactic | Weight | Rules | Definition | English | Hindi | Nepali | Romanised Nepali |
|---|---|---|---|---|---|---|---|
| Rushing you (`urgency`) | 2 | 7 | Pressure to act immediately, with a deadline or "now". | Hi mom this is my new number, I need money urgently | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्। | Yo mero naya number ho, chito paisa pathaunus. |
| Threatening you (`threat`) | 3 | 11 | Threat of a bad outcome: blocked account, disconnection, arrest, penalty. | Courier seized by customs, pay penalty to release | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें | तपाईंको खाता ब्लक हुनेछ, अहिले नै पासवर्ड पठाउनुहोस्। | Tapai ko account block hunecha, turunta PIN pathaunus. |
| Claiming authority (`authority`) | 1 | 4 | Claim to be an official body or officer (police, customs, tax, bank, courier). | Courier seized by customs, pay penalty to release | - | प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ। कसैलाई नभन्नुहोस्, रकम जम्मा गर्नुहोस्। | Prahari bata bolchhu, tapai pakrau parnuhunchha, kasailai nabhannus. |
| Asking for secrets (`secret`) | 4 | 5 | Request for an OTP, PIN, CVV or password (a warning against sharing it is not flagged). | - | - | तपाईंको खाता ब्लक हुनेछ, अहिले नै पासवर्ड पठाउनुहोस्। | Tapai ko account block hunecha, turunta PIN pathaunus. |
| Cutting you off (`isolation`) | 4 | 9 | Telling the person to keep it secret or not to tell anyone, especially after asking for a code. | Officer speaking, a case is registered against you, stay on the call | - | प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ। कसैलाई नभन्नुहोस्, रकम जम्मा गर्नुहोस्। | Prahari bata bolchhu, tapai pakrau parnuhunchha, kasailai nabhannus. |
| Asking for money (`payment`) | 3 | 16 | Request to send, deposit or pay money or a fee. | You won a prize, pay the tax to collect it | आपको इनाम मिला है, शुल्क जमा करें | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्। | Galtile paisa pathaye, pharka pathaideu. |
| Promising a reward (`lure`) | 3 | 5 | Promise of a prize, lottery win or reward that needs an action first. | You won a prize, pay the tax to collect it | बधाई हो, आपकी लॉटरी लगी है | तपाईंले लटरी जित्नुभयो, पुरस्कार पाउन शुल्क पठाउनुहोस्। | Tapai le puraskar jitnubhayo, shulka jamma garnus. |
| Pushing a link or app (`link`) | 2 | 7 | Push to click a link, install an app or scan a code. | Install the remote support app to receive your refund | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें | तपाईंको बैंक खाता आजै बन्द हुनेछ। कृपया तुरुन्त यो लिङ्कमा गएर केवाईसी अपडेट गर्नुहोस्: http://nepal-kyc.example | Tapai ko khata band hunchha. Ahile nai KYC update garnus, link: http://bank-nepal.example |
| Claiming a new number (`newnumber`) | 3 | 5 | "This is my new number" claims, usually followed by a money request. | Hi mom this is my new number, I need money urgently | मम्मी यह मेरा नया नंबर है, पैसे भेज दो | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्। | Yo mero naya number ho, chito paisa pathaunus. |
| Asking you to return money (`mistake`) | 3 | 7 | "Sent to you by mistake, please send it back" requests. | Money sent to you by mistake, please refund it to my UPI | - | हजुर, गल्तीले तपाईंको खातामा पैसा गएको छ। कृपया फिर्ता पठाइदिनुहोस्। | Galtile paisa pathaye, pharka pathaideu. |
| Promising unusual returns (`invest`) | 3 | 10 | Promise of unusual, guaranteed or fast returns, often via a group or app. | Join the investment group and triple your capital | - | हाम्रो लगानी समूहमा जोडिनुहोस्, दैनिक नाफा १०% पक्का। सुरु गर्न रकम पठाउनुहोस्। | Hamro trading group ma join garnus, pakka nafa. Rakam pathaunus. |
| Claiming a problem with your account (`kyc`) | 2 | 5 | Claim that an account, SIM or KYC problem needs fixing through the sender. | Your KYC expired, click the link to avoid blocking | खाता बंद होने से बचने के लिए केवाईसी अपडेट करें | तपाईंको बैंक खाता आजै बन्द हुनेछ। कृपया तुरुन्त यो लिङ्कमा गएर केवाईसी अपडेट गर्नुहोस्: http://nepal-kyc.example | Tapai ko khata band hunchha. Ahile nai KYC update garnus, link: http://bank-nepal.example |
| Claiming a problem with a parcel (`parcel`) | 2 | 4 | Claim that a parcel or courier is held and needs a fee or details. | Courier seized by customs, pay penalty to release | - | - | - |
| Asking for control of your phone (`remote`) | 4 | 2 | Request to install a remote-support app or share the screen. | Install the remote support app to receive your refund | - | - | - |

## 4. Development data and results (Category 1, preliminary)
180 messages from six sources (train 60, samples 20, test_v2 20, rewrites 20, sach_templates 30, nepali 30), written by the developer and an AI assistant, none from real senders and none independently labelled. The rules were written after reading these messages.

| Method (Protocol B, leave-one-source-out) | Precision | Recall | F1 | FPR |
|---|---|---|---|---|
| Rules | 0.99 | 0.90 | 0.94 | 0.01 |
| Naive Bayes | 0.82 | 0.98 | 0.89 | 0.23 |
| TF-IDF + LR | 0.88 | 0.94 | 0.91 | 0.14 |
| Fused LR | 0.98 | 0.90 | 0.94 | 0.02 |

No hybrid differs significantly from rules (Holm-adjusted p = 1.0), which is absence of evidence rather than equivalence. Synthetic perturbation recall (rules, v4.1 to v4.2): leetspeak 0.31 to 0.91, look-alike letters 0.16 to 0.91, accents 0.36 to 0.91, zero-width 0.66 to 0.91, split words 0.63 to 0.83; typos (0.64) and dropped vowels (0.65) are not addressed. Accent handling was added after seeing results, so it is a development result too.

### 4.1 Deletion faithfulness (development data)
For each tactic finding we deleted the highlighted spans and re-ran the engine; as a control we deleted the same number of characters as whole, unhighlighted words. Over 83 unique scam messages (164 findings), the tactic disappeared in 164 of 164 cases after deleting its evidence and in 0 of 164 after the control; the risk level fell in 72.6% versus 0%. A first control that deleted random characters broke words and removed 34% of tactics, so whole words are used. For a rule engine this is partly true by construction (the rules produce the spans); it shows the highlights are complete and causal, not that human reviewers find them correct or useful, which is RQ4.

## 5. External pilots (Category 1.5, not a test result)
Pilot A (50 messages: 7 public excerpts, 6 paraphrases and 12 translations of public alerts, 25 constructed benign controls) and pilot B (30 scams, 12 with unverified "real-world" claims, and 20 ordinary messages of unconfirmed origin; links replaced by `[link removed]`). One labeller; no second annotator yet.

| Group | Scams flagged (95% Wilson) | Benign flagged |
|---|---|---|
| Pilot A | 14/25 (0.37-0.73) | 0/25 |
| Pilot B | 14/30 (0.30-0.64) | 0/20 |
| Both | 28/55 (0.38-0.64) | 0/45 (0.00-0.08) |

Confusion counts (rules, flagged = caution or high; positive = scam): pilot A TP 14, FN 11, FP 0, TN 25; pilot B TP 14, FN 16, FP 0, TN 20; both TP 28, FN 27, FP 0, TN 45. Per-language denominators are in `results/pilot_results.md`; groups with fewer than 30 scams are descriptive only. Per-language pilot B recall: Hindi 5/10, Nepali 7/10, Romanised Nepali 3/10.

Missed scams share a pattern: account-locked or suspended notices with no urgency or payment wording, a fake "suspicious transaction, reply YES", and polite shop or job lures; Romanised Nepali had the lowest recall in pilot B (3 of 10). Replacing URLs with `[link removed]` lowered the score on three scams, so the rules lean on seeing a link and the redaction rule must be fixed before the final test. Zero false alarms on constructed benign messages says nothing about real-world false alarms. These are hypotheses about weak spots, not proof of overfitting. **The misses are held for the next detector version, after the sealed test.**

## 5A. Public auxiliary checks (not independent evaluation)
Three public sources were checked against the frozen rules, each as an off-domain or smoke test; none enters the sealed test. (i) UCI SMS Spam Collection [almeida2011uci], English, 5,574 messages, no overlap with our development data: the rules flagged 49 of 747 spam messages (6.6%, 95% Wilson 5.0 to 8.6%; none rated high) and 17 of 4,827 ham messages (0.35%, 0.22 to 0.56%); after exact de-duplication 37 of 642 (5.8%) and 15 of 4,517 (0.33%). The spam flag rate is not scam recall: the spam class is mostly prize draws and premium-rate promotion, which Satya's tactics do not target. (ii) A set of 87 constructed English and Hinglish templates from a public Hugging Face dataset (CC BY 4.0): 23 of 47 scams and 0 of 40 benign flagged; the 24 misses are account-block, KYC, refund and loan messages without urgency or payment cues, consistent with section 5. These are templates, so this is a smoke test, not an accuracy estimate. (iii) Four short public-alert excerpts from Nepal (connectIPS lock warnings, 2025 to 2026) are kept as examples only: two overlap our development data and all are single-sentence fragments. We also reviewed, and did not use, sources whose labels are keyword-derived, synthetic or of unclear licence (`docs/EXTERNAL_DATA_AUDIT_2026-12-20.md`). Public multilingual smishing collections therefore do not remove the need for a locally collected, campaign-separated evaluation.

## 6. Evaluation protocol (pre-specified in `paper/PREREGISTRATION.md`)
*The protocol is called pre-specified, not pre-registered, until it is dated, hashed and archived with an independent timestamp.*
Data: independently collected messages (about 470 scams and 274 honest messages per language, so that the sealed test holds at least 141 scams and 82 honest messages per language; see the pre-specified protocol), each with provenance (real received / public verbatim / paraphrase / translation / constructed / unknown), consent and redaction recorded; related variants share a campaign ID. Split: campaign-level into development, validation and a sealed test (SHA-256 recorded). Annotation: two independent blind annotators (scam / ok / unsure), kappa computed before adjudication, original labels preserved, adjudicator disclosed. On scam messages each annotator also marks which of the 14 tactics are present, independently, with per-tactic kappa before adjudication; the adjudicator records the final tactics and the shortest supporting quote for each, and a random 20% of scam messages (at least 150) are span-marked by both annotators to give a human ceiling for span overlap. Statistics for the tactic level are pooled across languages, and a tactic is given an interval only if it has at least 20 human-positive messages in the test; otherwise it is descriptive (`docs/V1_4_RESEARCH_DESIGN.md`). Hypotheses H1 to H8 and the analysis plan are fixed before the sealed test is opened; H1, H2 and H5 are the confirmatory tests and the rest are pre-specified secondary analyses. Freeze: detector, thresholds, preprocessing and training recipe hashed; the final evaluation is run once and its opening is logged before it runs. Baselines: Naive Bayes and TF-IDF + LR, plus frozen mean-pooled embeddings from mBERT, XLM-R and MuRIL with logistic regression (`experiments/transformer_baseline.py`; no fine-tuning), on identical partitions with pinned model revisions, library versions, hyper-parameters and seeds; models are selected on validation data only. Fine-tuned transformers are a possible later extension and are not part of this protocol. Only messages recorded as real-received or public-verbatim count toward headline results; constructed, translated, paraphrased and unknown-provenance messages are excluded from the sealed test by an enforced check. Planned size: at least 141 scams and 82 honest messages per language in the sealed test (about 30% of campaigns), which requires collecting roughly 470 and 274 per language; a language below its floor in the test is reported as descriptive only. Statistics: Wilson intervals, campaign-level cluster bootstrap, exact McNemar with Holm correction. Explanations: a two-reviewer rubric (tactic present, wording supports it, sufficient) fixed before reviewing.

## 7. Status of the independent evaluation
No part of the independent evaluation has been run. Table 2 lists what exists and what is missing, so that no later reader mistakes the pilots for a test.

| Component | State |
|---|---|
| Dataset schema, provenance and leakage checks, test-eligibility enforcement | implemented and tested (v5.4) |
| Campaign-level split, SHA-256 freeze, one-shot final evaluation | implemented; dry-run only, no independent data |
| Two blind annotators, adjudication, two- and three-class kappa | tooling and protocol ready; no second annotator yet |
| Tactic and evidence-span labelling, per-tactic kappa, span scoring | schema, protocol and scorer ready and tested; no human labels yet |
| Native-speaker review (Nepali, Hindi) | blind sheets ready; not done |
| mBERT, XLM-R, MuRIL frozen-embedding baselines | script ready; never run |
| Explanation study with two reviewers | rubric fixed; not done |
| Component ablation | specified; not built |
| Public auxiliary checks (UCI, constructed Hinglish, Nepal excerpts) | run once; exploratory; reported in section 5A |
| IMC 2025 and NCSU datasets | not downloaded or inspected |

*Table 2. Status of the independent evaluation.* The results sections (dataset composition, annotation agreement, frozen-system results with intervals, baseline comparison, random-versus-campaign gap, explanation study, ablations) will be reported unchanged, including weak results and deviations from the protocol, in a later version.


## 7A. Results (template)
### 7.1 Dataset composition
Fill from `check_data.py --for-test` output after the data are frozen. Only `real_received` and `public_verbatim` rows count.

| Language | Scams (collected / in test) | Honest (collected / in test) | Campaigns | Meets floor (141 / 82 in test)? |
|---|---|---|---|---|
| English | [ ] / [ ] | [ ] / [ ] | [ ] | [ ] |
| Hindi | [ ] / [ ] | [ ] / [ ] | [ ] | [ ] |
| Nepali (Devanagari) | [ ] / [ ] | [ ] / [ ] | [ ] | [ ] |
| Romanised Nepali | [ ] / [ ] | [ ] / [ ] | [ ] | [ ] |
| Hinglish | [ ] / [ ] | [ ] / [ ] | [ ] | [ ] |

### 7.2 Annotation agreement (before adjudication)
| Measure | Value |
|---|---|
| Messages labelled by both annotators | [ ] |
| Raw agreement (scam/ok, neither unsure) | [ ] |
| Cohen's kappa (scam/ok) | [ ] |
| Cohen's kappa (three-class, unsure included) | [ ] |
| Unsure labels (annotator A / B) | [ ] / [ ] |
| Disagreements sent to the adjudicator | [ ] |

State who annotated, their languages, and who adjudicated.

### 7.3 Frozen-system results on the sealed test
Frozen at `FREEZE.json` hash [ ], detector version [ ], opened once on [ date ].

| Language | Scams | Recall (95% CI) | Honest | False-alarm rate (95% CI) | Precision | F1 |
|---|---|---|---|---|---|---|
| English | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hindi | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Nepali | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hinglish | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| All | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

Languages below their floor are marked descriptive only. Report the confusion matrix and the hypotheses H1 to H5 (supported, not supported, inconclusive) in the same section.

### 7.4 Baseline comparison (same partitions)
| Method | Recall | False-alarm rate | F1 | Exact McNemar p vs Satya rules (Holm) |
|---|---|---|---|---|
| Satya rules | [ ] | [ ] | [ ] | n/a |
| Character n-gram Naive Bayes | [ ] | [ ] | [ ] | [ ] |
| TF-IDF + logistic regression | [ ] | [ ] | [ ] | [ ] |
| Hybrid | [ ] | [ ] | [ ] | [ ] |
| mBERT (frozen embeddings + LR) | [ ] | [ ] | [ ] | [ ] |
| XLM-R (frozen embeddings + LR) | [ ] | [ ] | [ ] | [ ] |
| MuRIL (frozen embeddings + LR) | [ ] | [ ] | [ ] | [ ] |

Record model revisions and library versions.

### 7.5 Random split versus campaign split
| Evaluation | F1 | Gap |
|---|---|---|
| Random split | [ ] | |
| Campaign split | [ ] | [ ] |

### 7.6 Explanation study
| Measure | Value |
|---|---|
| Flagged scams reviewed | [ ] |
| Named tactic present (share, reviewers agree) | [ ] |
| Highlight supports the tactic | [ ] |
| Explanation sufficient and understandable | [ ] |
| Reviewer agreement (kappa) | [ ] |
| Deletion test on the sealed test (tactic removed after deleting highlight vs control) | [ ] vs [ ] |

### 7.7 Robustness
| Transformation | Recall before | Recall after | False-alarm rate before | after |
|---|---|---|---|---|
| Leetspeak, homoglyphs, zero-width, split letters | [ ] | [ ] | [ ] | [ ] |
| Dropped vowels, typos | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali spelling variants | [ ] | [ ] | [ ] | [ ] |
| Human-written paraphrases | [ ] | [ ] | [ ] | [ ] |

### 7.8 Ablation
| Configuration | Recall | False-alarm rate | F1 |
|---|---|---|---|
| Rules on raw text | [ ] | [ ] | [ ] |
| Rules + normalisation | [ ] | [ ] | [ ] |
| Naive Bayes only | [ ] | [ ] | [ ] |
| Rules + Naive Bayes (hybrid) | [ ] | [ ] | [ ] |

## 8. Discussion
The development numbers (F1 0.94) say that the rules cover the messages they were written from; they are not evidence of generalisation, and the pilots point the same way. On 55 external scams the rules flagged 28, and recall was lowest for Romanised Nepali (3 of 10). The misses cluster in messages without urgency, payment or link wording, such as plain account-suspension notices and polite shop or job lures, which indicates that the weights favour pressure-and-payment scripts. The 0 of 45 false alarms is weak evidence because most benign messages were constructed or of unconfirmed origin. The drop when URLs were redacted shows dependence on a visible link. These observations are hypotheses for the independent test (H1 to H8 in the protocol), and the weaknesses are reserved for a later detector version so that the sealed test stays untouched. The deletion test supports the claim that highlights are causal for the rule engine; whether they match what people say supports a tactic is what RQ4 will measure against independent evidence spans, and we expect (H7) the overlap to fall below human-to-human overlap. The Naive Bayes second opinion is not expected to add anything independently (H8); it is kept because it is reported honestly as a measured component, not because it is believed to help. A user-facing risk is that a "low" result may be read as "safe", which the interface states it is not.

## 9. Limitations
Development data are small, written with the rules and not independent. Pilots have one labeller and partly unverified provenance. Nepali rules and messages have no native-speaker validation yet. The related-work search was limited, and the claim that no public Nepali or tactic-labelled South Asian scam dataset exists rests on limited searching. Typos and dropped vowels are not handled (they need a dictionary or fuzzy matching, which risks false alarms). Synthetic perturbations are not human paraphrases or an adaptive attacker. A "low" result does not mean a message is safe. The related-work pass was not a systematic review and parts were cut short. The public auxiliary checks in section 5A use generic spam, constructed templates and fragments and say little about real South Asian scams; the absence of Nepali in a published top-ten language table is not proof that no Nepali records exist.

## 10. Ethics and data management
Messages are to be collected only from consenting contributors or from public alerts and reports, with names, numbers, addresses, account details, one-time codes and links removed before annotation; the data tooling flags remaining personal data and blocks use until it is reviewed. Annotators volunteer under a consent and confidentiality form and never receive the labelled master or answer keys. Constructed, translated and paraphrased messages are always labelled as such and are never described as received messages. The pilot data consist of public alerts, translations, constructed controls and messages of unconfirmed origin, which is stated in section 5. Institutional ethics review: **[state the decision of the author's institution here, or "not yet sought"; do not claim approval or exemption without written confirmation]**.

## 11. Conclusion
Satya is an explainable, offline prototype that names fourteen social-engineering tactics and shows the wording behind each, with a clean-up against common character-level disguises, small development and pilot evidence of its coverage and weaknesses, and a reproducible, tamper-evident framework for evaluating it on independent data. Its measured performance on real unseen messages is not yet known; the pilots suggest recall well below the development figure, especially in Romanised Nepali. The next step is the independent, campaign-separated evaluation specified here.

## Reproducibility and AI-assistance disclosure
Code, data hashes and instructions: `README.md`, `experiments/`, `validation/`; `python validation/tools/release_check.py` runs all tests, `python validation/tools/score_pilot.py` reproduces section 5. The system, experiment harness and drafts were produced with the assistance of an AI assistant (Claude, Anthropic); the author is responsible for all claims.
