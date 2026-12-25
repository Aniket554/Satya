# SATYA public-benchmark protocol (draft; not preregistered)

**Protocol status:** Draft for author/institution review. Do not describe this file as preregistered until the author approves it and an independently timestamped copy is archived.

**Prepared:** 2026-12-23  
**System:** SATYA v5.5.1 (confirm exact build hash before evaluation)  
**Study route:** public-data, CPU-only fixed-detector evaluation  
**Ethics:** PENDING institutional determination  
**Independent people:** not available for this phase; no new human annotations will be claimed.

## 1. Objective

Evaluate the fixed SATYA rule detector on existing, public datasets with clearly documented labels and reuse terms. Distinguish generic SMS spam detection, smishing classification, and public user-report analysis. This protocol does not create new human ground truth and does not validate tactic labels or evidence spans.

## 2. Primary scope

The current dataset inventory does not identify a complete, five-variety corpus with licensed verbatim messages, both scam and benign classes, reliable source/campaign IDs, and independent labels. Therefore, the study will use dataset-specific auxiliary analyses rather than pooling sources into one claimed representative South Asian test set.

- UCI SMS Spam Collection: English generic spam/ham benchmark; report separately and explicitly as spam/ham, not scam/ok.
- Mishra & Soni Mendeley dataset: if downloaded and audited, evaluate `Smishing` vs `Legitimate (Ham)`; exclude generic `Spam` from that binary comparison and report its disposition.
- IMC 2025 corpus: scam-side/language/source audit only unless a valid benign comparison set and row-level provenance are established. No FPR can be calculated from this source alone.
- ScamShield / Bolewara / machine-translated derivatives: candidate-only until row-level upstream rights, development overlap and synthetic/real separation are audited.

## 3. Detector and fixed threshold

The rules detector outputs a weighted score. The application labels scores >=3 as caution and >=6 as high. The benchmark's default binary predicted-positive threshold is **score >=3**. This threshold must be fixed before any benchmark outputs are examined. No retuning on an evaluation dataset is permitted.

## 4. Data eligibility

For every dataset version, archive: official landing-page URL; citation; licence; exact commit/version; retrieval date; SHA-256; schema; label distribution; language distribution; source/collection method; known grouping fields; exclusion log; privacy/redaction decision. Do not infer consent or rights from public accessibility. Do not redistribute source text when terms or privacy status are unclear.

## 5. Label mapping

Mappings must follow the dataset's original semantics. `spam` is not automatically `smishing`; `smishing` is not automatically all social engineering. For multi-class datasets, define positive, negative and excluded classes before running the detector. Never silently merge ambiguous labels.

## 6. Leakage and grouping

- Exact and normalized deduplication within and across candidate sources.
- Similarity review for near duplicates and examples already seen during SATYA development.
- Use campaign/source groups for split construction where available.
- If groups are absent, do not report campaign-cluster confidence intervals. Report fixed external-set descriptive estimates and clearly state the lack of cluster-aware inference.
- No training or tuning of SATYA on the benchmark test data.

## 7. Outcomes

For each eligible dataset: N, class counts, exclusions, confusion matrix, precision, recall, F1, specificity, FPR, accuracy, Wilson intervals, and per-language estimates only where language labels are supported. If campaign/source groups are available and sufficiently numerous, report campaign-cluster bootstrap intervals. Do not overinterpret small strata.

## 8. CPU baselines and ablations

- Fixed SATYA rule detector (primary system).
- Existing Naive Bayes and TF-IDF + Logistic Regression baselines as dataset-trained comparators only where the source supports a defensible split; distinguish them from fixed SATYA.
- Raw vs SATYA-normalised input ablation.
- Threshold sensitivity is secondary and must not replace the pre-fixed threshold result.
- Report runtime, memory and CPU environment.

## 9. Explanations and tactics

Because independent reviewers are unavailable, no tactic-level precision/recall, evidence-span F1, human-human agreement, native-speaker validity, or explanation usefulness claim will be made in this phase. Existing tooling remains available for a future reviewed study.

## 10. Ethics and dissemination

Institutional ethics determination remains pending. Before any data processing beyond public metadata review, follow the institution's direction. Remove personal identifiers where permitted and appropriate. Keep source text out of public outputs unless the source licence and privacy review permit redistribution. Publish scripts, configurations and aggregate results separately from restricted corpora.

## 11. Freeze and reporting

Record detector hash, input dataset hashes, script versions, threshold, Python/Node versions, random seeds and command line. Keep untouched source archives read-only. Store all predictions and aggregate results; do not store raw messages in reports by default. Report all failed runs and deviations.

## 12. Author approvals still required

- Institutional ethics status and conditions.
- Exact dataset versions, rights and exclusions.
- Threshold lock at score >=3.
- Whether the study remains five-variety in scope or is narrowed to available source coverage.
- Article type and venue.
- Author identity, affiliation, email, contributions and AI-use disclosure.
