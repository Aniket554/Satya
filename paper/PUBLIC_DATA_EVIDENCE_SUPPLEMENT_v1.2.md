# Public-data evidence supplement for SATYA manuscript v1.2

This supplement is a literature/data-source update, not a replacement for Sections 7.1–7.8. Do not copy the auxiliary benchmark into the independent-evaluation tables.

## Suggested addition to Section 2 (Datasets)

Agarwal et al. (2025) release a public-report smishing collection from five forums. Their paper reports 33,869 unique message texts across 66 detected languages; however, only 13 languages contain more than 100 messages, and the published top-ten language table contains 175 Hindi texts. The collection also includes translated text fields and annotations produced with OpenAI. The authors caution that reports and posts are not fully verified and that some records are generic spam rather than smishing. The public repository distributes the artifact under CC BY 4.0. This dataset is a valuable comparison source, but the published distribution does not provide the per-language balanced scam/benign sample required by SATYA, and row-level campaign/provenance details require a separate audit.

## Suggested limitation addition

Public multilingual smishing collections do not remove the need for a locally collected, campaign-separated evaluation. For example, the IMC 2025 collection includes 175 Hindi texts in its published top-ten language table, while it does not list Nepali there; the latter must not be interpreted as proof that no Nepali records exist in the long tail. Its labels and source reports also require careful separation from SATYA's message-level scam/ok definition.

## Auxiliary English result to report separately

The included UCI SMS Spam Collection produced 49/747 flagged publisher-labelled spam messages and 17/4,827 flagged ham messages with the frozen v5.4.7 rule engine. After normalized exact de-duplication, the corresponding rates were 37/642 and 15/4,517. These are generic spam/ham benchmark rates, not phishing recall or headline multilingual results. Cite the detailed output in `results/uci_auxiliary_results_v5.4.7.md`.

## Status that remains unchanged

The following remain unmeasured: independent campaign-separated test performance, pre-adjudication human agreement on the final dataset, native-speaker validation, explanation review, human-written paraphrase robustness, and sealed-test ablations/baseline comparisons. Tables 7.1–7.8 must remain marked pending until the actual studies are completed.


## Additional sources found in the 20 December 2026 audit (not merged into headline data)

A second public SMS-phishing release from Nahapetyan et al. (IEEE S&P 2024) describes 67,991 phishing messages associated with 35,128 campaigns. Its data repository exposes separate message and campaign CSV files and is valuable for a campaign-aware English-only auxiliary comparison. The study's source population primarily targets English-speaking recipients in the US and UK, and this release has no matched benign class, so it cannot fill SATYA's five-language scam/benign design. The raw CSV files were not downloaded or schema-audited in this environment; no rows have been imported.

A Hindi Spam SMS dataset hosted through IEEE DataPort is reported as 3,894 spam/ham messages collected from students and their peers. Its public description defines spam broadly to include promotional, irrelevant and annoying messages, so the spam class cannot be treated as social-engineering scam. Its message-level campaign/provenance information and dataset licence require verification before use. A separate 1,580-message Indian dataset is explicitly synthetic and may be considered only for robustness analysis, never as evidence of real-world accuracy.

These sources improve the public-source map but do not resolve the lack of verified Nepali Devanagari and Romanised Nepali data, nor do they substitute for the two independent human annotators and explanation reviewers.
