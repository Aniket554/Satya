#!/usr/bin/env python3
"""Evaluate the pre-specified confirmatory hypotheses from final_eval predictions.

Reads results/final_predictions.csv written by final_eval.py. Uses a campaign-level
bootstrap; H1/H2 compare rules recall/FPR to the development reference rates. H5
uses a pre-declared practical recall-gain margin of 2 percentage points for the
raise-only NB hybrid. The margin is a proposed default and MUST be approved and
frozen before the sealed test is opened.
"""
import argparse, csv, math, os, sys
from collections import defaultdict
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C


def metric(pred, y, which):
    pred=np.asarray(pred,bool);y=np.asarray(y,bool)
    if which=='recall':
        n=int(y.sum());return float((pred&y).sum()/n) if n else float('nan')
    if which=='fpr':
        n=int((~y).sum());return float((pred&~y).sum()/n) if n else float('nan')
    if which=='recall_delta':
        n=int(y.sum());return float(((pred[1]&y).sum()-(pred[0]&y).sum())/n) if n else float('nan')
    if which=='fpr_delta':
        n=int((~y).sum());return float(((pred[1]&~y).sum()-(pred[0]&~y).sum())/n) if n else float('nan')
    if which=='changed':return float(np.mean(pred[0]!=pred[1]))


def cluster_boot(rows, draws=5000, seed=20261220):
    groups=defaultdict(list)
    for i,r in enumerate(rows):groups[r['campaign']].append(i)
    camps=sorted(groups)
    if len(camps)<2:raise ValueError('at least two campaigns are required')
    rng=np.random.default_rng(seed); outputs=defaultdict(list)
    y=np.array([r['label_final']=='scam' for r in rows])
    rules=np.array([r['rules_pred']=='1' for r in rows])
    hybrid=np.array([r['rules_or_nb_pred']=='1' for r in rows])
    for _ in range(draws):
        chosen=rng.choice(camps,size=len(camps),replace=True)
        ix=np.array([j for c in chosen for j in groups[c]],dtype=int)
        yy=y[ix];rr=rules[ix];hh=hybrid[ix]
        outputs['recall'].append(metric(rr,yy,'recall'))
        outputs['fpr'].append(metric(rr,yy,'fpr'))
        outputs['recall_delta'].append(metric(np.vstack([rr,hh]),yy,'recall_delta'))
        outputs['fpr_delta'].append(metric(np.vstack([rr,hh]),yy,'fpr_delta'))
        outputs['changed'].append(metric(np.vstack([rr,hh]),yy,'changed'))
    return {k:np.asarray(v,dtype=float) for k,v in outputs.items()},len(camps),y,rules,hybrid


def quantiles(x):
    x=x[np.isfinite(x)]
    if not len(x):return (float('nan'),float('nan'))
    return tuple(float(v) for v in np.quantile(x,[.05,.95]))

def status_less(x,threshold):
    lo,hi=quantiles(x)
    if hi<threshold:return 'supported'
    if lo>=threshold:return 'not supported'
    return 'inconclusive'

def status_greater(x,threshold):
    lo,hi=quantiles(x)
    if lo>threshold:return 'supported'
    if hi<=threshold:return 'not supported'
    return 'inconclusive'

def status_nonpositive(x):
    lo,hi=quantiles(x)
    if hi<=0:return 'supported'
    if lo>0:return 'not supported'
    return 'inconclusive'

def fmt(v):return 'n/a' if not math.isfinite(v) else f'{v:.3f}'


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('csv',nargs='?',default=os.path.join(C.ROOT,'results','final_predictions.csv'))
    ap.add_argument('--out',default=os.path.join(C.ROOT,'results','confirmatory_hypotheses.md'))
    ap.add_argument('--draws',type=int,default=5000)
    ap.add_argument('--seed',type=int,default=20261220)
    ap.add_argument('--recall-reference',type=float,default=.90)
    ap.add_argument('--fpr-reference',type=float,default=.01)
    ap.add_argument('--hybrid-recall-margin',type=float,default=.02)
    ap.add_argument('--hybrid-fpr-margin',type=float,default=.01)
    a=ap.parse_args();rows=C.read_csv(a.csv)
    req={'campaign','label_final','rules_pred','rules_or_nb_pred'}
    if not rows or req-set(rows[0]):sys.exit(f'REFUSED: prediction file needs {sorted(req)}')
    if any(not r['campaign'].strip() for r in rows):sys.exit('REFUSED: campaign ID is blank')
    if any(r['label_final'] not in ('scam','ok') for r in rows):sys.exit('REFUSED: labels must be scam/ok')
    if any(r['rules_pred'] not in ('0','1') or r['rules_or_nb_pred'] not in ('0','1') for r in rows):sys.exit('REFUSED: prediction columns must be 0/1')
    boot,nc,y,rules,hybrid=cluster_boot(rows,a.draws,a.seed)
    recall=metric(rules,y,'recall');fpr=metric(rules,y,'fpr');dr=metric(np.vstack([rules,hybrid]),y,'recall_delta');df=metric(np.vstack([rules,hybrid]),y,'fpr_delta');changed=metric(np.vstack([rules,hybrid]),y,'changed')
    h1=status_less(boot['recall'],a.recall_reference)
    h2=status_greater(boot['fpr'],a.fpr_reference)
    h5=status_less(boot['recall_delta'],a.hybrid_recall_margin)
    h5_fpr=status_less(boot['fpr_delta'],a.hybrid_fpr_margin)
    h8_changed=status_less(boot['changed'],.05)
    h8_delta=status_nonpositive(boot['recall_delta'])
    h8='supported' if h8_changed=='supported' and h8_delta=='supported' else ('not supported' if h8_changed=='not supported' or h8_delta=='not supported' else 'inconclusive')
    ci={k:quantiles(v) for k,v in boot.items()}
    L=['# Confirmatory and secondary hypothesis analysis','',f'Rows: {len(rows)}; campaigns: {nc}; bootstrap draws: {a.draws}.',
       '**Inference:** campaign-cluster bootstrap, 90% central percentile interval (5th and 95th percentiles; the 5th/95th quantiles are used as one-sided 95% decision bounds). With fewer than 20 campaigns, treat interval-based conclusions as fragile and report the limitation.','',
       '| Measure | Estimate | 90% central bootstrap interval (5th–95th pct.) |','|---|---:|---:|',
       f'| Rules scam recall | {fmt(recall)} | {fmt(ci["recall"][0])} to {fmt(ci["recall"][1])} |',
       f'| Rules false-alarm rate | {fmt(fpr)} | {fmt(ci["fpr"][0])} to {fmt(ci["fpr"][1])} |',
       f'| Hybrid minus rules recall | {fmt(dr)} | {fmt(ci["recall_delta"][0])} to {fmt(ci["recall_delta"][1])} |',
       f'| Hybrid minus rules FPR | {fmt(df)} | {fmt(ci["fpr_delta"][0])} to {fmt(ci["fpr_delta"][1])} |',
       f'| Verdict-change rate | {fmt(changed)} | {fmt(ci["changed"][0])} to {fmt(ci["changed"][1])} |','',
       '## Hypothesis decisions','', '| Hypothesis | Decision rule | Result | Status |','|---|---|---:|---|',
       f'| H1 | Rules recall below {a.recall_reference:.2f}; supported if upper bound is below reference | upper={fmt(ci["recall"][1])} | **{h1}** |',
       f'| H2 | Rules FPR above {a.fpr_reference:.2f}; supported if lower bound is above reference | lower={fmt(ci["fpr"][0])} | **{h2}** |',
       f'| H5a | Hybrid recall gain smaller than {a.hybrid_recall_margin:.2f}; supported if upper bound is below margin | upper={fmt(ci["recall_delta"][1])} | **{h5}** |',
       f'| H5b | Hybrid FPR increase below safety guardrail {a.hybrid_fpr_margin:.2f}; supported if upper bound is below margin | upper={fmt(ci["fpr_delta"][1])} | **{h5_fpr}** |',
       f'| H8 | Verdict changes below 5% AND paired recall gain is below zero; change-rate upper={fmt(ci["changed"][1])}, recall-gain upper={fmt(ci["recall_delta"][1])} | **{h8}** |','',
       'H3, H4, H6 and H7 are secondary analyses and are not decided by this script. H3 is reported by language; H4 requires paired raw/normalised predictions on the same messages; H6 is reported by the tactic scorer; H7 compares system end-to-end span overlap against human-human overlap.','',
       '## Interpretation cautions','',
       '- The H5 2-percentage-point recall margin and 1-percentage-point FPR guardrail are proposed practical margins, not established clinical or policy thresholds. The author must approve and freeze them before opening the sealed test. H5a and H5b are reported separately; do not hide a recall/FPR trade-off in one composite status.',
       '- H1/H2 compare independent-test performance with development reference rates. Development messages were not independent; this is a comparison to the previously reported development result, not a causal test of generalisation.',
       '- If campaigns are few or cluster sizes are highly unequal, the bootstrap is unstable. Report number of campaigns and cluster-size distribution.',
       '- Do not change the detector after reading this report and then continue calling the same dataset sealed.']
    os.makedirs(os.path.dirname(os.path.abspath(a.out)),exist_ok=True);open(a.out,'w',encoding='utf-8').write('\n'.join(L)+'\n')
    print('\n'.join(L));print('Wrote',a.out)

if __name__=='__main__':main()
