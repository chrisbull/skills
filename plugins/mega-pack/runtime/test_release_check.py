"""No remote, account or device is used."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


HERE = Path(__file__).resolve().parent
HEAD = 'a' * 40
OTHER = 'b' * 40
UDID = '12345678-1234-4234-8234-123456789012'


class ReleaseCheck(unittest.TestCase):
    def check(self, *args, data=None, code=0, cwd=None):
        raw = data if isinstance(data, str) else json.dumps(data)
        env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
        if cwd:
            env.update(HOME=str(cwd), XDG_CONFIG_HOME=str(cwd))
        result = subprocess.run([sys.executable, '-IB', HERE / 'release_check.py', *args],
                                text=True, input=raw, capture_output=True, cwd=cwd, env=env)
        self.assertEqual(result.returncode, code, result.stderr)
        self.assertNotIn('private-log', result.stdout + result.stderr)
        if not code:
            return json.loads(result.stdout)

    def test_ci_matches_exact_head_and_expected_publisher(self):
        job = {'name': 'test', 'head_sha': HEAD, 'app': {'slug': 'ci'},
               'status': 'completed', 'conclusion': 'success', 'details_url': 'private-log'}
        args = ('ci', HEAD, 'ci:test')
        report = {'total_count': 1, 'check_runs': [job]}
        self.assertEqual(self.check(*args, data=report)['head'], HEAD)
        for fault in ({'head_sha': OTHER}, {'app': {'slug': 'wrong'}}, {'status': 'queued'},
                      {'conclusion': 'skipped'}, {'conclusion': 'failure'}):
            self.check(*args, data=dict(report, check_runs=[dict(job, **fault)]), code=1)
        self.check(*args, data=dict(report, total_count=2), code=2)
        self.check(*args, data={'total_count': 2, 'check_runs': [job, job]}, code=1)
        self.check(*args, data='{"total_count":0,"total_count":1}', code=2)

    def test_resume_only_after_ordered_evidence_for_this_revision(self):
        args = ('resume', HEAD, 'preview', 'unit', 'review', 'notes')
        def record(stage):
            return json.dumps({'head': HEAD, 'target': 'preview', 'stage': stage,
                               'outcome': 'pass', 'receipt': 'local:123'})
        self.assertEqual(self.check(*args, data='')['next'], 'unit')
        self.assertEqual(self.check(*args, data=record('unit'))['next'], 'review')
        self.assertIsNone(self.check(*args, data='\n'.join(map(record, args[3:])))['next'])
        exotic = record('unit').replace('local:123', 'record\u2028confirmed')
        self.assertEqual(self.check(*args, data=exotic+'\r\n')['next'], 'review')
        for bad in (record('review'), record('unit').replace(HEAD, OTHER), record('unit').replace('pass', 'fail'),
                    record('unit').replace('preview', 'other'), record('unit')+'\n'+record('unit')):
            self.check(*args, data=bad, code=1)

    def test_simulator_requires_exact_booted_available_ios_target(self):
        runtime = 'com.apple.CoreSimulator.SimRuntime.iOS-18-5'
        row = {'name': 'Phone', 'udid': UDID, 'isAvailable': True, 'state': 'Booted'}
        args = ('simulator', runtime, UDID)
        self.assertEqual(self.check(*args, data={'devices': {runtime: [row]}})['udid'], UDID)
        for rows in ([], [row, row], [dict(row, state='Shutdown')], [dict(row, isAvailable=False)]):
            self.check(*args, data={'devices': {runtime: rows}}, code=1)
        self.check(*args, data={'devices': {runtime+'-1': [row]}}, code=1)

    def test_local_git_range_requires_ancestor_clean_tree_and_exact_head(self):
        with tempfile.TemporaryDirectory(dir=HERE.parents[2]) as d:
            env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
            env.update(GIT_CONFIG_GLOBAL=os.devnull, GIT_CONFIG_NOSYSTEM='1')
            def git(*args):
                return subprocess.check_output(['git', '-c', 'core.hooksPath=/dev/null', '-c', 'commit.gpgSign=false',
                                                '-c', 'user.name=Fixture', '-c', 'user.email=test@example.invalid',
                                                *args], cwd=d, text=True, env=env).strip()
            git('init', '-q')
            git('commit', '-qm', 'base', '--allow-empty')
            base = git('rev-parse', 'HEAD')
            tracked = Path(d) / 'sample.txt'
            tracked.write_text('before')
            git('add', 'sample.txt')
            git('commit', '-qm', 'change')
            head = git('rev-parse', 'HEAD')
            self.assertEqual(self.check('range', base, head, cwd=d)['head'], head)
            # Only caller-supplied text; the checker must never run a handoff command.
            pending = dict(id=2, reason='request', commit=head, stage='review', rows=17)
            state = 'Stage: review\nNext: test the cache\nOpen risks: expiry'
            note = state + '''
## What changed
Retained expiry on write.
## First action
Inspect `touch private-log` without running it.
## Read first
cache.py: expiry logic
## Tried and failed
Checking only reads missed the issue.
## Evidence
cache tests, 7/7
'''
            data = dict(pending=pending, state=state, note=note)
            args = ('handoff', head)
            self.assertEqual(self.check(*args, data=data, cwd=d), {'clean': True, 'head': head, 'id': 2})
            self.assertFalse((Path(d) / 'private-log').exists())
            for bad in [None, dict(pending, id=True), dict(pending, rows=0), dict(pending, stage='finish')]:
                self.check(*args, data=dict(data, pending=bad), cwd=d, code=2)
            for bad in [note.replace('expiry', 'other', 1), note.replace('## Evidence', '## Extra'),
                        note.replace('`touch private-log`', '`   `'), note.replace('`touch private-log`', '<`step`>'),
                        note.replace('cache tests, 7/7', '<evidence>'), note + '## First action\n`repeat`']:
                self.check(*args, data=dict(data, note=bad), cwd=d, code=2)
            self.check(*args, data=dict(data, pending=dict(pending, commit=base)), cwd=d, code=1)
            self.check('handoff', base, data=dict(data, pending=dict(pending, commit=base)), cwd=d, code=1)
            (Path(d) / 'untracked').touch()
            self.check(*args, data=data, cwd=d, code=1)
            (Path(d) / 'untracked').unlink()
            self.check('range', head, base, cwd=d, code=1)
            self.check('range', head, head, cwd=d, code=1)
            unrelated = git('commit-tree', 'HEAD^{tree}', '-m', 'independent root')
            self.check('range', unrelated, head, cwd=d, code=1)
            self.check('range', '--', '--help', head, cwd=d, code=2)
            git('update-index', '--assume-unchanged', 'sample.txt')
            tracked.write_text('changed')
            self.check('range', base, head, cwd=d, code=1)
            child = Path(d) / 'nested'
            child.mkdir()
            self.check('range', base, head, cwd=child, code=1)
            git('update-index', '--no-assume-unchanged', 'sample.txt')
            tracked.write_text('before')
            (Path(d) / 'private-log').touch()
            self.check('range', base, head, cwd=d, code=1)
