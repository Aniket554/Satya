#!/usr/bin/env python3
"""Score the two-reviewer explanation rubric produced by make_sheets.py."""
import argparse, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
FIELDS=('tactic_present','evidence_supports_tactic','explanation_sufficient')

def kappa(a,b):
    n=len(a)
    if not n:return float('nan')
    po=sum(x==y for x,y in zip(a,b))/n; pa=sum(a)/n;pb=sum(b)/n;pe=pa*pb+(1-pa)*(1-pb)
    return 1.0 if pe==1 else (po-pe)/(1-pe)

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('csv');ap.add_argument('--out');a=ap.parse_args()
    rows=C.read_csv(a.csv)
    if not rows:sys.exit('empty rubric file')
    L=['# Two-reviewer explanation rubric results','',f'Rows reviewed: {len(rows)}. Both reviewers must complete every field using 1=yes or 0=no.','', '| Criterion | Reviewer 1 yes | Reviewer 2 yes | Complete pairs | Raw agreement | Cohen kappa | Agreed yes / pair |','|---|---:|---:|---:|---:|---:|---:|']
    results={}
    for f in FIELDS:
        cols=[f'a{k}_{f}(1/0)' for k in (1,2)]
        missing=[r.get('id','?') for r in rows if any(r.get(c,'').strip() not in ('0','1') for c in cols)]
        if missing:sys.exit(f'REFUSED: {f} incomplete/invalid for {len(missing)} rows; first IDs: {missing[:5]}')
        x=[int(r[cols[0]]) for r in rows];y=[int(r[cols[1]]) for r in rows];n=len(x);agree=sum(a==b for a,b in zip(x,y));yes=sum(a==b==1 for a,b in zip(x,y));kap=kappa(x,y)
        L.append(f'| {f.replace("_"," ")} | {sum(x)} | {sum(y)} | {n} | {agree}/{n} = {agree/n:.3f} | {kap:.3f} | {yes}/{n} = {yes/n:.3f} |')
        results[f]={'reviewer1_yes':sum(x),'reviewer2_yes':sum(y),'n':n,'agreement':agree/n,'kappa':kap,'agreed_yes_rate':yes/n}
    out=a.out or os.path.join(C.ROOT,'results','explanation_rubric_results.md');os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True)
    open(out,'w',encoding='utf-8').write('\n'.join(L)+'\n')
    import json
    with open(os.path.splitext(out)[0]+'.json','w',encoding='utf-8') as f:json.dump(results,f,indent=2,allow_nan=False)
    print('\n'.join(L));print('Wrote',out)
if __name__=='__main__':main()
