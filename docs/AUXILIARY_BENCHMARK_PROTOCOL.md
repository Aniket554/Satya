# Auxiliary public-data benchmark: protocol (decided before any scoring)

**Purpose.** A secondary, English-heavy check on public messages. It is not the independent evaluation and cannot support a headline claim. Nepali, Romanised Nepali and Hindi scams are absent from the inspected public sources, so this set cannot say anything about them.

**Why it is auxiliary.** Provenance stops at the aggregator (a dataset page), not the original message; there are no campaign identities; the sources (UCI SMS Spam, Smishing, Mishra and Soni, Kaggle Hindi, a Hinglish set) are widely used, partly synthetic or machine-translated, and carry publisher labels that mix spam and marketing with scams. Every row is therefore `source_type=unknown` and is refused by `check_data.py --for-test`, `split.py` and `final_eval.py`.

**Rules fixed now.**
1. Source: records from `validation/auxiliary/source/`, converted by `import_candidates.py`. Rows with `synth_` ids are excluded.
2. Labels: two independent blind annotators label under Satya's definition (`scam` deceives the reader into paying, sharing a secret or granting access; marketing and ordinary spam are `ok`), a third adjudicates. Publisher labels are never shown to annotators and never used as gold; they are kept separately only to report how often they disagree.
3. Hindi and Hinglish rows are checked by a native reader; rows that are garbled or machine-translated are marked `unsure` and excluded from scoring (count reported).
4. Scoring: the frozen detector, run once, by `score_auxiliary.py`, which refuses to run until human labels are complete. No tuning, no re-running after changes.
5. Reporting: a separate table and the label "auxiliary" in the text; never merged with the independent test; the publisher-versus-human disagreement rate is reported.
6. Contamination: nobody runs the detector on these rows before step 4. If the detector is later changed, this set is development data for that version.
7. Size: with about 50 rows this is a pilot of the workflow only; a larger pull needs the full dataset downloaded and its licence and origin checked per row.
