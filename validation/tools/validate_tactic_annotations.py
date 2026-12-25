#!/usr/bin/env python3
"""Validate completed paired tactic labels/spans against the sealed message file."""
import argparse, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
TACT=set('urgency threat authority secret isolation payment lure link newnumber mistake invest kyc parcel remote'.split())

def parse_tactics(v,where):
    v=(v or '').strip().lower()
    if not v:raise ValueError(f'{where}: blank; use none if no tactic applies')
    s=set() if v=='none' else {x for x in re.split(r'[;,\s]+',v) if x}
    if s-TACT:raise ValueError(f'{where}: unknown tactic ids {sorted(s-TACT)}')
    return s

def parse_spans(text,v,where):
    v=(v or '').strip()
    if not v:raise ValueError(f'{where}: blank; use none if no spans apply')
    if v.lower()=='none':return set()
    found=set()
    for item in v.split('||'):
        if '=' not in item:raise ValueError(f'{where}: expected tactic=exact quote')
        t,q=item.split('=',1);t=t.strip().lower();q=q.strip()
        if t not in TACT:raise ValueError(f'{where}: invalid tactic {t}')
        if not q or q not in text:raise ValueError(f'{where}: quote not found verbatim: {q[:60]!r}')
        if text.find(q,text.find(q)+1)>=0:raise ValueError(f'{where}: quote occurs more than once; add surrounding words to make it unique')
        found.add(t)
    return found

def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('annotated');ap.add_argument('--base',default=os.path.join(C.VAL,'data','test_SEALED.csv'));a=ap.parse_args()
    base=C.read_csv(a.base);ann=C.read_csv(a.annotated)
    if not base or not ann:sys.exit('base and annotated files must both be non-empty')
    bm={r['id']:r for r in base};am={r['id']:r for r in ann}
    if len(bm)!=len(base) or len(am)!=len(ann):sys.exit('duplicate IDs in base or annotation file')
    if set(bm)!=set(am):sys.exit(f'ID mismatch: {len(set(bm)-set(am))} missing and {len(set(am)-set(bm))} extra')
    errors=[];n_scam=n_ok=sp_scam=sp_ok=0
    for i,b in bm.items():
        r=am[i]
        for col in ('text','label_final','language'):
            if r.get(col)!=b.get(col):errors.append(f'{i}: {col} differs from the sealed base file')
        if b.get('label_final')=='scam':n_scam+=1
        elif b.get('label_final')=='ok':n_ok+=1
        else:errors.append(f'{i}: base label_final is not scam/ok')
        try:
            aa=parse_tactics(r.get('tactics_1'),f'{i} tactics_1');bb=parse_tactics(r.get('tactics_2'),f'{i} tactics_2');ff=parse_tactics(r.get('tactics_final'),f'{i} tactics_final')
            sr=r.get('span_reviewed')
            if sr not in ('yes','no'):raise ValueError(f'{i}: span_reviewed must be yes/no')
            if sr=='yes':
                if b.get('label_final')=='scam':sp_scam+=1
                else:sp_ok+=1
                for col,expected in (('spans_1',aa),('spans_2',bb),('spans_final',ff)):
                    got=parse_spans(r['text'],r.get(col),f'{i} {col}')
                    if got!=expected:raise ValueError(f'{i}: {col} tactic IDs {sorted(got)} do not match labels {sorted(expected)}')
            elif any((r.get(c) or '').strip() for c in ('spans_1','spans_2','spans_final')):
                raise ValueError(f'{i}: span fields must be blank when span_reviewed=no')
        except ValueError as e:errors.append(str(e))
    span_n=sp_scam+sp_ok
    min_span=min(len(base),max(150,math.ceil(.25*len(base))))
    if span_n<min_span:errors.append(f'span-reviewed rows {span_n} below required {min_span} (25% of all rows, minimum 150 when available; sampled without gold-class stratification)')
    if errors:sys.exit('REFUSED: tactic annotation validation failed:\n'+'\n'.join(errors[:50]))
    print(f'VALID: {len(ann)} rows; {n_scam} scam, {n_ok} honest; paired tactic labels complete; span review {span_n} total ({sp_scam} scam + {sp_ok} honest).')
if __name__=='__main__':main()
