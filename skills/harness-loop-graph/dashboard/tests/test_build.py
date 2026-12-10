"""Dashboard builder checks. Run: python3 -m unittest discover tests (from dashboard/)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
DASH = os.path.dirname(HERE)
BUILD = os.path.join(DASH, 'build.py')
FIXTURE = os.path.join(HERE, 'fixture')
EDGE = os.path.join(HERE, 'fixture_edge')
sys.path.insert(0, DASH)
import build  # noqa: E402


def run(*args, cwd=None):
    return subprocess.run([sys.executable, BUILD, *args], capture_output=True, text=True, cwd=cwd)


class FixtureTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.mkdtemp()
        cls.json_path = os.path.join(cls.tmp, 'x.json')
        cls.proc = run('--root', FIXTURE, '--json', cls.json_path)
        with open(cls.json_path, encoding='utf-8') as f:
            cls.text = f.read()
        cls.d = json.loads(cls.text)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.tmp)

    def test_exit_zero(self):
        self.assertEqual(self.proc.returncode, 0, self.proc.stderr)

    def test_top_level_counts(self):
        d = self.d
        self.assertEqual(d['schema'], 1)
        self.assertEqual(len(d['repos']), 3)
        self.assertEqual(len(d['features']), 4)
        self.assertEqual(len(d['sessions']), 8)
        self.assertEqual(len(d['tasks']), 3)
        self.assertEqual(len(d['evidence']), 15)
        self.assertEqual(d['warnings'], [])

    def test_decisions_merged(self):
        ds = self.d['decisions']
        self.assertEqual(len(ds), 5)
        self.assertEqual(sum(len(x['refs']) for x in ds), 8)
        # English header "D-0002 · date · T-001/N2 · T2": title from Decision:, feature from the task
        d2 = next(x for x in ds if x['title'].startswith('validate coupons'))
        self.assertEqual((d2['scope'], d2['tier'], d2['deciders']), ('checkout-v2', 'T2', ['agent', 'reviewer']))

    def test_approvals_merged(self):
        a = self.d['approvals']
        self.assertEqual(len(a), 6)
        self.assertEqual(sum(len(x['refs']) for x in a), 7)  # api and web both copy A-0001
        self.assertEqual(sum(x['status'] == 'pending' for x in a), 2)
        self.assertTrue(all(x['status_source'] == 'field' and x['feature'] == 'checkout-v2' for x in a))
        self.assertTrue(any(x['title'].startswith('run migration 0042') and x['recommend'].startswith('approve') for x in a))

    def test_runs_per_repo(self):
        by = {t['repo']: t for t in self.d['tasks']}
        count = lambda repo, kind: sum(r['kind'] == kind for r in by[repo]['runs'])
        self.assertEqual([count(r, 'attempt') for r in ('api', 'web', 'jobs')], [4, 3, 2])
        self.assertEqual([count(r, 'review') for r in ('api', 'web', 'jobs')], [2, 1, 1])
        # "### N1 · attempt 1" and "### N2 · attempt 1" are different attempts
        self.assertEqual([(r['node'], r['n']) for r in by['web']['runs'] if r['kind'] == 'attempt'], [('N1', 1), ('N2', 1), ('N2', 2)])
        self.assertEqual(by['api']['runs'][-1]['verdict'], 'approve')
        for t in self.d['tasks']:
            self.assertGreaterEqual(len(t['unverified']), 2, t['repo'])
            self.assertEqual(t['feature'], 'checkout-v2')
        self.assertEqual([(u['id'], u['status']) for u in by['jobs']['unverified']], [('R1', 'open'), ('R2', 'accepted')])
        self.assertTrue(by['jobs']['done'])

    def test_no_secrets_no_input(self):
        self.assertNotIn('SECRET_CANARY', self.text)
        self.assertNotIn('"command"', self.text)  # trace input objects never leave read_traces (graph.md has its own 'input' column)
        baseline = next(r for r in self.d['repos'] if r['id'] == 'api')['baseline']['raw']
        self.assertIn('token: ‹가림›', baseline)

    def test_html_embed(self):
        tpl = os.path.join(self.tmp, 'template.html')
        with open(tpl, 'w') as f:
            f.write('<script id="harness-data" type="application/json">/*__DATA__*/</script>')
        html = build.to_html({'x': '</script><b>'}, tpl)
        self.assertNotIn('</script><b>', html)
        self.assertIn('<\\/script>', html)
        html = build.to_html(self.d, tpl)
        self.assertNotIn('SECRET_CANARY', html)
        blob = re.search(r'json">(.*)</script>', html, re.S).group(1)
        self.assertEqual(json.loads(blob)['schema'], 1)


class EdgeTest(unittest.TestCase):
    def test_messy_input_never_fails(self):
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'e.json')
            p = run('--root', EDGE, '--json', out)
            self.assertEqual(p.returncode, 0, p.stderr)
            with open(out) as f:
                d = json.load(f)
            self.assertGreaterEqual(len(d['warnings']), 1)
            self.assertTrue(any('못 읽은 줄' in w['msg'] for w in d['warnings']))
            self.assertEqual(len(d['repos']), 2)

    def test_missing_root(self):
        d = build.build(['/nonexistent/hd-root'])
        self.assertTrue(d['warnings'])


class SecurityTest(unittest.TestCase):
    def test_allowlist_symlinks_and_secrets(self):
        with tempfile.TemporaryDirectory() as tmp:
            outside = os.path.join(tmp, 'outside.md')
            with open(outside, 'w') as f:
                f.write('## D-0001 · 2026-01-01 · LEAK_VIA_SYMLINK\n')
            a = os.path.join(tmp, 'root', 'repo', '.agent')
            os.makedirs(os.path.join(a, 'evidence', 'T-001'))
            os.makedirs(os.path.join(tmp, 'root', 'repo', 'config'))
            os.symlink(outside, os.path.join(a, 'DECISIONS.md'))
            os.symlink(outside, os.path.join(a, 'evidence', 'T-001', 'link.md'))
            for rel in ('.env', '.env.local', 'server.key', 'README.md'):
                with open(os.path.join(a, rel), 'w') as f:
                    f.write('LEAK_FORBIDDEN_FILE\n')
            with open(os.path.join(tmp, 'root', 'repo', 'config', 'production.json'), 'w') as f:
                f.write('{"k": "LEAK_FORBIDDEN_FILE"}')
            with open(os.path.join(a, 'LESSONS.md'), 'w') as f:
                f.write('L-0001 key sk-abcdefghijklmnop AKIAABCDEFGHIJKLMNOP password=hunter2\n'
                        '-----BEGIN RSA PRIVATE KEY-----\nMIIBOgIB\n-----END RSA PRIVATE KEY-----\n')
            text = json.dumps(build.build([os.path.join(tmp, 'root')]), ensure_ascii=False)
            for leak in ('LEAK_VIA_SYMLINK', 'LEAK_FORBIDDEN_FILE', 'sk-abcdef', 'AKIAABCD', 'hunter2', 'MIIBOgIB'):
                self.assertNotIn(leak, text)
            self.assertIn('‹가림›', text)
            self.assertNotIn('link.md', text)

    def test_safe_path_allowlist(self):
        a = os.path.join(FIXTURE, 'web', '.agent')
        self.assertIsNotNone(build.safe_path(a, 'SESSIONS.md'))
        self.assertIsNotNone(build.safe_path(a, 'tasks/T-001/runs.md'))
        for rel in ('README.md', '../SESSIONS.md', 'tasks/../../x.md', '.env', 'bin/trace.sh'):
            self.assertIsNone(build.safe_path(a, rel), rel)


class CliTest(unittest.TestCase):
    def test_stdlib_only(self):
        with open(BUILD) as f:
            mods = {re.match(r'(?:from|import) (\w+)', l).group(1) for l in f if re.match(r'^(import|from) ', l)}
        self.assertLessEqual(mods, {'argparse', 'json', 'os', 're', 'sys', 'collections', 'datetime', 'urllib'})

    def test_out_needs_template_json_does_not(self):
        with tempfile.TemporaryDirectory() as tmp:
            shutil.copy(BUILD, tmp)  # copy has no template.html beside it
            script = os.path.join(tmp, 'build.py')
            j = os.path.join(tmp, 'a.json')
            p = subprocess.run([sys.executable, script, '--root', FIXTURE, '--json', j], capture_output=True, text=True)
            self.assertEqual(p.returncode, 0, p.stderr)
            p = subprocess.run([sys.executable, script, '--root', FIXTURE, '--out', os.path.join(tmp, 'a.html')],
                               capture_output=True, text=True)
            self.assertNotEqual(p.returncode, 0)
            self.assertIn('template.html', p.stderr)

    def test_out_required_without_default(self):
        p = run('--root', FIXTURE)  # fixture root has no .agent/ of its own
        self.assertNotEqual(p.returncode, 0)
        self.assertIn('--out', p.stderr)


if __name__ == '__main__':
    unittest.main()


class ThumbTest(unittest.TestCase):
    @unittest.skipUnless(shutil.which('sips'), 'sips (macOS) only')
    def test_image_gets_data_uri_others_untouched(self):
        import base64
        png = base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAIAAAACCAIAAAD91JpzAAAAEklEQVR4nGP4z8DAwMDAwMAAAA0CAQAjS0YbAAAAAElFTkSuQmCC')
        with tempfile.TemporaryDirectory() as tmp:
            img = os.path.join(tmp, 'a b.png')
            with open(img, 'wb') as f:
                f.write(png)
            data = {'evidence': [{'kind': 'image', 'ext': 'png', 'href': build.href(img)},
                                 {'kind': 'log', 'ext': 'log', 'href': build.href(img)}]}
            self.assertEqual(build.add_thumbs(data), 1)
            self.assertTrue(data['evidence'][0]['thumb'].startswith('data:image/jpeg;base64,'))
            self.assertNotIn('thumb', data['evidence'][1])


class StageGuessTest(unittest.TestCase):
    def test_master_never_guessed_and_dev_hash_counts(self):
        d = build.build([os.path.join(FIXTURE, r) for r in ('api', 'web', 'jobs')])
        st = {(x['repo'], x['feature']): (x['stage'], x['stage_source']) for x in d['sessions']}
        self.assertNotIn('master', [v[0] for v in st.values()])  # "master merged into the branch" is not master
        self.assertEqual(st[('web', 'search-tune')], (None, None))
        self.assertEqual(st[('api', 'auth-refresh')], ('dev', 'keyword'))  # "dev 5f54941 · Deploy Dev success"
        self.assertEqual(st[('jobs', 'search-tune')], ('dev', 'keyword'))



class NewFormatTest(unittest.TestCase):
    """한국어 기록 형식이면 추정 없이 필드에서 읽는다."""
    FILES = {
        'SESSIONS.md': '| 기능 | 브랜치 | dispatch id | workspace | 단계 | 남은 확인 | 상태 |\n'
                       '|---|---|---|---|---|---|---|\n'
                       '| feat-x | feat/x | ctx_aaaaaaaaaaaa | /abs | master | 실기기 1 | 반영 끝 |\n',
        'DECISIONS.md': '## D-0001 · 2026-12-09 · feat-x · T2\n결정: 공용 타입은 레포 로컬에 둔다\n결정자: user\n',
        'APPROVALS.md': '## A-0001 · 2026-12-09 · feat-x · T3\n상태: approved (2026-12-10)\n요청: 운영 배포\n\n'
                        '## A-0002 · 2026-12-09 · feat-x · T3\n상태: pending\n요청: 키 발급\n',
        'tasks/T-001/contract.md': '# T-001 feat-x\ngoal: g\nundo_tier: T2\nunverified:\n'
                                   '- R1 · 통합 테스트 · 확인 방법: Colima · 상태: 미확인\n'
                                   '- R2 · 실기기 · 확인 방법: dev 빌드 · 상태: 확인됨 (2026-12-08)\n',
        'tasks/T-001/runs.md': '## attempt 1 · 2026-12-07 · ctx_bbbbbbbbbbbb\n변경: c\nEXPECTED: e\nSAW: unit 10 통과\n'
                               '증거: evidence/T-001/unit-a1.txt\n\n## review 1 · 2026-12-07\n판정: changes\n지적: blocker 1\n',
    }

    def test_fields_win_over_guessing(self):
        with tempfile.TemporaryDirectory() as tmp:
            for rel, text in self.FILES.items():
                p = os.path.join(tmp, 'repo', '.agent', rel)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                with open(p, 'w', encoding='utf-8') as f:
                    f.write(text)
            d = build.build([tmp])
        s = d['sessions'][0]
        self.assertEqual((s['stage'], s['stage_source'], s['open_mentions']), ('master', 'column', 1))
        dec = d['decisions'][0]
        self.assertEqual((dec['tier'], dec['deciders'], dec['scope']), ('T2', ['user'], 'feat-x'))
        ap = {a['id']: a for a in d['approvals']}
        self.assertEqual({k: (a['status'], a['status_source'], a['tier'], a['date']) for k, a in ap.items()},
                         {'A-0001': ('approved', 'field', 'T3', '2026-12-09'), 'A-0002': ('pending', 'field', 'T3', '2026-12-09')})
        t = d['tasks'][0]
        self.assertEqual([(u['id'], u['status']) for u in t['unverified']], [('R1', 'open'), ('R2', 'verified')])
        att, rev = sorted(t['runs'], key=lambda r: r['kind'])
        self.assertEqual((att['expected'], att['worker'], att['evidence'], att['metrics']),
                         ('e', 'ctx_bbbbbbbbbbbb', ['evidence/T-001/unit-a1.txt'], {'unit': 10}))
        self.assertEqual(rev['verdict'], 'changes')
        self.assertFalse([w for w in d['warnings'] if 'APPROVALS' in w['file']])
