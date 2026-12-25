# SATYA research-completion package

Prepared 23 December 2026 for the selected project route: **public datasets only | CPU-only | no independent reviewers currently available | ethics pending | cybersecurity publication target**.

## What is included

- `SATYA_v5.5.1_project/` — a sanitized working/public-release candidate of the SATYA source project plus the completion documents.
- `SATYA_COMPLETION_PLAN.docx` and `.pdf` — master work plan with dependencies, gates, deliverables and submission strategy.
- `SATYA_ETHICS_INQUIRY_DRAFT.docx` — draft to send to the institution's authorised ethics/research office.
- `SATYA_PAPER_v1.8_WORKING.docx` — manuscript metadata/scope synchronised to v5.5.1; this is not a final submission paper and contains no new benchmark results.
- `SATYA_COMPLETION_TRACKER.xlsx` — dashboard, task register, data-source register, experiment matrix and submission gates.
- `SATYA_Research_Completion_Package.zip` — complete bundle.

## Immediate scientific boundary

The supplied SATYA v5.5.1 package reports that independent evaluation has not been run and requires independent human labels/tactic annotations for its full confirmatory workflow. The project’s public-data audit found no candidate rows yet verified for the full headline test. This package does not fabricate missing annotations, ethics approval, campaign identifiers, source rights or benchmark results.

## First actions

1. Send the ethics inquiry draft to the actual institutional office and keep the status **PENDING** until written determination.
2. Start with the already included UCI file as a generic spam/ham auxiliary benchmark, not a smishing benchmark.
3. Download and inspect the Mendeley and IMC 2025 sources only from their official records; use the data protocol and source register.
4. Run the public benchmark script at the fixed SATYA threshold (score >=3).
5. Update the tracker and manuscript only from the generated results.

## Quick start

From `SATYA_v5.5.1_project/`:

```bash
node --test test/*.test.js
python experiments/public_benchmark.py --input validation/auxiliary/uci/SMSSpamCollection --delimiter tab --no-header --text-column 1 --label-column 0 --positive-label spam --negative-label ham --dataset-name UCI_SMS_Spam_Collection
```

Read `project_completion/PUBLIC_DATA_PROTOCOL.md` before importing additional datasets.

## Removed from this share candidate

The public candidate excludes private answer keys, private publisher labels, source-specific raw external pilot CSVs and an unverified raw candidate preview. The original uploaded archive is not modified. This candidate still requires a human licence/privacy and third-party notices review before any public repository release.
