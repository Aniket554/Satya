# Satya dataset schema (v5.5)

One CSV, UTF-8 (a BOM is fine), one row per message. `check_data.py` enforces the collection fields; the v1.5 post-annotation file adds the tactic/span fields described below.

| column | required | values / meaning |
|---|---|---|
| `id` | yes | unique stable message ID |
| `text` | yes | redacted message (`<PHONE>`, `<ACCOUNT>`, `<NAME>`, `[link removed]`) |
| `campaign` | yes | one ID per scam run or sender; cross-language translations/variants of one campaign share the ID; groups never cross splits |
| `source_type` | yes | `real_received`, `public_verbatim`, `public_paraphrase`, `translation`, `constructed`, `unknown` |
| `language` | yes | `en`, `hi`, `ne`, `ne-roman`, `hinglish` (also `mixed`, `other`) |
| `label_1`, `label_2` | yes | independent scam/ok/unsure labels |
| `label_final` | after adjudication | `scam` or `ok`; required for sealed data |
| `notes` | no | provenance/consent/PII and stress tags |
| `script` | optional | `latin`, `devanagari`, `mixed` |
| `tactics_1`, `tactics_2` | v1.5 post-annotation | independent semicolon-separated tactic IDs or `none`; **all scam and honest messages** |
| `tactics_final` | v1.5 post-annotation | agreed/adjudicated tactic set or `none`; all rows |
| `spans_1`, `spans_2` | v1.5 post-annotation | on `span_reviewed=yes` rows, exact quotes formatted `tactic=quote` and separated by ` || `; otherwise blank |
| `spans_final` | v1.5 post-annotation | adjudicated exact evidence quotes; `none` if no tactic applies on a reviewed row |
| `span_reviewed` | v1.5 post-annotation | `yes` or `no`; distinguishes an unreviewed span row from an explicitly empty span set |

The 14 tactic IDs are `urgency`, `threat`, `authority`, `secret`, `isolation`, `payment`, `lure`, `link`, `newnumber`, `mistake`, `invest`, `kyc`, `parcel`, `remote` (definitions in `docs/TAXONOMY.md`). Tactic labels are message-level judgments of manipulative use, not keyword-presence labels. Honest safety notices and legitimate account notices should not be labelled as scam-style tactics merely because they contain similar terms.

## Sealed-test eligibility and workflow

Only `real_received` and `public_verbatim` messages are eligible for headline independent-test claims. `real_received` requires recipient-confirmed receipt and consent (`consent:yes receipt:yes` in notes). Public sources require source reference and licence documentation. Constructed, translated, paraphrased and unknown-provenance messages may be used only in development/validation/descriptive checks, never in the headline sealed test.

After campaign splitting, create paired blind tactic sheets with `validation/tools/make_tactic_annotation.py`. Both annotators label every sealed message (scam and honest) without scam/ok labels or detector output. A label-blind subset is span-marked by both: 25% of all rows (minimum 150 where available), sampled by language only. The same selection probability is used for scam and honest messages so `span_reviewed` does not leak the gold class. Resolve disagreements with a third adjudicator using `merge_tactic_annotations.py`. The final `validation/data/test_tactics.csv` must match the exact IDs, text, labels and language in `test_SEALED.csv` and pass `validate_tactic_annotations.py` before freeze.

## Sample-size targets

The existing detection floors are per language in the sealed test: 141 scams and 82 honest messages (approximately ±0.05 Wilson half-width around recall 0.90 / FPR 0.05). At a 30% campaign test fraction this implies approximately 470 eligible scams and 274 eligible honest messages collected per language before clustering/design-effect inflation. These are precision floors, not guarantees of power for a 1% false-alarm rate. Estimating an FPR near 0.01 to ±0.01 requires about 432 independent honest test messages overall; a per-language ±0.01 claim needs that many per language. See `validation/tools/sample_size.py --deff 1.5` for the iid exact-binomial power approximation and design-effect planning.
