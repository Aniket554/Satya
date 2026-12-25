#!/usr/bin/env python3
"""Validate a newly collected message file before it is used.

    python3 validation/tools/check_data.py validation/data/collected.csv --out validation/data/clean.csv

Input CSV columns: id,text,campaign,source_type,language,label_1,label_2,label_final,notes   (see validation/GUIDELINES.md)
  label_1 / label_2: two labellers working independently, scam | ok | unsure.  label_final: required where they disagree
  (an adjudicator decides); otherwise left blank or equal to the agreed label.
Provenance (blocking): source_type must be one of real_received, public_verbatim, public_paraphrase, translation, constructed, unknown.
  real_received needs `consent:yes` and `receipt:yes` in notes; public_* and translation need `ref:<where it came from>` in notes (add `licence:<name>` when
  reusing a dataset); possible personal data is an error unless notes contain `pii-reviewed`. `unknown` is allowed but warned and never counts as real.
Checks: columns and values; exact and near duplicates (inside the file, and against the development messages in eval/ — a
message too similar to a development message is NOT independent); personal data left in the text; labeller agreement
(Cohen's kappa); balance by language, class and campaign. Writes a cleaned CSV (duplicates and 'unsure' removed).
Exit status 1 if there are errors."""
import argparse, collections, math, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

TEST_ELIGIBLE = C.TEST_ELIGIBLE
TACTIC_IDS = ['urgency', 'threat', 'authority', 'secret', 'isolation', 'payment', 'lure', 'link', 'newnumber', 'mistake', 'invest', 'kyc', 'parcel', 'remote']
SCRIPTS = ['latin', 'devanagari', 'mixed']
SOURCE_TYPES = ['real_received', 'public_verbatim', 'public_paraphrase', 'translation', 'constructed', 'unknown']
PII = [('phone number', r'(?<!\d)(\+?\d[\d\s\-]{8,}\d)(?!\d)'), ('e-mail address', r'[\w.+-]+@[\w-]+\.[\w.]+'),
       ('long digit string (account/ID?)', r'(?<!\d)\d{9,}(?!\d)'), ('Devanagari phone digits', r'[०-९]{8,}')]

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('csv'); ap.add_argument('--out'); ap.add_argument('--near', type=float, default=0.85)
    ap.add_argument('--max-campaign-share', type=float, default=0.10)
    ap.add_argument('--for-test', action='store_true', help='this file feeds the sealed test: constructed, translation, public_paraphrase and unknown rows are errors')
    a = ap.parse_args()
    rows = C.read_csv(a.csv); errors, warns = [], []
    if not rows: sys.exit('empty file')
    missing = [c for c in C.COLUMNS if c not in rows[0]]
    if missing: sys.exit(f'missing columns: {missing}')
    for r in rows:
        for k in r: r[k] = (r[k] or '').strip()
    # values
    for r in rows:
        i = r['id'] or '?'
        if not r['text']: errors.append(f'{i}: empty text')
        if r['language'] not in C.LANGS: errors.append(f'{i}: language "{r["language"]}" not in {C.LANGS}')
        st = r['source_type']
        if st not in SOURCE_TYPES: errors.append(f'{i}: source_type "{st}" must be one of {SOURCE_TYPES}')
        elif st == 'real_received' and not all(t in r['notes'] for t in ('consent:yes', 'receipt:yes')): errors.append(f'{i}: real_received needs "consent:yes" and "receipt:yes" in notes (do not call a message real without the recipient confirming)')
        elif st in ('public_verbatim', 'public_paraphrase', 'translation') and 'ref:' not in r['notes']: errors.append(f'{i}: {st} needs "ref:<source>" in notes')
        elif st == 'unknown': warns.append(f'{i}: source_type unknown: keep out of the sealed test unless provenance is resolved')
        if not r['campaign']: errors.append(f'{i}: campaign id missing (use a unique id per message if there is no campaign)')
        for k in ('label_1', 'label_2'):
            if r[k] not in ('scam', 'ok', 'unsure'): errors.append(f'{i}: {k} must be scam|ok|unsure, got "{r[k]}"')
        if r['label_1'] in ('scam', 'ok') and r['label_2'] in ('scam', 'ok'):
            if r['label_1'] != r['label_2'] and r['label_final'] not in ('scam', 'ok'): errors.append(f'{i}: labellers disagree; label_final (adjudicator) required')
            if r['label_1'] == r['label_2'] and r['label_final'] not in ('', r['label_1']): errors.append(f'{i}: label_final contradicts the agreed label; explain in notes')
    # optional columns (DATASET_SCHEMA.md): validated only when present
    for r in rows:
        i = r['id'] or '?'
        if 'script' in r and r['script'] and r['script'] not in SCRIPTS: errors.append(f'{i}: script "{r["script"]}" not in {SCRIPTS}')
        if 'tactics' in r and r['tactics']:
            bad_t = [t for t in re.split(r'[;,\s]+', r['tactics']) if t and t not in TACTIC_IDS]
            if bad_t: errors.append(f'{i}: unknown tactic id(s) {bad_t} (see docs/TAXONOMY.md)')
        for col in ('tactics_1', 'tactics_2', 'tactics_final'):
            if col in r and r[col]:
                bad_t = [t for t in re.split(r'[;,\s]+', r[col].lower()) if t and t != 'none' and t not in TACTIC_IDS]
                if bad_t: errors.append(f'{i}: unknown tactic id(s) {bad_t} in {col} (see docs/TAXONOMY.md)')
        if a.for_test and r['source_type'] not in TEST_ELIGIBLE: errors.append(f'{i}: source_type "{r["source_type"]}" is not eligible for the sealed test (allowed: {list(TEST_ELIGIBLE)})')
    ids = collections.Counter(r['id'] for r in rows); errors += [f'duplicate id {k}' for k, v in ids.items() if v > 1]
    STRESS = {'otp-safety', 'bank-notice', 'school-fee', 'parcel-update', 'payment-request', 'govt-notice'}
    for r in rows:
        for tag in re.findall(r'stress:([\w-]+)', r['notes']):
            if tag not in STRESS: warns.append(f'{r["id"]}: unknown stress tag "{tag}" (known: {sorted(STRESS)})')
            if tag in STRESS and 'ok' not in (r['label_final'] or r['label_1']): warns.append(f'{r["id"]}: stress tags are for honest messages')
    # personal data
    for r in rows:
        for name, pat in PII:
            if re.search(pat, r['text']):
                (warns if 'pii-reviewed' in r['notes'] else errors).append(f'{r["id"]}: possible {name} in text: replace with <PHONE>, <ACCOUNT>, <NAME> ... or, after checking it is a defanged scam artefact, add "pii-reviewed" to notes')
    # duplicates
    keep = []; seen = {}
    for r in rows:
        k = C.norm_key(r['text'])
        if k in seen: warns.append(f'{r["id"]}: exact duplicate of {seen[k]} (dropped)'); continue
        seen[k] = r['id']; keep.append(r)
    pairs = C.near_dup_pairs([r['text'] for r in keep], thr=a.near); drop = set()
    for i, j, s in pairs: warns.append(f'{keep[j]["id"]}: near-duplicate of {keep[i]["id"]} (cosine {s:.2f}); dropped, unless in different campaigns — then review by hand'); drop.add(j) if keep[i]['campaign'] == keep[j]['campaign'] else None
    keep = [r for n, r in enumerate(keep) if n not in drop]
    # independence from development data
    dev = []
    for s in C.R.SOURCES:
        dev += [l.split('\t')[1] for l in open(os.path.join(C.ROOT, 'eval', s + '.tsv'), encoding='utf-8').read().strip().splitlines()]
    import glob
    for pf in glob.glob(os.path.join(C.ROOT, 'validation', 'pilot', 'external', '*.csv')):
        try: dev += [(x.get('text') or x.get('message_text') or '').strip() for x in C.read_csv(pf) if (x.get('text') or x.get('message_text'))]
        except Exception: pass
    contam = C.near_dup_pairs([r['text'] for r in keep], dev, thr=a.near)
    bad = {i for i, _, _ in contam}
    for i, j, s in contam: errors.append(f'{keep[i]["id"]}: too similar to a development message (cosine {s:.2f}) — not independent; remove it')
    # agreement
    both = [(r['label_1'], r['label_2']) for r in keep if r['label_1'] in ('scam', 'ok') and r['label_2'] in ('scam', 'ok')]
    kap = C.kappa([x for x, _ in both], [y for _, y in both]); dis = sum(x != y for x, y in both)
    # balance
    final = [r for r in keep if r['id'] and r['label_1'] != 'unsure' and r['label_2'] != 'unsure']
    for r in final: r['_label'] = r['label_final'] or r['label_1']
    cells = collections.Counter((r['language'], r['_label']) for r in final); camp = collections.Counter(r['campaign'] for r in final)
    print(f'{len(rows)} rows read; {len(final)} usable ({len(rows) - len(keep)} duplicates dropped, {len(keep) - len(final)} unsure).')
    print(f'Labeller agreement: kappa {kap:.2f} on {len(both)} messages; {dis} disagreements sent to the adjudicator.')
    elig = collections.Counter((r['language'], r['_label']) for r in final if r['source_type'] in TEST_ELIGIBLE)
    tf = C.TEST_FRACTION; need_s, need_o = math.ceil(141 / tf), math.ceil(82 / tf)
    print(f'\nlanguage     scam(all/eligible)  ok(all/eligible)')
    print(f'The floors (141 scams, 82 honest per language) apply to the SEALED TEST, which gets about {tf:.0%} of the campaigns. To reach them collect about {need_s} eligible scams and {need_o} eligible honest messages per language (more if campaigns are few: see sample_size.py --deff).')
    print('Only real_received and public_verbatim rows are eligible.')
    for l in C.LANGS:
        if cells[(l, 'scam')] or cells[(l, 'ok')]:
            fs, fo = elig[(l, 'scam')], elig[(l, 'ok')]
            print(f'{l:<12}{cells[(l, "scam")]:>6}/{fs:<6}{cells[(l, "ok")]:>12}/{fo:<6}' + ('' if fs * tf >= 141 and fo * tf >= 82 else f'  expected test share {fs * tf:.0f}/{fo * tf:.0f}: below floor, descriptive only'))
    mixed = [c for c in camp if len({r['_label'] for r in final if r['campaign'] == c}) > 1]
    for c in mixed: warns.append(f'campaign "{c}" contains both scam and ok messages: check the campaign id (a campaign is one scam run or one sender)')
    comp = collections.Counter(r['source_type'] for r in final); print('\nsource_type: ' + ', '.join(f'{k} {v}' for k, v in sorted(comp.items())))
    print(f'\n{len(camp)} campaigns; largest {max(camp.values()) if camp else 0} messages ({max(camp.values()) / max(1, len(final)):.0%}).')
    for c, n in camp.items():
        if n / len(final) > a.max_campaign_share: warns.append(f'campaign "{c}" is {n / len(final):.0%} of the data; one campaign should not dominate')
    if kap < 0.6: warns.append(f'kappa {kap:.2f} < 0.60: labelling guidelines may be unclear; revisit before relying on the labels')
    for w in warns: print('WARN ', w)
    for e in errors: print('ERROR', e)
    if a.out and not errors:
        C.write_csv(a.out, [dict(r, label_final=r['_label']) for r in final], list(C.COLUMNS) + [c for c in rows[0] if c not in C.COLUMNS and not c.startswith('_')]); print('wrote', a.out)
    elif a.out: print('not written: fix the errors first')
    sys.exit(1 if errors else 0)
if __name__ == '__main__': main()
