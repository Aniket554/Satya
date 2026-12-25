#!/usr/bin/env python3
"""Score multi-label tactic detection and evidence spans on scam AND honest messages.

Input is the completed output of merge_tactic_annotations.py. Required columns:
  id,text,label_final,tactics_1,tactics_2,tactics_final,span_reviewed,
  spans_1,spans_2,spans_final
Tactic ids are semicolon-separated. Evidence is `tactic=exact quote || ...`.
Every row (scam and honest) must have a tactic annotation; use `none` when absent.
Only span_reviewed=yes rows enter evidence-span metrics. Output is Markdown + JSON.
"""
import csv, json, math, os, re, subprocess, sys
from collections import defaultdict
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
TACT = "urgency threat authority secret isolation payment lure link newnumber mistake invest kyc parcel remote".split()
TSET=set(TACT)
MIN_POS=20


def split_t(v, where='tactics'):
    v=(v or '').strip().lower()
    if not v: raise ValueError(f'{where} is blank; use none when no tactic applies')
    vals=set() if v=='none' else {x for x in re.split(r'[;,\s]+',v) if x}
    bad=vals-TSET
    if bad: raise ValueError(f'{where} contains unknown tactic ids {sorted(bad)}')
    return vals


def parse_spans(text,v,where):
    v=(v or '').strip()
    if not v: raise ValueError(f'{where} is blank; use none when no span exists')
    if v.lower()=='none': return {}
    out={}
    for item in v.split('||'):
        if '=' not in item: raise ValueError(f'{where}: malformed span item {item!r}; use tactic=exact quote')
        t,q=item.split('=',1); t=t.strip().lower(); q=q.strip()
        if t not in TSET: raise ValueError(f'{where}: unknown tactic {t}')
        if not q: raise ValueError(f'{where}: empty quote for {t}')
        start=text.find(q)
        if start<0: raise ValueError(f'{where}: quote not found verbatim in message: {q[:80]!r}')
        if text.find(q,start+1)>=0: raise ValueError(f'{where}: quote occurs more than once; add surrounding words to make the evidence span unique')
        out.setdefault(t,[]).append((start,start+len(q)))
    return out


def charset(spans): return {p for intervals in spans.values() for s,e in intervals for p in range(s,e)}

def utf16_to_codepoint(text, offset):
    """Convert JavaScript UTF-16 string offset to Python Unicode code-point offset."""
    units=0
    for i,ch in enumerate(text):
        if units==offset:return i
        units+=2 if ord(ch)>0xFFFF else 1
        if units>offset:raise ValueError('detector span splits a UTF-16 surrogate pair')
    if units==offset:return len(text)
    raise ValueError(f'detector span offset {offset} exceeds text length')

def f1_counts(tp,fp,fn):
    p=tp/(tp+fp) if tp+fp else float('nan')
    r=tp/(tp+fn) if tp+fn else float('nan')
    f=2*p*r/(p+r) if p+r and math.isfinite(p+r) else float('nan')
    return p,r,f

def pct(v): return 'n/a' if not math.isfinite(v) else f'{v:.3f}'
def ci(k,n):
    if n<=0:return (float('nan'),float('nan'))
    return C.wilson(k,n)

def kappa_binary(a,b):
    n=len(a)
    if not n:return float('nan')
    po=sum(x==y for x,y in zip(a,b))/n
    pa=sum(bool(x) for x in a)/n; pb=sum(bool(x) for x in b)/n
    pe=pa*pb+(1-pa)*(1-pb)
    return 1.0 if pe==1 else (po-pe)/(1-pe)

def clean_json(x):
    if isinstance(x,dict):return {k:clean_json(v) for k,v in x.items()}
    if isinstance(x,list):return [clean_json(v) for v in x]
    if isinstance(x,float) and not math.isfinite(x):return None
    return x

def detector(texts):
    js=("const {analyse}=require(process.argv[1]+'/src/engine.js');const t=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "console.log(JSON.stringify(t.map(x=>analyse(x).findings.map(f=>({id:f.id,spans:f.spans||[]})))))")
    r=subprocess.run(['node','-e',js,C.ROOT],input=json.dumps(texts),capture_output=True,text=True,encoding='utf-8')
    if r.returncode: sys.exit(r.stderr)
    try:return json.loads(r.stdout)
    except Exception:sys.exit('could not parse detector output: '+r.stdout[:500])


def main(path,out=None):
    rows=C.read_csv(path)
    if not rows:sys.exit('input annotation file is empty')
    required=('id','text','label_final','tactics_1','tactics_2','tactics_final','span_reviewed','spans_1','spans_2','spans_final')
    missing=set(required)-set(rows[0])
    if missing:sys.exit(f'REFUSED: missing columns {sorted(missing)}; run merge_tactic_annotations.py')
    errors=[]; g=[]; a1=[]; a2=[]; gold_sp=[]; spans1=[]; spans2=[]; reviewed=[]
    for r in rows:
        i=r['id']
        if r.get('label_final') not in ('scam','ok'): errors.append(f'{i}: label_final must be scam or ok'); continue
        try:
            a=split_t(r['tactics_1'],f'{i} tactics_1'); b=split_t(r['tactics_2'],f'{i} tactics_2'); f=split_t(r['tactics_final'],f'{i} tactics_final')
            if r.get('span_reviewed') not in ('yes','no'):raise ValueError('span_reviewed must be yes/no')
            a1.append(a);a2.append(b);g.append(f)
            if r['span_reviewed']=='yes':
                s1=parse_spans(r['text'],r['spans_1'],f'{i} spans_1');s2=parse_spans(r['text'],r['spans_2'],f'{i} spans_2');sf=parse_spans(r['text'],r['spans_final'],f'{i} spans_final')
                if set(s1)!=a:raise ValueError('spans_1 tactic IDs must match tactics_1')
                if set(s2)!=b:raise ValueError('spans_2 tactic IDs must match tactics_2')
                if set(sf)!=f:raise ValueError('spans_final tactic IDs must match tactics_final')
                gold_sp.append(sf);spans1.append(s1);spans2.append(s2);reviewed.append(len(g)-1)
            else:
                if any((r.get(k) or '').strip() for k in ('spans_1','spans_2','spans_final')):raise ValueError('span fields must be blank when span_reviewed=no')
        except ValueError as e:errors.append(f'{i}: {e}')
    if errors:sys.exit('REFUSED: annotation validation failed:\n'+'\n'.join(errors[:40]))
    pred=detector([r['text'] for r in rows]); pred_sets=[{f['id'] for f in p} for p in pred]
    L=['# Multi-label tactic and evidence-span evaluation','',f'Messages: {len(rows)} ({sum(r["label_final"]=="scam" for r in rows)} scam; {sum(r["label_final"]=="ok" for r in rows)} honest).',
       f'Span-reviewed subset: {len(reviewed)} messages ({sum(rows[i]["label_final"]=="scam" for i in reviewed)} scam; {sum(rows[i]["label_final"]=="ok" for i in reviewed)} honest).','',
       'Tactic annotations cover scam and honest messages. A tactic is considered present only when it is used as a social-engineering manipulation tactic, not merely mentioned in ordinary safety advice or a legitimate service notice. The table separately shows human-positive honest rows (and how many SATYA also found); these are not counted as false alarms. The false-tactic rate denominator uses human-negative honest rows only.','',
       '| Tactic | Human positive | Honest human-positive (detector found) | A/B kappa | TP | FP | FN | Precision (95% CI) | Recall (95% CI) | F1 | Benign false tactic rate (95% CI) |','|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|']
    results={}; totals={'tp':0,'fp':0,'fn':0}
    for t in TACT:
        truth=[t in x for x in g]; pa=[t in x for x in pred_sets]
        tp=sum(y and p for y,p in zip(truth,pa));fp=sum((not y) and p for y,p in zip(truth,pa));fn=sum(y and (not p) for y,p in zip(truth,pa))
        pr,rc,f1=f1_counts(tp,fp,fn); kp=kappa_binary([t in x for x in a1],[t in x for x in a2])
        p_ci=ci(tp,tp+fp); r_ci=ci(tp,tp+fn)
        honest_positive=[i for i,r in enumerate(rows) if r['label_final']=='ok' and t in g[i]]
        honest_positive_detected=sum(t in pred_sets[i] for i in honest_positive)
        neg_ok=[i for i,r in enumerate(rows) if r['label_final']=='ok' and t not in g[i]]
        benign_fp=sum(t in pred_sets[i] for i in neg_ok); lo,hi=ci(benign_fp,len(neg_ok))
        marked=' *' if sum(truth)<MIN_POS else ''
        L.append(f'| {t}{marked} | {sum(truth)} | {len(honest_positive)} ({honest_positive_detected}) | {pct(kp)} | {tp} | {fp} | {fn} | {pct(pr)} [{pct(p_ci[0])}-{pct(p_ci[1])}] | {pct(rc)} [{pct(r_ci[0])}-{pct(r_ci[1])}] | {pct(f1)} | {benign_fp}/{len(neg_ok)} = {pct(benign_fp/len(neg_ok) if neg_ok else float("nan"))} [{pct(lo)}-{pct(hi)}] |')
        results[t]={'human_positive':sum(truth),'honest_human_positive':len(honest_positive),'honest_human_positive_predicted':honest_positive_detected,'kappa':kp,'tp':tp,'fp':fp,'fn':fn,'precision':pr,'precision_wilson95':list(p_ci),'recall':rc,'recall_wilson95':list(r_ci),'f1':f1,'benign_fp':benign_fp,'benign_negative_n':len(neg_ok),'benign_fpr':benign_fp/len(neg_ok) if neg_ok else None,'benign_fpr_wilson95':[lo,hi]}
        for q in totals:totals[q]+=({'tp':tp,'fp':fp,'fn':fn}[q])
    mp,mr,mf=f1_counts(totals['tp'],totals['fp'],totals['fn'])
    defined_macro=[v['f1'] for v in results.values() if math.isfinite(v['f1'])]
    macro_f1=sum(defined_macro)/len(defined_macro) if defined_macro else float('nan')
    L += ['',f'**Micro-averaged tactic performance:** TP={totals["tp"]}, FP={totals["fp"]}, FN={totals["fn"]}; precision={pct(mp)}, recall={pct(mr)}, F1={pct(mf)}.','',f'**Macro-averaged tactic F1:** {pct(macro_f1)} over {len(defined_macro)} tactics with defined F1.','',
          '* Fewer than 20 human-positive message instances: descriptive only; do not interpret as a stable per-tactic estimate.','',
          '## Evidence-span scoring','',
          'The end-to-end character score is computed across every tactic-message pair in the span-reviewed subset. A missed human tactic contributes false-negative characters; an unsupported detector tactic contributes false-positive characters. It therefore penalises tactic misses and false alarms, unlike the conditional score.']
    # Calculate end-to-end system-vs-human and annotator-vs-annotator character overlap.
    sys_tp=sys_fp=sys_fn=hh_tp=hh_fp=hh_fn=0; cond_f1=[]; cond_hits=0; cond_n=0
    for idx, spf, s1, s2 in zip(reviewed,gold_sp,spans1,spans2):
        prmap={}
        for f in pred[idx]:
            prmap.setdefault(f['id'],[]).extend((s['start'],s['end']) for s in f.get('spans',[]))
        for t in TACT:
            gold_chars=charset({t:spf.get(t,[])})
            pred_chars=set()
            for st,en in prmap.get(t,[]):
                py_st=utf16_to_codepoint(rows[idx]['text'],st); py_en=utf16_to_codepoint(rows[idx]['text'],en)
                pred_chars.update(range(py_st,py_en))
            sys_tp+=len(gold_chars & pred_chars);sys_fp+=len(pred_chars-gold_chars);sys_fn+=len(gold_chars-pred_chars)
            ca=charset({t:s1.get(t,[])});cb=charset({t:s2.get(t,[])})
            hh_tp+=len(ca&cb);hh_fp+=len(cb-ca);hh_fn+=len(ca-cb)
            if t in g[idx] and t in pred_sets[idx]:
                cond_n+=1;inter=len(gold_chars&pred_chars);cond_hits+=bool(inter)
                cond_f1.append(0.0 if not inter else 2*inter/(len(gold_chars)+len(pred_chars)) if len(gold_chars)+len(pred_chars) else 1.0)
    sp, sr, sf1=f1_counts(sys_tp,sys_fp,sys_fn); hp, hr, hf1=f1_counts(hh_tp,hh_fp,hh_fn)
    cond_mean=sum(cond_f1)/len(cond_f1) if cond_f1 else float('nan')
    L += ['', '| Span metric | Precision | Recall | F1 |', '|---|---:|---:|---:|',
          f'| SATYA vs adjudicated human spans (end-to-end) | {pct(sp)} | {pct(sr)} | {pct(sf1)} |',
          f'| Annotator A vs B (human agreement ceiling) | {pct(hp)} | {pct(hr)} | {pct(hf1)} |',
          f'| Conditional SATYA span F1 where both mark the tactic | n/a | n/a | {pct(cond_mean)} (n={len(cond_f1)}) |',
          '',f'Conditional any-overlap hit rate: {cond_hits}/{cond_n} = {pct(cond_hits/cond_n if cond_n else float("nan"))}.',
          'End-to-end span F1 is the primary RQ4 localisation metric. Conditional span F1 is supplementary and must not be interpreted without the tactic-level precision/recall table. Human-human overlap is a reference ceiling, not a perfect gold standard.']
    json_out={'messages':len(rows),'span_reviewed':len(reviewed),'tactics':results,'micro':{**totals,'precision':mp,'recall':mr,'f1':mf},'macro_f1':macro_f1,'spans':{'system_end_to_end':{'tp_chars':sys_tp,'fp_chars':sys_fp,'fn_chars':sys_fn,'precision':sp,'recall':sr,'f1':sf1},'human_human':{'tp_chars':hh_tp,'fp_chars':hh_fp,'fn_chars':hh_fn,'precision':hp,'recall':hr,'f1':hf1},'conditional_f1_mean':cond_mean,'conditional_n':len(cond_f1),'conditional_any_overlap_rate':cond_hits/cond_n if cond_n else None}}
    out=out or os.path.join(C.ROOT,'results','tactic_results.md');os.makedirs(os.path.dirname(os.path.abspath(out)),exist_ok=True)
    with open(out,'w',encoding='utf-8') as f:f.write('\n'.join(L)+'\n')
    with open(os.path.splitext(out)[0]+'.json','w',encoding='utf-8') as f:json.dump(clean_json(json_out),f,indent=2,ensure_ascii=False,allow_nan=False)
    print('\n'.join(L));print(f'\nWrote {out} and JSON sidecar.')

if __name__=='__main__':
    if len(sys.argv)<2:sys.exit(__doc__)
    main(sys.argv[1],sys.argv[2] if len(sys.argv)>2 else None)
