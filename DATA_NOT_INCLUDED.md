# Data deliberately not in this repository

Answer keys, private files, the raw pilot messages (provenance unverified), the UCI SMS Spam Collection file, the constructed-Hinglish CSV, the public-alert candidate file and per-row prediction files are left out. Reasons: unverified provenance, third-party licences and privacy review (see `docs/PUBLIC_SOURCES_ASSESSMENT.md`).

- To reproduce the UCI benchmark, download the dataset from https://archive.ics.uci.edu/dataset/228/sms+spam+collection (CC BY 4.0, doi 10.24432/C5CC84) and save it as `validation/auxiliary/uci/SMSSpamCollection`.
- `validation/tests/test_kit.py` tests 16 and 17 need the pilot files, so they fail in this public copy. The engine tests, build and the other kit tests do not.
- `results/pilot_results.md` and `results/public_benchmark/*_summary.json` are the aggregate outputs.

Status: research prototype. No independent evaluation has been run. Ethics status: pending. See `paper/PAPER_v2.0_FINAL.md`.
