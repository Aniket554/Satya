# Satya: Explainable Detection of Social-Engineering Tactics in Multilingual South Asian Messages

*A rule-based prototype and a pre-specified protocol for independent evaluation*

Aniket Jha · final manuscript v2.0 for SATYA v5.5.3 · December 2026

> **Scope.** This is a working prototype-and-protocol manuscript aligned to SATYA v5.5.3. It reports existing development and pilot evidence plus a reproducible fixed-threshold auxiliary benchmark on the UCI generic SMS spam/ham collection. The UCI result is not a smishing-specific or multilingual South Asian evaluation. The independent human-validation workflow and the campaign-separated confirmatory sealed test have not been completed; this manuscript makes no claim that tactic labels, evidence spans or explanations have been validated by independent reviewers. Institutional ethics determination remains pending.

## Abstract

Scam messages in South Asia mix English, Hindi, Nepali (Devanagari and Roman script) and Hinglish, and users need to know *why* a message is suspicious, not only a score. We present Satya, a browser-based, offline detector that finds fourteen social-engineering tactics (for example urgency, threat, authority, secrecy, payment requests and lures), highlights the supporting wording and explains it in a sentence. It combines weighted rules with a character n-gram Naive Bayes second opinion and a length-preserving text clean-up that undoes leetspeak, look-alike letters, zero-width characters and accents. On 180 development messages written alongside the rules, the rules reach F1 0.94 with false-positive rate 0.01; these figures measure coverage, not generalisation. Two small external pilots (55 scam-labelled and 45 benign messages; single labeller, partly unverified provenance) flagged 28 of 55 scams and 0 of 45 benign messages. In a reproducible fixed-threshold run on the 5,574-message UCI English SMS Spam Collection, SATYA flagged 49 of 747 generic spam messages (recall 6.56%, 95% Wilson CI 5.00–8.57%) and 17 of 4,827 ham messages (false-positive rate 0.352%, 95% Wilson CI 0.220–0.563%), giving F1 0.121. This result demonstrates low coverage of generic SMS spam and must not be interpreted as smishing or South Asian scam performance. A deletion test on development data demonstrates that rule highlights are causal for the rule engine but does not establish human-validated evidence quality. The campaign-separated evaluation with independent labelling, native-speaker review and explanation review remains unrun; this paper makes no claim about unseen real-world messages or independent explanation validation.

## 1. Introduction

Messages that ask for a one-time code, threaten account closure, or promise a prize are common across languages, but published work and public datasets concentrate on English, and in our searches we found no public scam or spam SMS dataset for Nepali or Romanised Nepali and none labelled by tactic in any South Asian language (limited searching; not proof of absence; see section 2). Satya’s contribution, stated conservatively, is (1) a fourteen-tactic taxonomy tied to channel scripts common in South Asia, (2) a transparent, offline, deterministic detector covering five language/script varieties with evidence-span output and a length-preserving obfuscation clean-up, (3) early pilot evidence of its specific weaknesses, and (4) a pre-specified, tamper-evident protocol for an independent, campaign-separated evaluation, with the tooling to run it. We do not claim to be the first multilingual scam detector, and we do not report independent performance.

Research questions (answered only by the independent evaluation): **RQ1a** how well does Satya separate scam from honest messages in each language variety (recall and false-alarm rate on a sealed, campaign-separated test); **RQ1b** does it name the right tactics (per-tactic precision and recall against independent human tactic labels); **RQ2** does character-level normalisation improve robustness to Unicode obfuscation, leetspeak and spelling variation; **RQ3** does the Naive Bayes second opinion change any verdict, and are the changes correct (it can only add caution and never lowers a rules verdict); **RQ4** do the highlighted words match the wording that human annotators say supports each tactic (character-level overlap with human evidence spans, plus a two-reviewer rubric). RQ1b and RQ4 require independent tactic and evidence-span labels in addition to scam/ok labels. Tactic labels are collected on both scam and honest messages so that false tactic alarms can be measured; the annotation design in section 6 collects them.

## 2. Related work

Datasets. Public SMS and smishing resources differ substantially in language coverage, collection method, label quality and intended task. Salman, Ikram, and Kaafar (2022) describe a 153,551-message SMS scam dataset and compare a range of machine-learning approaches, including robustness to adversarial manipulation. Nahapetyan et al. (2024) analyse 67,991 phishing messages and group them into 35,128 campaigns, illustrating why campaign-aware partitioning matters. Agarwal et al. (2025) collect public user reports across 66 detected languages and release a labelled smishing resource; however, the published top-ten language summary is not a complete audit of the long tail. It would therefore be too strong to infer that the resource contains no Nepali examples. Cejas, Guo, and Tang (2026) study multilingual HAM, SPAM and SMISHING classification using a proprietary telecom dataset and multilingual embeddings. These resources are important comparators, but they do not by themselves establish the availability of a publicly documented, independently labelled Nepali/Romanised-Nepali corpus with message-level social-engineering tactic and evidence-span annotations. The present manuscript's dataset-gap statement is consequently limited to the resources inspected and should not be read as proof that no such data exist. The UCI SMS Spam Collection remains a useful English spam benchmark, but its generic spam label is not equivalent to a social-engineering scam label.

Tactics and explanations. Scam-psychology frameworks (Stajano and Wilson 2010; Ferreira, Coventry, and Lenzini 2015; Norris, Brookes, and Dowell 2019) motivate categories such as urgency, authority and reward, while operational channel scripts such as KYC updates, parcel fees and 'new number' requests require domain-specific operationalisation. Explainable smishing research already includes both LLM-based explanation systems and human-centred evaluation: KorSmishing Explainer evaluates generated explanations using automatic measures and qualitative human assessment (Lee and Han 2024), while SmishX combines external context with LLM-based explanations and reports a user study with 175 participants (Wang et al. 2025). Satya should therefore not claim that human evaluation of SMS-phishing explanations is absent. Its narrower proposed contribution is to evaluate whether the particular tactic labels and highlighted character spans correspond to independently annotated human evidence spans, including on honest messages where tactic false alarms can occur. This is distinct from asking users whether an explanation is helpful or whether it improves phishing decisions.

Evaluation methodology. Campaign grouping is important because near-identical messages may recur across a campaign; Nahapetyan et al. (2024) provide a large SMS-specific example of campaign construction. The present protocol therefore assigns related variants a campaign identifier and separates campaigns before opening the sealed test. Exact deduplication alone may not remove paraphrased or operationally related messages, so the campaign assignment procedure, adjudication rules and any residual cross-split similarity checks should be reported. Paired classifier comparison follows Dietterich (1998), and inter-annotator agreement follows Artstein and Poesio (2008).

Baselines. For Nepali, Karki et al. (2026) report that MuRIL-large performs strongly on a Nepali sentence-level topic-classification benchmark. This is indirect evidence for model selection, not evidence that MuRIL is best for scam detection. MuRIL (Khanuja et al. 2021), mBERT and XLM-R are therefore proposed as frozen-embedding baselines, with their exact model revisions, pooling method and software versions to be pinned before evaluation. Evidence that character n-gram Naive Bayes matches transformers on noisy Romanised text remains limited; Satya's comparison should be treated as an empirical question rather than a premise.

Obfuscation. Character-level perturbations can undermine NLP classifiers (Hosseini et al. 2017; Boucher et al. 2022). Cooper, Surdeanu, and Blanco (2023) document homoglyph-masked hate-speech text and report substantial gains from normalisation in their task. These findings motivate testing character-level clean-up, but they do not establish that the same mappings work for Devanagari or Romanised Nepali scam messages. Satya's synthetic perturbation results must therefore remain development evidence until tested on a frozen, independently collected set containing naturally occurring variants and human paraphrases.

## 3. System

![Satya architecture (implemented system only)](figures/architecture.png)

*Figure 1. The implemented pipeline. The transformer branch and evidence-aware fusion are future work and are not drawn as parts of the system.*

Pipeline: input -\> text clean-up -\> rules (14 tactics, evidence spans) -\> character 3-5-gram Naive Bayes as a second opinion -\> rules-led decision -\> explanation. Score \>= 3 is “caution” and \>= 6 is “high”. The clean-up (`normalise`) is length-preserving, so highlights map back to the original text; rules run on both original and cleaned text and a `disguised` flag is raised when a finding appears only after clean-up. Negation and everyday-context handling prevent, for example, “never share your OTP” from being flagged. The classifier is trained on 60 messages and by default never lowers or raises a rules verdict. A transformer branch and an evidence-aware fusion stage are *not* implemented; mBERT, XLM-R and MuRIL appear only as planned frozen-embedding baselines. The default interface reports the NB second opinion without changing the rules verdict; `rules_or_nb` is a separate raise-only research ablation.

### 3.1 Tactic taxonomy

Table 1 gives the fourteen tactics, weights and rule counts. Table 2 gives illustrative developer-written examples for the five language varieties. These are development examples, not received messages or a native-speaker validation set. The Hinglish examples were checked against the current rule engine to confirm that the corresponding pattern fires; this is not a claim of language-level generalisation. Fourteen tactics are partly grounded in scam-psychology frameworks and partly in channel scripts such as KYC, parcel fees and “new number”; the mapping to the frameworks is our inference.

**Table 1. Tactic taxonomy and rule coverage.**

| Tactic                                       | Weight | Rules | Definition                                                                                      |
|----------------------------------------------|--------|-------|-------------------------------------------------------------------------------------------------|
| Rushing you (`urgency`)                      | 2      | 7     | Pressure to act immediately, with a deadline or “now”.                                          |
| Threatening you (`threat`)                   | 3      | 11    | Threat of a bad outcome: blocked account, disconnection, arrest, penalty.                       |
| Claiming authority (`authority`)             | 1      | 4     | Claim to be an official body or officer (police, customs, tax, bank, courier).                  |
| Asking for secrets (`secret`)                | 4      | 5     | Request for an OTP, PIN, CVV or password (a warning against sharing it is not flagged).         |
| Cutting you off (`isolation`)                | 4      | 9     | Telling the person to keep it secret or not to tell anyone, especially after asking for a code. |
| Asking for money (`payment`)                 | 3      | 16    | Request to send, deposit or pay money or a fee.                                                 |
| Promising a reward (`lure`)                  | 3      | 5     | Promise of a prize, lottery win or reward that needs an action first.                           |
| Pushing a link or app (`link`)               | 2      | 7     | Push to click a link, install an app or scan a code.                                            |
| Claiming a new number (`newnumber`)          | 3      | 5     | “This is my new number” claims, usually followed by a money request.                            |
| Asking you to return money (`mistake`)       | 3      | 7     | “Sent to you by mistake, please send it back” requests.                                         |
| Promising unusual returns (`invest`)         | 3      | 10    | Promise of unusual, guaranteed or fast returns, often via a group or app.                       |
| Claiming a problem with your account (`kyc`) | 2      | 5     | Claim that an account, SIM or KYC problem needs fixing through the sender.                      |
| Claiming a problem with a parcel (`parcel`)  | 2      | 4     | Claim that a parcel or courier is held and needs a fee or details.                              |
| Asking for control of your phone (`remote`)  | 4      | 2     | Request to install a remote-support app or share the screen.                                    |

**Table 2. Developer-written examples by language variety.**

#### English

| Tactic                                       | Illustrative example                                                 |
|----------------------------------------------|----------------------------------------------------------------------|
| Rushing you (`urgency`)                      | Hi mom this is my new number, I need money urgently                  |
| Threatening you (`threat`)                   | Courier seized by customs, pay penalty to release                    |
| Claiming authority (`authority`)             | Courier seized by customs, pay penalty to release                    |
| Cutting you off (`isolation`)                | Officer speaking, a case is registered against you, stay on the call |
| Asking for money (`payment`)                 | You won a prize, pay the tax to collect it                           |
| Promising a reward (`lure`)                  | You won a prize, pay the tax to collect it                           |
| Pushing a link or app (`link`)               | Install the remote support app to receive your refund                |
| Claiming a new number (`newnumber`)          | Hi mom this is my new number, I need money urgently                  |
| Asking you to return money (`mistake`)       | Money sent to you by mistake, please refund it to my UPI             |
| Promising unusual returns (`invest`)         | Join the investment group and triple your capital                    |
| Claiming a problem with your account (`kyc`) | Your KYC expired, click the link to avoid blocking                   |
| Claiming a problem with a parcel (`parcel`)  | Courier seized by customs, pay penalty to release                    |
| Asking for control of your phone (`remote`)  | Install the remote support app to receive your refund                |

#### Hindi

| Tactic                                       | Illustrative example                              |
|----------------------------------------------|---------------------------------------------------|
| Rushing you (`urgency`)                      | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें |
| Threatening you (`threat`)                   | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें |
| Asking for money (`payment`)                 | आपको इनाम मिला है, शुल्क जमा करें                      |
| Promising a reward (`lure`)                  | बधाई हो, आपकी लॉटरी लगी है                         |
| Pushing a link or app (`link`)               | आपका बैंक खाता बंद कर दिया जाएगा। तुरंत लिंक पर क्लिक करें |
| Claiming a new number (`newnumber`)          | मम्मी यह मेरा नया नंबर है, पैसे भेज दो                   |
| Claiming a problem with your account (`kyc`) | खाता बंद होने से बचने के लिए केवाईसी अपडेट करें            |

#### Nepali (Devanagari)

| Tactic                                       | Illustrative example                                                                            |
|----------------------------------------------|-------------------------------------------------------------------------------------------------|
| Rushing you (`urgency`)                      | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्।                                                          |
| Threatening you (`threat`)                   | तपाईंको खाता ब्लक हुनेछ, अहिले नै पासवर्ड पठाउनुहोस्।                                                    |
| Claiming authority (`authority`)             | प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ। कसैलाई नभन्नुहोस्, रकम जम्मा गर्नुहोस्।                               |
| Asking for secrets (`secret`)                | तपाईंको खाता ब्लक हुनेछ, अहिले नै पासवर्ड पठाउनुहोस्।                                                    |
| Cutting you off (`isolation`)                | प्रहरीबाट बोल्दैछु, तपाईं पक्राउ गरिनेछ। कसैलाई नभन्नुहोस्, रकम जम्मा गर्नुहोस्।                               |
| Asking for money (`payment`)                 | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्।                                                          |
| Promising a reward (`lure`)                  | तपाईंले लटरी जित्नुभयो, पुरस्कार पाउन शुल्क पठाउनुहोस्।                                                   |
| Pushing a link or app (`link`)               | तपाईंको बैंक खाता आजै बन्द हुनेछ। कृपया तुरुन्त यो लिङ्कमा गएर केवाईसी अपडेट गर्नुहोस्: http://nepal-kyc.example |
| Claiming a new number (`newnumber`)          | यो मेरो नयाँ नम्बर हो, छिटो पैसा पठाउनुहोस्।                                                          |
| Asking you to return money (`mistake`)       | हजुर, गल्तीले तपाईंको खातामा पैसा गएको छ। कृपया फिर्ता पठाइदिनुहोस्।                                     |
| Promising unusual returns (`invest`)         | हाम्रो लगानी समूहमा जोडिनुहोस्, दैनिक नाफा १०% पक्का। सुरु गर्न रकम पठाउनुहोस्।                            |
| Claiming a problem with your account (`kyc`) | तपाईंको बैंक खाता आजै बन्द हुनेछ। कृपया तुरुन्त यो लिङ्कमा गएर केवाईसी अपडेट गर्नुहोस्: http://nepal-kyc.example |

#### Romanised Nepali

| Tactic                                       | Illustrative example                                                                      |
|----------------------------------------------|-------------------------------------------------------------------------------------------|
| Rushing you (`urgency`)                      | Yo mero naya number ho, chito paisa pathaunus.                                            |
| Threatening you (`threat`)                   | Tapai ko account block hunecha, turunta PIN pathaunus.                                    |
| Claiming authority (`authority`)             | Prahari bata bolchhu, tapai pakrau parnuhunchha, kasailai nabhannus.                      |
| Asking for secrets (`secret`)                | Tapai ko account block hunecha, turunta PIN pathaunus.                                    |
| Cutting you off (`isolation`)                | Prahari bata bolchhu, tapai pakrau parnuhunchha, kasailai nabhannus.                      |
| Asking for money (`payment`)                 | Galtile paisa pathaye, pharka pathaideu.                                                  |
| Promising a reward (`lure`)                  | Tapai le puraskar jitnubhayo, shulka jamma garnus.                                        |
| Pushing a link or app (`link`)               | Tapai ko khata band hunchha. Ahile nai KYC update garnus, link: http://bank-nepal.example |
| Claiming a new number (`newnumber`)          | Yo mero naya number ho, chito paisa pathaunus.                                            |
| Asking you to return money (`mistake`)       | Galtile paisa pathaye, pharka pathaideu.                                                  |
| Promising unusual returns (`invest`)         | Hamro trading group ma join garnus, pakka nafa. Rakam pathaunus.                          |
| Claiming a problem with your account (`kyc`) | Tapai ko khata band hunchha. Ahile nai KYC update garnus, link: http://bank-nepal.example |

#### Hinglish

| Tactic                                       | Illustrative example                            |
|----------------------------------------------|-------------------------------------------------|
| Rushing you (`urgency`)                      | Abhi ke abhi reply karo.                        |
| Threatening you (`threat`)                   | Aapka account block ho jayega.                  |
| Claiming authority (`authority`)             | Police se bol raha hoon.                        |
| Asking for secrets (`secret`)                | Apna OTP bhejo.                                 |
| Cutting you off (`isolation`)                | Kisi ko mat batana.                             |
| Asking for money (`payment`)                 | Paise transfer karo.                            |
| Promising a reward (`lure`)                  | Aap lottery jeet gaye.                          |
| Pushing a link or app (`link`)               | Is link par click karo: https://example.invalid |
| Claiming a new number (`newnumber`)          | Mera naya number hai, paise bhejo.              |
| Asking you to return money (`mistake`)       | Galti se paise bheje, wapas bhejo.              |
| Promising unusual returns (`invest`)         | 10% profit daily, trading group join karo.      |
| Claiming a problem with your account (`kyc`) | KYC expire ho gaya, update karo.                |
| Claiming a problem with a parcel (`parcel`)  | Aapka parcel hold hai.                          |
| Asking for control of your phone (`remote`)  | Install AnyDesk to receive refund.              |

## 4. Development data and results (Category 1, preliminary)

180 messages from six sources (train 60, samples 20, test_v2 20, rewrites 20, sach_templates 30, nepali 30), written by the developer and an AI assistant, none from real senders and none independently labelled. The rules were written after reading these messages.

| Method (Protocol B, leave-one-source-out) | Precision | Recall | F1   | FPR  |
|-------------------------------------------|-----------|--------|------|------|
| Rules                                     | 0.99      | 0.90   | 0.94 | 0.01 |
| Naive Bayes                               | 0.82      | 0.98   | 0.89 | 0.23 |
| TF-IDF + LR                               | 0.88      | 0.94   | 0.91 | 0.14 |
| Fused LR                                  | 0.98      | 0.90   | 0.94 | 0.02 |

No hybrid differs significantly from rules (Holm-adjusted p = 1.0), which is absence of evidence rather than equivalence. Synthetic perturbation recall (rules, v4.1 to v4.2): leetspeak 0.31 to 0.91, look-alike letters 0.16 to 0.91, accents 0.36 to 0.91, zero-width 0.66 to 0.91, split words 0.63 to 0.83; typos (0.64) and dropped vowels (0.65) are not addressed. Accent handling was added after seeing results, so it is a development result too.

### 4.1 Deletion faithfulness (development data)

For each tactic finding we deleted the highlighted spans and re-ran the engine; as a control we deleted the same number of characters as whole, unhighlighted words. Over 83 unique scam messages (164 findings), the tactic disappeared in 164 of 164 cases after deleting its evidence and in 0 of 164 after the control; the risk level fell in 72.6% versus 0%. A first control that deleted random characters broke words and removed 34% of tactics, so whole words are used. For a rule engine this is partly true by construction (the rules produce the spans); it shows the highlights are complete and causal, not that human reviewers find them correct or useful, which is RQ4.

## 5. External pilots (Category 1.5, not a test result)

Pilot A (50 messages: 7 public excerpts, 6 paraphrases and 12 translations of public alerts, 25 constructed benign controls) and pilot B (30 scams, 12 with unverified “real-world” claims, and 20 ordinary messages of unconfirmed origin; links replaced by `[link removed]`). One labeller; no second annotator yet.

| Group   | Scams flagged (95% Wilson) | Benign flagged   |
|---------|----------------------------|------------------|
| Pilot A | 14/25 (0.37-0.73)          | 0/25             |
| Pilot B | 14/30 (0.30-0.64)          | 0/20             |
| Both    | 28/55 (0.38-0.64)          | 0/45 (0.00-0.08) |

Confusion counts (rules, flagged = caution or high; positive = scam): pilot A TP 14, FN 11, FP 0, TN 25; pilot B TP 14, FN 16, FP 0, TN 20; both TP 28, FN 27, FP 0, TN 45. Per-language denominators are in `results/pilot_results.md`; groups with fewer than 30 scams are descriptive only. Per-language pilot B recall: Hindi 5/10, Nepali 7/10, Romanised Nepali 3/10.

Missed scams share a pattern: account-locked or suspended notices with no urgency or payment wording, a fake “suspicious transaction, reply YES”, and polite shop or job lures; Romanised Nepali had the lowest recall in pilot B (3 of 10). Replacing URLs with `[link removed]` lowered the score on three scams, so the rules lean on seeing a link and the redaction rule must be fixed before the final test. Zero false alarms on constructed benign messages says nothing about real-world false alarms. These are hypotheses about weak spots, not proof of overfitting. **The misses are held for the next detector version, after the sealed test.**

## 5A. Public auxiliary checks (not independent evaluation)

Three public sources were checked against the frozen rules, each as an off-domain or smoke test; none enters the sealed test. (i) UCI SMS Spam Collection (Almeida and Gómez Hidalgo 2011), English, 5,574 messages, no overlap with our development data: the rules flagged 49 of 747 spam messages (6.6%, 95% Wilson 5.0 to 8.6%; none rated high) and 17 of 4,827 ham messages (0.35%, 0.22 to 0.56%); after exact de-duplication 37 of 642 (5.8%) and 15 of 4,517 (0.33%). The spam flag rate is not scam recall: the spam class is mostly prize draws and premium-rate promotion, which Satya’s tactics do not target. (ii) A set of 87 constructed English and Hinglish templates from a public Hugging Face dataset (CC BY 4.0): 23 of 47 scams and 0 of 40 benign flagged; the 24 misses are account-block, KYC, refund and loan messages without urgency or payment cues, consistent with section 5. These are templates, so this is a smoke test, not an accuracy estimate. (iii) Four short public-alert excerpts from Nepal (connectIPS lock warnings, 2025 to 2026) are kept as examples only: two overlap our development data and all are single-sentence fragments. We also reviewed, and did not use, sources whose labels are keyword-derived, synthetic or of unclear licence (`docs/EXTERNAL_DATA_AUDIT_2026-12-20.md`). Public multilingual smishing collections therefore do not remove the need for a locally collected, campaign-separated evaluation. Public benchmark rerun for this completion package (2026-12-23): the bundled UCI TSV was evaluated with the fixed SATYA v5.5.3 engine at score >=3. The parsed file contained 5,574 messages (747 spam, 4,827 ham): TP=49, FN=698, FP=17, TN=4,810; precision=0.742, recall=0.0656 (95% Wilson CI 0.0500–0.0857), F1=0.121, and FPR=0.00352 (95% Wilson CI 0.00220–0.00563). An exact NFKC + case-fold + whitespace-normalised comparison against the 180 SATYA development messages found zero exact overlaps; near-duplicate/semantic overlap was not tested. No source/campaign field was supplied, so no campaign-cluster interval is available. The result is an auxiliary generic spam/ham benchmark only; JSON, predictions and hashes are archived under `results/public_benchmark/`.

## 6. Evaluation protocol (pre-specified, not yet pre-registered)

The protocol is called pre-specified, not pre-registered, until it is dated, hashed and archived with an independent timestamp. Messages are collected independently with provenance, consent and redaction recorded; related variants share a campaign ID. Only `real_received` and `public_verbatim` messages enter headline results. Campaign-level splits create development, validation and a sealed test, with SHA-256 recorded.

Scam/ok labels are assigned by two independent blind annotators (scam / ok / unsure), with agreement computed before adjudication. **The v1.5 tactic design labels every sealed message, both scam and honest, for all fourteen manipulative tactics.** Annotators do not see scam/ok gold labels, provenance, campaign IDs or detector output. This permits tactic-level false-positive measurement on honest messages rather than reporting only recall on scams. A third adjudicator resolves disagreements. Evidence spans are independently marked on a label-blind subset: 25% of all messages (minimum 150 where available), sampled by language only with the same selection probability for scam and honest messages. This prevents the visible span-review flag from leaking the gold class. Quotes are copied verbatim, validated as unique substrings of the original redacted text, and scored after converting JavaScript UTF-16 span offsets to Unicode code-point positions. The completed `validation/data/test_tactics.csv` is validated against the sealed base file and hashed before the detector test.

The detector, thresholds, preprocessing and training recipe are frozen before the final evaluation. Baselines are character n-gram Naive Bayes, TF-IDF + logistic regression, and frozen mean-pooled embeddings from mBERT, XLM-R and MuRIL with logistic regression (no fine-tuning), on identical partitions with pinned revisions, library versions, hyperparameters and seeds. `rules_or_nb` is the raise-only NB research ablation; `rules_or_lr` and `fused_lr` are distinct logistic-regression experiments and are not labelled as the NB hybrid.

Statistics include Wilson intervals, campaign-level cluster bootstrap, exact McNemar with Holm correction and per-tactic kappa. Tactic intervals are shown only with at least 20 human-positive test messages. End-to-end evidence-span F1 counts missing tactic evidence as false negatives and unsupported detector spans as false positives; conditional span overlap is secondary. Two explanation reviewers score tactic correctness, evidence support and explanation sufficiency. The analysis plan and hypotheses H1-H8 are in `docs/V1_5_RESEARCH_DESIGN.md` and `paper/PREREGISTRATION.md`. The protocol is not archived or independently timestamped yet.

The minimum per-language sealed-test sample-size targets are 141 scam messages and 82 honest messages (approximately +/-0.05 Wilson half-width around assumed recall 0.90 and FPR 0.05). At a 30% test share, this corresponds to approximately 470 scam and 274 honest messages collected per language before accounting for campaign clustering. These are planning targets, not guarantees of statistical power and not a guarantee that the realised confidence intervals will attain the target width. Approximately 432 independent honest test messages are needed for +/-0.01 precision around a 1% FPR overall, with more likely to be required after campaign clustering. validation/tools/sample_size.py also reports exact iid-binomial power approximations for H1 and H2; assumptions and limitations are documented.

## 7. Status of the independent evaluation

The independent human-validation and campaign-separated confirmatory evaluation have not been run. The v5.5.3 package implements additional annotation and scoring infrastructure, but no independent human tactic labels, evidence spans, native-speaker review, sealed-test model results or explanation-review scores are supplied. The fixed-threshold UCI generic spam/ham benchmark in section 5A is an auxiliary public-label result and does not satisfy the sealed-test or human-validation gates.

| Component                                                       | State at v5.5.3                                                                           |
|-----------------------------------------------------------------|-------------------------------------------------------------------------------------------|
| Dataset schema, provenance and leakage checks                   | implemented and tested in earlier release; new annotations remain human work              |
| Campaign-level split, SHA-256 freeze, one-shot final evaluation | implemented; dry-run only until independent data exist                                    |
| Two blind scam/ok annotators and adjudication                   | tooling and protocol ready; independent human labels pending                              |
| Paired blind tactic sheets for scam and honest messages         | generator, merger, adjudication template and validator implemented; human labels pending  |
| Per-tactic metrics and benign tactic false-positive rates       | scorer implemented; no independent labels/results                                         |
| End-to-end and conditional evidence-span scoring                | implemented; human span labels pending                                                    |
| Native-speaker review (Nepali, Hindi)                           | blind sheets ready; not done                                                              |
| mBERT, XLM-R, MuRIL frozen-embedding baselines                  | script ready; exact model revisions must be pinned; never run on independent data         |
| Raise-only NB hybrid comparison                                 | included in final-evaluation predictions; not run on independent data                     |
| Two-reviewer explanation rubric                                 | sheet generator and scorer implemented; reviewers not recruited                           |
| Component ablation                                              | specified; not all ablations built                                                        |
| Public auxiliary checks                                         | exploratory only; reported in section 5A                                                  |
| Institutional ethics decision                                   | must be completed and accurately stated by the author                                     |
| Bibliography                                                    | draft BibTeX entries included; flagged entries still require publisher-level verification |

*Table 3. Status of the independent evaluation. The implementation does not imply completed human validation. Results will be reported unchanged, including weak results and protocol deviations, in a later version.*

## 8. Planned analyses and discussion

The development numbers (F1 0.94) describe coverage of messages used while writing the rules; they are not evidence of generalisation. The two pilots flagged 28 of 55 scams, and Romanised Nepali recall was 3 of 10 in pilot B. Misses cluster in messages without urgency, payment or link wording, including plain account-suspension notices and polite shop or job lures. The zero false alarms among 45 pilot benign messages is weak evidence because many were constructed or of unconfirmed origin. The v1.5 protocol therefore annotates tactics on honest messages as well as scams, allowing it to measure false tactic outputs on genuine service messages.

The system’s deletion test shows that rule highlights are causal for the rule engine; it does not establish that the highlighted phrase is the correct human evidence. The new end-to-end span metric penalises missed tactics and unsupported detector evidence, while human-human span overlap provides an empirical reference. The NB second opinion is evaluated as a separate raise-only ablation; no benefit is presumed. A user-facing risk remains that a low score may be read as safe, which the interface explicitly warns against. H1-H8 are hypotheses, not findings, until the sealed evaluation is run.

## 9. Limitations

Development data are small, written with the rules and not independent. Pilots have one labeller and partly unverified provenance. The new UCI public benchmark is an English generic spam/ham dataset, not a smishing benchmark, and SATYA spam recall is low (6.56%) at the fixed caution threshold. The v1.5 tactic/evidence workflow is implemented but no independent human tactic labels, span annotations or explanation-review scores have been collected yet. Nepali rules and messages have no native-speaker validation yet. The related-work search was limited, and the claim that no public Nepali or tactic-labelled South Asian scam dataset exists rests on limited searching; multilingual public collections such as Agarwal et al. (2025) have language long tails that require direct inspection before absence can be asserted. The 2026 multilingual telecom study by Cejas et al. also means the paper must not frame multilingual SMS fraud classification itself as an unaddressed problem. Typos and dropped vowels are not handled (they need a dictionary or fuzzy matching, which risks false alarms). Synthetic perturbations are not human paraphrases or an adaptive attacker. A 'low' result does not mean a message is safe. The related-work pass was not a systematic review and parts were cut short. Public auxiliary checks use generic spam, constructed templates and fragments and say little about real South Asian scams.

## 10. Ethics and data management

For the current public-data-only route, use only existing public datasets after licence, upstream rights, source provenance, privacy and institutional ethics requirements have been checked. Do not collect private messages or recruit annotators while the institutional ethics determination is pending, unless the authorised office confirms that review is not required or gives approval. If later human data collection is proposed, use consent, withdrawal, redaction, access-control and retention procedures approved by the institution. Constructed, translated and paraphrased messages must always be identified as such. Do not redistribute source text unless licence and privacy review permit it. Institutional ethics status: **PENDING; no approval or exemption is claimed.**

## 11. Conclusion

Satya is an offline prototype that operationalises fourteen social-engineering tactics and highlights rule-matched wording across five language/script varieties. Development experiments and small pilots reveal substantial weaknesses. The fixed-threshold UCI generic spam/ham benchmark flags only 6.56% of spam messages while maintaining a 0.35% false-positive rate, demonstrating that the current rules cover only a narrow portion of generic SMS spam. The system should therefore be presented as a research prototype, not a validated general scam detector. Human tactic, evidence-span, native-speaker and explanation validation remain outstanding, and the institution’s ethics determination is pending. The next step is to collect and independently annotate the planned dataset, complete native-speaker and explanation review, freeze the full baseline suite, and report the sealed evaluation without selective omission.

## Reproducibility and AI-assistance disclosure

Code, data hashes and instructions: `README.md`, `experiments/`, `validation/` and `project_completion/`. The fixed-threshold UCI benchmark is reproduced with `experiments/public_benchmark.py`; its command, dataset hash, engine hash and outputs are in `project_completion/PUBLIC_BENCHMARK_RESULTS.md` and `results/public_benchmark/`. The full release check (`python validation/tools/release_check.py`: engine tests, build, validation-kit tests, experiment smoke run, final-evaluation dry run) and `python run_all.py` (release check, pilot scoring, deletion test, UCI benchmark, sample-size plan) passed on the author's Windows machine (Python 3.14, Node 24) at v5.5.3, after a Windows text-encoding bug in the benchmark script was fixed. The sanitised share archive omits the pilot files that two kit tests need and is not itself a test target. Tactic annotations are generated and merged with `make_tactic_annotation.py` and `merge_tactic_annotations.py`; the completed file is checked with `validate_tactic_annotations.py` and scored with `score_tactics.py`. `hypothesis_analysis.py` evaluates H1/H2/H5a/H5b/H8 from the row-level predictions exported by `final_eval.py`. The BibTeX file is a working bibliography; entries with incomplete author fields or verification notes must be checked against publisher records before submission. The system, experiment harness and drafts were produced with the assistance of an AI assistant (Claude, Anthropic); the author is responsible for all claims.

Agarwal, Sharad, Antonis Papasavva, Guillermo Suarez-Tangil, and Marie Vasek. 2025. “Fishing for Smishing: Understanding SMS Phishing Infrastructure and Strategies by Mining Public User Reports.” In *ACM Internet Measurement Conference (IMC)*. <https://doi.org/10.1145/3730567.3764431>.

Almeida, Tiago, and José Gómez Hidalgo. 2011. “SMS Spam Collection.” UCI Machine Learning Repository. <https://doi.org/10.24432/C5CC84>.

Artstein, Ron, and Massimo Poesio. 2008. “Survey Article: Inter-Coder Agreement for Computational Linguistics.” *Computational Linguistics* 34 (4): 555–96.

Boucher, Nicholas, Ilia Shumailov, Ross Anderson, and Nicolas Papernot. 2022. “Bad Characters: Imperceptible NLP Attacks.” In *IEEE Symposium on Security and Privacy*. (check pages/DOI)

Cejas, Orlando Amaral, Yuejun Guo, and Qiang Tang. 2026. "Large-Scale Multilingual SMS Fraud Detection for Telecom Networks." In Proceedings of the Second International Conference on Natural Language Processing and Artificial Intelligence for Cyber Security, 64–73. https://aclanthology.org/2026.nlpaics-1.7/.

Cooper, Portia, Mihai Surdeanu, and Eduardo Blanco. 2023. "Hiding in Plain Sight: Tweets with Hate Speech Masked by Homoglyphs." Findings of the Association for Computational Linguistics: EMNLP 2023. https://aclanthology.org/2023.findings-emnlp.192/.

Cooper, Surdeanu, Blanco. 2025. “The Lies Characters Tell: Utilizing Large Language Models to Normalize Adversarial Unicode Perturbations.” In *Findings of ACL*, 18932–44.

Dalton, Thomas, et al. 2025. “PhreshPhish: A Real-World, High-Quality, Large-Scale Phishing Website Dataset and Benchmark.” arXiv:2507.10854.

Dietterich, Thomas G. 1998. “Approximate Statistical Tests for Comparing Supervised Classification Learning Algorithms.” *Neural Computation* 10: 1895–1923.

Ferreira, A., L. Coventry, and G. Lenzini. 2015. “Principles of Persuasion in Social Engineering and Their Use in Phishing.” In *HAS 2015, LNCS 9190*. Springer.

Hosseini, Hossein, Sreeram Kannan, Baosen Zhang, and Radha Poovendran. 2017. “Deceiving Google’s Perspective API Built for Detecting Toxic Comments.” arXiv:1702.08138.

Karki, Nischal, Bipesh Subedi, Prakash Poudyal, Rupak Raj Ghimire, and Bal Krishna Bal. 2026. "Benchmarking BERT-Based Models for Sentence-Level Topic Classification in Nepali Language." arXiv:2602.23940. https://arxiv.org/abs/2602.23940.

Khanuja, Simran, et al. 2021. “MuRIL: Multilingual Representations for Indian Languages.” arXiv:2103.10730.

Lee, Yunseung, and Daehee Han. 2024. “KorSmishing Explainer: A Korean-Centric LLM-Based Framework for Smishing Detection and Explanation Generation.” In *EMNLP 2024 Industry Track*, 642–56.

Mazumder, Debajyoti, Aakash Kumar, and Jasabanta Patro. 2024. “Improving Code-Mixed Hate Detection by Native Sample Mixing: A Case Study for Hindi-English Code-Mixed Scenario.” arXiv:2405.20755.

Nahapetyan, Aleksandr et al. 2024. “On SMS Phishing Tactics and Infrastructure.” In *IEEE Symposium on Security and Privacy*. <https://doi.org/10.1109/SP54263.2024.00169>.

Norris, G., A. Brookes, and D. Dowell. 2019. “The Psychology of Internet Fraud Victimisation: A Systematic Review.” *Journal of Police and Criminal Psychology* 34: 231–45.

Panda, Rounak. 2026. "Deployment-Oriented Evaluation of Lightweight SMS Spam Filters: False-Alarm Guarantees, Adaptive Evasion and Shortcut Side-Effects." International Journal of Engineering Research & Technology 15 (9). https://doi.org/10.5281/zenodo.22854012.

Salman, Muhammad, Muhammad Ikram, and Mohamed Ali Kaafar. 2022. "An Empirical Analysis of SMS Scam Detection Systems." arXiv:2210.10451. https://arxiv.org/abs/2210.10451.

Shim, Ho Sung, Hyoungjun Park, Kyuhan Lee, Jang-Sun Park, and Seonhye Kang. 2024. “A Persuasion-Based Prompt Learning Approach to Improve Smishing Detection Through Data Augmentation.” arXiv:2411.02403.

Stajano, Frank, and Paul Wilson. 2010. “Understanding Scam Victims: Seven Principles for Systems Security.” In *USENIX Security*.

Timko, Daniel, and Muhammad Lutfor Rahman. 2024. “Smishing Dataset i: Phishing SMS Dataset from Smishtank.com.” arXiv:2402.18430.

Uddin, Mohammad Amaz, Muhammad Nazrul Islam, Leandros Maglaras, Helge Janicke, and Iqbal H. Sarker. 2024. “ExplainableDetector: Exploring Transformer-Based Language Modeling Approach for SMS Spam Detection with Explainability Analysis.” arXiv:2405.08026.

Wang, Yizhu, Haoyu Zhai, Chenkai Wang, Qingying Hao, Nick A. Cohen, Roopa Foulger, Jonathan A. Handler, and Gang Wang. 2025. "Can You Walk Me Through It? Explainable SMS Phishing Detection Using LLM-Based Agents." In Proceedings of the Twenty-First Symposium on Usable Privacy and Security (SOUPS 2025), 37–56. USENIX Association. https://www.usenix.org/conference/soups2025/presentation/wang.

*Reference note: author lists marked "et al." and any Hosseini/Mazumder author names added in v1.9 were not re-checked against publisher records and must be verified before submission.*
