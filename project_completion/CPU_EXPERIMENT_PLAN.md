# SATYA CPU-only experimental plan

## Purpose

Create a reproducible, low-resource evaluation path that can run on a standard laptop/desktop CPU. The plan separates the fixed detector from classifiers trained on each dataset. It does not require a GPU or transformer models.

## Primary system

- SATYA v5.5.1 rules engine (`src/engine.js`).
- Binary positive rule: SATYA risk score >=3 (the existing caution threshold).
- High risk: score >=6, report as an optional three-level descriptive output.
- No rule/weight changes during benchmark evaluation.

## Comparators

1. Character n-gram Naive Bayes already in SATYA.
2. Word/character TF-IDF + Logistic Regression (scikit-learn), trained only on the permitted development portion of an audited dataset.
3. Optional Linear SVM if CPU budget permits.

A dataset-trained baseline is not the same as the fixed SATYA detector. Report the training split, feature settings, random seed and threshold. Do not describe the raise-only NB hybrid as fused Logistic Regression.

## Experiment matrix

| ID | Experiment | Purpose | Primary metrics | Notes |
|---|---|---|---|---|
| E1 | Fixed SATYA on UCI spam/ham | Generic English spam stress check | Recall, FPR, precision, F1 | Not smishing-specific |
| E2 | Fixed SATYA on Mishra-Soni smishing vs ham | English smishing auxiliary set | Recall, FPR, precision, F1 | Exclude generic spam or report separately |
| E3 | Fixed SATYA on IMC 2025 | Scam-side coverage audit | Flag rate, language/source counts | No benign class; no FPR |
| E4 | SATYA vs TF-IDF+LR/NB | Compare rules with CPU baselines | Same benchmark-specific metrics | Train/test split only after source audit |
| E5 | Raw vs normalised input | Test the implemented normaliser | Paired recall/FPR deltas | Keep synthetic perturbations separate |
| E6 | Rule ablation | Measure selected tactics' contribution | Recall/FPR changes | Development/validation only unless predeclared |
| E7 | Runtime and memory | Verify low-resource practicality | ms/message, peak memory | Record hardware/software versions |
| E8 | Error taxonomy | Understand misses and false alarms | Error counts by cue/category | Manual error categorisation is author analysis, not independent annotation |

## CPU environment capture

Record CPU model, physical/logical cores, RAM, OS, Python, Node, NumPy, SciPy, scikit-learn and SATYA commit/hash. Record whether execution was offline, warm/cold and batch size. Report mean/median/p95 runtime if measured; do not estimate values.

## Statistical reporting

- Provide confusion matrix and Wilson intervals for proportions on small fixed sets.
- If campaign/source groups are reliable and >=20 independent groups, use group bootstrap with resampling unit = group.
- If there are no source groups, report message-level uncertainty only as descriptive and explicitly state clustering is unknown.
- Avoid pooling across heterogeneous sources and languages.
- Do not interpret non-significance as equivalence.

## Required machine-readable output

`results/public_benchmark/<dataset>_summary.json` and `<dataset>_predictions.csv` are produced by `experiments/public_benchmark.py`. Predictions exclude raw message text by default. Include the command, dataset SHA-256, engine SHA-256, threshold, row counts, label mapping and exclusions.

## Current state

- v5.5.1 provides rules and character n-gram Naive Bayes; transformer baselines are optional and are not required for this CPU route.
- Existing development and pilot results remain exploratory and should not be relabelled as this new public benchmark.
- Independent tactic/span/explanation evaluation cannot be completed without human reviewers.
