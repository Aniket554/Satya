# Reproducibility and release checklist

## Code and environment
- [ ] Confirm `VERSION` and displayed application version are both v5.5.1.
- [ ] Record commit ID or release archive SHA-256.
- [ ] Record operating system, CPU, RAM, Python and Node versions.
- [ ] Pin Python dependency versions in a lock/requirements file.
- [ ] Run `node --test test/*.test.js`.
- [ ] Run `python validation/tools/release_check.py` on the target environment.
- [ ] Run CPU benchmark commands and preserve stdout/stderr.
- [ ] Verify no model downloads or GPU dependency in the primary path.

## Data
- [ ] Record canonical source URLs, citations, licences, dataset versions and hashes.
- [ ] Preserve original labels and raw-to-mapped label logic.
- [ ] Record every exclusion and duplication action.
- [ ] Audit overlap with SATYA's development and pilot records.
- [ ] Preserve source/campaign identifiers where actually available.
- [ ] Complete PII review and redaction decision.
- [ ] Keep raw source datasets out of the public release unless redistribution is permitted.

## Evaluation
- [ ] Lock score threshold >=3 before benchmark run.
- [ ] Do not change rules after inspecting benchmark errors.
- [ ] Include confusion matrices and uncertainty intervals.
- [ ] Avoid campaign-cluster inference when groups are absent or too few.
- [ ] Keep source datasets separate in reporting.
- [ ] Clearly label generic spam, smishing, user reports, translated examples and synthetic examples.

## Privacy and release
- [ ] Remove files matching `*PRIVATE*`, `*KEY_DO_NOT_SEND*`, `*ANSWER_KEY*` and engine answer keys from public archives.
- [ ] Exclude unverified raw pilot messages and unreviewed public-source candidate text.
- [ ] Review `LICENSE`, third-party notices and dataset licences.
- [ ] Confirm every file intended for publication is redistributable.
- [ ] Publish code, aggregate results and source manifest; avoid redistributing raw text where uncertain.
- [ ] Generate SHA-256 sums for the release archive.

## Research integrity
- [ ] Report the actual ethics status.
- [ ] Disclose AI assistance as required by the venue/institution.
- [ ] Keep development, pilot and external benchmark results separate.
- [ ] Do not invent data, annotations, approvals, power, or statistical results.
- [ ] Report all failed and incomplete runs.
