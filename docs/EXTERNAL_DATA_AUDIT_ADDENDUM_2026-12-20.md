# External data audit addendum — 20 December 2026

This addendum records additional public sources identified after the initial v5.4.7 audit. It does **not** mean any source below has been downloaded, merged, independently annotated, or accepted into the sealed test.

## 1. NCSU / WSPR SMS Phishing Dataset (2024)

- Repository: https://github.com/wspr-ncsu/sms-phishing
- Files: `phishing_messages.csv` (repository page reports 12.2 MB) and `phishing_campaigns.csv` (page reports 6 MB).
- Repository page identifies an MIT licence. The README says messages were collected from public SMS gateways and that messages were marked as phishing by VirusTotal and APWG; it also provides a separate campaign file.
- The associated IEEE S&P 2024 paper reports 67,991 phishing messages from more than 200 million SMS gateway posts and 35,128 campaigns; the paper says campaigns are formed by near-identical wording after normalising identifiers. It also reports the targeting is primarily English-speaking in the US and UK.
- **Potential value:** strong candidate for an English positive-only, campaign-grouped auxiliary or external recall study.
- **Limitations:** no matching benign class in this release; source population is not South Asian; message-to-campaign join and field schema must be inspected; PII such as phone numbers, URLs and OTPs must be redacted; confirm that repository MIT licence applies to the data files and that use is compatible with the source gateway terms.
- **SATYA decision:** not merged because the raw files could not be fetched in this runtime (network DNS resolution failed); schema, language distribution and joins were therefore not inspected. If downloaded by the author, preserve campaign IDs and treat as a separate English auxiliary positive-only set unless all source and privacy checks pass. Do not use it to claim five-language results.

## 2. Hindi Spam SMS Dataset (IEEE DataPort, 2024)

- Dataset page: https://sites.google.com/cse.nits.ac.in/ramanujamge/publications/datasets-offered
- DOI: https://dx.doi.org/10.21227/5y8x-n678
- Reported size: 3,894 Hindi messages labelled spam/ham. The curator page says messages were contributed by students from their own experiences and from friends/peers; spam is described broadly as unsolicited promotional, irrelevant or annoying messages.
- **Potential value:** possibly a useful Hindi auxiliary spam/ham benchmark and potentially a source of benign Hindi messages.
- **Limitations:** spam is not synonymous with scam/social engineering; public page does not report class counts, message-level source/campaign IDs, source-specific consent, or a clear dataset licence. The DOI endpoint was inaccessible through the current web runtime.
- **SATYA decision:** candidate only. Do not classify all spam as scam, and do not mark rows `real_received` for SATYA until the license, data-collection/consent terms, source provenance, text quality and per-record campaign metadata are checked.

## 3. Dravidian Spam SMS Dataset (IEEE DataPort, 2023)

- DOI: https://dx.doi.org/10.21227/dcym-pd69
- Curator page reports nearly 7,700 spam/ham messages in English, Tamil, Telugu, Kannada and Malayalam, gathered through a form circulated to friends/contacts and labelled by language experts.
- **Potential value:** English-only auxiliary spam/ham comparison; other language varieties are outside SATYA's five target varieties.
- **Limitations:** generic spam is broader than fraud; public page does not provide row-level provenance, campaign IDs or licence terms.
- **SATYA decision:** candidate only pending licence and data-access review; not a headline scam dataset.

## 4. HCIC Hinglish BERT project / claimed 2,098-message dataset

- Repository: https://github.com/arush4213/HCIC
- README claims 2,098 records (970 phishing, 1,128 legitimate), but its ethical framework says the dataset contains only synthetic or anonymised data. The visible repository file tree inspected during this audit showed the README, while the README's illustrative project structure names `sms_dataset.csv`; this does not establish that the CSV is actually available in the repository.
- README reports 99.67% accuracy on 302 examples, but gives no independently verifiable data provenance or campaign-level split evidence.
- **SATYA decision:** do not import until the actual CSV, data provenance, licence for the dataset itself, duplicates and data origin are independently checked. If synthetic, use only for synthetic robustness/development. Do not report its claimed model metrics as an independently reproduced result.

## 5. Keyword-relabelled combined smishing dataset

- Repository: https://github.com/shaghayegh-hp/Smishing_Dataset
- README says the file combines five public sources and labels messages based on the presence of frequent smishing-related keywords.
- **SATYA decision:** unsuitable for independent evaluation as currently documented. Keyword-derived labels risk circular evaluation of a rule-based detector, the source corpus mix needs auditing, and no distinct data licence is visible in the repository metadata inspected.

## 6. Synthetic Indian Scam SMS (1,580)

- Dataset: https://huggingface.co/datasets/bhavya2910/indian-scam-sms-synthetic-audited
- Dataset card explicitly states all rows were generated by LLMs, then audited, and must not be used to estimate real-world accuracy. It provides English, Hindi, Hinglish and several other code-mixed forms, with 797 scam and 783 safe records.
- License shown: CC BY 4.0.
- **SATYA decision:** eligible only for a clearly labelled synthetic robustness / stress-test analysis after download and duplicate checks. Never headline real-world results.

## 7. Revised source priorities

1. Request/download the NCSU phishing messages and campaign files; preserve the campaign file and inspect the join before any use.
2. Obtain the IEEE DataPort Hindi dataset and its licence / data collection statement; manually assess scam-vs-generic-spam labels before any inclusion.
3. Continue collecting Nepali Devanagari and Romanised Nepali real messages with consent, plus real benign controls. No source found in this pass satisfies those requirements at the required scale.
4. Keep synthetic Hinglish/Hindi data as a separate robustness set.

## Sources reviewed

- NCSU dataset repository README and data files: https://github.com/wspr-ncsu/sms-phishing
- Nahapetyan et al., “On SMS Phishing Tactics and Infrastructure,” IEEE S&P 2024, DOI: https://doi.org/10.1109/SP54263.2024.00169
- Hindi Spam SMS Dataset page: https://sites.google.com/cse.nits.ac.in/ramanujamge/publications/datasets-offered
- HCIC repository: https://github.com/arush4213/HCIC
- Keyword-labelled repository: https://github.com/shaghayegh-hp/Smishing_Dataset
- Synthetic Indian dataset: https://huggingface.co/datasets/bhavya2910/indian-scam-sms-synthetic-audited
