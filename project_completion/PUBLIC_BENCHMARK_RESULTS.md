# Public benchmark result: UCI SMS Spam Collection

**Run date:** 2026-12-23  
**System:** SATYA v5.5.1 fixed rules engine  
**Threshold:** score >= 3 (existing caution threshold; not retuned on this set)  
**Task:** generic English SMS spam vs ham. This is not a smishing-specific or multilingual South Asian scam benchmark.

## Dataset and provenance

The bundled UCI `SMSSpamCollection` file contains 5,574 messages: 747 labelled `spam` and 4,827 labelled `ham`. The UCI catalogue record describes 5,574 instances and identifies the dataset under CC BY 4.0. See the official [UCI record](https://archive.ics.uci.edu/dataset/228/sms+spam+collection) and DOI `10.24432/C5CC84`.

The benchmark runner reads the two-column, headerless TSV, preserves the source labels, maps `spam` to positive and `ham` to negative, and does not create or infer any additional labels. No source/campaign grouping field was provided, so no campaign-cluster bootstrap interval is reported. A separate exact NFKC + case-fold + whitespace-normalised comparison against all 180 SATYA development messages found zero exact normalised overlaps. This is not a near-duplicate or semantic overlap audit. The result is a fixed external-set descriptive result; it should not be described as a new human-labelled sealed test.

## Results

| Metric | Result |
|---|---:|
| N | 5,574 |
| Spam | 747 |
| Ham | 4,827 |
| True positives | 49 |
| False negatives | 698 |
| False positives | 17 |
| True negatives | 4,810 |
| Precision | 0.7424 (95% Wilson CI 0.6257–0.8325) |
| Recall | 0.0656 (95% Wilson CI 0.0500–0.0857) |
| F1 | 0.1205 |
| Specificity | 0.9965 |
| False-positive rate | 0.00352 (95% Wilson CI 0.00220–0.00563) |
| Accuracy | 0.8717 |

## Interpretation

At the existing threshold, SATYA flags only 49 of 747 generic spam messages (6.56% recall) while flagging 17 of 4,827 ham messages (0.35% false-positive rate). The high specificity is paired with very low recall. Accuracy is not a useful headline metric for this imbalanced set. This outcome supports a conservative conclusion: the fixed tactic rules cover only a small subset of generic SMS spam patterns and do not constitute a general-purpose SMS spam filter.

This benchmark does **not** validate SATYA's claims about South Asian social-engineering scams, Nepali or Romanised Nepali, individual tactic labels, evidence spans, explanation quality, or real-world deployment. Do not compare this directly with the earlier 55-scam/45-benign pilot, because the datasets, label constructs and collection methods differ.

## Reproducibility

Command:

```bash
python experiments/public_benchmark.py \
  --input validation/auxiliary/uci/SMSSpamCollection \
  --delimiter tab --no-header --text-column 1 --label-column 0 \
  --positive-label spam --negative-label ham \
  --dataset-name UCI_SMS_Spam_Collection
```

Machine-readable files:
- `results/public_benchmark/UCI_SMS_Spam_Collection_summary.json`
- `results/public_benchmark/UCI_SMS_Spam_Collection_predictions.csv`

Hashes recorded in JSON:
- Dataset SHA-256: `7d039a24a6083ed9ef0f806ebad56bbb976e3aeb8de05669173bfdc4996c239d`
- `src/engine.js` SHA-256: `e14acca578f54a50ead7d074b83e14c81374fc615dd2e03a6c3ba418aa740af6`

The predictions file contains message row IDs, labels, predicted class, score, risk level, language guess and tactic IDs; it does not reproduce source message text. The dataset file is part of the user's source archive; independently check its licence and preserve attribution before redistributing it.

## Next experiments

The next dataset to investigate is Mishra and Soni's Mendeley SMS Phishing Dataset. Before running it, inspect the downloaded version and confirm exact schema/label values; evaluate `Smishing` vs `Legitimate (Ham)` only if these are the actual labels. Keep generic `Spam` separate. Audit source provenance, near duplicates, and campaign grouping. Do not pool with UCI or use Mendeley records as representative South Asian messages without evidence.
