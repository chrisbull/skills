"""Exercise the production adapter boundary without running supplied source or a service."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


CHECK = Path(__file__).resolve().with_name('local_checks.py')
ADAPTER = '''import json, pathlib, sys
raw = sys.stdin.buffer.read()
p = pathlib.Path('started')
assert not p.exists()
p.touch()
if raw == b'error':
    print('not for the report', file=sys.stderr)
    sys.exit(1)
if raw == b'duplicate':
    print('{"edge": false, "edge": true, "nearby": true}')
    sys.exit(0)
if raw == b'broken':
    print('{"edge": null, "nearby": true}')
    sys.exit(0)
rule = json.loads(raw)
limit = rule['limit']
results = {'edge': 10 >= limit, 'nearby': 9 < limit}
if 'drop' in rule: del results['nearby']
if 'extra' in rule: results['extra'] = True
print(json.dumps(results))
'''


class Probes(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.cwd = Path(temp.name).resolve()
        self.runner = self.cwd / 'fixture'
        self.runner.write_text(f'#!{sys.executable} -I\n' + ADAPTER, encoding='utf-8')
        self.runner.chmod(0o700)
        self.old = self.cwd / 'old.json'
        self.new = self.cwd / 'new.json'
        self.old.write_bytes(b'{"limit":11}')
        self.new.write_bytes(b'{"limit":10}')

    def cli(self, *args, code=0):
        result = subprocess.run([sys.executable, '-IB', CHECK, *args], cwd=self.cwd,
                                capture_output=True, text=True, timeout=12)
        self.assertEqual(result.returncode, code, (result.stdout[:300], result.stderr[:300]))
        self.assertNotIn('not for the report', result.stderr + result.stdout)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(set(self.cwd.iterdir()), {self.runner, self.old, self.new})
        if code == 2:
            self.assertEqual(result.stdout, '')
        else:
            return json.loads(result.stdout)

    def proof(self, **kwargs):
        return self.cli('proof', '--approved', self.runner, 'edge', 'old.json', 'new.json', **kwargs)

    def test_identical_probe_fails_on_old_code_and_passes_both_checks_on_new(self):
        report = self.proof()
        self.assertEqual(report['before_failed'], ['edge'])
        self.assertEqual(report['after_failed'], [])
        self.assertEqual(report['tests'], 2)
        self.assertEqual(report['after_sha256'], hashlib.sha256(self.new.read_bytes()).hexdigest())
        self.assertNotEqual(report['before_sha256'], report['after_sha256'])
        self.assertFalse(report['blocking'])

    def test_wrong_failure_new_failure_or_still_broken_is_not_a_fix(self):
        self.old.write_bytes(b'{"limit":9}')
        self.assertTrue(self.proof(code=1)['blocking'])
        self.old.write_bytes(b'{"limit":11}')
        for target in (9, 12):
            self.new.write_text(json.dumps(dict(limit=target)))
            self.assertTrue(self.proof(code=1)['after_failed'])
        self.new.write_bytes(self.old.read_bytes())
        self.proof(code=2)

    def test_probe_requires_same_suite_real_booleans_and_a_named_neighbour(self):
        for body in (b'error', b'broken', b'duplicate', b'{"limit":10,"drop":1}', b'{"limit":10,"extra":1}'):
            self.new.write_bytes(body)
            self.proof(code=2)
        self.new.write_bytes(b'{"limit":10}')
        self.cli('proof','--approved',self.runner,'other','old.json','new.json',code=2)

    def test_mutations_are_independent_and_survivors_block(self):
        before = self.new.read_bytes()
        args = ['mutate','--approved',self.runner,'new.json','--replace','10','11','--replace','10','9']
        result = self.cli(*args)
        self.assertEqual(result['killed'], 2)
        self.assertEqual([m['failed'] for m in result['mutations']], [['edge'], ['nearby']])
        result = self.cli(*args,'--replace','10','10.0',code=1)
        self.assertEqual(result['survived'], 1)
        self.assertEqual(result['killed'], 2)
        self.assertEqual(self.new.read_bytes(), before)
        self.assertTrue(self.cli('mutate','--approved',self.runner,'old.json','--replace','11','9',code=1)['baseline_failed'])

    def test_refuse_ambiguous_mutations_and_inconclusive_adapters(self):
        args = ['mutate','--approved',self.runner,'new.json']
        for change in [[], ['--replace','1','1'], ['--replace','"','x'], ['--replace','abc','def'],
                       ['--replace','10','11'] * 2, ['--replace','10','bad'], ['--replace','10','0,"extra":1']]:
            self.cli(*args,*change,code=2)

    def test_non_ascii_whitespace_is_not_a_valid_mutant(self):
        self.new.write_bytes(b'x')
        self.runner.write_text(f'#!{sys.executable} -I\nimport sys,json\n'
                               'print(json.dumps(dict(edge=bool(sys.stdin.read().strip()),nearby=True)))\n')
        self.cli('mutate','--approved',self.runner,'new.json','--replace','x','\u00a0',code=2)

    def test_approval_flag_cannot_be_abbreviated(self):
        self.runner.write_text('#!/bin/sh\ntouch "' + str(self.cwd / 'invoked') + '"\nexit 1\n')
        for task, args in [('proof', ['edge','old.json','new.json']),
                           ('mutate', ['new.json','--replace','10','11'])]:
            for flag in ('--a', '--approve'):
                with self.subTest(task=task, flag=flag):
                    self.cli(task, flag, self.runner, *args, code=2)
                    self.assertFalse((self.cwd / 'invoked').exists())

    def test_no_opt_in_no_invocation_and_no_reading_ambiguous_paths(self):
        self.runner.write_text('#!/bin/sh\ntouch "' + str(self.cwd / 'should-not-run') + '"\nexit 1\n')
        self.cli('proof',self.runner,'edge','old.json','new.json',code=2)
        self.cli('mutate','--approved','fixture','new.json','--replace','10','9',code=2)
        for name in ['../outside','/dev/null','.env','secrets.env','nested/file']:
            self.cli('proof','--approved',self.runner,'edge',name,'new.json',code=2)
        self.new.unlink()
        self.new.symlink_to(self.old)
        self.proof(code=2)
        self.new.unlink()
        self.new.write_bytes(b'0' * (2**20 + 1))
        self.proof(code=2)
