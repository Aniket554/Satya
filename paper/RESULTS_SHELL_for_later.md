# Satya — independent evaluation results shell (v1.1)

**Status:** NOT READY TO POPULATE. The manuscript v1.6 states that the independent evaluation has not been run. This template is a reporting scaffold, not a source of results. Do not fill any numeric field from development data, pilot data, public auxiliary checks, expected values, or illustrative examples.

## Completion rules

1. Populate only from the frozen evaluation package, prediction files, annotation records and analysis outputs.
2. Record the exact `FREEZE.json` SHA-256, detector version, source-code commit, model revisions, library versions, random seeds and test-opening date.
3. Keep campaign IDs grouped across partitions. Report the number of campaigns in each partition and document any campaign adjudication or exclusion.
4. Report all five varieties separately: English, Hindi, Nepali (Devanagari), Romanised Nepali and Hinglish. Do not merge Nepali scripts.
5. Keep scam/ok labels, tactic labels and evidence-span labels distinct. Tactic labels on honest messages are required to estimate false tactic outputs.
6. Report confidence intervals and denominators. A blank, missing, or underpowered cell must be labelled `not estimable` or `descriptive only`, not silently omitted.
7. Do not call the evaluation preregistered unless the protocol, hypotheses, thresholds and analysis plan were timestamped and archived independently before test access.
8. Record all protocol deviations, missingness, exclusions and failed runs. Preserve negative and inconclusive findings.
9. Do not claim a low Satya score means a message is safe.

## 7A. Results (populate only from measured, frozen runs)

### 7.1 Dataset composition

| Language variety | Scam collected | Scam sealed test | Honest collected | Honest sealed test | Test campaigns | Meets test target (141 scam / 82 honest)? |
|---|---:|---:|---:|---:|---:|---|
| English | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hindi | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Nepali (Devanagari) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hinglish | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| **Total** | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

Report collection dates, source categories, provenance classes (`real_received`, `public_verbatim`, constructed, translated, paraphrased), language identification procedure, duplicate counts, campaign-assignment procedure and exclusions. Only the protocol-eligible classes should enter headline results.

### 7.2 Scam/ok annotation agreement

| Measure | Value |
|---|---|
| Messages independently labelled by both annotators | [ ] |
| Raw agreement (two-class, after excluding unsure) | [ ] |
| Cohen's kappa (two-class) with CI | [ ] |
| Three-class agreement including unsure | [ ] |
| Three-class agreement statistic and CI | [ ] |
| Unsure labels (annotator A / B) | [ ] / [ ] |
| Disagreements sent to adjudication | [ ] |
| Final adjudicated labels | [ ] |

State the exact agreement statistic used for the three-class case. Do not describe adjudicated agreement as independent inter-annotator agreement.

### 7.3 Frozen scam-detection results

Freeze hash: `[ ]`  
Detector version: `[ ]`  
Test opened on: `[ ]`  
Source commit / environment: `[ ]`

| Language variety | Scam N | Honest N | Recall (95% CI) | False-alarm rate (95% CI) | Precision (95% CI) | F1 |
|---|---:|---:|---:|---:|---:|---:|
| English | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hindi | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Nepali (Devanagari) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Hinglish | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| **All** | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

State the decision threshold and whether `caution` and `high` both count as positive. Provide confusion counts (TP, FN, FP, TN) for every row. Explain the prevalence used for precision; if test prevalence differs from deployment prevalence, add prevalence-adjusted precision separately.

### 7.4 Tactic-level results across scam and honest messages

**Detection against independent tactic labels**

| Tactic | Human-positive test N | Annotator agreement (statistic, CI) | Precision (95% CI) | Recall (95% CI) | F1 |
|---|---:|---:|---:|---:|---:|
| urgency | [ ] | [ ] | [ ] | [ ] | [ ] |
| threat | [ ] | [ ] | [ ] | [ ] | [ ] |
| authority | [ ] | [ ] | [ ] | [ ] | [ ] |
| secret | [ ] | [ ] | [ ] | [ ] | [ ] |
| isolation | [ ] | [ ] | [ ] | [ ] | [ ] |
| payment | [ ] | [ ] | [ ] | [ ] | [ ] |
| lure | [ ] | [ ] | [ ] | [ ] | [ ] |
| link | [ ] | [ ] | [ ] | [ ] | [ ] |
| newnumber | [ ] | [ ] | [ ] | [ ] | [ ] |
| mistake | [ ] | [ ] | [ ] | [ ] | [ ] |
| invest | [ ] | [ ] | [ ] | [ ] | [ ] |
| kyc | [ ] | [ ] | [ ] | [ ] | [ ] |
| parcel | [ ] | [ ] | [ ] | [ ] | [ ] |
| remote | [ ] | [ ] | [ ] | [ ] | [ ] |

**Tactic outputs on honest messages**

| Tactic | Human-positive honest N | Detected among human-positive honest N | Human-negative honest N | False tactic outputs among human-negative honest N (95% CI) |
|---|---:|---:|---:|---:|
| urgency | [ ] | [ ] | [ ] | [ ] |
| threat | [ ] | [ ] | [ ] | [ ] |
| authority | [ ] | [ ] | [ ] | [ ] |
| secret | [ ] | [ ] | [ ] | [ ] |
| isolation | [ ] | [ ] | [ ] | [ ] |
| payment | [ ] | [ ] | [ ] | [ ] |
| lure | [ ] | [ ] | [ ] | [ ] |
| link | [ ] | [ ] | [ ] | [ ] |
| newnumber | [ ] | [ ] | [ ] | [ ] |
| mistake | [ ] | [ ] | [ ] | [ ] |
| invest | [ ] | [ ] | [ ] | [ ] |
| kyc | [ ] | [ ] | [ ] | [ ] |
| parcel | [ ] | [ ] | [ ] | [ ] |
| remote | [ ] | [ ] | [ ] | [ ] |

Tactics with fewer than 20 human-positive sealed-test examples are descriptive only. Report micro- and macro-averaged precision, recall and F1, with the averaging method stated. Human-positive honest messages are not false positives; false-tactic rate uses only human-negative honest messages. Include per-variety breakdowns where sample sizes permit.

### 7.5 Baseline and NB comparison

| Method | Recall (95% CI) | FPR (95% CI) | Precision | F1 | Exact McNemar p vs rules | Holm-adjusted p |
|---|---:|---:|---:|---:|---:|---:|
| Rules | [ ] | [ ] | [ ] | [ ] | n/a | n/a |
| NB only | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| Rules + NB (raise-only) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| TF-IDF + LR | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| mBERT + LR (frozen) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| XLM-R + LR (frozen) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |
| MuRIL + LR (frozen) | [ ] | [ ] | [ ] | [ ] | [ ] | [ ] |

Record exact model identifiers/revisions, pooling, classifier settings, preprocessing, training partition, software versions and seeds. State explicitly that frozen-embedding baselines were not fine-tuned if that remains the implemented design.

### 7.6 Evidence-span and explanation evaluation

| Measure | Value |
|---|---:|
| Span-reviewed messages: scam / honest | [ ] / [ ] |
| Satya end-to-end character-span precision | [ ] |
| Satya end-to-end character-span recall | [ ] |
| Satya end-to-end character-span F1 | [ ] |
| Human-human character-span F1 | [ ] |
| Conditional span F1 (both annotators mark tactic) | [ ] |
| Conditional any-overlap hit rate | [ ] |
| Reviewer agreement: tactic present / evidence supports / explanation sufficient | [ ] / [ ] / [ ] |
| Reviewer kappa by criterion (with CI) | [ ] |

Describe sampling, annotator blinding, span offset conversion, treatment of missing tactic evidence, unsupported spans, partial overlap and adjudication. Report scam and honest subsets separately where possible.

### 7.7 Robustness and ablation

| Condition | N | Recall before (95% CI) | Recall after (95% CI) | FPR before (95% CI) | FPR after (95% CI) |
|---|---:|---:|---:|---:|---:|
| Character obfuscation (specified attacks) | [ ] | [ ] | [ ] | [ ] | [ ] |
| Typos / dropped vowels | [ ] | [ ] | [ ] | [ ] | [ ] |
| Romanised Nepali variants | [ ] | [ ] | [ ] | [ ] | [ ] |
| Human paraphrases | [ ] | [ ] | [ ] | [ ] | [ ] |

Separate synthetic perturbations from naturally occurring obfuscation and human paraphrases. List every transformation and its rate. Report results for benign messages too, to detect normalisation-induced false alarms.

### 7.8 Hypothesis decisions

Before test opening, attach the dated, hashed hypothesis and margin specification. H1, H2, H5a and H5b are confirmatory only if the thresholds, margins, direction, test and multiplicity family were frozen in advance. H5a (recall gain) and H5b (FPR guardrail) must be reported separately.

| Hypothesis | Estimate / test result | Decision rule applied | Status (supported / not supported / inconclusive) |
|---|---|---|---|
| H1: rules recall < 0.90 | [ ] | [ ] | [ ] |
| H2: rules FPR > 0.01 | [ ] | [ ] | [ ] |
| H3: Romanised Nepali has lowest recall | [ ] | [ ] | [ ] |
| H4: normalisation robustness effect | [ ] | [ ] | [ ] |
| H5a: NB recall gain vs approved +0.02 margin | [ ] | [ ] | [ ] |
| H5b: NB FPR increase within approved +0.01 guardrail | [ ] | [ ] | [ ] |
| H6: tactic recall differs across groups | [ ] | [ ] | [ ] |
| H7: system span overlap below human-human overlap | [ ] | [ ] | [ ] |
| H8: NB changes <5% of verdicts and yields no recall gain | [ ] | [ ] | [ ] |

Do not retrospectively choose margins or reclassify secondary analyses as confirmatory.

## Required appendices before submission

- Frozen protocol and timestamp/archive evidence (if preregistration is claimed).
- Dataset flow diagram, provenance table, consent and redaction procedure.
- Campaign assignment and leakage audit.
- Annotator instructions, blank annotation sheets and adjudication record.
- Model and library version manifest.
- Exact command lines, seeds, logs and prediction-level outputs.
- Ethics decision and reference number, or an accurate statement that review was not sought / is pending.
- Data/code availability statement, licence and access conditions.
- Complete bibliography verified against publisher or repository records.

## Current status from the v1.6 manuscript

The manuscript explicitly states that the independent evaluation has not been run. Therefore every numeric field in sections 7.1–7.8 remains intentionally blank. Existing development results, pilot findings and public auxiliary checks belong in their existing manuscript sections and must not be copied into these independent-evaluation tables.
