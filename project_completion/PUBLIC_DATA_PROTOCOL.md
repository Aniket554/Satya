# SATYA public-data protocol and data-management plan

## Selected route

Public data only; CPU-only analysis; no independent annotators at this stage; institutional ethics status pending. This is not a substitute for institutional review. A publicly accessible record can still contain personal data, confidential context or copyrighted text. Apply source-specific terms and institutional instructions.

## Intake sequence

1. **Source lock:** capture the official landing page, publisher/repository, DOI, revision, licence, date checked and citation.
2. **Rights decision:** verify the licence on the canonical source, plus any upstream or third-party terms. Record permission to use, adapt, quote and redistribute separately. A hosting platform's dataset-card label does not automatically resolve rights in upstream data.
3. **Download integrity:** record exact file name, byte size and SHA-256. Keep a read-only original archive and never modify it in place.
4. **Schema inspection:** identify text, label, language, source, timestamp, URL, sender, group and metadata fields. Preserve raw labels.
5. **Privacy screen:** identify names, phone numbers, email addresses, account IDs, addresses, tracking IDs and URLs that may encode personal information. Preserve only what is necessary for the research question. Store raw data privately where permitted.
6. **Label semantics:** write a dataset-specific mapping table. Do not equate generic spam, phishing, fraud, scam, and smishing without an operational definition.
7. **Deduplication:** exact, whitespace-normalised, Unicode-normalised and near-duplicate checks. Preserve a duplicate-group ID; do not discard campaign evidence without recording it.
8. **Source grouping:** use actual campaign/source/thread identifiers where available. Never synthesize a campaign label from a guess. If no grouping exists, mark `group_unknown` and restrict inference.
9. **Development overlap:** compare candidate records against SATYA's existing development and pilot material. Anything already inspected or used to make rules must not be called an unseen independent test.
10. **Eligibility decision:** `eligible_auxiliary`, `eligible_fixed_external_test`, `development_only`, or `exclude`. Record a reason for every row/source.
11. **Benchmark:** run the fixed detector at score >=3. Never alter rules or threshold after examining test outputs and still call the same set independent.
12. **Release:** publish aggregate outputs and scripts; include message text only if source licence and privacy review explicitly allow it.

## Dataset-specific use

- **UCI SMS Spam Collection:** CC BY 4.0 on UCI; 5,574 English messages. The UCI record describes mixed source material, including Grumbletext complaint excerpts and NUS messages. Use as generic spam/ham auxiliary benchmark only.
- **Mishra & Soni Mendeley:** CC BY 4.0; 5,971 English records: 638 smishing, 4,844 ham, 489 spam. Publisher says messages were digitised from Internet images. Use smishing vs ham only for an auxiliary comparison, excluding generic spam from the binary task. Source/campaign reconstruction is still required.
- **IMC 2025 artifact:** CC BY 4.0; public forum reports, 66 detected languages in the paper, 33,869 unique texts reported. The study notes potential report/awareness content and no benign class. Use only for scam-side/language audit after row-level inspection; it cannot estimate false-positive rate.
- **ScamShield:** dataset card shows MIT and 85,680 rows, but fields include multiple upstream datasets and generated/real source IDs. Verify all upstream rights and separate synthetic from real material before any result is presented.
- **Bolewara Hinglish/English:** dataset card states CC BY 4.0 and 3,787 examples, including only 35 Hinglish scam and 28 Hinglish benign handwritten examples; English data partly derived from UCI. Auxiliary only after overlap analysis.
- **Machine-translated UCI derivative:** not suitable as natural-language evidence; rights and upstream compatibility require further confirmation.

## Public benchmark design

Use each dataset as a separate benchmark. Never concatenate these sources into one pooled dataset unless provenance, label mapping and class semantics have been harmonised and every source-group leakage risk has been resolved. A fixed detector evaluated on an external source is a useful external-set check, but the label quality and domain mismatch remain limitations.

## Minimum metadata table

The intake template is `templates/PUBLIC_DATA_INTAKE_TEMPLATE.csv`. The source-level register is `PUBLIC_DATA_SOURCE_REGISTER.csv`. Required row fields include dataset ID/version, source record locator, original label, mapped label, language/script, licence, source type, campaign/source group, duplicate group, PII review, redaction action, inclusion/exclusion decision, script version and input hash.

## What not to do

- Do not scrape private messages, closed groups or personal accounts.
- Do not infer user consent from a public post.
- Do not publish raw message text merely because a dataset is downloadable.
- Do not claim Nepali or Romanised Nepali coverage from a multilingual dataset until actual records are counted and audited.
- Do not claim representative South Asian performance from English-only benchmarks.
- Do not call synthetic or translated text naturally occurring messages.
