#!/usr/bin/env python3
"""Run before any release or freeze (works on Windows, macOS and Linux):

    python validation/tools/release_check.py [--fast]

Runs, in order: engine unit tests + version check, build, validation-kit tests, experiment smoke run, dry run of the final evaluation.
Each step's own exit status decides; a failing step prints the end of its output and stops the check with exit status 1.
--fast skips the experiment smoke run (about 15 s) and says it is not a release check.
SATYA_PYTHON_STEP_CMD (a JSON list) overrides the Python interpreter command for the Python steps (used by the kit tests to check that a failing
step fails the whole check)."""
import glob, json, os, shutil, subprocess, sys
for _s in (sys.stdout, sys.stderr):
    try: _s.reconfigure(encoding='utf-8', errors='replace')   # node prints check marks; a cp1252 Windows console would crash on them
    except Exception: pass
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FAST = '--fast' in sys.argv
PY = json.loads(os.environ.get('SATYA_PYTHON_STEP_CMD') or 'null') or [sys.executable]   # JSON list, e.g. ["python", "stub.py"]
NODE = shutil.which('node')

def step(name, cmd):
    print(f'== {name} ... ', end='', flush=True)
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf-8', errors='replace')
    out = (p.stdout + p.stderr).strip().splitlines()
    if p.returncode == 0:
        print('ok (' + (out[-1][:90] if out else '') + ')'); return
    print('FAILED'); print('\n'.join(out[-25:])); print(f'release check FAILED at: {name}'); sys.exit(1)

if not NODE: sys.exit('node was not found on PATH: install Node.js (nodejs.org, LTS), then open a NEW terminal.')
step('engine unit tests and version check', [NODE, '--test'] + sorted(glob.glob(os.path.join(ROOT, 'test', '*.test.js'))))
step('build', [NODE, 'build.js'])
step('validation-kit tests', PY + ['-W', 'ignore', os.path.join('validation', 'tests', 'test_kit.py')])
if not FAST: step('experiment smoke run', PY + [os.path.join('experiments', 'run_experiments.py')])
else: print('== experiment smoke run ... skipped (--fast); this is NOT a release check')
step('dry run of the final evaluation', PY + [os.path.join('validation', 'tools', 'final_eval.py'), '--dry-run'])
try: os.remove(os.path.join(ROOT, 'results', 'final_eval_DRYRUN.md'))
except OSError: pass
print('fast check passed (not a release check)' if FAST else 'release check passed')
