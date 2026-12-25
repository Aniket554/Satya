#!/usr/bin/env python3
"""One command to see everything Satya can do today (no data needed):  python run_all.py
1 release check (tests, build, smoke runs)  2 pilot scoring  3 deletion-faithfulness  4 sample-size plan.  Then open dist/index.html in a browser."""
import os, subprocess, sys
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT)
for s in (sys.stdout, sys.stderr):
    try: s.reconfigure(encoding='utf-8', errors='replace')
    except Exception: pass
steps = [('release check (tests, build, dry runs)', [sys.executable, 'validation/tools/release_check.py']),
         ('pilot results with the frozen detector', [sys.executable, 'validation/tools/score_pilot.py']),
         ('deletion-faithfulness of the highlights (development data)', ['node', 'experiments/faithfulness.js']),
         ('UCI public spam/ham benchmark (auxiliary, English only)', [sys.executable, 'experiments/public_benchmark.py', '--input', 'validation/auxiliary/uci/SMSSpamCollection', '--delimiter', 'tab', '--no-header', '--text-column', '1', '--label-column', '0', '--positive-label', 'spam', '--negative-label', 'ham', '--dataset-name', 'UCI_SMS_Spam_Collection']),
         ('how many messages the independent evaluation needs', [sys.executable, 'validation/tools/sample_size.py'])]
bad = []
for name, cmd in steps:
    print(f'\n===== {name} =====', flush=True)
    env = dict(os.environ, PYTHONIOENCODING='utf-8')
    r = subprocess.run(cmd, env=env)
    if r.returncode: bad.append(name)
print('\n' + ('ALL STEPS PASSED' if not bad else 'FAILED: ' + '; '.join(bad)))
print('Next: open', os.path.join(ROOT, 'dist', 'index.html'), 'in your browser and try the example buttons. Pilot table: results/pilot_results.md')
sys.exit(1 if bad else 0)
