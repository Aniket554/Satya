#!/usr/bin/env python3
"""Run the fixed SATYA rule engine on a labelled public CSV/TSV benchmark.

Example UCI (headerless TSV):
  python experiments/public_benchmark.py --input validation/auxiliary/uci/SMSSpamCollection \\
    --delimiter tab --no-header --text-column 1 --label-column 0 \\
    --positive-label spam --negative-label ham --dataset-name UCI_SMS_Spam_Collection

Example Mendeley (inspect actual header and values first):
  python experiments/public_benchmark.py --input data/mendeley.csv --delimiter comma \\
    --text-column TEXT --label-column LABEL --positive-label Smishing \\
    --negative-label "Legitimate (Ham)" --exclude-label Spam --dataset-name Mishra_Soni

This produces aggregate JSON and an ID-only predictions CSV (no raw message text).
"""
import argparse, csv, hashlib, json, math, os, random, subprocess, sys, re, io
from collections import Counter, defaultdict
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]

def sha256(path):
    h=hashlib.sha256()
    with open(path,'rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''): h.update(b)
    return h.hexdigest()

def read_text(path):
    raw=Path(path).read_bytes()
    for enc in ('utf-8-sig','utf-16'):
        try: return raw.decode(enc)
        except UnicodeDecodeError: pass
    raise ValueError('Input must be UTF-8/UTF-16 text. Re-export as CSV UTF-8; legacy encodings are refused.')

def parse_col(row, col, headers):
    if isinstance(col,int): return row[col] if col < len(row) else ''
    if headers is None: raise ValueError(f'Column {col!r} requires a header row.')
    return row.get(col,'')

def load_data(args):
    content=read_text(args.input)
    delimiter={'comma':',','tab':'\t','semicolon':';'}[args.delimiter]
    rows=[]
    if args.no_header and args.delimiter == 'tab':
        # UCI-style TSV stores one record per physical line. Parsing each line
        # separately prevents stray quotation marks in message text from
        # accidentally joining adjacent records.
        for i,line in enumerate(content.splitlines(),1):
            if not line: continue
            parsed=next(csv.reader([line],delimiter=delimiter),[])
            if parsed: rows.append((i,parsed,None))
    elif args.no_header:
        for i,r in enumerate(csv.reader(io.StringIO(content,newline=''),delimiter=delimiter),1):
            if not r: continue
            rows.append((i,r,None))
    else:
        reader=csv.DictReader(io.StringIO(content,newline=''),delimiter=delimiter)
        headers=reader.fieldnames or []
        for i,r in enumerate(reader,2): rows.append((i,r,headers))
    pos={x.strip().casefold() for x in args.positive_label}
    neg={x.strip().casefold() for x in args.negative_label}
    ex={x.strip().casefold() for x in args.exclude_label}
    if not pos or not neg: raise ValueError('At least one --positive-label and one --negative-label are required.')
    out=[]; excluded=Counter()
    for line,row,headers in rows:
        lab=str(parse_col(row,args.label_column,headers)).strip()
        text=str(parse_col(row,args.text_column,headers)).strip()
        if not text: excluded['empty_text']+=1; continue
        norm=lab.casefold()
        if norm in pos: mapped=1
        elif norm in neg: mapped=0
        else:
            excluded[lab or 'empty_or_unmapped_label']+=1
            continue
        ident=str(parse_col(row,args.id_column,headers)).strip() if args.id_column is not None else str(line)
        lang=str(parse_col(row,args.language_column,headers)).strip() if args.language_column is not None else ''
        camp=str(parse_col(row,args.campaign_column,headers)).strip() if args.campaign_column is not None else ''
        out.append({'id':ident,'text':text,'label_raw':lab,'y':mapped,'language':lang,'campaign':camp})
    return out,dict(excluded)

def wilson(k,n,z=1.959963984540054):
    if n<=0: return [None,None]
    p=k/n; d=1+z*z/n
    c=(p+z*z/(2*n))/d
    h=z*math.sqrt((p*(1-p)+z*z/(4*n))/n)/d
    return [max(0,c-h),min(1,c+h)]

def counts(rows):
    tp=sum(1 for r in rows if r['y']==1 and r['pred']==1)
    fn=sum(1 for r in rows if r['y']==1 and r['pred']==0)
    fp=sum(1 for r in rows if r['y']==0 and r['pred']==1)
    tn=sum(1 for r in rows if r['y']==0 and r['pred']==0)
    return {'tp':tp,'fn':fn,'fp':fp,'tn':tn}

def metrics(rows):
    c=counts(rows); tp,fn,fp,tn=(c[k] for k in ('tp','fn','fp','tn'))
    div=lambda a,b: (a/b if b else None)
    precision=div(tp,tp+fp); recall=div(tp,tp+fn); spec=div(tn,tn+fp); fpr=div(fp,fp+tn)
    f1=div(2*precision*recall,precision+recall) if precision is not None and recall is not None and precision+recall else None
    acc=div(tp+tn,tp+fn+fp+tn)
    return {**c,'n':len(rows),'positive_n':tp+fn,'negative_n':fp+tn,'precision':precision,'precision_wilson95':wilson(tp,tp+fp),
            'recall':recall,'recall_wilson95':wilson(tp,tp+fn),'f1':f1,'specificity':spec,'fpr':fpr,'fpr_wilson95':wilson(fp,fp+tn),'accuracy':acc}

def group_bootstrap(rows, draws=2000, seed=20261223):
    groups=defaultdict(list)
    for r in rows: groups[r['campaign']].append(r)
    keys=list(groups)
    if len(keys)<20: return {'status':'not_reported','reason':f'Only {len(keys)} non-empty source/campaign groups; fewer than 20.'}
    rng=random.Random(seed); vals={'precision':[],'recall':[],'fpr':[],'f1':[]}
    for _ in range(draws):
        sample=[]
        for _ in keys: sample.extend(groups[rng.choice(keys)])
        m=metrics(sample)
        for k in vals:
            if m[k] is not None: vals[k].append(m[k])
    out={'status':'reported','groups':len(keys),'draws':draws,'seed':seed,'intervals':{}}
    for k,v in vals.items():
        v.sort(); n=len(v)
        out['intervals'][k]=[v[int(.025*(n-1))],v[int(.975*(n-1))]] if n else [None,None]
    return out

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('--input',required=True); ap.add_argument('--delimiter',choices=['comma','tab','semicolon'],default='comma')
    ap.add_argument('--no-header',action='store_true'); ap.add_argument('--text-column',required=True); ap.add_argument('--label-column',required=True)
    ap.add_argument('--id-column'); ap.add_argument('--language-column'); ap.add_argument('--campaign-column')
    ap.add_argument('--positive-label',action='append',default=[]); ap.add_argument('--negative-label',action='append',default=[]); ap.add_argument('--exclude-label',action='append',default=[])
    ap.add_argument('--dataset-name',default='public_dataset'); ap.add_argument('--threshold',type=int,default=3); ap.add_argument('--out-dir',default='results/public_benchmark'); ap.add_argument('--bootstrap-draws',type=int,default=2000)
    a=ap.parse_args()
    # CLI column selectors: numeric values are zero-based positions in headerless files; header names remain strings.
    if a.no_header:
        a.text_column=int(a.text_column); a.label_column=int(a.label_column)
        if a.id_column is not None: a.id_column=int(a.id_column)
        if a.language_column is not None: a.language_column=int(a.language_column)
        if a.campaign_column is not None: a.campaign_column=int(a.campaign_column)
    rows,excluded=load_data(a)
    if not rows: raise SystemExit('No rows remain after label mapping. Inspect the raw label values and mapping arguments.')
    node_code="const E=require('./src/engine.js');let s='';process.stdin.on('data',d=>s+=d).on('end',()=>{const xs=JSON.parse(s);process.stdout.write(JSON.stringify(xs.map(x=>{const r=E.analyse(x);return {score:r.score,level:r.level,language:r.language,findings:r.findings.map(f=>f.id)}})))});"
    proc=subprocess.run(['node','-e',node_code],cwd=ROOT,input=json.dumps([r['text'] for r in rows],ensure_ascii=True),text=True,encoding='utf-8',errors='replace',capture_output=True)
    if proc.returncode: raise SystemExit('Node SATYA engine failed: '+proc.stderr)
    preds=json.loads(proc.stdout)
    for row,p in zip(rows,preds):
        row.update(p); row['pred']=int(p['score']>=a.threshold)
    summary=metrics(rows)
    bylang={}
    for lang in sorted({r['language'] for r in rows if r['language']}): bylang[lang]=metrics([r for r in rows if r['language']==lang])
    result={'dataset_name':a.dataset_name,'input_file':os.path.abspath(a.input),'input_sha256':sha256(a.input),'satya_engine_sha256':sha256(ROOT/'src'/'engine.js'),
            'n_included':len(rows),'excluded_counts':excluded,'positive_labels':a.positive_label,'negative_labels':a.negative_label,'unmapped_labels_excluded':True,
            'threshold_score_gte':a.threshold,'prediction_rule':'predicted_positive = SATYA score >= threshold','overall':summary,'by_language':bylang,
            'group_bootstrap':group_bootstrap(rows,a.bootstrap_draws) if a.campaign_column else {'status':'not_available','reason':'No campaign/source-group column was supplied.'},
            'interpretation_warning':'Dataset-label benchmark only. This does not create independent human labels or validate tactic/evidence explanations. Interpret each source using its own label definitions.'}
    out=ROOT/a.out_dir; out.mkdir(parents=True,exist_ok=True)
    stem=re.sub(r'[^A-Za-z0-9_.-]+','_',a.dataset_name)
    jp=out/(stem+'_summary.json'); cp=out/(stem+'_predictions.csv')
    jp.write_text(json.dumps(result,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    with cp.open('w',newline='',encoding='utf-8-sig') as f:
        w=csv.writer(f);w.writerow(['id','label_raw','label_binary','predicted_positive','score','risk_level','language_guess','campaign_or_group','tactics'])
        for r in rows: w.writerow([r['id'],r['label_raw'],r['y'],r['pred'],r['score'],r['level'],r['language'],r['campaign'],';'.join(r['findings'])])
    print(json.dumps({'summary':str(jp),'predictions':str(cp),'overall':summary,'excluded':excluded},indent=2))
if __name__=='__main__': main()
