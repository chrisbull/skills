"""Exercise the receipt CLI in private, disposable projects under this checkout."""
import fcntl
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
CLI = PACK / 'toolkit' / 'hundredx' / 'receipts.py'
CHECK = PACK / 'runtime' / 'local_checks.py'
DECISION = ('decision', 'pivot', 'Static page', 'App shell', 'Faster first paint',
            'Dropped hydration', 'measured. load 230 ms vs 540 ms', 'keep')
START = ('proof', 'start', 'fix', 'edge', 'Ten is rejected', 'Accept ten')
BEFORE = ('proof', 'before', 'edge', 'fail', 'base', 'Ten rejected; nine still rejected')
DONE = ('proof', 'done', 'No independent review', 'Not checked on mobile')


class Receipts(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=PACK / 'tests')
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.file = self.project / '.megapack-100x-receipts.jsonl'

    def cli(self, *args, data='', code=0, tool=CLI):
        p = subprocess.run([sys.executable, '-IB', tool, *args], cwd=self.project, input=data,
                           capture_output=True, text=True, timeout=10)
        self.assertNotIn('Traceback', p.stderr)
        self.assertNotIn('private-example', p.stdout + p.stderr)
        self.assertEqual(p.returncode, code, p.stderr or p.stdout[:200])
        if code == 2:
            self.assertTrue(p.stderr)
            self.assertFalse(p.stdout)
        else:
            return json.loads(p.stdout)

    def test_read_only_until_valid_input_and_no_command_execution(self):
        self.assertEqual(self.cli('status')['decision_rows'], 0)
        self.assertEqual(self.cli('report')['events'], [])
        for row in [DECISION[:-1], ('decision', 'missing', *DECISION[2:]),
                    (*DECISION[:3], 'STATIC page', *DECISION[4:]), (*DECISION[:4], '', *DECISION[5:]),
                    (*DECISION[:-2], 'no prefix', 'open'), (*DECISION[:-2], 'guess.', 'open'),
                    (*DECISION[:-1], 'NaN'), (*DECISION[:-2], 'guess. x\ny', 'open'),
                    (*DECISION[:-2], 'inferred. ' + 'a' * 513, 'open'),
                    (*DECISION[:-2], 'measured. API_KEY=private-example', 'keep'),
                    (*START[:-1], 'Bearer private-example'), ('proof', 'pair', 'not-a-file')]:
            self.cli(*row, code=2)
        self.assertEqual(list(self.project.iterdir()), [])
        self.cli(*DECISION[:-2], 'guess. $(touch ran)', 'open')
        self.assertEqual(list(self.project.iterdir()), [self.file])
        self.assertEqual(stat.S_IMODE(self.file.stat().st_mode), 0o600)
        self.assertNotIn('events', self.cli('status'))
        row = self.cli('report')['events'][0]
        self.assertEqual([row[k] for k in ('stage', 'choice', 'alternate', 'rationale', 'change')], list(DECISION[1:6]))
        self.assertEqual(row['evidence'], 'guess. $(touch ran)')
        self.assertGreater(row['at'], 0)

    def test_rows_not_commands_or_screen_passes_and_done_is_final(self):
        self.cli(*DECISION)
        self.cli(*DECISION, code=2)
        self.cli(*START)
        self.cli('proof', 'drop', 'Cannot reproduce with owner inputs')
        self.cli('decision', 'ops', *DECISION[2:6], 'inferred. missing credentials', 'open')
        self.cli('decision', 'review', *DECISION[2:-1], '-2.5')
        polish = ('decision', 'polish', *DECISION[2:])
        self.cli(*polish)
        self.cli(*polish, '--screens', '1', '3', '5', '2', '1')
        self.cli(*polish, '--screens', '1', '2', '1', '0', '1')
        for invalid in [(*polish, '--screens', '1', '0', '1', '0', '0'),
                        (*polish, '--screens', '3', '0', '1', '0', '0'),
                        (*polish, '--screens', '2', '-1', '0', '0', '0'),
                        (*DECISION, '--screens', '2', '0', '0', '0', '0'),
                        (*polish[:-2], 'guess. unknown', 'keep', '--screens', '2', '0', '0', '0', '0')]:
            self.cli(*invalid, code=2)
        status = self.cli('status')
        self.assertEqual((status['decision_rows'], status['polish_rows'], status['reported_screen_passes']), (6, 3, 1))
        self.assertEqual(status['open_rows'], 1)
        self.assertEqual(self.cli('report')['events'][-1]['screens']['weak_after'], 1)
        self.cli('decision', 'done', *DECISION[2:-1], 'done')
        self.cli('decision', 'start', *DECISION[2:], code=2)
        self.assertTrue(self.cli('status')['decisions_closed'])

    def test_before_after_same_target_distinct_revisions_and_explicit_gaps(self):
        self.cli(*BEFORE, code=2)
        self.cli(*START)
        self.cli(*START, code=2)
        self.cli('proof', 'after', 'edge', 'pass', 'v1', 'Ten accepted', code=2)
        self.cli('proof', 'before', 'edge', 'pass', 'base', 'Did not reproduce', code=2)
        self.cli('proof', 'before', 'other', 'fail', 'base', 'Different bug', code=2)
        self.cli(*BEFORE)
        self.cli(*BEFORE, code=2)
        self.cli(*DONE, code=2)
        self.cli('proof', 'after', 'other', 'pass', 'v1', 'Unrelated', code=2)
        self.cli('proof', 'after', 'edge', 'pass', 'base', 'Same version', code=2)
        self.cli('proof', 'after', 'edge', 'pass', 'v1', BEFORE[-1], code=2)
        self.cli('proof', 'after', 'edge', 'fail', 'v1', 'Still wrong', code=1)
        self.cli('proof', 'after', 'edge', 'pass', 'v1', 'Reused version', code=2)
        result = self.cli('proof', 'after', 'edge', 'pass', 'v2', 'Ten accepted, nine rejected')
        self.assertEqual(result['proof']['status'], 'reported-pass')
        self.cli('proof', 'done', code=2)
        self.cli(*DONE)
        self.cli('proof', 'drop', 'rewrite history', code=2)
        self.cli(*START, code=2)
        report = self.cli('report')
        self.assertEqual(report['decision_rows'], 0)
        self.assertEqual(report['proof']['status'], 'reported-done')
        self.assertEqual(report['proof']['failed_attempts'], 1)
        self.assertEqual(report['events'][-1]['not_checked'], DONE[-1])
        self.assertEqual(report['events'][2]['observed'], 'Still wrong')
        self.assertIn('not authenticated', report['notice'])

    def test_feature_regression_blocks_done_until_a_fresh_pass(self):
        self.cli('proof', 'start', 'feature', 'csv', 'Download invoices', 'CSV includes a total')
        self.cli('proof', 'before', 'csv', 'fail', 'old', 'Download missing')
        self.cli('proof', 'after', 'csv', 'pass', 'new', 'Found total')
        self.cli('proof', 'after', 'csv', 'fail', 'review', 'Total missing for empty month', code=1)
        self.cli(*DONE, code=2)
        self.cli('proof', 'after', 'csv', 'pass', 'fixed', 'Total present even in empty month')
        self.assertEqual(self.cli(*DONE)['proof']['failed_attempts'], 1)

    def test_three_failures_stop_then_drop_preserves_attempts_and_reason(self):
        self.cli('proof', 'start', 'feature', *START[3:])
        self.cli(*BEFORE)
        for n in range(3):
            status = self.cli('proof', 'after', 'edge', 'fail', f'v{n}', 'Action still absent', code=1)
        self.assertEqual(status['proof']['status'], 'stop-and-drop')
        self.cli('proof', 'after', 'edge', 'pass', 'v4', 'Claimed fixed', code=2)
        self.cli(*DONE, code=2)
        self.cli('proof', 'drop', '  ', code=2)
        self.cli('proof', 'drop', 'Revisit the data boundary')
        self.cli('proof', 'after', 'edge', 'pass', 'v4', 'Claimed fixed', code=2)
        report = self.cli('report')
        self.assertEqual(report['proof']['status'], 'dropped')
        self.assertEqual(report['proof']['failed_attempts'], 3)
        self.assertEqual(report['events'][-1]['reason'], 'Revisit the data boundary')

    def test_real_local_checks_json_proves_format_not_origin(self):
        self.cli(*START)
        runner = self.project / 'fixture'
        runner.write_text(f'#!{sys.executable} -I\nimport json,sys\nlimit=int(sys.stdin.read())\n'
                          'print(json.dumps(dict(edge=10>=limit, neighbour=9<limit)))\n')
        runner.chmod(0o700)
        (self.project / 'old.txt').write_text('11')
        checks = ('proof', '--approved', runner, 'edge', 'old.txt', 'new.txt')
        (self.project / 'new.txt').write_text('9')
        bad = self.cli(*checks, code=1, tool=CHECK)
        (self.project / 'new.txt').write_text('10')
        good = self.cli(*checks, tool=CHECK)
        runner.unlink()  # Only the JSON is needed; never re-execute the adapter.
        for change in [dict(blocking=0), dict(target='unrelated'), dict(tests=True), dict(tests=1),
                       dict(before_failed=[]), dict(before_failed=['edge', 'neighbour']),
                       dict(after_failed=['edge']), dict(after_sha256=good['before_sha256']),
                       dict(before_sha256='x' * 64), dict(command='private-example'),
                       dict(blocking=True, after_failed=['a', 'b'])]:
            self.cli('proof', 'pair', data=json.dumps(good | change), code=2)
        self.cli('proof', 'pair', data='{"target":"edge",' + json.dumps(good)[1:], code=2)
        self.cli('proof', 'pair', data=' ' * 65537 + json.dumps(good), code=2)
        self.cli('proof', 'pair', data=json.dumps(bad), code=1)
        self.cli('proof', 'pair', data=json.dumps(bad), code=2)
        self.cli('proof', 'after', 'edge', 'pass', 'v2', 'Switched probe', code=2)
        for change in [dict(before_sha256='a' * 64), dict(tests=3)]:
            self.cli('proof', 'pair', data=json.dumps(good | change), code=2)
        self.cli('proof', 'pair', data=json.dumps(good))
        self.cli(*DONE)
        report = self.cli('report')
        self.assertEqual(report['proof']['failed_attempts'], 1)
        self.assertEqual(report['events'][1]['report'], bad)
        self.assertEqual(report['events'][2]['report'], good)

    def test_private_owned_state_no_links_locks_overwrites_or_bad_replay(self):
        target = self.project / 'unrelated'
        target.write_text('private-example')
        target.chmod(0o600)
        for link in (self.file.symlink_to, self.file.hardlink_to):
            link(target)
            self.cli(*DECISION, code=2)
            self.cli('report', code=2)
            self.file.unlink()
        self.assertEqual(target.read_text(), 'private-example')
        os.mkfifo(self.file, 0o600)
        self.cli(*DECISION, code=2)
        self.file.unlink()
        self.cli(*DECISION)
        initial = self.file.read_bytes()
        self.file.chmod(0o644)
        self.cli('report', code=2)
        self.cli(*START, code=2)
        self.file.chmod(0o600)
        with self.file.open('rb') as stream:
            fcntl.flock(stream, fcntl.LOCK_EX)
            self.cli(*START, code=2)
        self.assertEqual(self.file.read_bytes(), initial)
        self.cli(*START)
        self.assertTrue(self.file.read_bytes().startswith(initial))
        full = initial[:-1].ljust((1 << 20) - 1) + b'\n'
        self.file.write_bytes(full)
        self.assertEqual(self.cli('status')['decision_rows'], 1)
        self.cli(*START, code=2)
        self.assertEqual(self.file.read_bytes(), full)
        for data in [b'', b'{}\n', initial[:-1], initial * 2, b'{"private-example":1}\n',
                     b'{"op":"drop","reason":"test","at":1}\n', b' ' * (1 << 20) + b'\n']:
            self.file.write_bytes(data)
            self.cli('report', code=2)
            self.cli(*START, code=2)
            self.assertEqual(self.file.read_bytes(), data)


if __name__ == '__main__':
    unittest.main()
