# SATYA cybersecurity submission checklist

## Scientific scope
- [ ] State exactly whether the manuscript is a prototype/protocol, public benchmark paper, or fully validated empirical detector paper.
- [ ] Distinguish generic spam, smishing and social engineering.
- [ ] Include a contribution beyond “we implemented a classifier”: threat model, source-aware evaluation, explainability protocol, multilingual/script limitations, and reproducibility.
- [ ] Report development, pilot and public benchmark results in separate sections/tables.
- [ ] Include a clear limitations statement for no independent human annotators.

## Dataset and ethics
- [ ] Confirm ethics determination in writing; currently PENDING.
- [ ] Confirm source-specific licence and upstream rights.
- [ ] Report source version, hash, inclusion/exclusion, deduplication and label mapping.
- [ ] Explain absence/presence of campaign groups and impact on confidence intervals.
- [ ] Publish only permitted redacted data or aggregated outputs.

## Experimental methods
- [ ] Fixed SATYA version/hash and threshold >=3.
- [ ] CPU/hardware/software environment.
- [ ] Baseline implementation and split methodology.
- [ ] Confusion matrix, precision, recall, F1, FPR, confidence intervals.
- [ ] Per-language results only where counts support interpretation.
- [ ] Robustness experiments separated into naturally occurring and synthetic perturbations.
- [ ] Error analysis and false-alarm audit.
- [ ] Reproducibility commands and package tested on clean environment.

## Manuscript and declarations
- [ ] Title, abstract and metadata agree with SATYA v5.5.1 and manuscript version.
- [ ] All references, DOIs and claim-to-source links checked.
- [ ] Ethics statement is truthful and matches institutional wording.
- [ ] Funding statement; if none, use venue-approved no-funding wording.
- [ ] Conflict-of-interest statement.
- [ ] Author contributions and corresponding author details.
- [ ] Data/code availability statement.
- [ ] AI assistance disclosure in accordance with venue and institution policy.
- [ ] All co-authors have approved the submission.
- [ ] Journal article type, format, word/page limit and fee checked.
