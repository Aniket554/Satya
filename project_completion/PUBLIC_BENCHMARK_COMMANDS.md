# SATYA public benchmark commands (CPU)

## UCI SMS Spam Collection (already included in the SATYA archive)

```bash
python experiments/public_benchmark.py \
  --input validation/auxiliary/uci/SMSSpamCollection \
  --delimiter tab --no-header --text-column 1 --label-column 0 \
  --positive-label spam --negative-label ham \
  --dataset-name UCI_SMS_Spam_Collection
```

Interpretation: this is **generic spam vs ham**, not a direct smishing/social-engineering benchmark.

## Mishra & Soni Mendeley dataset

Download from the official Mendeley record, inspect the column names and label values, then adapt the command. Example only (verify exact values first):

```bash
python experiments/public_benchmark.py \
  --input data/Dataset_5971.csv --delimiter comma \
  --text-column TEXT --label-column LABEL \
  --positive-label Smishing --negative-label "Legitimate (Ham)" \
  --exclude-label Spam --dataset-name Mishra_Soni_Smishing_vs_Ham
```

Do not use the example command until the extracted archive's actual filename, column names and exact label strings have been confirmed.

## With actual source/campaign grouping

Add `--campaign-column campaign_id` only if the dataset genuinely supplies a meaningful source/campaign field. The tool only reports group-bootstrap intervals when at least 20 groups are present. Do not create fake campaign IDs to satisfy the command.

## Results

The tool writes a JSON summary and an ID-only prediction CSV under `results/public_benchmark/`. Raw message text is deliberately not copied into the prediction output.

The UCI command has been executed for this completion package. The measured summary is in `PUBLIC_BENCHMARK_RESULTS.md` and the raw machine-readable output is in `results/public_benchmark/`. The runner reads the headerless TSV one physical record at a time so quotation marks in the SMS body cannot accidentally merge adjacent rows. `predicted_positive` is intentionally generic: it means the selected dataset's mapped positive class, not necessarily a scam in every dataset.

## Download and inspect Mishra & Soni (Mendeley Data)

Open the [official Mendeley Data record](https://data.mendeley.com/datasets/f45bkkt8pr/1) and use **Download All**. It identifies the fields `LABEL` and `TEXT`, and reports the original label values as `Legitimate (Ham)`, `Spam`, and `Smishing`. Confirm these exact values and the archive's file name after download before using the example command below:

```bash
python experiments/public_benchmark.py \
  --input data/<verified_extracted_filename>.csv --delimiter comma \
  --text-column TEXT --label-column LABEL \
  --positive-label Smishing --negative-label "Legitimate (Ham)" \
  --exclude-label Spam --dataset-name Mishra_Soni_Smishing_vs_Ham
```

The dataset record reports 5,971 messages (4,844 ham, 638 smishing, 489 spam), CC BY 4.0, and that texts were extracted from Internet images. Keep the generic Spam class separate; audit source provenance, duplicate campaigns, upstream rights and PII before treating the file as an eligible benchmark. The example does not create campaign IDs or claim independent relabelling.
