# Experiments

    python3 experiments/run_experiments.py                      # ~10 s; writes results/results.md, results.json, annotation_sheet.csv
    python3 experiments/run_experiments.py --extra my_data.tsv  # add your own collected messages (label<TAB>text, scam|ok)
    python3 experiments/score_annotations.py results/annotation_sheet.csv   # after two people fill the sheet

Needs Python 3.9+, numpy, scipy, scikit-learn and Node 18+. The rule engine is the real `src/engine.js`, called through Node.

| Paper experiment | Where |
|---|---|
| 1 Baselines (Naive Bayes, TF-IDF + LR, Linear SVM, word TF-IDF + LR, rules) | results.md §2 |
| 2 Hybrid (rules OR/AND model, v4.0 raise mode, fused LR over TF-IDF + rule features) | results.md §2, McNemar tests |
| 3 Per language | results.md §3 |
| 4 Explainability | `annotation_sheet.csv` + `score_annotations.py` (needs two human annotators) |
| 5 Robustness (case, typos, split words, leetspeak, benign padding) | results.md §5 |
| Prevalence, cross-language and cross-script | results.md §3b, §3c |
| Transformers (mBERT, XLM-R; not run yet) | `python3 experiments/transformer_baseline.py` (needs torch + transformers + network) |
| 6 Ablation (leave one tactic out, threshold sweep, hybrid halves) | results.md §4 |

Protocols: **B** leave-one-source-out (primary), **A** repeated stratified 5-fold CV (optimistic), **C** the v4.0 README split.
Hyper-parameters are fixed in advance. Intervals are 95% bootstrap over messages. All current data are development data; see the warning at the top of results.md.
`--extra` files become their own source, so leave-one-source-out then tests on them without training on them.

## Adding your own data (for the final evaluation)
- Format: `label<TAB>text` with an optional third column, a **campaign id** (messages from the same scam campaign or sender share one). Each file is its own source; with the third column, clusters become `source:campaign`.
- Every file's SHA-256, size, class counts and cluster count are written to `results/results.json`, together with the SHA-256 of `src/engine.js`, `classifier.js` and `hybrid.js`. **Freeze the code and record those hashes before you look at the final test file**, and check them again afterwards.
- Cluster-aware intervals (results.md §2) resample whole clusters; they only become trustworthy with many (20+) clusters.
- Human steps: `annotation_sheet.csv` (is the tactic present / does the quote support it), `tactic_recall_sheet.csv` (annotators list tactics blind to the engine; `tactic_recall_key.csv` is the engine's answer, keep it away from them), `language_validation_sheet.csv`. Score them with `score_annotations.py` (see its header). Coverage, joint answers, agreement counts and Cohen's kappa are printed.
- Not done in code: text normalisation (leetspeak, split words, confusables) is an engine change planned for v5.0; the robustness table shows why it is needed.
