#!/usr/bin/env python3
"""Regression tests for the validation kit itself. They copy the project to a temporary directory and run the real tools there on
SYNTHETIC data, so nothing here touches validation/data or your sealed test set.

    python3 validation/tests/test_kit.py        (about a minute)

Covered: duplicate / near-duplicate / personal-data / missing-campaign / unresolved-disagreement detection, contamination of the new
data by development messages, campaign separation, deterministic split, seed search, refusal to re-split, freeze coverage, tamper
refusal (code, guideline, test file), one-shot test-set opening, re-opening log, strict transformer failure (nothing logged), and the
annotation / native-review scoring (kappa, coverage)."""
import csv, json, os, random, re, shutil, subprocess, sys, tempfile, unittest
HERE = os.path.dirname(os.path.abspath(__file__)); SRC = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(SRC, 'validation', 'tools')); sys.path.insert(0, os.path.join(SRC, 'experiments'))
import common as C
COLS = ['id', 'text', 'campaign', 'source_type', 'language', 'label_1', 'label_2', 'label_final', 'notes']

def synthetic(n_campaigns=60, seed=5):
    random.seed(seed)
    greet = ['Dear customer', 'Hello sir', 'Namaste', 'Hi', 'Attention', 'Notice', 'Respected user', 'Hey']
    scam_a = ['your {b} account will be {x} today', 'we found a problem with your {b} profile', 'you have won {n} in our {w} draw', 'a parcel in your name is held at {c}', 'your {b} wallet needs verification now', 'special offer: earn {n} daily from home']
    scam_b = ['send {n} to claim it', 'pay a fee of {n} to this number', 'click the link and enter your PIN', 'install the app to continue', 'reply with the code you received']
    ok_a = ['your {b} statement for {m} is ready in the app', 'lunch at {t}? the usual place', 'the meeting moved to {t} tomorrow', 'thanks for the {n} payment, received', 'your order {o} has shipped', 'reminder: dentist appointment at {t}', 'happy birthday, see you at the party at {t}']
    fill = dict(b=['bank', 'paytm', 'esewa', 'wallet', 'mobile'], x=['blocked', 'suspended', 'closed', 'frozen'], n=['Rs 500', 'Rs 2000', 'NPR 1500', '5 lakh', 'Rs 99'], w=['lucky', 'festival', 'online'], c=['customs', 'the depot'], m=['March', 'June', 'October'], t=['1pm', '5:30', 'noon', '7pm'], o=['A12', 'B77', 'Z903'])
    fm = lambda s: re.sub(r'\{(\w)\}', lambda m: random.choice(fill[m.group(1)]), s)
    langs = ['en', 'hinglish', 'ne-roman', 'ne', 'hi']; rows = []; i = 0
    for c in range(n_campaigns):
        scam = c % 2 == 0
        for _ in range(random.randint(3, 6)):
            i += 1
            t = (f"{random.choice(greet)}, {fm(random.choice(scam_a))}. {fm(random.choice(scam_b))}. ref{random.randint(100, 999)}" if scam
                 else f"{random.choice(greet)}, {fm(random.choice(ok_a))}. ref{random.randint(100, 999)}")
            lab = 'scam' if scam else 'ok'; l2 = lab if random.random() > 0.1 else ('ok' if scam else 'scam')
            rows.append(dict(id=f'm{i}', text=t, campaign=f'camp{c}', source_type='public_verbatim', language=random.choice(langs), label_1=lab, label_2=l2, label_final='' if l2 == lab else lab, notes='ref:synthetic-fixture'))
    return rows

def write(path, rows):
    with open(path, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=COLS); w.writeheader(); w.writerows(rows)
def readc(path):
    sys.path.insert(0, os.path.join(SRC, 'experiments')); import csvio
    return csvio.read_rows(path)

class Kit(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp(prefix='satya_kit_'); cls.root = os.path.join(cls.tmp, 'repo')
        shutil.copytree(SRC, cls.root, ignore=shutil.ignore_patterns('__pycache__', 'dist', 'node_modules', 'SEALED.json', 'FREEZE.json', 'FINAL_LOG.json', 'collected*.csv', 'clean.csv', 'train.csv', 'val.csv', 'test_SEALED.csv', 'final_eval*.md', 'final_eval*.json'))
        cls.rows = synthetic(); cls.data = os.path.join(cls.root, 'validation', 'data')
        for r in cls.rows:
            if r['label_1'] == 'ok' and r['label_2'] == 'ok': r['notes'] = 'ref:synthetic-fixture stress:bank-notice'      # exercise the false-alarm stress report
        write(os.path.join(cls.data, 'collected.csv'), cls.rows)
    @classmethod
    def tearDownClass(cls): shutil.rmtree(cls.tmp, ignore_errors=True)

    def run_tool(self, *args, check=None, env=None):
        # no -I: isolated mode ignores per-user site-packages, which is where `pip install` puts numpy for many Windows users
        p = subprocess.run([sys.executable, '-W', 'ignore'] + list(args), cwd=self.root, capture_output=True, text=True, encoding='utf-8', errors='replace', env=env)
        if check is not None: self.assertEqual(p.returncode, check, p.stdout + p.stderr)
        return p.stdout + p.stderr
    def path(self, *p): return os.path.join(self.root, *p)

    def test_01_checker_catches_problems(self):
        bad = [dict(r) for r in self.rows[:20]]
        dev = open(self.path('eval', 'samples.tsv'), encoding='utf-8').read().strip().splitlines()[0].split('\t')[1]
        bad += [dict(bad[0], id='dupe1'),                                                    # exact duplicate
                dict(bad[1], id='near1', text=bad[1]['text'] + ' ok'),                        # near-duplicate, same campaign
                dict(bad[2], id='pii1', text='call 9812345678 or mail a.b@x.com for the code ' + bad[2]['text'], campaign='cPII'),
                dict(bad[3], id='nocamp', campaign='', text='something completely different about a quiet evening walk'),
                dict(bad[4], id='disagree', label_1='scam', label_2='ok', label_final='', text='zebra quartz vexing jumbled sphinx of black'),
                dict(bad[5], id='devcopy', text=dev, campaign='cDev')]                        # copy of a development message
        write(self.path('validation', 'data', 'bad.csv'), bad)
        out = self.run_tool('validation/tools/check_data.py', 'validation/data/bad.csv', '--out', 'validation/data/bad_clean.csv', check=1)
        for needle in ('dupe1: exact duplicate', 'near1: near-duplicate', 'pii1: possible', 'nocamp: campaign id missing', 'disagree: labellers disagree', 'devcopy: too similar to a development message'):
            self.assertIn(needle, out)
        self.assertFalse(os.path.exists(self.path('validation', 'data', 'bad_clean.csv')), 'no cleaned file may be written when there are errors')

    def test_02_checker_accepts_clean_data(self):
        out = self.run_tool('validation/tools/check_data.py', 'validation/data/collected.csv', '--out', 'validation/data/clean.csv', check=0)
        self.assertIn('Labeller agreement: kappa', out); self.assertTrue(os.path.exists(self.path('validation', 'data', 'clean.csv')))

    def test_03_split_separates_campaigns_and_refuses_resplit(self):
        out = self.run_tool('validation/tools/split.py', 'validation/data/clean.csv', '--try-seeds', '20', check=0)
        self.assertIn('tried 20 seeds', out)
        sp = {k: readc(self.path('validation', 'data', f)) for k, f in (('train', 'train.csv'), ('val', 'val.csv'), ('test', 'test_SEALED.csv'))}
        camps = {k: {r['campaign'] for r in v} for k, v in sp.items()}
        self.assertFalse(camps['train'] & camps['test'] or camps['train'] & camps['val'] or camps['val'] & camps['test'], 'a campaign appears in two splits')
        self.assertEqual(sum(len(v) for v in sp.values()), len(readc(self.path('validation', 'data', 'clean.csv'))))
        sealed = json.load(open(self.path('validation', 'SEALED.json'))); self.assertEqual(sealed['seeds_tried'], 20)
        again = self.run_tool('validation/tools/split.py', 'validation/data/clean.csv', check=1); self.assertIn('already sealed', again)
        import split as S, common as C                                                      # determinism and seed-search property
        rows = readc(self.path('validation', 'data', 'clean.csv'))
        a, b = S.assign(rows, sealed['seed'], 0.3, 0.1), S.assign(rows, sealed['seed'], 0.3, 0.1)
        self.assertEqual([r['id'] for r in a['test']], [r['id'] for r in b['test']])
        self.assertEqual({r['id'] for r in a['test']}, {r['id'] for r in sp['test']})
        self.assertGreaterEqual(S.min_test_cell(rows, a), S.min_test_cell(rows, S.assign(rows, sealed['requested_seed'], 0.3, 0.1)))

    def test_04_freeze_covers_the_pipeline(self):
        pre = self.path('paper', 'PREREGISTRATION.md'); txt = open(pre, encoding='utf-8').read(); self.assertIn('____', txt)
        self.assertIn('PREREGISTRATION', self.run_tool('validation/tools/freeze.py', check=1))          # a protocol with blank fields cannot be frozen
        open(pre, 'w', encoding='utf-8').write(txt.replace('____', 'TEST-FIXTURE-FILLED'))
        # Freeze now requires adjudicated tactic labels/spans for every sealed message.
        import common as C
        sealed_rows = C.read_csv(self.path('validation', 'data', 'test_SEALED.csv'))
        ann = [dict(r, tactics_1='none', tactics_2='none', tactics_final='none', spans_1='none', spans_2='none', spans_final='none', span_reviewed='yes') for r in sealed_rows]
        C.write_csv(self.path('validation', 'data', 'test_tactics.csv'), ann, list(ann[0].keys()))
        self.run_tool('validation/tools/freeze.py', check=0)
        files = json.load(open(self.path('validation', 'FREEZE.json')))['files']
        for f in ('validation/tools/split.py', 'validation/tools/freeze.py', 'validation/tools/check_data.py', 'validation/tools/score_native_review.py', 'validation/tools/make_sheets.py',
                  'validation/tools/final_eval.py', 'validation/tools/make_tactic_annotation.py', 'validation/tools/merge_tactic_annotations.py', 'validation/tools/validate_tactic_annotations.py', 'validation/tools/score_tactics.py', 'validation/GUIDELINES.md', 'docs/V1_5_RESEARCH_DESIGN.md', 'paper/PREREGISTRATION.md', 'validation/tests/test_kit.py', 'experiments/score_annotations.py', 'src/engine.js', 'VERSION', 'validation/data/train.csv', 'validation/data/test_tactics.csv'):
            self.assertIn(f, files)
        self.run_tool('validation/tools/freeze.py', check=1)                                  # a second freeze needs --force

    def test_05_dry_run(self):
        self.run_tool('validation/tools/final_eval.py', '--dry-run', check=0); self.assertTrue(os.path.exists(self.path('results', 'final_eval_DRYRUN.md')))
        self.assertFalse(os.path.exists(self.path('validation', 'FINAL_LOG.json')), 'a dry run must not log an opening')

    def test_06_tamper_is_refused_and_logs_stay_clean(self):
        for rel, tag in (('validation/GUIDELINES.md', 'validation/GUIDELINES.md'), ('src/engine.js', 'src/engine.js'), ('validation/tools/split.py', 'validation/tools/split.py')):
            p = self.path(*rel.split('/')); orig = open(p, 'rb').read()
            open(p, 'ab').write(b'\n# edit\n')
            try: out = self.run_tool('validation/tools/final_eval.py', check=1); self.assertIn(tag, out); self.assertIn('differ from the frozen', out)
            finally: open(p, 'wb').write(orig)
        tp = self.path('validation', 'data', 'test_SEALED.csv'); orig = open(tp, 'rb').read(); open(tp, 'ab').write(b'x,y\n')
        try: self.assertIn('TEST FILE', self.run_tool('validation/tools/final_eval.py', check=1))
        finally: open(tp, 'wb').write(orig)
        self.assertFalse(os.path.exists(self.path('validation', 'FINAL_LOG.json')), 'refused runs must not log an opening')

    def test_07_transformers_are_strict(self):
        import importlib.util
        if importlib.util.find_spec('torch') and importlib.util.find_spec('transformers'):
            self.skipTest('torch/transformers installed: this test needs them absent')
        out = self.run_tool('validation/tools/final_eval.py', '--with-transformers', check=1)
        self.assertIn('not pinned', out); self.assertIn('Nothing was logged', out); self.assertFalse(os.path.exists(self.path('validation', 'FINAL_LOG.json')))   # unpinned revisions stop a real run before anything is logged
        # A transformer dry-run may download hundreds of MB; package availability is
        # tested here, while the ordinary dry-run is covered by test_05.

    def test_08_one_shot_opening_and_reopen(self):
        self.run_tool('validation/tools/final_eval.py', check=0)
        log = json.load(open(self.path('validation', 'FINAL_LOG.json'))); self.assertEqual(len(log), 1)
        out = self.run_tool('validation/tools/final_eval.py', check=1); self.assertIn('already opened 1 time', out)
        self.assertEqual(len(json.load(open(self.path('validation', 'FINAL_LOG.json')))), 1)
        self.run_tool('validation/tools/final_eval.py', '--reopen', 'unit test', check=0)
        self.assertEqual(len(json.load(open(self.path('validation', 'FINAL_LOG.json')))), 2)
        rep = open(self.path('results', 'final_eval.md'), encoding='utf-8').read(); self.assertIn('opened 2 time', rep); self.assertIn('unit test', rep)
        for needle in ('Campaign-level bootstrap', 'Wilson', 'McNemar', 'Precision at lower scam prevalence', 'False-alarm stress test', 'bank-notice'): self.assertIn(needle, rep)

    def test_09_annotation_and_review_scoring(self):
        self.run_tool('validation/tools/make_sheets.py', 'validation/data/test_SEALED.csv', '--out', 'validation/review/t', '--n-explain', '10', '--n-recall', '12', check=0)
        sheet = self.path('validation', 'review', 't', 'annotation_sheet.csv'); rows = readc(sheet)
        for r in rows[:-2]: r['a1_tactic_present(1/0)'] = r['a2_tactic_present(1/0)'] = '1'; r['a1_evidence_supports_tactic(1/0)'] = '1'; r['a2_evidence_supports_tactic(1/0)'] = '1'
        for r in rows[:2]: r['a1_tactic_present(1/0)'] = '1'; r['a2_tactic_present(1/0)'] = '0'
        with open(sheet, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        out = self.run_tool('experiments/score_annotations.py', sheet, check=0)
        self.assertIn('both answered', out); self.assertIn('disputed', out); self.assertRegex(out, r'coverage \d+/\d+')
        key = readc(self.path('validation', 'review', 't', 'tactic_recall_key.csv')); rs = self.path('validation', 'review', 't', 'tactic_recall_sheet.csv'); sheet_rows = readc(rs)
        for r, k in zip(sheet_rows, key): r['a1_tactics_present'] = r['a2_tactics_present'] = k['system_tactics'] or 'none'
        with open(rs, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(sheet_rows[0])); w.writeheader(); w.writerows(sheet_rows)
        rec = self.run_tool('experiments/score_annotations.py', '--recall', rs, '--key', self.path('validation', 'review', 't', 'tactic_recall_key.csv'), check=0)
        self.assertIn('tactic recall', rec); self.assertRegex(rec, r'consensus.*recall \d+/\d+ = 1\.00')       # annotators who copy the engine give recall 1.00
        self.run_tool('validation/tools/make_native_review.py', check=0)
        mp = self.path('validation', 'review', 'nepali_messages_review.csv'); mr = readc(mp)
        keyp = self.path('validation', 'review', 'nepali_messages_ANSWER_KEY_do_not_send.csv'); key = {r['id']: r['current_label'] for r in readc(keyp)}
        self.assertNotIn('current_label', mr[0]); self.assertNotIn('source', mr[0])                     # reviewers get a blind sheet
        self.assertIn('is blind', self.run_tool('validation/tools/score_native_review.py', mp, check=1))
        for r in mr: r['current_label'] = key[r['id']]
        for r in mr: r['r1_label(scam|ok|unsure)'] = r['r2_label(scam|ok|unsure)'] = r['current_label']; r['r1_natural(1-5)'] = r['r2_natural(1-5)'] = '4'
        with open(mp, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(mr[0])); w.writeheader(); w.writerows(mr)
        for r in mr: r.pop('current_label')
        with open(mp, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(mr[0])); w.writeheader(); w.writerows(mr)
        nr = self.run_tool('validation/tools/score_native_review.py', mp, '--key', keyp, check=0)
        self.assertIn('kappa 1.00', nr); self.assertIn('mean naturalness 4.00', nr)
        # a disagreement on a Devanagari message must print without crashing even when the console is cp1252 (Windows)
        row = next(r for r in mr if any(ord(c) > 127 for c in r['text'])); row['r1_label(scam|ok|unsure)'] = 'ok' if key[row['id']] == 'scam' else 'scam'
        with open(mp, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(mr[0])); w.writeheader(); w.writerows(mr)
        out = self.run_tool('validation/tools/score_native_review.py', mp, '--key', keyp, check=0, env=dict(os.environ, PYTHONIOENCODING='cp1252:strict'))
        self.assertIn('disagrees with current label on 1', out)

    def test_10_release_check_fails_when_a_step_fails(self):
        self.assertTrue(os.path.exists(self.path('validation', 'tools', 'release_check.py')))
        # regression: a failing step used to be hidden by `| tail`, and the script still said "release check passed"
        stub = self.path('fail_stub.py')
        with open(stub, 'w', encoding='utf-8') as f: f.write('import sys\nprint("FAILED (failures=1)")\nsys.exit(3)\n')
        p = subprocess.run([sys.executable, 'validation/tools/release_check.py', '--fast'], cwd=self.root, capture_output=True, text=True, encoding='utf-8', errors='replace',
                           env=dict(os.environ, SATYA_PYTHON_STEP_CMD=json.dumps([sys.executable, stub]), PYTHONIOENCODING='cp1252'))
        self.assertNotEqual(p.returncode, 0, p.stdout + p.stderr)
        self.assertIn('release check FAILED at: validation-kit tests', p.stdout, p.stdout + p.stderr); self.assertNotIn('release check passed', p.stdout); self.assertNotIn('fast check passed', p.stdout)

    def test_11_messy_csv_files_are_read_correctly(self):
        import csvio
        rows = [['id', 'text', 'campaign'], ['a1', 'तुरंत पैसे भेजो\nदूसरी लाइन, "quoted"', 'c1'], ['a2', 'Your khata band hune cha; ghar ko "link" ma click garnu', 'c2']]
        want = [dict(id=r[0], text=r[1], campaign=r[2]) for r in rows[1:]]
        import io
        def dump(delim):
            b = io.StringIO(newline=''); csv.writer(b, delimiter=delim, lineterminator='\r\n').writerows(rows); return b.getvalue()
        d = self.tmp; variants = {'utf8bom_crlf.csv': ('\ufeff' + dump(','), 'utf-8'), 'utf16_tab.txt': (dump('\t'), 'utf-16'), 'semicolon_nobom.csv': (dump(';'), 'utf-8')}
        for name, (text, enc) in variants.items():
            p = os.path.join(d, name); open(p, 'wb').write(text.encode(enc)); self.assertEqual(csvio.read_rows(p), want, name)
        bad = os.path.join(d, 'legacy.csv'); open(bad, 'wb').write('id,text\n1,caf\xe9\n'.encode('cp1252'))
        with self.assertRaises(ValueError) as cm: csvio.read_rows(bad)
        self.assertIn('CSV UTF-8', str(cm.exception))

    def test_12_blind_labelling_sheets_and_merge(self):
        coll = self.path('validation', 'pilot'); os.makedirs(coll, exist_ok=True)
        rows = [dict(id=f'p{i}', text=f'pilot message number {i} about topic {i * 7}', campaign=f'pc{i}', source_type='x', language='en') for i in range(1, 9)]
        with open(os.path.join(coll, 'collect.csv'), 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        self.run_tool('validation/tools/make_labelling_sheets.py', 'validation/pilot/collect.csv', '--out', 'validation/pilot', check=0)
        s1, s2 = readc(os.path.join(coll, 'labeller1.csv')), readc(os.path.join(coll, 'labeller2.csv'))
        self.assertEqual(list(s1[0]), ['id', 'text', 'label', 'notes']); self.assertEqual(list(s2[0]), ['id', 'text', 'label', 'notes'])   # no campaign / language / source / other labels
        self.assertNotEqual([r['id'] for r in s1], [r['id'] for r in s2], 'the two labellers must see different orders')
        def fill(sheet, path, flip):
            for r in sheet: r['label'] = 'scam' if int(r['id'][1:]) % 2 == 0 else 'ok'
            if flip: [r.update(label='ok' if r['label'] == 'scam' else 'scam') for r in sheet if r['id'] == flip]
            with open(path, 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=['id', 'text', 'label', 'notes']); w.writeheader(); w.writerows(sheet)
        fill(s1, os.path.join(coll, 'labeller1.csv'), None); fill(s2, os.path.join(coll, 'labeller2.csv'), 'p3')
        args = ['validation/tools/merge_labels.py', 'validation/pilot/collect.csv', 'validation/pilot/labeller1.csv', 'validation/pilot/labeller2.csv', '--out', 'validation/pilot/collected.csv']
        out = self.run_tool(*args, check=0); self.assertIn('raw agreement 7/8', out); self.assertIn('1 disagreements (1 still need', out)
        dis = readc(os.path.join(coll, 'disagreements.csv')); self.assertEqual([r['id'] for r in dis], ['p3'])
        dis[0]['label_final'] = 'ok'
        with open(os.path.join(coll, 'disagreements.csv'), 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=list(dis[0])); w.writeheader(); w.writerows(dis)
        out = self.run_tool(*args, '--adjudicated', 'validation/pilot/disagreements.csv', check=0); self.assertIn('(0 still need', out)
        merged = {r['id']: r for r in readc(os.path.join(coll, 'collected.csv'))}; self.assertEqual(merged['p3']['label_final'], 'ok'); self.assertEqual(merged['p2']['label_final'], '')
        s2[0]['text'] += ' EDITED'                                                                  # an edited text must be refused
        with open(os.path.join(coll, 'labeller2.csv'), 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=['id', 'text', 'label', 'notes']); w.writeheader(); w.writerows(s2)
        self.assertIn('was edited', self.run_tool(*args, check=1))
        with open(os.path.join(coll, 'labeller2.csv'), 'w', encoding='utf-8', newline='') as f: w = csv.DictWriter(f, fieldnames=['id', 'text', 'label', 'notes']); w.writeheader(); w.writerows(s2[1:])
        self.assertIn('missing', self.run_tool(*args, check=1))
        # the merged pilot file is accepted by the data checker's column rules (labels present, finals only where needed)
        self.assertTrue(all(k in merged['p1'] for k in ('label_1', 'label_2', 'label_final')))

    def test_13_provenance_pii_and_split_coverage_are_blocking(self):
        base = [dict(r) for r in self.rows[:12]]
        def run(rows, name):
            write(self.path('validation', 'data', name), rows)
            return self.run_tool('validation/tools/check_data.py', 'validation/data/' + name, '--out', 'validation/data/' + name + '.out')
        r0 = dict(base[0], id='srcbad', source_type='real-ish')
        r1 = dict(base[1], id='noconsent', source_type='real_received', notes='receipt:yes')
        r2 = dict(base[2], id='noref', source_type='public_verbatim', notes='')
        r3 = dict(base[3], id='pii2', text='call 9812345678 now ' + base[3]['text'], campaign='cP2')
        out = run(base + [r0, r1, r2, r3], 'prov.csv')
        for needle in ('srcbad: source_type', 'noconsent: real_received needs', 'noref: public_verbatim needs', 'ERROR pii2: possible phone number'): self.assertIn(needle, out)
        self.assertFalse(os.path.exists(self.path('validation', 'data', 'prov.csv.out')), 'blocking provenance or PII errors must stop the cleaned file')
        ok1 = dict(base[1], id='good1', source_type='real_received', notes='consent:yes receipt:yes', campaign='cG1', text='an entirely separate harmless note about the weather and bus times today')
        ok2 = dict(base[3], id='good2', text='call 9812345678 now ' + base[3]['text'], campaign='cG2', notes='pii-reviewed', source_type='constructed')
        out = run(base + [ok1, ok2], 'prov2.csv'); self.assertIn('WARN  good2: possible phone number', out); self.assertIn('source_type:', out)
        import split as S                                                                          # a split that cannot train both classes is refused
        rows = [dict(r, label_final=r['label_1']) for r in base]
        out = {'train': [r for r in rows if r['label_final'] == 'scam'], 'val': [], 'test': []}
        probs = S.coverage_problems(rows, out); self.assertTrue(any('train has only 0 "ok"' in p for p in probs), probs); self.assertTrue(any('val has only' in p for p in probs))

    def test_14_test_eligibility_optional_columns_and_three_class_kappa(self):
        base = [dict(r) for r in self.rows[:12]]
        def run(rows, name, *extra):
            write(self.path('validation', 'data', name), rows)
            return self.run_tool('validation/tools/check_data.py', 'validation/data/' + name, *extra)
        base = [dict(r, source_type='constructed') for r in base]
        out = run(base, 'elig.csv', '--for-test')
        self.assertIn('not eligible for the sealed test', out)               # fixture rows are constructed/unknown: refused in test mode
        out = run(base, 'elig2.csv'); self.assertNotIn('not eligible', out)  # not an error outside test mode
        self.assertIn('below floor, descriptive only', out); self.assertIn('collect about', out)
        bad = dict(base[0], id='tbad', script='klingon', tactics='urgency;made_up')
        import csv as _csv                                                       # extra columns need their own writer
        allrows = [dict(r, script='latin', tactics='') for r in base] + [bad]
        with open(self.path('validation', 'data', 'cols.csv'), 'w', encoding='utf-8-sig', newline='') as f:
            w = _csv.DictWriter(f, fieldnames=list(allrows[0])); w.writeheader(); w.writerows(allrows)
        out = self.run_tool('validation/tools/check_data.py', 'validation/data/cols.csv'); self.assertIn('tbad: script "klingon"', out); self.assertIn('unknown tactic id(s) [\'made_up\']', out)
        import common as C                                                       # three-class kappa counts 'unsure' as a class
        a = ['scam', 'ok', 'unsure', 'scam']; b = ['scam', 'ok', 'scam', 'scam']
        self.assertLess(C.kappa(a, b), 1.0); self.assertEqual(C.kappa(['scam', 'ok'], ['scam', 'ok']), 1.0)

    def test_15_v541_gates_split_final_eval_revisions_faithfulness(self):
        import common as C, subprocess as sp
        rows = [dict(r) for r in self.rows]
        rows[0]['source_type'] = 'constructed'; write(self.path('validation', 'data', 'inel.csv'), rows)       # split refuses ineligible rows
        self.assertIn('REFUSED', self.run_tool('validation/tools/split.py', 'validation/data/inel.csv', check=1))
        rows = [dict(r) for r in self.rows]; rows[0]['label_final'] = ''; write(self.path('validation', 'data', 'nolab.csv'), rows)
        self.assertIn('without a final', self.run_tool('validation/tools/split.py', 'validation/data/nolab.csv', check=1))
        self.assertTrue(C.ineligible_rows([{'source_type': 'translation'}, {'source_type': 'real_received'}]) == [{'source_type': 'translation'}])
        fz = C.freeze_files()                                                                       # protocol documents, revisions file and pilot CSVs are frozen
        for f in ('experiments/model_revisions.json', 'docs/DATASET_SCHEMA.md', 'docs/ANNOTATION_PROTOCOL.md', 'docs/V5_4_SPEC_FINAL.md'): self.assertIn(f, fz)
        import final_eval as F; self.assertEqual(sorted(F.TRANSFORMERS), ['mbert', 'muril', 'xlmr'])
        import transformer_baseline as T; self.assertEqual(T.load_pins('/nonexistent.json'), {})
        out = sp.run(['node', 'experiments/faithfulness.js', '--files', 'validation/data/collected.csv'], cwd=self.root, capture_output=True, text=True, encoding='utf-8').stdout   # CSV input
        self.assertIn('tactic findings tested', out)
        bad = self.path('validation', 'data', 'nocols.csv'); open(bad, 'w').write('a,b\n1,2\n')
        self.assertEqual(sp.run(['node', 'experiments/faithfulness.js', '--files', bad], cwd=self.root, capture_output=True).returncode, 2)

    def test_16_second_annotator_pack_is_blind_and_scorer_validates(self):
        out = self.path('validation', 'pilot', 'a2'); self.run_tool('validation/tools/make_annotator2_pack.py', '--out', out, check=0)
        import common as C
        blind = C.read_csv(os.path.join(out, 'annotator2_blind.csv')); key = {r['opaque_id']: r['original_id'] for r in C.read_csv(os.path.join(out, 'annotator2_KEY_do_not_send.csv'))}
        self.assertEqual(len(blind), 50); self.assertTrue(all(r['id'].startswith('P') for r in blind)); self.assertNotIn('label', ' '.join(blind[0]).replace('annotator_2_label', ''))
        pos = [int(key[r['id']]) > 30 for r in blind]; self.assertNotEqual(pos[:30], [False] * 30, 'row order must not group the classes')
        good = [dict(r, annotator_2_label=('ok' if int(key[r['id']]) > 30 else 'scam')) for r in blind]
        def put(rows, name):
            with open(os.path.join(out, name), 'w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        put(good, 'ret.csv'); o = self.run_tool('validation/tools/score_annotator2.py', os.path.join(out, 'ret.csv'), '--key', os.path.join(out, 'annotator2_KEY_do_not_send.csv'), '--out', out, check=0)
        self.assertIn('Cohen kappa', o); self.assertIn('Sensitivity (three-class', o)
        bad = [dict(r) for r in good]; bad[0]['annotator_2_label'] = 'maybe'; bad[1]['text'] += 'x'; put(bad, 'bad.csv')
        o = self.run_tool('validation/tools/score_annotator2.py', os.path.join(out, 'bad.csv'), '--key', os.path.join(out, 'annotator2_KEY_do_not_send.csv'), '--out', out, check=1)
        self.assertIn('not scam|ok|unsure', o); self.assertIn('text differs', o)

    def test_17_screening_pack_and_scorer(self):
        out = self.path('validation', 'pilot', 'scr'); self.run_tool('validation/tools/make_screening_pack.py', '--out', out, check=0)
        import common as C
        key = {r['id']: r for r in C.read_csv(os.path.join(out, 'screening_KEY_do_not_send.csv'))}; blind = C.read_csv(os.path.join(out, 'screening_blind.csv'))
        self.assertEqual(len(key), len(blind)); self.assertTrue(all('reference' not in r for r in blind))
        self.assertTrue({'Hindi', 'Hinglish', 'Nepali', 'Romanised Nepali'} <= {r['language'] for r in blind})
        def put(rows, name):
            with open(os.path.join(out, name), 'w', encoding='utf-8', newline='') as f:
                w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
        put([dict(r, label=key[r['id']]['reference']) for r in blind], 'good.csv')
        k = os.path.join(out, 'screening_KEY_do_not_send.csv')
        self.run_tool('validation/tools/score_screening.py', os.path.join(out, 'good.csv'), '--key', k, '--languages', 'Hindi', 'Romanised Nepali', check=0)
        put([dict(r, label='unsure') for r in blind], 'bad.csv')
        self.assertIn('BELOW', self.run_tool('validation/tools/score_screening.py', os.path.join(out, 'bad.csv'), '--key', k, '--languages', 'Hindi', check=1))

    def test_18_auxiliary_import_refuses_test_use_and_scores_only_after_labels(self):
        import common as C
        src = self.path('validation', 'auxiliary', 'source'); os.makedirs(src, exist_ok=True)
        cand = [dict(message_id='real_1', message_text_redacted='Your parcel is held, pay Rs 50 at the link now: [URL REDACTED]', language_variety='English', publisher_is_scam_label='1', public_source_reference='https://example.org/ds (row 1)', upstream_source_dataset='X', publisher_taxonomy_label='Courier Scam'),
                dict(message_id='real_2', message_text_redacted='See you at six, bring the notes.', language_variety='English', publisher_is_scam_label='0', public_source_reference='https://example.org/ds (row 2)', upstream_source_dataset='X', publisher_taxonomy_label='Legitimate'),
                dict(message_id='synth_3', message_text_redacted='synthetic row', language_variety='English', publisher_is_scam_label='1', public_source_reference='x', upstream_source_dataset='Y', publisher_taxonomy_label='Z')]
        cf = os.path.join(src, 'cand.csv'); write_plain = lambda p, rows: (lambda f: (lambda w: (w.writeheader(), w.writerows(rows)))(csv.DictWriter(f, fieldnames=list(rows[0]))))(open(p, 'w', encoding='utf-8', newline=''))
        write_plain(cf, cand); out = self.path('validation', 'auxiliary')
        o = self.run_tool('validation/tools/import_candidates.py', cf, '--out', out, check=0); self.assertIn('wrote 2 auxiliary rows (skipped 1)', o)
        rows = C.read_csv(os.path.join(out, 'aux_collect.csv')); self.assertTrue(all(r['source_type'] == 'unknown' and r['label_final'] == '' for r in rows))
        self.assertNotIn('Courier Scam', open(os.path.join(out, 'aux_collect.csv'), encoding='utf-8').read())          # publisher labels stay out of the shareable file
        self.assertIn('not eligible', self.run_tool('validation/tools/check_data.py', os.path.join(out, 'aux_collect.csv'), '--for-test', check=1))
        self.assertIn('REFUSED', self.run_tool('validation/tools/split.py', os.path.join(out, 'aux_collect.csv'), check=1))
        self.assertIn('REFUSED', self.run_tool('validation/tools/score_auxiliary.py', os.path.join(out, 'aux_collect.csv'), check=1))   # no human labels: no scoring
        lab = [dict(r, label_1=l, label_2=l, label_final=l) for r, l in zip(rows, ['scam', 'ok'])]; write_plain(os.path.join(out, 'aux_labelled.csv'), lab)
        o = self.run_tool('validation/tools/score_auxiliary.py', os.path.join(out, 'aux_labelled.csv'), '--publisher', os.path.join(out, 'publisher_labels_PRIVATE.csv'), check=0)
        self.assertIn('NOT headline', o); self.assertIn('disagrees with the adjudicated human label on 0 of 2', o)

    def test_19_tactic_scoring_refuses_missing_labels_and_validates_spans(self):
        from score_tactics import utf16_to_codepoint
        self.assertEqual(utf16_to_codepoint('😀ab', 2), 1)
        self.assertEqual(utf16_to_codepoint('😀ab', 3), 2)
        hdr = 'id,text,campaign,source_type,language,label_final,tactics_1,tactics_2,tactics_final,spans_1,spans_2,spans_final,span_reviewed\n'
        good = hdr + 't1,"Your account will be locked in 6 hours. Verify immediately",c1,public_verbatim,en,scam,urgency,urgency,urgency,urgency=locked in 6 hours,urgency=locked in 6 hours,urgency=locked in 6 hours,yes\n'
        good += 't2,"Never share your OTP with anyone.",c2,public_verbatim,en,ok,none,none,none,none,none,none,yes\n'
        gp = self.path('tactics_good.csv'); open(gp, 'w', encoding='utf-8').write(good)
        o = self.run_tool('validation/tools/score_tactics.py', gp, self.path('results', 'tactic_results.md'), check=0)
        self.assertIn('| urgency *', o); self.assertIn('End-to-end', o); self.assertIn('Benign false tactic rate', o); self.assertIn('Honest human-positive', o)
        bp = self.path('tactics_missing.csv'); open(bp, 'w', encoding='utf-8').write(good.replace(',none,none,none,none,none,none,yes\n', ',none,,none,none,none,none,yes\n', 1))
        self.assertIn('REFUSED', self.run_tool('validation/tools/score_tactics.py', bp, check=1))
        sp = self.path('tactics_badspan.csv'); open(sp, 'w', encoding='utf-8').write(good.replace('urgency=locked in 6 hours,urgency=locked in 6 hours,urgency=locked in 6 hours', 'urgency=not in text,urgency=not in text,urgency=not in text'))
        self.assertIn('quote not found verbatim', self.run_tool('validation/tools/score_tactics.py', sp, check=1))

    def test_20_blind_tactic_annotation_merge_and_validation(self):
        import common as C
        base = [
            dict(id='a1', text='Please pay this fee now to receive the parcel.', campaign='camp1', source_type='public_verbatim', language='en', label_final='scam'),
            dict(id='a2', text='Never share your OTP with anyone.', campaign='camp2', source_type='public_verbatim', language='en', label_final='ok'),
        ]
        bp = self.path('mini_sealed.csv'); C.write_csv(bp, base, list(base[0].keys()))
        outdir = self.path('review', 'tactics')
        self.run_tool('validation/tools/make_tactic_annotation.py', bp, '--out', outdir, '--span-min', '2', '--span-fraction', '0.25', check=0)
        a = C.read_csv(os.path.join(outdir, 'annotator_A.csv')); b = C.read_csv(os.path.join(outdir, 'annotator_B.csv'))
        self.assertEqual({r['id'] for r in a}, {'a1','a2'}); self.assertNotIn('label_final', a[0]); self.assertNotIn('campaign', a[0])
        for rows, who in ((a,'A'),(b,'B')):
            for r in rows:
                r['tactics_present'] = 'payment' if r['id']=='a1' else 'none'
                r['evidence_spans'] = 'payment=pay this fee' if r['id']=='a1' else 'none'
            C.write_csv(os.path.join(outdir, f'annotator_{who}.csv'), rows, list(rows[0].keys()))
        # Deliberately introduce an independent disagreement to exercise adjudication.
        b_a1 = next(r for r in b if r['id']=='a1')
        b_a1['tactics_present'] = 'payment;urgency'
        b_a1['evidence_spans'] = 'payment=pay this fee || urgency=now'
        C.write_csv(os.path.join(outdir, 'annotator_B.csv'), b, list(b[0].keys()))
        merged = os.path.join(outdir, 'merged_draft.csv')
        self.run_tool('validation/tools/merge_tactic_annotations.py', bp, os.path.join(outdir,'annotator_A.csv'), os.path.join(outdir,'annotator_B.csv'), '--out', merged, check=0)
        adjp = os.path.join(outdir, 'tactic_adjudication.csv'); adj=C.read_csv(adjp)
        self.assertTrue(adj, 'disagreement should create an adjudication row')
        for r in adj:
            r['tactics_final']='payment;urgency'
            r['spans_final']='payment=pay this fee || urgency=now'
        C.write_csv(adjp, adj, list(adj[0].keys()))
        final=os.path.join(outdir,'merged_final.csv')
        self.run_tool('validation/tools/merge_tactic_annotations.py', bp, os.path.join(outdir,'annotator_A.csv'), os.path.join(outdir,'annotator_B.csv'), '--out', final, '--adjudicated', adjp, check=0)
        self.run_tool('validation/tools/validate_tactic_annotations.py', final, '--base', bp, check=0)
        scored=self.run_tool('validation/tools/score_tactics.py', final, os.path.join(outdir,'scored.md'), check=0)
        self.assertIn('Benign false tactic rate', scored)

    def test_21_hypothesis_analysis_reports_separate_H5_decisions(self):
        rows=[]
        for i in range(100):
            y='scam' if i < 50 else 'ok'
            rule='1' if (i < 40 or 50 <= i < 52) else '0'
            rows.append(dict(id=f'x{i}',campaign=f'camp{i}',language='en',label_final=y,rules_pred=rule,rules_or_nb_pred=rule))
        src=self.path('results','final_predictions_fixture.csv'); C.write_csv(src,rows,list(rows[0].keys()))
        out=self.path('results','hypotheses_fixture.md')
        report=self.run_tool('validation/tools/hypothesis_analysis.py',src,'--out',out,'--draws','500','--seed','5',check=0)
        self.assertIn('H5a',report); self.assertIn('H5b',report); self.assertIn('H8',report)
        self.assertIn('90% central bootstrap interval',report)
        self.assertTrue(os.path.exists(out))

if __name__ == '__main__':
    unittest.main(verbosity=2, warnings='ignore')
