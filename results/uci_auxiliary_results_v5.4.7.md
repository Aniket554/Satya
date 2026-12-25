# UCI SMS Spam auxiliary benchmark — Satya v5.4.7

**Status:** exploratory, off-domain English spam/ham benchmark only. This is not the independent evaluation and must not be presented as scam recall on real-world social-engineering messages. The UCI positive class is generic `spam`, which includes promotional/marketing material; the source is an older English SMS collection.

## Reproduced result

The included `validation/auxiliary/uci/eval_uci.js` script was run against the unchanged `src/engine.js` in v5.4.7. It reported zero text overlap with the Satya development files.

| Dataset view | Class | n | Flagged | Flag rate | 95% Wilson interval |
|---|---:|---:|---:|---:|---:|
| All rows | UCI spam | 747 | 49 | 6.56% | 5.00%–8.57% |
| All rows | UCI ham | 4827 | 17 | 0.35% | 0.22%–0.56% |
| Normalized exact-deduplicated | UCI spam | 642 | 37 | 5.76% | 4.21%–7.84% |
| Normalized exact-deduplicated | UCI ham | 4517 | 15 | 0.33% | 0.20%–0.55% |

## Data audit

- Rows in file: 5,574 (spam 747; ham 4,827).
- Unique raw message strings: 5,171; raw exact duplicate rows: 403.
- After Unicode NFKC + lowercase + whitespace normalization: 5,159 unique text groups; 415 repeated rows removed across 290 duplicate groups.
- Conflicting labels among normalized duplicate groups: 0.
- This deduplicated score is a sensitivity analysis; the source script's raw counts remain the direct reproduction.
- Per-message predictions are in `validation/auxiliary/uci/uci_engine_predictions_v5.4.7.csv`; only row IDs, source labels, model level, and normalized text hashes are included (not raw message text).

## Interpretation

The detector flagged 49 of 747 publisher-labelled spam messages and 17 of 4827 ham messages. Because UCI's spam class is not equivalent to SATYA's scam/social-engineering definition, the first rate is a **spam flag rate**, not phishing/scam recall. The ham rate is an exploratory false-alarm rate for this historical English benchmark only. Exact deduplication reduces the flagged spam rate to 5.76%; the ham rate is 0.33%.

Do not merge these records into `validation/data/collected.csv`, do not use them in the five-language sealed test, and do not use the publisher spam/ham labels as SATYA human labels.
