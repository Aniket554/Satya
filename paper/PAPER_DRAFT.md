# Satya: Explainable Detection of Social-Engineering Tactics in Multilingual South Asian Messages

*A rule-based prototype and a pre-specified protocol for independent evaluation*

*Draft v0.2 for Satya v5.3. Author: Aniket Jha. Status: work in progress. Sections marked **[PENDING]** need results that do not exist yet; do not fill them with anything but real measurements. Every citation is listed in `paper/references.bib` and its verification status is in `docs/related_work.md`; re-check each before submission. Suggested venues for the current state (a prototype plus protocol plus development and pilot evidence): a workshop on low-resource or multilingual NLP/security, a student research track, or an arXiv preprint. A full venue paper needs the independent evaluation (section 7). Before submission also audit the 66-language IMC 2025 public-report corpus for Nepali entries and re-verify every reference; do not write "no public Nepali scam dataset exists" until that is done.*

## Abstract
Scam messages in South Asia mix English, Hindi, Nepali (Devanagari and Roman script) and Hinglish, and users need to know *why* a message is suspicious, not only a score. We present Satya, a browser-based, offline detector that finds fourteen social-engineering tactics (for example urgency, threat, authority, secrecy, payment requests and lures), highlights the supporting wording and explains it in a sentence. It combines weighted rules with a character n-gram Naive Bayes second opinion and a length-preserving text clean-up that undoes leetspeak, look-alike letters, zero-width characters and accents. On 180 development messages written alongside the rules, the rules reach F1 0.94 with false-positive rate 0.01; these figures measure coverage, not generalisation. Two small external pilots (55 scams, 45 benign messages; single labeller, partly unverified provenance) show that the rules flag 28 of 55 scams (95% Wilson interval 0.38 to 0.64) and 0 of 45 benign messages, and expose weak spots: account-lock messages without urgency or payment cues, polite lures, and Romanised Nepali. We specify (and will date, hash and timestamp before the test is opened) a campaign-separated, sealed-test evaluation with two independent annotators, native-speaker review, transformer baselines and a human evaluation of the explanations. **[PENDING: replace this paragraph's last sentence with the independent results.]**

## 1. Introduction
Messages that ask for a one-time code, threaten account closure, or promise a prize are common across languages, but published work and public datasets concentrate on English, and in our searches we found no public scam or spam SMS dataset for Nepali or Romanised Nepali and none labelled by tactic in any South Asian language (limited searching; not proof of absence; see section 2). Satya's contribution, stated conservatively, is a transparent, offline, deterministic tactic detector covering five language/script varieties with evidence-span output, together with an evaluation design that separates development data from a sealed test. We do not claim to be the first multilingual scam detector.

Research questions (answered only by the independent evaluation): **RQ1** how well do rules and learned models detect tactics in multilingual, cross-script messages; **RQ2** does character-level normalisation improve robustness to Unicode obfuscation, leetspeak and spelling variation; **RQ3** does combining rules with a learned model help without raising false alarms; **RQ4** do Satya's explanations identify the real tactics and the wording that supports them.

## 2. Related work
*Based on `docs/related_work.md`; shortened here. Items are citable only once re-opened.*

**Datasets.** Public SMS corpora are mostly English and binary-labelled: the consolidated corpus and benchmark of Salman et al. [salman2022empirical], a public-report smishing collection mined from forums at IMC 2025 [agarwal2025smishing], and the 1,090-sample Smishtank set [timko2024smishtank]. A Hindi spam set exists behind IEEE DataPort, a tiny hand-written Hinglish scam set exists on Hugging Face, and several Bangla sets exist; for Nepali and Romanised Nepali we found only general NLP corpora. The nearest multilingual SMS fraud paper reports a proprietary ~86k-message dataset including Hindi [cejas2026multilingual].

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

## 5. External pilots (Category 1.5, not a test result)
Pilot A (50 messages: 7 public excerpts, 6 paraphrases and 12 translations of public alerts, 25 constructed benign controls) and pilot B (30 scams, 12 with unverified "real-world" claims, and 20 ordinary messages of unconfirmed origin; links replaced by `[link removed]`). One labeller; no second annotator yet.

| Group | Scams flagged (95% Wilson) | Benign flagged |
|---|---|---|
| Pilot A | 14/25 (0.37-0.73) | 0/25 |
| Pilot B | 14/30 (0.30-0.64) | 0/20 |
| Both | 28/55 (0.38-0.64) | 0/45 (0.00-0.08) |

Confusion counts (rules, flagged = caution or high; positive = scam): pilot A TP 14, FN 11, FP 0, TN 25; pilot B TP 14, FN 16, FP 0, TN 20; both TP 28, FN 27, FP 0, TN 45. Per-language denominators are in `results/pilot_results.md`; groups with fewer than 30 scams are descriptive only. Per-language pilot B recall: Hindi 5/10, Nepali 7/10, Romanised Nepali 3/10.

Missed scams share a pattern: account-locked or suspended notices with no urgency or payment wording, a fake "suspicious transaction, reply YES", and polite shop or job lures; Romanised Nepali had the lowest recall in pilot B (3 of 10). Replacing URLs with `[link removed]` lowered the score on three scams, so the rules lean on seeing a link and the redaction rule must be fixed before the final test. Zero false alarms on constructed benign messages says nothing about real-world false alarms. These are hypotheses about weak spots, not proof of overfitting. **The misses are held for the next detector version, after the sealed test.**

## 6. Evaluation protocol (pre-specified in `paper/PREREGISTRATION.md`)
*It counts as pre-registered only after the protocol is dated, its SHA-256 is recorded in `validation/FREEZE.json` (`freeze.py` refuses to freeze with blank fields) and the freeze record has been archived somewhere independently timestamped, for example an e-mail to a supervisor. Until then call it a pre-specified protocol.*
Data: independently collected messages (about 470 scams and 274 honest messages per language, so that the sealed test holds at least 141 scams and 82 honest messages per language; see the pre-specified protocol), each with provenance (real received / public verbatim / paraphrase / translation / constructed / unknown), consent and redaction recorded; related variants share a campaign ID. Split: campaign-level into development, validation and a sealed test (SHA-256 recorded). Annotation: two independent blind annotators (scam / ok / unsure), kappa computed before adjudication, original labels preserved, adjudicator disclosed. Freeze: detector, thresholds, preprocessing and training recipe hashed; the final evaluation is run once and its opening is logged before it runs. Baselines: Naive Bayes and TF-IDF + LR, plus frozen mean-pooled embeddings from mBERT, XLM-R and MuRIL with logistic regression (`experiments/transformer_baseline.py`; no fine-tuning), on identical partitions with pinned model revisions, library versions, hyper-parameters and seeds; models are selected on validation data only. Fine-tuned transformers are a possible later extension and are not part of this protocol. Statistics: Wilson intervals, campaign-level cluster bootstrap, exact McNemar with Holm correction. Explanations: a two-reviewer rubric (tactic present, wording supports it, sufficient) fixed before reviewing.

## 7. Independent results **[PENDING]**
7.1 Dataset composition table (language x label x provenance). 7.2 Annotation agreement (kappa, raw agreement, unsure rate). 7.3 Frozen-system results on the sealed test with intervals and subgroup denominators. 7.4 Baseline comparison (S1). 7.5 Random vs campaign split gap (S3). 7.6 Explanation study (P3). 7.7 Ablations E1-E6. Report weak results and all deviations unchanged.

## 8. Discussion **[PENDING]**
What the independent evidence supports and does not support; error analysis of missed scams and false alarms; what the pilots predicted (H1-H5 in the pre-registration) and what held.

## 9. Limitations
Development data are small, written with the rules and not independent. Pilots have one labeller and partly unverified provenance. Nepali rules and messages have no native-speaker validation yet. Typos and dropped vowels are not handled (they need a dictionary or fuzzy matching, which risks false alarms). Synthetic perturbations are not human paraphrases or an adaptive attacker. A "low" result does not mean a message is safe. The related-work pass was not a systematic review and parts were cut short.

## 10. Ethics and data management **[PENDING institutional decision]**
Messages are collected only from consenting contributors or public alerts, with names, numbers, addresses, account details, OTPs and links removed before annotation. Annotators volunteer under a consent and confidentiality form. Do not claim ethics approval or exemption unless your institution has confirmed it in writing. Constructed and translated messages are never described as received messages.

## 11. Conclusion **[PENDING]**
To be written after section 7. At the current stage the supportable statement is: Satya is a reasonable explainable prototype with a reproducible experiment framework, early pilot evidence of specific weaknesses, and a pre-registered plan for an independent evaluation.

## Reproducibility and AI-assistance disclosure
Code, data hashes and instructions: `README.md`, `experiments/`, `validation/`; `python validation/tools/release_check.py` runs all tests, `python validation/tools/score_pilot.py` reproduces section 5. The system, harness and drafts were produced with an AI assistant (Claude); disclose this as the venue requires and verify every claim yourself.
