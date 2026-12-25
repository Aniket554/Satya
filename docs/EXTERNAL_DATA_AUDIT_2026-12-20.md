# External public-data audit for SATYA v5.4.7

Audit date: 2026-12-20. This supplements `docs/PUBLIC_SOURCES_ASSESSMENT.md`; it does not change the detector or convert auxiliary sources into headline evaluation data.

## Summary decision

No inspected public source supplies the complete 3,720-message SATYA dataset across English, Hindi, Nepali Devanagari, Romanised Nepali and Hinglish, with both scam and honest classes, message-level source traceability, verified campaign IDs and independently adjudicated SATYA labels. The current project therefore has **zero verified headline-test rows** in its auxiliary/public candidate files.

## IMC 2025 “Fishing for Smishing” release

**Source:** Agarwal, Papasavva, Suarez-Tangil & Vasek, “Fishing for Smishing: Understanding SMS Phishing Infrastructure and Strategies by Mining Public User Reports,” ACM IMC 2025, DOI 10.1145/3730567.3764431. Public artifact: `https://github.com/reportsmishing/Smishing-Dataset-IMC25`; dataset CSV `dataset/final_dataset_output.csv`; repository licence CC BY 4.0.

The paper reports 33,869 unique SMS texts from five public forums and says 66 languages were detected, while only 13 languages had more than 100 messages. Its Table 11 reports 175 Hindi messages (0.5%) among the top ten languages; Nepali is not in that top-ten table. This does **not** prove that the long tail has no Nepali, but it establishes that the published source is far below SATYA's 470-scam / 274-honest per-language target for Hindi alone, and the article does not provide a corresponding benign class.

The corpus has original text and translated text fields; the article says language was annotated/translated with OpenAI. The authors explicitly caution that user posts/reports are not verified and may include awareness posts or images that are not actual smishing; the paper also reports 1,710 messages in a generic “Spam” category and says this set needs checking before all messages are treated as scams. Thus its category labels cannot be substituted for SATYA's scam/ok labels.

**SATYA decision:** valuable related-work and auxiliary evaluation source. Not admitted to the sealed headline test on the evidence inspected. Reasons: no row-level original public forum permalink / independent source evidence is described in the published dataset field list; no explicit campaign-group field is described in the public field list; language annotation includes machine translation/classification; and reports are not all independently verified as smishing. If the CSV is later obtained and row-level columns reviewed, a human-audited auxiliary subset may be prepared. Do not assume that the 66-language claim means useful Nepali coverage.

Repository page states that the artifact includes `final_dataset_output.csv` and that the work is CC BY 4.0. The file page reports a 9.02 MB CSV, but that file could not be downloaded into this runtime on this pass, so no row-level language count or campaign audit is claimed here.

## UCI SMS Spam Collection

The archive already includes the full 5,574-row tab-separated file and the supplied evaluator. Running `node validation/auxiliary/uci/eval_uci.js` against `src/engine.js` reproduced: 49/747 UCI spam rows flagged (6.56%, 95% Wilson 5.00–8.57%) and 17/4,827 UCI ham rows flagged (0.35%, 95% Wilson 0.22–0.56%), with zero overlap against the development messages checked by the script. The dataset is English, old and labelled spam/ham rather than scam/ok.

A normalized exact-deduplication sensitivity audit found 5,159 unique messages, removing 415 repeated rows across 290 duplicate groups; none of those normalized duplicate groups had conflicting spam/ham labels. On the deduplicated messages, 37/642 spam rows were flagged (5.76%, 95% Wilson 4.21–7.84%) and 15/4,517 ham rows were flagged (0.33%, 95% Wilson 0.20–0.55%). The detailed report and row-level prediction file are in `results/uci_auxiliary_results_v5.4.7.md`, `.json` and `validation/auxiliary/uci/uci_engine_predictions_v5.4.7.csv`.

**SATYA decision:** retain as an off-domain English spam/ham benchmark only. The positive-class rate must not be labelled scam recall. Do not include in the independent multilingual headline test.

## ScamShield multilingual corpus preview

The project contains 51 rows transcribed from the dataset viewer preview (English/Hindi/Hinglish). The importer correctly converts these to `source_type=unknown`, blanks the human labels, and keeps publisher labels in `publisher_labels_PRIVATE.csv`. These are not 51 verified independent messages: preview-only rows with unresolved upstream source records, campaign identity and source-level rights. Publisher label is not SATYA gold. The two blind label files are blank by design.

**SATYA decision:** auxiliary annotation candidates only. `score_auxiliary.py` correctly refuses to score while two independent human labels and adjudicated final labels are absent. `check_data.py --for-test` correctly refuses all 51 rows because their source type is `unknown` and their labels are blank.

## Bolewar Hinglish dataset

The project contains 87 constructed examples, not original received messages. The smoke test run flags 23/47 publisher-marked scam examples and 0/40 benign examples; 24 scam templates are missed. This is a construction smoke test, not an accuracy estimate on real messages. The broader 3,787-row Hugging Face collection also includes 3,700 UCI-derived rows, so it is not a distinct 3,787-message Hinglish corpus.

**SATYA decision:** constructed robustness / development smoke test only; never headline test data.

## Nepal public-article excerpts already in the project

Four excerpts exist in `validation/data/public_verbatim_candidates.csv`. Public pages now verify the quoted wording: (a) Nepal Telecom's ConnectIPS warning (20 Aug 2025) quotes a message beginning “Dear valued customer, your Connect IPS account has been locked. Please verify…”; (b) Kathmandu Post's Cyber Bureau report (2 Jun 2025) quotes “Your account will be locked in 6 hours. Verify immediately” and a second connectIPS suspension message; (c) NEPSE Trading's report (6 May 2026) quotes “तपाईंको खाता लक गरिएको छ”.

Two Kathmandu Post excerpts are near-duplicates of development/pilot data at the current 0.85 similarity threshold and must stay excluded. The other two are still short fragments, not complete message captures, and have no independent human labels. Treat them as public-source evidence/examples, not independent sealed-test rows. Exact source URLs: `https://www.nepalitelecom.com/2025/08/nepal-telecom-alerts-its-customer-of-fake-connect-ips-message.html`, `https://kathmandupost.com/national/2025/06/02/cyber-bureau-warns-of-phishing-scams-targeting-bank-and-digital-wallet-users`, `https://nepsetrading.com/news/your-bank-account-has-been-locked-new-cyber-scam-spreads-panic?lang=en`.

## Operational gates checked

- 35 JavaScript/unit tests pass (`node --test test/*.test.js`).
- `python experiments/run_experiments.py` completed and regenerated development-only `results/results.md`.
- `python validation/tools/final_eval.py --dry-run` passed; it did not open a sealed test.
- UCI auxiliary evaluation ran successfully.
- Bolewar constructed smoke test ran successfully.
- Auxiliary scorer correctly refused to run because the 51 candidate rows still have blank independent labels.
- `check_data.py --for-test` correctly refused the 51 unknown-provenance candidate rows.
- The full `release_check.py --fast` did not complete in this runtime: it timed out during `validation/tests/test_kit.py`. Key individual kit tests for PII/provenance, three-class kappa, v5.4.1 gating and auxiliary importer/scorer passed when run with their setup fixtures; this is not a full regression-suite pass.
- The transformer baseline remains unexecuted; model revisions are not pinned and the runtime lacks the required transformer execution environment.

## Remaining human-only work

1. Two independent annotators must label the 51 ScamShield preview candidates if an auxiliary labelled benchmark is desired; publisher labels must stay hidden.
2. Native Hindi/Hinglish reviewer must check non-English rows for language correctness.
3. Nepal public excerpts need to be replaced by complete source-verifiable messages or excluded; no generated expansion is permitted.
4. Obtain the full IMC CSV through an accessible source, inspect every row's original language, text, metadata and licensing; do not use machine translations as independent messages.
5. Collect real-received consented data for Nepali Devanagari, Romanised Nepali and honest messages; no current source meets those floors.
6. Complete the pre-registration blanks, archive a dated copy, then run the actual campaign-separated data protocol.
7. Two reviewers must fill explanation assessment; native speakers must fill language validation; human-written paraphrases must be recorded separately.

## Research integrity

No labels, consent, campaign IDs, human review values or sealed-test results have been fabricated or auto-filled. Development results, auxiliary source labels, constructed smoke tests and public article excerpts are kept distinct.
