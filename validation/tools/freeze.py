#!/usr/bin/env python3
"""Freeze the system before the final evaluation: records the SHA-256 of ALL code, tests, guidelines and configuration that can
influence the result (see common.freeze_files), of the train/val files, and of the sealed test file, with a timestamp, in validation/FREEZE.json.
final_eval.py refuses to run if any of them has changed. Commit/archive FREEZE.json (e.g. e-mail it to yourself or a supervisor)
BEFORE running the final evaluation, so the order of events can be shown."""
import datetime, json, os, sys, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C
def main():
    sealed = os.path.join(C.VAL, 'SEALED.json'); fz = os.path.join(C.VAL, 'FREEZE.json')
    if not os.path.exists(sealed): sys.exit('no SEALED.json: run split.py first')
    if os.path.exists(fz) and '--force' not in sys.argv: sys.exit('FREEZE.json exists. A second freeze means the system changed after the first; pass --force only if you will report that.')
    pre = os.path.join(C.ROOT, 'paper', 'PREREGISTRATION.md')
    if os.path.exists(pre):
        txt = open(pre, encoding='utf-8').read()
        if '____' in txt: sys.exit('paper/PREREGISTRATION.md still has blank fields (____): fill in the date and detector version first. The protocol is frozen with the system and must be complete.')
    S = json.load(open(sealed)); files = {}
    tactic_file = os.path.join(C.VAL, 'data', 'test_tactics.csv')
    if not os.path.exists(tactic_file):
        sys.exit('validation/data/test_tactics.csv is missing. Complete blind tactic/evidence annotation and adjudication before freezing the independent evaluation.')
    check = subprocess.run([sys.executable, os.path.join(C.VAL, 'tools', 'validate_tactic_annotations.py'), tactic_file, '--base', os.path.join(C.VAL, 'data', 'test_SEALED.csv')], cwd=C.ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    if check.returncode: sys.exit('tactic annotation validation failed; not frozen:\n' + check.stdout + check.stderr)
    for f in C.freeze_files() + ['validation/data/train.csv', 'validation/data/val.csv'] + [f'eval/{s}.tsv' for s in C.R.SOURCES]:
        p = os.path.join(C.ROOT, f)
        if os.path.exists(p): files[f] = C.sha256_file(p)
    if C.sha256_file(os.path.join(C.ROOT, S['file'])) != S['sha256']: sys.exit('the sealed test file changed since split.py')
    json.dump(dict(created=datetime.datetime.now(datetime.timezone.utc).isoformat(), files=files, sealed=S), open(fz, 'w'), indent=1)
    print(f'froze {len(files)} files; test set {S["n"]} messages, sha256 {S["sha256"][:16]}...'); print('Now archive validation/FREEZE.json somewhere you cannot silently edit it (e-mail it to yourself and a supervisor: the e-mail timestamp is your independent record). The protocol hash is in FREEZE.json under paper/PREREGISTRATION.md.')
if __name__ == '__main__': main()
