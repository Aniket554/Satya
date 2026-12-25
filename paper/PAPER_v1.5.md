# Satya: Explainable Detection of Social-Engineering Tactics in Multilingual South Asian Messages

*A rule-based prototype and a pre-specified protocol for independent evaluation*

Aniket Jha · manuscript v1.5 for Satya v5.5.0 · December 2026

> **STATUS: complete except for the independent results.** Sections 1 to 6 and 8 to 11 are final for the work done so far. Section 7A is a results shell: every `[ ]` must be filled from a measured run of the frozen protocol, no number may be copied from an example, and the banner and the status table in section 7 are deleted when it is filled. Until then this is a prototype-and-protocol paper and should be submitted only to venues that accept that (see the cover note), not as a detection-performance paper.

## Abstract
Scam messages in South Asia mix English, Hindi, Nepali (Devanagari and Roman script) and Hinglish, and users need to know *why* a message is suspicious, not only a score. We present Satya, a browser-based, offline detector that finds fourteen social-engineering tactics (for example urgency, threat, authority, secrecy, payment requests and lures), highlights the supporting wording and explains it in a sentence. It combines weighted rules with a character n-gram Naive Bayes second opinion and a length-preserving text clean-up that undoes leetspeak, look-alike letters, zero-width characters and accents. On 180 development messages written alongside the rules, the rules reach F1 0.94 with false-positive rate 0.01; these figures measure coverage, not generalisation. Two small external pilots (55 scams, 45 benign messages; single labeller, partly unverified provenance) show that the rules flag 28 of 55 scams (95% Wilson interval 0.38 to 0.64) and 0 of 45 benign messages, and expose weak spots: account-lock messages without urgency or payment cues, polite lures, and Romanised Nepali. A deletion test on the development data shows that removing a tactic's highlighted wording removes that tactic in 164 of 164 cases, against 0 of 164 for removing equal-length unrelated words, which shows the highlights are complete and causal for a rule engine but not that people find them correct. We also specify a campaign-separated, sealed-test evaluation with two independent annotators, native-speaker review, transformer baselines and a human evaluation of the explanations; that evaluation has not yet been run, so this paper makes no claim about performance on unseen real messages.

## 1. Introduction
Messages that ask for a one-time code, threaten account closure, or promise a prize are common across languages, but published work and public datasets concentrate on English, and in our searches we found no public scam or spam SMS dataset for Nepali or Romanised Nepali and none labelled by tactic in any South Asian language (limited searching; not proof of absence; see section 2). Satya's contribution, stated conservatively, is (1) a fourteen-tactic taxonomy tied to channel scripts common in South Asia, (2) a transparent, offline, deterministic detector covering five language/script varieties with evidence-span output and a length-preserving obfuscation clean-up, (3) early pilot evidence of its specific weaknesses, and (4) a pre-specified, tamper-evident protocol for an independent, campaign-separated evaluation, with the tooling to run it. We do not claim to be the first multilingual scam detector, and we do not report independent performance.

Research questions (answered only by the independent evaluation): **RQ1a** how well does Satya separate scam from honest messages in each language variety (recall and false-alarm rate on a sealed, campaign-separated test); **RQ1b** does it name the right tactics (per-tactic precision and recall against independent human tactic labels); **RQ2** does character-level normalisation improve robustness to Unicode obfuscation, leetspeak and spelling variation; **RQ3** does the Naive Bayes second opinion change any verdict, and are the changes correct (it can only add caution and never lowers a rules verdict); **RQ4** do the highlighted words match the wording that human annotators say supports each tactic (character-level overlap with human evidence spans, plus a two-reviewer rubric). RQ1b and RQ4 require independent tactic and evidence-span labels in addition to scam/ok labels. In v1.5, tactic labels are collected on both scam and honest messages so that false tactic alarms can be measured; the annotation design in section 6 collects them.

## 2. Related work
**Datasets.** Public SMS corpora are mostly English and binary-labelled: the consolidated corpus and benchmark of Salman et al. [@salman2022empirical], a public-report smishing collection mined from forums at IMC 2025 [@agarwal2025smishing], and the 1,090-sample Smishtank set [@timko2024smishtank]. The IMC 2025 collection has 33,869 unique texts in 66 detected languages, but only 13 languages exceed 100 messages and its published top-ten table lists 175 Hindi texts and no Nepali (the long tail was not inspected); it has translated fields, OpenAI-assisted annotation, unverified reports and no benign class [@agarwal2025smishing]. A campaign-grouped English phishing release (67,991 messages, 35,128 campaigns, US/UK-targeted, positive-only) exists [@nahapetyan2024smsphishing]. The UCI SMS Spam Collection [@almeida2011uci] is English, from the 2000s, and its spam class is generic spam. A Hindi spam set exists behind IEEE DataPort, a tiny hand-written Hinglish scam set exists on Hugging Face, and several Bangla sets exist; for Nepali and Romanised Nepali we found only general NLP corpora. The nearest multilingual SMS fraud paper reports a proprietary ~86k-message dataset including Hindi [@cejas2026multilingual].

**Tactics and explanations.** Scam-psychology frameworks [@stajano2011scam; @ferreira2015persuasion; @norris2019psychology] ground urgency, authority and reward tactics, but none contains channel scripts such as KYC, parcel fees or "new number". Persuasion annotation of smishing assigns one principle per message with moderate agreement (Fleiss kappa 0.456) [@shim2024persuasion]. Explainable detectors use LLM explanations judged by user studies or unspecified human assessment [@wang2025smishx; @lee2024korsmishing] or token attributions inspected on a few examples [@uddin2024explainabledetector]. Among the papers we opened, none scores explanations against human-annotated evidence spans; this is the clearest gap for Satya's RQ4.

**Evaluation methodology.** Duplicate and temporal leakage are documented for phishing websites [@dalton2026phreshphish]; the one SMS-specific measurement we confirmed found template leakage immaterial after exact de-duplication [@panda2026deployment]. We therefore report the random-versus-campaign gap as a measurement rather than assume inflation. Paired classifier comparison follows [@dietterich1998approximate]; agreement follows [@artstein2008intercoder].

**Baselines.** For Nepali, MuRIL-large was best in a Nepali topic-classification benchmark, ahead of NepBERTa and multilingual models [@karki2026nepalitopic]; MuRIL [@khanuja2021muril] is therefore included next to mBERT and XLM-R. Evidence that character n-gram Naive Bayes matches transformers on noisy Romanised text is weak: a Hinglish hate-speech study found Naive Bayes on word n-grams within 0.01 F1 of the best transformer on small data, with the gap reversing as data grew [@mazumder2024nativemix]. We test this claim rather than cite it.

**Obfuscation.** Character-level perturbations defeat toxicity filters and general classifiers [@hosseini2017deceiving; @boucher2022bad]; homoglyph normalisation raised hate-speech detector F1 from 0.04-0.52 to 0.59-0.71 [@cooper2023hiding], and fixed mapping tables are known to be incomplete [@cooper2025lies]. We found no study of Devanagari or Romanised-Nepali obfuscation against scam filters.

## 3. System
![Satya architecture (implemented system only)](figures/architecture.png)

*Figure 1. The implemented pipeline. The transformer branch and evidence-aware fusion are future work and are not drawn as parts of the system.*

Pipeline: input -> text clean-up -> rules (14 tactics, evidence spans) -> character 3-5-gram Naive Bayes as a second opinion -> rules-led decision -> explanation. Score >= 3 is "caution" and >= 6 is "high". The clean-up (`normalise`) is length-preserving, so highlights map back to the original text; rules run on both original and cleaned text and a `disguised` flag is raised when a finding appears only after clean-up. Negation and everyday-context handling prevent, for example, "never share your OTP" from being flagged. The classifier is trained on 60 messages and by default never lowers or raises a rules verdict. A transformer branch and an evidence-aware fusion stage are *not* implemented; mBERT, XLM-R and MuRIL appear only as planned frozen-embedding baselines. The default interface reports the NB second opinion without changing the rules verdict; `rules_or_nb` is a separate raise-only research ablation.

### 3.1 Tactic taxonomy
Table 1 gives the fourteen tactics, weights and rule counts. Table 2 gives illustrative developer-written examples for the five language varieties. These are development examples, not received messages or a native-speaker validation set. The Hinglish examples were checked against the current rule engine to confirm that the corresponding pattern fires; this is not a claim of language-level generalisation. Fourteen tactics are partly grounded in scam-psychology frameworks and partly in channel scripts such as KYC, parcel fees and “new number”; the mapping to the frameworks is our inference.

**Table 1. Tactic taxonomy and rule coverage.**

| Tactic | Weight | Rules | Definition |
|---|---:|---:|---|
| Rushing you (`urgency`) | 2 | 7 | Pressure to act immediately, with a deadline or "now". |
| Threatening you (`threat`) | 3 | 11 | Threat of a bad outcome: blocked account, disconnection, arrest, penalty. |
| Claiming authority (`authority`) | 1 | 4 | Claim to be an official body or officer (police, customs, tax, bank, courier). |
| Asking for secrets (`secret`) | 4 | 5 | Request for an OTP, PIN, CVV or password (a warning against sharing it is not flagged). |
| Cutting you off (`isolation`) | 4 | 9 | Telling the person to keep it secret or not to tell anyone, especially after asking for a code. |
| Asking for money (`payment`) | 3 | 16 | Request to send, deposit or pay money or a fee. |
| Promising a reward (`lure`) | 3 | 5 | Promise of a prize, lottery win or reward that needs an action first. |
| Pushing a link or app (`link`) | 2 | 7 | Push to click a link, install an app or scan a code. |
| Claiming a new number (`newnumber`) | 3 | 5 | "This is my new number" claims, usually followed by a money request. |
| Asking you to return money (`mistake`) | 3 | 7 | "Sent to you by mistake, please send it back" requests. |
| Promising unusual returns (`invest`) | 3 | 10 | Promise of unusual, guaranteed or fast returns, often via a group or app. |
| Claiming a problem with your account (`kyc`) | 2 | 5 | Claim that an account, SIM or KYC problem needs fixing through the sender. |
| Claiming a problem with a parcel (`parcel`) | 2 | 4 | Claim that a parcel or courier is held and needs a fee or details. |
| Asking for control of your phone (`remote`) | 4 | 2 | Request to install a remote-support app or share the screen. |

**Table 2. Developer-written examples by language variety.**

#### English

| Tactic | Illustrative example |
|---|---|
| Rushing you (`urgency`) | Hi mom this is my new number, I need money urgently |
| Threatening you (`threat`) | Courier seized by customs, pay penalty to release |
| Claiming authority (`authority`) | Courier seized by customs, pay penalty to release |
| Cutting you off (`isolation`) | Officer speaking, a case is registered against you, stay on the call |
| Asking for money (`payment`) | You won a prize, pay the tax to collect it |
| Promising a reward (`lure`) | You won a prize, pay the tax to collect it |
| Pushing a link or app (`link`) | Install the remote support app to receive your refund |
| Claiming a new number (`newnumber`) | Hi mom this is my new number, I need money urgently |
| Asking you to return money (`mistake`) | Money sent to you by mistake, please refund it to my UPI |
| Promising unusual returns (`invest`) | Join the investment group and triple your capital |
| Claiming a problem with your account (`kyc`) | Your KYC expired, click the link to avoid blocking |
| Claiming a problem with a parcel (`parcel`) | Courier seized by customs, pay penalty to release |
| Asking for control of your phone (`remote`) | Install the remote support app to receive your refund |

#### Hindi

| Tactic | Illustrative example |
|---|---|
| Rushing you (`urgency`) | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें |
| Threatening you (`threat`) | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें |
| Asking for money (`payment`) | आपको इनाम मिला है, शुल्क जमा करें |
| Promising a reward (`lure`) | बधाई हो, आपकी लॉटरी लगी है |
| Pushing a link or app (`link`) | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें |
| Claiming a new number (`newnumber`) | मम्मी यह मेरा नया नंबर है, पैसे भेज दो |
| Claiming a problem with your account (`kyc`) | खाता बंद होने से बचने के लिए केवाईसी अपडेट करें |

#### Nepali (Devanagari)

| Tactic | Illustrative example |
|---|---|
| Rushing you (`urgency`) | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्। |
| Threatening you (`threat`) | तपाईंको खाता ब्लक हुनेछ, अहिले नै पासवर्ड पठाउनुहोस्। |
| Claiming authority (`authority`) | प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ। कसैलाई नभन्नुहोस्, रकम जम्मा गर्नुहोस्। |
| Asking for secrets (`secret`) | तपाईंको खाता ब्लक हुनेछ, अहिले नै पासवर्ड पठाउनुहोस्। |
| Cutting you off (`isolation`) | प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ। कसैलाई नभन्नुहोस्, रकम जम्मा गर्नुहोस्। |
| Asking for money (`payment`) | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्। |
| Promising a reward (`lure`) | तपाईंले लटरी जित्नुभयो, पुरस्कार पाउन शुल्क पठाउनुहोस्। |
| Pushing a link or app (`link`) | तपाईंको बैंक खाता आजै बन्द हुनेछ। कृपया तुरुन्त यो लिङ्कमा गएर केवाईसी अपडेट गर्नुहोस्: http://nepal-kyc.example |
| Claiming a new number (`newnumber`) | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्। |
| Asking you to return money (`mistake`) | हजुर, गल्तीले तपाईंको खातामा पैसा गएको छ। कृपया फिर्ता पठाइदिनुहोस्। |
| Promising unusual returns (`invest`) | हाम्रो लगानी समूहमा जोडिनुहोस्, दैनिक नाफा १०% पक्का। सुरु गर्न रकम पठाउनुहोस्। |
| Claiming a problem with your account (`kyc`) | तपाईंको बैंक खाता आजै बन्द हुनेछ। कृपया तुरुन्त यो लिङ्कमा गएर केवाईसी अपडेट गर्नुहोस्: http://nepal-kyc.example |

#### Romanised Nepali

| Tactic | Illustrative example |
|---|---|
| Rushing you (`urgency`) | Yo mero naya number ho, chito paisa pathaunus. |
| Threatening you (`threat`) | Tapai ko account block hunecha, turunta PIN pathaunus. |
| Claiming authority (`authority`) | Prahari bata bolchhu, tapai pakrau parnuhunchha, kasailai nabhannus. |
| Asking for secrets (`secret`) | Tapai ko account block hunecha, turunta PIN pathaunus. |
| Cutting you off (`isolation`) | Prahari bata bolchhu, tapai pakrau parnuhunchha, kasailai nabhannus. |
| Asking for money (`payment`) | Galtile paisa pathaye, pharka pathaideu. |
| Promising a reward (`lure`) | Tapai le puraskar jitnubhayo, shulka jamma garnus. |
| Pushing a link or app (`link`) | Tapai ko khata band hunchha. Ahile nai KYC update garnus, link: http://bank-nepal.example |
| Claiming a new number (`newnumber`) | Yo mero naya number ho, chito paisa pathaunus. |
| Asking you to return money (`mistake`) | Galtile paisa pathaye, pharka pathaideu. |
| Promising unusual returns (`invest`) | Hamro trading group ma join garnus, pakka nafa. Rakam pathaunus. |
| Claiming a problem with your account (`kyc`) | Tapai ko khata band hunchha. Ahile nai KYC update garnus, link: http://bank-nepal.example |

#### Hinglish

| Tactic | Illustrative example |
|---|---|
| Rushing you (`urgency`) | Abhi ke abhi reply karo. |
| Threatening you (`threat`) | Aapka account block ho jayega. |
| Claiming authority (`authority`) | Police se bol raha hoon. |
| Asking for secrets (`secret`) | Apna OTP bhejo. |
| Cutting you off (`isolation`) | Kisi ko mat batana. |
| Asking for money (`payment`) | Paise transfer karo. |
| Promising a reward (`lure`) | Aap lottery jeet gaye. |
| Pushing a link or app (`link`) | Is link par click karo: https://example.invalid |
| Claiming a new number (`newnumber`) | Mera naya number hai, paise bhejo. |
| Asking you to return money (`mistake`) | Galti se paise bheje, wapas bhejo. |
| Promising unusual returns (`invest`) | 10% profit daily, trading group join karo. |
| Claiming a problem with your account (`kyc`) | KYC expire ho gaya, update karo. |
| Claiming a problem with a parcel (`parcel`) | Aapka parcel hold hai. |
| Asking for control of your phone (`remote`) | Install AnyDesk to receive refund. |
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
Three public sources were checked against the frozen rules, each as an off-domain or smoke test; none enters the sealed test. (i) UCI SMS Spam Collection [@almeida2011uci], English, 5,574 messages, no overlap with our development data: the rules flagged 49 of 747 spam messages (6.6%, 95% Wilson 5.0 to 8.6%; none rated high) and 17 of 4,827 ham messages (0.35%, 0.22 to 0.56%); after exact de-duplication 37 of 642 (5.8%) and 15 of 4,517 (0.33%). The spam flag rate is not scam recall: the spam class is mostly prize draws and premium-rate promotion, which Satya's tactics do not target. (ii) A set of 87 constructed English and Hinglish templates from a public Hugging Face dataset (CC BY 4.0): 23 of 47 scams and 0 of 40 benign flagged; the 24 misses are account-block, KYC, refund and loan messages without urgency or payment cues, consistent with section 5. These are templates, so this is a smoke test, not an accuracy estimate. (iii) Four short public-alert excerpts from Nepal (connectIPS lock warnings, 2025 to 2026) are kept as examples only: two overlap our development data and all are single-sentence fragments. We also reviewed, and did not use, sources whose labels are keyword-derived, synthetic or of unclear licence (`docs/EXTERNAL_DATA_AUDIT_2026-12-20.md`). Public multilingual smishing collections therefore do not remove the need for a locally collected, campaign-separated evaluation.

## 6. Evaluation protocol (v1.5; pre-specified, not yet pre-registered)

The protocol is called pre-specified, not pre-registered, until it is dated, hashed and archived with an independent timestamp. Messages are collected independently with provenance, consent and redaction recorded; related variants share a campaign ID. Only `real_received` and `public_verbatim` messages enter headline results. Campaign-level splits create development, validation and a sealed test, with SHA-256 recorded.

Scam/ok labels are assigned by two independent blind annotators (scam / ok / unsure), with agreement computed before adjudication. **The v1.5 tactic design labels every sealed message, both scam and honest, for all fourteen manipulative tactics.** Annotators do not see scam/ok gold labels, provenance, campaign IDs or detector output. This permits tactic-level false-positive measurement on honest messages rather than reporting only recall on scams. A third adjudicator resolves disagreements. Evidence spans are independently marked on a label-blind subset: 25% of all messages (minimum 150 where available), sampled by language only with the same selection probability for scam and honest messages. This prevents the visible span-review flag from leaking the gold class. Quotes are copied verbatim, validated as unique substrings of the original redacted text, and scored after converting JavaScript UTF-16 span offsets to Unicode code-point positions. The completed `validation/data/test_tactics.csv` is validated against the sealed base file and hashed before the detector test.

The detector, thresholds, preprocessing and training recipe are frozen before the final evaluation. Baselines are character n-gram Naive Bayes, TF-IDF + logistic regression, and frozen mean-pooled embeddings from mBERT, XLM-R and MuRIL with logistic regression (no fine-tuning), on identical partitions with pinned revisions, library versions, hyperparameters and seeds. `rules_or_nb` is the raise-only NB research ablation; `rules_or_lr` and `fused_lr` are distinct logistic-regression experiments and are not labelled as the NB hybrid.

Statistics include Wilson intervals, campaign-level cluster bootstrap, exact McNemar with Holm correction and per-tactic kappa. Tactic intervals are shown only with at least 20 human-positive test messages. End-to-end evidence-span F1 counts missing tactic evidence as false negatives and unsupported detector spans as false positives; conditional span overlap is secondary. Two explanation reviewers score tactic correctness, evidence support and explanation sufficiency. The analysis plan and hypotheses H1-H8 are in `docs/V1_5_RESEARCH_DESIGN.md` and `paper/PREREGISTRATION.md`.

The detection precision floors are 141 scams and 82 honest messages per language in the sealed test (about +/-0.05 Wilson half-width around assumed recall 0.90 / FPR 0.05). At a 30% test share, this corresponds to about 470 scams and 274 honest messages collected per language before clustering. These are precision floors, not guarantees of power for a 1% false-alarm rate: approximately 432 independent honest test messages are needed for +/-0.01 precision around a 1% FPR overall, and more after campaign clustering. `validation/tools/sample_size.py` also reports exact iid-binomial power approximations for H1 and H2; the assumptions and limitations are documented.

## 7. Status of the independent evaluation

No part of the independent evaluation has been run. The v5.5.0 package implements additional annotation and scoring infrastructure, but no human tactic labels, evidence spans, native-speaker review or sealed-test model results are supplied.

| Component | State at v5.5.0 |
|---|---|
| Dataset schema, provenance and leakage checks | implemented and tested in earlier release; new annotations remain human work |
| Campaign-level split, SHA-256 freeze, one-shot final evaluation | implemented; dry-run only until independent data exist |
| Two blind scam/ok annotators and adjudication | tooling and protocol ready; independent human labels pending |
| Paired blind tactic sheets for scam and honest messages | generator, merger, adjudication template and validator implemented; human labels pending |
| Per-tactic metrics and benign tactic false-positive rates | scorer implemented; no independent labels/results |
| End-to-end and conditional evidence-span scoring | implemented; human span labels pending |
| Native-speaker review (Nepali, Hindi) | blind sheets ready; not done |
| mBERT, XLM-R, MuRIL frozen-embedding baselines | script ready; exact model revisions must be pinned; never run on independent data |
| Raise-only NB hybrid comparison | included in final-evaluation predictions; not run on independent data |
| Two-reviewer explanation rubric | sheet generator and scorer implemented; reviewers not recruited |
| Component ablation | specified; not all ablations built |
| Public auxiliary checks | exploratory only; reported in section 5A |
| Institutional ethics decision | must be completed and accurately stated by the author |
| Bibliography | draft BibTeX entries included; flagged entries still require publisher-level verification |

*Table 2. Status of the independent evaluation. Results sections must be filled only from measured runs. The implementation does not imply completed human validation.*

## 7A. Results (template)

All empty fields below must be filled from measured, frozen runs. Do not copy example numbers.

### 7.1 Dataset composition

| Language | Scam messages collected / test | Honest messages collected / test | Campaigns | Meets test floor (141 / 82)? |
|---|---:|---:|---:|---|
| English | [ ] | [ ] | [ ] | [ ] |
| Hindi | [ ] | [ ] | [ ] | [ ] |
| Nepali (Devanagari) | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali | [ ] | [ ] | [ ] | [ ] |
| Hinglish | [ ] | [ ] | [ ] | [ ] |
### 7.2 Scam/ok annotation agreement

| Measure | Value |
|---|---|
| Messages labelled by both annotators | [ ] |
| Raw agreement; two-class Cohen kappa | [ ] |
| Three-class agreement/kappa including unsure | [ ] |
| Unsure labels (A / B) | [ ] / [ ] |
| Disagreements adjudicated | [ ] |

### 7.3 Frozen scam detection results

Frozen at `FREEZE.json` hash [ ], detector version [ ], opened on [date].

| Language | Recall (95% CI) | False-alarm rate (95% CI) | Precision | F1 |
|---|---:|---:|---:|---:|
| English | [ ] | [ ] | [ ] | [ ] |
| Hindi | [ ] | [ ] | [ ] | [ ] |
| Nepali | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali | [ ] | [ ] | [ ] | [ ] |
| Hinglish | [ ] | [ ] | [ ] | [ ] |
| All | [ ] | [ ] | [ ] | [ ] |

### 7.4 Tactic-level results across scam and honest messages

**Detection against independent tactic labels**

| Tactic | Human positive | A/B kappa | Precision (95% CI) | Recall (95% CI) | F1 |
|---|---:|---:|---:|---:|---:|
| urgency | [ ] | [ ] | [ ] | [ ] | [ ] |
| threat | [ ] | [ ] | [ ] | [ ] | [ ] |
| authority | [ ] | [ ] | [ ] | [ ] | [ ] |
| secret | [ ] | [ ] | [ ] | [ ] | [ ] |
| isolation | [ ] | [ ] | [ ] | [ ] | [ ] |
| payment | [ ] | [ ] | [ ] | [ ] | [ ] |
| lure | [ ] | [ ] | [ ] | [ ] | [ ] |
| link | [ ] | [ ] | [ ] | [ ] | [ ] |
| new no. | [ ] | [ ] | [ ] | [ ] | [ ] |
| mistake | [ ] | [ ] | [ ] | [ ] | [ ] |
| invest | [ ] | [ ] | [ ] | [ ] | [ ] |
| kyc | [ ] | [ ] | [ ] | [ ] | [ ] |
| parcel | [ ] | [ ] | [ ] | [ ] | [ ] |
| remote | [ ] | [ ] | [ ] | [ ] | [ ] |

**Tactic outputs on honest messages**

| Tactic | Human-positive honest (detected) | Human-negative honest | False tactic outputs (95% CI) |
|---|---:|---:|---:|
| urgency | [ ] | [ ] | [ ] |
| threat | [ ] | [ ] | [ ] |
| authority | [ ] | [ ] | [ ] |
| secret | [ ] | [ ] | [ ] |
| isolation | [ ] | [ ] | [ ] |
| payment | [ ] | [ ] | [ ] |
| lure | [ ] | [ ] | [ ] |
| link | [ ] | [ ] | [ ] |
| new no. | [ ] | [ ] | [ ] |
| mistake | [ ] | [ ] | [ ] |
| invest | [ ] | [ ] | [ ] |
| kyc | [ ] | [ ] | [ ] |
| parcel | [ ] | [ ] | [ ] |
| remote | [ ] | [ ] | [ ] |

Tactics with fewer than 20 human-positive test examples are descriptive only. Report micro- and macro-averaged precision/recall/F1. Human-positive honest messages are shown separately and are not counted as false positives; false-tactic rate uses only human-negative honest messages. Precision and recall cells include 95% Wilson intervals. The scoring output provides the underlying counts and JSON sidecar for audit.

### 7.5 Baseline and NB comparison

| Method | Recall | FPR | F1 | Exact McNemar p vs rules (Holm) |
|---|---:|---:|---:|---:|
| Rules | [ ] | [ ] | [ ] | n/a |
| NB only | [ ] | [ ] | [ ] | [ ] |
| Rules + NB (raise-only) | [ ] | [ ] | [ ] | [ ] |
| TF-IDF + LR | [ ] | [ ] | [ ] | [ ] |
| mBERT + LR (frozen) | [ ] | [ ] | [ ] | [ ] |
| XLM-R + LR (frozen) | [ ] | [ ] | [ ] | [ ] |
| MuRIL + LR (frozen) | [ ] | [ ] | [ ] | [ ] |

Record model revisions and library versions.

### 7.6 Evidence-span and explanation evaluation

| Measure | Value |
|---|---:|
| Span-reviewed scams / honest messages | [ ] / [ ] |
| SATYA end-to-end character span precision / recall / F1 | [ ] / [ ] / [ ] |
| Human-human character span F1 | [ ] |
| Conditional span F1 (both mark tactic) | [ ] |
| Conditional any-overlap hit rate | [ ] |
| Reviewer agreement: tactic present / evidence supports / sufficient | [ ] / [ ] / [ ] |
| Reviewer kappa by criterion | [ ] |

### 7.7 Robustness and ablation

| Condition | Recall before | Recall after | FPR before | FPR after |
|---|---:|---:|---:|---:|
| Character obfuscation | [ ] | [ ] | [ ] | [ ] |
| Typos / dropped vowels | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali variants | [ ] | [ ] | [ ] | [ ] |
| Human paraphrases | [ ] | [ ] | [ ] | [ ] |

Character obfuscation includes leetspeak, homoglyphs, zero-width characters and split letters.

### 7.8 Hypothesis decisions

H1, H2, H5a and H5b are confirmatory decisions. H3, H4, H6, H7 and H8 are pre-specified secondary analyses. H5a (recall gain) and H5b (false-alarm guardrail) must be reported separately; one cannot compensate for the other. The proposed margins must be approved and frozen before test opening.

| Hypothesis | Result | Status (supported / not supported / inconclusive) |
|---|---:|---|
| H1: rules recall <0.90 | [ ] | [ ] |
| H2: rules FPR >0.01 | [ ] | [ ] |
| H3: Romanised Nepali lowest recall | [ ] | [ ] |
| H4: normalisation robustness effect | [ ] | [ ] |
| H5a: NB recall gain < approved +0.02 margin | [ ] | [ ] |
| H5b: NB FPR increase < approved +0.01 guardrail | [ ] | [ ] |
| H6: tactic recall uneven across groups | [ ] | [ ] |
| H7: system span overlap below human-human overlap | [ ] | [ ] |
| H8: NB changes <5% of verdicts and no recall gain | [ ] | [ ] |

## 8. Discussion

The development numbers (F1 0.94) describe coverage of messages used while writing the rules; they are not evidence of generalisation. The two pilots flagged 28 of 55 scams, and Romanised Nepali recall was 3 of 10 in pilot B. Misses cluster in messages without urgency, payment or link wording, including plain account-suspension notices and polite shop or job lures. The zero false alarms among 45 pilot benign messages is weak evidence because many were constructed or of unconfirmed origin. The v1.5 protocol therefore annotates tactics on honest messages as well as scams, allowing it to measure false tactic outputs on genuine service messages.

The system's deletion test shows that rule highlights are causal for the rule engine; it does not establish that the highlighted phrase is the correct human evidence. The new end-to-end span metric penalises missed tactics and unsupported detector evidence, while human-human span overlap provides an empirical reference. The NB second opinion is evaluated as a separate raise-only ablation; no benefit is presumed. A user-facing risk remains that a low score may be read as safe, which the interface explicitly warns against. H1-H8 are hypotheses, not findings, until the sealed evaluation is run.

## 9. Limitations
Development data are small, written with the rules and not independent. Pilots have one labeller and partly unverified provenance. The v1.5 tactic/evidence workflow is implemented but no independent human tactic labels, span annotations or explanation-review scores have been collected yet. Nepali rules and messages have no native-speaker validation yet. The related-work search was limited, and the claim that no public Nepali or tactic-labelled South Asian scam dataset exists rests on limited searching. Typos and dropped vowels are not handled (they need a dictionary or fuzzy matching, which risks false alarms). Synthetic perturbations are not human paraphrases or an adaptive attacker. A "low" result does not mean a message is safe. The related-work pass was not a systematic review and parts were cut short. The public auxiliary checks in section 5A use generic spam, constructed templates and fragments and say little about real South Asian scams; the absence of Nepali in a published top-ten language table is not proof that no Nepali records exist.

## 10. Ethics and data management
Messages are to be collected only from consenting contributors or from public alerts and reports, with names, numbers, addresses, account details, one-time codes and links removed before annotation; the data tooling flags remaining personal data and blocks use until it is reviewed. Annotators volunteer under a consent and confidentiality form and never receive the labelled master or answer keys. Constructed, translated and paraphrased messages are always labelled as such and are never described as received messages. The pilot data consist of public alerts, translations, constructed controls and messages of unconfirmed origin, which is stated in section 5. Institutional ethics review: **[AUTHOR TO COMPLETE: state the actual institutional decision and reference number if applicable; if no review has been sought, say so. Do not claim approval or exemption without written confirmation.]**

## 11. Conclusion
Satya is an explainable, offline prototype that names fourteen social-engineering tactics and shows the wording behind each, with a clean-up against common character-level disguises, small development and pilot evidence of its coverage and weaknesses, and a reproducible, tamper-evident framework for evaluating it on independent data. Its measured performance on real unseen messages is not yet known; the pilots suggest recall well below the development figure, especially in Romanised Nepali. The next step is the independent, campaign-separated evaluation specified here.

## Reproducibility and AI-assistance disclosure
Code, data hashes and instructions: `README.md`, `experiments/`, `validation/`; `python validation/tools/release_check.py` runs the release checks. Tactic annotations are generated and merged with `make_tactic_annotation.py` and `merge_tactic_annotations.py`; the completed file is checked with `validate_tactic_annotations.py` and scored with `score_tactics.py`. `hypothesis_analysis.py` evaluates H1/H2/H5a/H5b/H8 from the row-level predictions exported by `final_eval.py`. The BibTeX file is a working bibliography; entries with incomplete author fields or verification notes must be checked against publisher records before submission. The system, experiment harness and drafts were produced with the assistance of an AI assistant (Claude, Anthropic); the author is responsible for all claims.
