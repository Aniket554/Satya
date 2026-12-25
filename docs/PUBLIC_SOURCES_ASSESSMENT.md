# Public data sources assessed (v5.4.7)

None of these supports a headline claim. They are auxiliary or smoke-test material only. The detector was not changed.

| Source | Content | Eligible for sealed test? | Use |
|---|---|---|---|
| UCI SMS Spam Collection (Almeida & Gómez Hidalgo 2011, doi 10.24432/C5CC84, CC BY 4.0) | 5,574 English SMS (747 spam, 4,827 ham), UK/Singapore, 2000s; spam is mostly promotional | Not for the multilingual claim (English, off-domain, old) | Exploratory off-domain benchmark: `validation/auxiliary/uci/eval_uci.js`. Frozen detector: spam flagged 49/747 (6.6%), ham flagged 17/4827 (0.35%), 0 overlap with development data |
| bolewara/hinglish-scam-text-dataset (CC BY 4.0, Anuj Bolewar) | 3,787 rows; 3,700 are UCI; 87 are constructed English/Hinglish templates | No (`constructed`) | Smoke test only: `validation/auxiliary/bolewara/` (87 rows). Scams flagged 23/47, benign flagged 0/40; 24 misses listed by the script |
| ScamShield XLM-R model card (pavan-dangeti, CC BY-NC 4.0) | Model trained on UCI + Bengali + synthetic Indian SMS; validation-only, no real-traffic test | n/a (a model, not data) | Do not use UCI or its synthetic corpora to test it or us against it (training overlap). Weights not available here |
| IMC '25 "Fishing for Smishing" dataset (Agarwal et al., CC BY 4.0) | README only received; labelled smishing reports with lure principles | Unknown until the CSV is inspected | Candidate comparison source for lure labels; not yet reviewed |
| Public alerts (Nepal) | 4 short verbatim fragments, 2 overlap development data | No (fragments; unlabelled) | `validation/data/public_verbatim_candidates.csv`, verify against pages |

Rule: constructed or training-contaminated data never enters the sealed test. Misses seen here are development evidence for a later detector version, after the sealed test.


## Additional audit on 2026-12-20

| Source | Verified public facts | SATYA decision |
|---|---|---|
| IMC 2025 “Fishing for Smishing” dataset | 33,869 unique texts; 66 detected languages; 175 Hindi messages in Table 11; only 13 languages have >100 messages; CC BY 4.0 repository artifact. | Auxiliary/related work only. Hindi volume is below target and dataset has no benign class; campaign identity, row-level public source traceability and human language checks need audit. The top-ten table does not prove Nepali is absent from the long tail. |
| Nepal Telecom / Kathmandu Post / NEPSE Trading public examples | Four exact quoted fragments/phrases now have source URLs and dates recorded in `validation/data/public_verbatim_source_audit_2026-12-20.csv`. | Two Kathmandu Post items overlap development/pilot text at the current similarity threshold; the other two are fragments. None is admitted to the sealed test. |
| UCI SMS Spam | Full 5,574-row source file is present. Exact normalized deduplication leaves 5,159 unique texts; detailed raw and deduplicated scores are in `results/uci_auxiliary_results_v5.4.7.md`. | English spam/ham off-domain benchmark only; spam is not equivalent to SATYA scam. |

The downloadable 9.02 MB IMC CSV could not be obtained into this runtime on this pass; row-level language counts, campaign grouping and provenance were therefore not independently inspected.


Additional public sources identified on 2026-12-20 are audited in `docs/EXTERNAL_DATA_AUDIT_ADDENDUM_2026-12-20.md`. They remain candidate/auxiliary only; no new rows were promoted into the independent dataset.
