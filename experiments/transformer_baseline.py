#!/usr/bin/env python3
"""Multilingual-transformer baselines (mBERT, XLM-R) on the same protocols as run_experiments.py.

NOT RUN in the sandbox that produced versions 4.2 to 5.1: it had no PyTorch/transformers and no network to download the models.
Run it where both are available:  pip install torch transformers   then   python3 experiments/transformer_baseline.py
Models: mBERT, XLM-R and MuRIL (google/muril-base-cased; pin revisions with --revision before the final run).
Method: frozen mean-pooled sentence embeddings + logistic regression (same hyper-parameters for every model), evaluated with
Protocol B (leave-one-source-out) and Protocol C. Fine-tuning is the stronger baseline and is left to you; with a few hundred
messages, report it only with several seeds. Output: results/transformer_results.md (same table format as results.md).
Use your own data the same way: python3 experiments/transformer_baseline.py --extra my_data.tsv
"""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import run_experiments as R

MODELS = {'mbert': 'bert-base-multilingual-cased', 'xlmr': 'xlm-roberta-base', 'muril': 'google/muril-base-cased'}
import json as _json
def load_pins(path=os.path.join(os.path.dirname(os.path.abspath(__file__)), 'model_revisions.json')):
    try: return {k: v for k, v in _json.load(open(path)).items() if not k.startswith('_') and v}
    except OSError: return {}
REVISIONS = load_pins()      # commit hashes from experiments/model_revisions.json (frozen with the system); --revision mbert=<hash> overrides for exploration; hashes go into the results file

def embed(name, texts, batch=16, revision=None):
    import torch
    from transformers import AutoModel, AutoTokenizer
    tok, model = AutoTokenizer.from_pretrained(name, revision=revision), AutoModel.from_pretrained(name, revision=revision).eval()
    out = []
    with torch.no_grad():
        for i in range(0, len(texts), batch):
            enc = tok(texts[i:i + batch], padding=True, truncation=True, max_length=128, return_tensors='pt')
            h = model(**enc).last_hidden_state; m = enc['attention_mask'].unsqueeze(-1)
            out.append(((h * m).sum(1) / m.sum(1)).numpy())
    return np.vstack(out)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--extra', nargs='*', default=[]); ap.add_argument('--models', nargs='*', default=list(MODELS), choices=list(MODELS))
    ap.add_argument('--revision', nargs='*', default=[], help='model=commit_hash, e.g. mbert=abc123'); args = ap.parse_args()
    REVISIONS.update(dict(x.split('=', 1) for x in args.revision)); MODELS_USED = {k: MODELS[k] for k in args.models}
    rows, *_ = R.load_data(args.extra)
    texts = [r['text'] for r in rows]; y = np.array([r['y'] for r in rows]); source = np.array([r['source'] for r in rows])
    import platform, torch, transformers
    emb = {k: embed(v, texts, revision=REVISIONS.get(k)) for k, v in MODELS_USED.items()}
    env = f'torch {torch.__version__}, transformers {transformers.__version__}, python {platform.python_version()}; revisions: ' + (', '.join(f'{k}={REVISIONS.get(k, "UNPINNED")}' for k in MODELS_USED))
    PB = {}; PC = {}
    for k, X in emb.items():
        pb = np.zeros(len(y), bool)
        for s in dict.fromkeys(source):
            te = np.where(source == s)[0]; tr = np.where(source != s)[0]
            pb[te] = R.lr().fit(X[tr], y[tr]).predict(X[te]).astype(bool)
        PB[k] = pb
        tr = np.where(source == 'train')[0]; te = np.where(source != 'train')[0]
        PC[k] = R.lr().fit(X[tr], y[tr]).predict(X[te]).astype(bool)
    # compare with the lightweight methods on identical folds
    PB_other, _ = R.protocol_B(texts, y, source)
    for m in ('rules', 'tfidf_lr', 'fused_lr'): PB[m] = PB_other[m]
    txt, _ = R.table_block('Protocol B — leave-one-source-out, transformers vs lightweight methods', PB, y, list(PB), R.SEED + 66, f'n = {len(y)}')
    names = list(MODELS_USED)
    txtc, _ = R.table_block('Protocol C — train on train.tsv', PC, y[source != 'train'], names, R.SEED + 67)
    open(os.path.join(R.OUT, 'transformer_results.md'), 'w', encoding='utf-8').write('# Transformer baselines\n\nFrozen mean-pooled embeddings + logistic regression (no fine-tuning; same hyper-parameters for every model). Same caveats as results.md.\n\n' + env + '\n\n' + txt + '\n' + txtc)
    print('wrote results/transformer_results.md')

if __name__ == '__main__':
    main()
