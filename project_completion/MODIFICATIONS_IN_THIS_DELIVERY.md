# Changes and boundaries in this delivery

- Original uploaded `satya_v5.5.1.zip` and `Satya_paper_v1.7.docx` were left unchanged.
- Included a sanitized SATYA v5.5.1 project copy, preserving the detector source (`src/engine.js`) and existing project history.
- Added `experiments/public_benchmark.py`, a CPU-only utility for running the fixed SATYA rules on a labelled public CSV/TSV file. It does not train or tune SATYA, fabricate labels, or replace the standard sealed evaluation workflow.
- Fixed the line-oriented TSV parser so message quotation marks cannot merge records, and changed output column naming to `predicted_positive` so label meaning remains dataset-specific.
- Ran the UCI SMS Spam Collection at the existing score >=3 threshold and saved aggregate JSON plus ID-only predictions.
- Added public-data provenance/rights protocol, source register, intake template, preregistration draft, CPU experiment plan, manuscript claim ledger, venue shortlist, release/submission checklists and project verification notes.
- Added editable DOCX and PDF copies of the completion plan, ethics inquiry and manuscript v1.8 working revision.
- Added an XLSX dashboard/workplan tracker with dataset register, experiment matrix and submission gates.
- Removed private answer keys, internal populated blind packs, unverified raw candidate records, internal reviewer sheets and the previous pilot tracking workbook from the sanitized share candidate.
- The UCI run does not establish smishing or multilingual South Asian efficacy. Human labels, tactic/evidence annotation, native-speaker review, explanation review, ethics determination and full release check remain pending.
