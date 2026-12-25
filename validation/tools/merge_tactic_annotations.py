#!/usr/bin/env python3
"""Merge independent tactic/evidence annotations and prepare adjudication.

First run:
  python validation/tools/merge_tactic_annotations.py validation/data/test_SEALED.csv \
    validation/review/tactics/annotator_A.csv validation/review/tactics/annotator_B.csv \
    --out validation/review/tactics/merged_draft.csv

A tactic set or span disagreement is written to tactic_adjudication.csv. A third
adjudicator fills tactics_final and/or spans_final for those rows, then reruns:
  ... --adjudicated validation/review/tactics/tactic_adjudication.csv
"""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
TACT = set("urgency threat authority secret isolation payment lure link newnumber mistake invest kyc parcel remote".split())


def tactics(v, where):
    v = (v or '').strip().lower()
    if not v:
        raise ValueError(f'{where}: tactics_present is blank; use none when no tactic applies')
    vals = set() if v == 'none' else {x for x in re.split(r'[;,\s]+', v) if x}
    bad = vals - TACT
    if bad: raise ValueError(f'{where}: unknown tactic ids {sorted(bad)}')
    return vals


def spans(text, v, where):
    v = (v or '').strip()
    if not v: raise ValueError(f'{where}: span-reviewed row has blank evidence_spans; use none if no evidence')
    if v.lower() == 'none': return {}
    out = {}
    for item in v.split('||'):
        if '=' not in item: raise ValueError(f'{where}: malformed span item {item!r}; use tactic=exact quote')
        t, q = item.split('=', 1); t, q = t.strip().lower(), q.strip()
        if t not in TACT: raise ValueError(f'{where}: unknown tactic id {t}')
        if not q or q not in text: raise ValueError(f'{where}: quote for {t} is not an exact substring of the message')
        if text.find(q, text.find(q)+1)>=0: raise ValueError(f'{where}: quote for {t} occurs more than once; add surrounding words to make it unique')
        out.setdefault(t, []).append(q)
    return {k: tuple(v) for k, v in out.items()}


def fmt_t(s): return 'none' if not s else ';'.join(sorted(s))
def fmt_s(s): return 'none' if not s else ' || '.join(f'{t}={q}' for t in sorted(s) for q in s[t])


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('base'); ap.add_argument('annotator_a'); ap.add_argument('annotator_b')
    ap.add_argument('--out', required=True); ap.add_argument('--adjudicated')
    a = ap.parse_args()
    base = C.read_csv(a.base); sheets = [C.read_csv(a.annotator_a), C.read_csv(a.annotator_b)]
    if not base: sys.exit('base file is empty')
    ids = [r['id'].strip() for r in base]
    if not ids or '' in ids or len(ids) != len(set(ids)): sys.exit('base IDs must be unique and non-empty')
    maps = []
    for k, rows in enumerate(sheets, 1):
        m = {r.get('id', '').strip(): r for r in rows}
        if len(m) != len(rows): sys.exit(f'annotator {k}: duplicate or blank IDs')
        if set(m) != set(ids): sys.exit(f'annotator {k}: IDs differ from base (missing {len(set(ids)-set(m))}, extra {len(set(m)-set(ids))})')
        maps.append(m)
    errors=[]; parsed={}
    for b in base:
        i=b['id'].strip(); parsed[i]=[]
        for k,m in enumerate(maps,1):
            r=m[i]
            if r.get('message','').strip()!=b['text'].strip(): errors.append(f'annotator {k}, {i}: message text changed')
            try:
                ts=tactics(r.get('tactics_present'),f'annotator {k}, {i}')
                sr=(r.get('span_reviewed') or '').strip().lower()
                if sr not in ('yes','no'): raise ValueError(f'annotator {k}, {i}: span_reviewed must be yes/no')
                sp=spans(b['text'],r.get('evidence_spans'),f'annotator {k}, {i}') if sr=='yes' else {}
                if sr=='no' and (r.get('evidence_spans') or '').strip(): raise ValueError(f'annotator {k}, {i}: evidence_spans must be blank when span_reviewed=no')
                if sr=='yes' and set(sp)!=ts: raise ValueError(f'annotator {k}, {i}: span tactic ids {sorted(sp)} must exactly match tactic labels {sorted(ts)}; use none if none')
                parsed[i].append((ts,sp,sr))
            except ValueError as e: errors.append(str(e))
    if errors: sys.exit('ANNOTATION ERRORS:\n'+'\n'.join(errors[:40]))
    adj_map={}
    if a.adjudicated:
        for r in C.read_csv(a.adjudicated):
            i=r.get('id','').strip()
            if i in adj_map: sys.exit(f'duplicate adjudication row: {i}')
            adj_map[i]=r
    out=[]; disputes=[]; unresolved=[]
    for b in base:
        i=b['id'].strip(); (ta,sa,sra),(tb,sb,srb)=parsed[i]
        if sra!=srb: sys.exit(f'{i}: span sample flags differ; regenerate both packs from the same command')
        same_t=ta==tb; same_s=(sa==sb)
        ar=adj_map.get(i,{})
        tf=fmt_t(ta) if same_t else (ar.get('tactics_final','').strip() or '')
        sf=fmt_s(sa) if same_s else (ar.get('spans_final','').strip() or '')
        needs=(not same_t) or (sra=='yes' and not same_s)
        if needs:
            disputes.append(dict(id=i,message=b['text'],tactics_A=fmt_t(ta),tactics_B=fmt_t(tb),tactics_final=tf,
                                 spans_A=fmt_s(sa) if sra=='yes' else '',spans_B=fmt_s(sb) if srb=='yes' else '',
                                 spans_final=sf if sra=='yes' else '',adjudicator_notes=ar.get('adjudicator_notes','')))
        if not tf: unresolved.append(f'{i}: tactics_final unresolved')
        if sra=='yes' and not sf: unresolved.append(f'{i}: spans_final unresolved')
        if tf:
            try: t_final=tactics(tf,f'adjudication {i}')
            except ValueError as e: sys.exit(str(e))
            tf=fmt_t(t_final)
        if sra=='yes' and sf:
            final_sp=spans(b['text'],sf,f'adjudication {i}')
            if set(final_sp)!=tactics(tf,f'adjudication {i}'):
                sys.exit(f'{i}: final span tactic IDs must exactly match adjudicated tactics')
            sf=fmt_s(final_sp)
        out.append(dict(b, tactics_1=fmt_t(ta), tactics_2=fmt_t(tb), tactics_final=tf,
                        spans_1=fmt_s(sa) if sra=='yes' else '', spans_2=fmt_s(sb) if srb=='yes' else '',
                        spans_final=sf if sra=='yes' else '', span_reviewed=sra))
    cols=list(dict.fromkeys(list(base[0].keys())+['tactics_1','tactics_2','tactics_final','spans_1','spans_2','spans_final','span_reviewed']))
    C.write_csv(a.out,out,cols)
    adj_path=os.path.join(os.path.dirname(os.path.abspath(a.out)),'tactic_adjudication.csv')
    C.write_csv(adj_path,disputes,['id','message','tactics_A','tactics_B','tactics_final','spans_A','spans_B','spans_final','adjudicator_notes'])
    if a.adjudicated:
        extra=set(adj_map)-set(ids)
        if extra: sys.exit(f'adjudication file contains unknown IDs: {sorted(extra)[:5]}')
        if unresolved: sys.exit('REFUSED: adjudication remains incomplete:\n'+'\n'.join(unresolved[:30]))
        print(f'COMPLETE: merged {len(out)} rows; {len(disputes)} rows adjudicated; output={a.out}')
    else:
        print(f'DRAFT: merged {len(out)} rows; {len(disputes)} rows need adjudication; template={adj_path}')
        if unresolved: print('The draft is intentionally unscorable until the adjudicator fills the template and you rerun with --adjudicated.')

if __name__=='__main__': main()
