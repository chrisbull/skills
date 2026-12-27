"""Exercise the local control CLI in private synthetic projects, without a live host."""
import fcntl
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
HX = PACK / 'toolkit' / 'hundredx'
END = 1893456000
UNTIL = '2030-01-01T02:00:00+02:00'
REV = 'a' * 40
# Control time only in tests, never by a flag or environment variable in the tool.
CLOCK = '''import runpy, sys, time
samples = [float(item) for item in sys.argv[1].split(',')]
time.time = lambda: samples.pop(0) if len(samples) > 1 else samples[0]
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")'''


class Control(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=PACK / 'tests')
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.state = self.project / '.megapack-100x-control.json'
        self.now = END - 3600

    def cli(self, *args, ok=True, journal=False):
        tool = HX / ('run.py' if journal else 'control.py')
        result = subprocess.run([sys.executable, '-IB', '-c', CLOCK, str(self.now), tool, *args],
                                cwd=self.project, capture_output=True, text=True, timeout=10)
        self.assertNotIn('Traceback', result.stderr)
        self.assertNotIn('private-example', result.stdout + result.stderr)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr or result.stdout)
        if ok:
            return json.loads(result.stdout)
        self.assertTrue(result.stderr)
        self.assertFalse(result.stdout)

    def test_settings_are_local_typed_and_read_only_by_default(self):
        self.assertEqual(self.cli('config', 'get', 'review.rounds'), 2)
        self.assertIsNone(self.cli('clock')['remaining_seconds'])
        self.assertTrue(self.cli('config', 'validate')['valid'])
        self.assertFalse(list(self.project.iterdir()))
        self.cli('config', 'set', 'review.enabled', 'false')
        self.assertIs(self.cli('config', 'print')['review.enabled'], False)
        self.assertEqual(self.cli('review')['decision'], 'disabled')
        self.cli('config', 'unset', 'review.enabled')
        self.assertIs(self.cli('config', 'get', 'review.enabled'), True)
        self.cli('config', 'set', 'subagents.atOnce', '5')
        self.assertEqual(self.cli('helpers', '2')['child_limit'], 2)
        self.assertEqual(self.cli('helpers', '0')['child_limit'], 0)
        self.assertEqual(self.cli('review')['decision'], 'budget')
        self.assertEqual(self.state.stat().st_mode & 0o777, 0o600)
        before = self.state.read_bytes()
        for key, value in [('review.enabled', '1'), ('review.rounds', '0'), ('review.rounds', '999'),
                           ('review.command', 'private-example'), ('helper.ceiling', '9'),
                           ('context.handoffAfter', '-1'), ('context.handoffAt', '20%'),
                           ('review.timeoutMinutes', '1.5'), ('subagents.atOnce', '5 --global')]:
            self.cli('config', 'set', key, value, ok=False)
        self.cli('helpers', '1e3', ok=False)
        self.assertEqual(self.state.read_bytes(), before)

    def test_exact_target_and_separate_effort_and_context(self):
        model = 'vendor/alpha.2-fast:beta+1@v2'
        self.cli('config', 'set', 'review.target', 'cursor', model, 'high', '300000')
        self.assertEqual(self.cli('config', 'get', 'review.target'),
                         dict(provider='cursor', model=model, effort='high', context=300000))
        for target in [('app', 'a;touch private-example', 'high', '300000'),
                       ('-app', 'a', 'high', '300000'), ('app', 'a\n', 'high', '1'),
                       ('app', 'a', 'huge', '1'), ('app', 'a', '0', '1'),
                       ('app', 'a', '2', '1m'), ('app', 'a', '2', '1000000'),
                       ('Cursor', 'a', 'max', '200000'), ('app', 'a', '1')]:
            self.cli('config', 'set', 'overnight.target', *target, ok=False)
        self.cli('config', 'set', 'overnight.target', 'app', 'a', '2', '200000')
        self.assertEqual(self.cli('config', 'get', 'overnight.target')['effort'], 2)
        self.assertEqual(list(self.project.iterdir()), [self.state])

    def test_review_replays_only_supplied_results_and_skips_one_lens(self):
        self.assertEqual(self.cli('review')['lens'], 'ship')
        self.assertEqual(self.cli('review', 'clean')['decision'], 'complete')
        self.assertEqual(self.cli('review', 'findings')['lens'], 'ship')
        self.cli('review', 'clean', 'findings', ok=False)
        self.cli('config', 'set', 'review.rounds', '5')
        before = self.state.read_bytes()
        self.assertEqual(self.cli('review', 'findings')['lens'], 'code')
        self.assertEqual(self.cli('review', 'clean')['lens'], 'ui')
        self.assertEqual(self.cli('review', 'clean', 'findings')['lens'], 'ui')
        self.assertEqual(self.cli('review', 'clean', 'clean')['lens'], 'ship')
        self.assertEqual(self.cli('review', 'clean', 'clean', 'findings')['decision'], 'complete')
        self.cli('review', 'timeout', ok=False)
        self.assertEqual(self.state.read_bytes(), before)
        self.cli('config', 'set', 'review.timeoutMinutes', '10')
        self.assertEqual(self.cli('review')['decision'], 'insufficient-time')

    def test_normal_deadline_preserves_final_fifth_and_minimum_review(self):
        for end in ('2030-01-01T00:00', '2030-01-01T00:00+00:60', 'yesterday', '2029-12-31T23:00Z'):
            self.cli('clock', 'set', 'normal', end, ok=False)
        self.assertFalse(self.state.exists())
        self.cli('clock', 'set', 'normal', UNTIL)
        self.assertEqual(self.cli('clock')['remaining_seconds'], 3600)
        self.assertEqual(self.cli('review')['seconds'], 1200)
        self.now = END - 1620
        self.assertEqual(self.cli('review')['seconds'], 900)
        self.now += 0.1
        self.assertEqual(self.cli('review')['decision'], 'insufficient-time')
        self.now = END - 720
        self.assertTrue(self.cli('clock')['final_fifth'])
        self.assertEqual(self.cli('clock')['review_seconds'], 0)
        self.now = END + 30
        self.assertTrue(self.cli('clock')['expired'])
        self.assertEqual(self.cli('review')['decision'], 'expired')
        self.assertEqual(self.cli('clock')['remaining_seconds'], 0)
        self.cli('clock', 'set', 'fill', '2031-01-01T01:00Z', ok=False)

    def test_clock_expiring_during_set_does_not_create_an_immutable_deadline(self):
        self.now = f'{END - 0.01},{END + 0.01}'
        self.cli('clock', 'set', 'normal', UNTIL, ok=False)
        self.assertFalse(list(self.project.iterdir()))

    def test_deadline_rechecked_before_replacement_only_when_creating_clock(self):
        self.cli('config', 'set', 'review.rounds', '3')
        before = self.state.read_bytes()
        self.now = f'{END - 0.03},{END - 0.02},{END + 0.01}'
        self.cli('clock', 'set', 'fill', UNTIL, ok=False)
        self.assertEqual(self.state.read_bytes(), before)
        self.assertEqual(list(self.project.iterdir()), [self.state])
        self.now = END - 60
        self.cli('clock', 'set', 'fill', UNTIL)
        self.now = END + 1
        self.cli('config', 'set', 'review.rounds', '4')
        self.assertEqual(self.cli('config', 'get', 'review.rounds'), 4)
        self.assertTrue(self.cli('clock')['expired'])

    def test_fill_budget_before_final_fifth_requires_a_working_version(self):
        self.now = END - 7200
        self.cli('clock', 'set', 'fill', UNTIL)
        self.now = END - 1500
        result = self.cli('review')
        self.assertEqual(result['decision'], 'insufficient-time')
        self.assertEqual(result['seconds'], 60)
        working = self.cli('review', '--working')
        self.assertEqual(working['decision'], 'budget')
        self.assertEqual(working['seconds'], 1200)

    def test_pending_does_not_hide_bad_or_excess_review_history(self):
        self.cli('handoff', 'request')
        self.cli('handoff', 'check', REV, 'review', '1')
        before = self.state.read_bytes()
        self.cli('review', 'timeout', ok=False)
        self.cli('review', 'clean', 'findings', ok=False)
        self.assertEqual(self.cli('review', 'clean')['decision'], 'pending')
        self.assertEqual(self.state.read_bytes(), before)

    def test_fill_protects_five_minutes_and_flags_missing_working_version(self):
        self.now = END - 7200
        self.cli('clock', 'set', 'fill', UNTIL)
        self.now = END - 1200
        self.assertEqual(self.cli('review')['decision'], 'wrap-up')
        self.assertEqual(self.cli('review', '--working')['seconds'], 900)
        self.now += 1
        self.assertEqual(self.cli('review', '--working')['decision'], 'insufficient-time')
        self.now = END - 300
        self.assertEqual(self.cli('clock')['review_seconds'], 0)

    def test_handoff_counts_distinct_boundaries_and_consumes_once(self):
        self.cli('config', 'set', 'context.handoffAfter', '2')
        check = ('handoff', 'check', REV, 'review')
        self.assertEqual(self.cli(*check, '1')['count'], 1)
        self.assertIsNone(self.cli(*check, '1')['pending'])
        second = self.cli(*check, '2')
        self.assertEqual(second['pending']['reason'], 'boundaries')
        self.assertEqual(self.cli('review')['decision'], 'pending')
        self.cli('handoff', 'clear', ok=False)
        self.cli('handoff', 'resume', '1', REV, ok=False)
        self.assertEqual(self.cli(*check, '3'), second)
        resumed = self.cli('handoff', 'resume', '2', 'b' * 40)
        self.assertTrue(resumed['stale'])
        self.assertEqual(resumed['count'], 0)
        self.assertIsNone(self.cli('handoff', 'resume', '2', REV)['resumed'])
        self.assertEqual(self.cli(*check, '2')['count'], 0)
        self.assertEqual(self.cli(*check, '3')['count'], 1)
        self.assertEqual(self.cli(*check, '1')['count'], 1)
        self.cli('handoff', 'check', REV, 'ship', '2', ok=False)
        self.assertEqual(self.cli('handoff', 'check', REV, 'ship', '3')['pending']['id'], 4)

    def test_request_clear_and_observed_tokens_have_no_journal_side_effect(self):
        self.cli('init', 'A synthetic run', journal=True)
        self.cli('handoff', 'Inspect the next stage', journal=True)
        journal = self.project / '.megapack-100x.jsonl'
        before = journal.read_bytes()
        self.cli('config', 'set', 'context.handoffAt', '300000')
        self.assertTrue(self.cli('handoff', 'request')['requested'])
        self.assertFalse(self.cli('handoff', 'clear')['requested'])
        check = ('handoff', 'check', REV, 'core', '1')
        for invalid in [('abc', 'core', '1'), (REV, 'finish', '1'), (REV, 'core', '-1'),
                        (REV, 'core', '1', '80%')]:
            self.cli('handoff', 'check', *invalid, ok=False)
        self.assertIsNone(self.cli(*check)['pending'])
        self.assertIsNone(self.cli(*check, '299999')['pending'])
        self.assertEqual(self.cli(*check, '300000')['pending']['reason'], 'tokens')
        self.cli('handoff', 'resume', '1', REV)
        self.cli('handoff', 'request')
        self.assertIsNone(self.cli('handoff', 'status')['pending'])
        self.assertEqual(self.cli('handoff', 'check', REV, 'build', '2')['pending']['reason'], 'request')
        self.assertEqual(journal.read_bytes(), before)

    def test_atomic_replacement_and_busy_or_invalid_state(self):
        self.cli('config', 'set', 'review.rounds', '3')
        with self.state.open() as original:
            self.cli('config', 'set', 'review.rounds', '4')
            self.assertNotEqual(original.read(), self.state.read_text())
        raw = self.state.read_text()
        folder = os.open(self.project, os.O_RDONLY | os.O_DIRECTORY)
        try:
            fcntl.flock(folder, fcntl.LOCK_EX)
            self.cli('config', 'unset', 'review.rounds', ok=False)
        finally:
            os.close(folder)
        self.assertEqual(self.state.read_text(), raw)
        self.state.chmod(0o644)
        self.cli('config', 'print', ok=False)
        self.state.chmod(0o600)
        self.state.write_text('{"version":1,' + raw[1:])
        self.cli('config', 'validate', ok=False)
        bad = json.loads(raw)
        bad['settings']['review.rounds'] = [True]
        self.state.write_text(json.dumps(bad))
        self.cli('config', 'validate', ok=False)
        self.assertEqual(list(self.project.iterdir()), [self.state])

    def test_refuses_links_malformed_or_large_state_without_replacing_it(self):
        self.cli('config', 'set', 'review.rounds', '3')
        other = self.project / 'fixture'
        self.state.rename(other)
        self.state.symlink_to(other)
        self.cli('config', 'set', 'review.rounds', '4', ok=False)
        self.assertTrue(self.state.is_symlink())
        self.state.unlink()
        os.link(other, self.state)
        self.cli('config', 'validate', ok=False)
        self.state.unlink()
        self.state.touch(mode=0o600)
        for raw in ('{', '[]', '{"private-example":1}', '{"x":1,"x":2}', ' ' * 300000):
            self.state.write_text(raw)
            self.cli('config', 'set', 'review.enabled', 'true', ok=False)
            self.assertEqual(self.state.read_text(), raw)


if __name__ == '__main__':
    unittest.main()
