"""Real local CLIs in private worktree fixtures; no host tasks, children or services."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
HX = PACK / 'toolkit' / 'hundredx'
UNTIL = '2030-01-01T02:00:00+02:00'
END = 1893456000
CLOCK = '''import runpy, sys, time
now = int(sys.argv[1])
time.time = lambda: now
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name='__main__')'''
RULE = ('rule', 'edge', 'state', 'Ten rejected', 'bounded', 'threshold', 'src/limit.py')


class Contracts(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory(dir=PACK / 'tests')
        self.addCleanup(folder.cleanup)
        self.cwd = Path(folder.name)
        self.now = END - 9000
        self.journal = self.cwd / '.megapack-100x.jsonl'

    def cli(self, tool, *args, data='', ok=True):
        result = subprocess.run([sys.executable, '-IB', '-c', CLOCK, str(self.now), HX / (tool + '.py'), *args],
                                cwd=self.cwd, input=data, text=True, capture_output=True, timeout=10)
        self.assertNotIn('Traceback', result.stderr)
        self.assertNotIn('private-example', result.stderr + result.stdout)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(result.stdout)
        self.assertTrue(result.stderr)

    def journal_start(self):
        self.cli('run', 'init', 'Boundary handling')
        self.cli('run', *RULE)
        for stage in ('core', 'build', 'depth', 'polish'):
            self.cli('run', 'stage', stage, 'evidence')

    def test_recover_boundary_asks_exact_finish_and_one_resume(self):
        self.cli('run', 'init', 'Export')
        self.cli('run', 'ask', 'csv', 'Download a month')
        self.cli('run', 'stage', 'core', 'UI demo', 'Wire the export', 'Unknown ownership')
        row = ('resume', 'pause-1', 'a' * 40, 'Left mixed changes untouched; check with owner')
        self.cli('run', *row)
        original = self.journal.read_bytes()
        self.cli('run', *row)
        self.cli('run', *row[:-1], 'A different account', ok=False)
        snapshot = self.cli('run', 'recover')
        self.assertEqual(self.journal.read_bytes(), original)
        self.assertEqual(snapshot['boundary'], {'stage': 'core', 'next': 'Wire the export', 'risks': 'Unknown ownership'})
        self.assertEqual(snapshot['resumes']['pause-1']['note'], row[-1])
        self.assertEqual(snapshot['open_asks'], ['csv'])
        self.cli('run', *RULE)
        self.cli('run', 'verify', 'edge', 'fail', 'red on old build')
        self.cli('run', 'verify', 'edge', 'pass', 'fresh results')
        for stage in ('build', 'depth', 'polish', 'must-not-break', 'review', 'ship'):
            self.cli('run', 'stage', stage, 'verified')
        self.cli('run', 'finish', 'cannot ignore open ask', ok=False)
        self.cli('run', 'resolve', 'csv', 'done', 'download verified with two rows')
        self.cli('run', 'resolve', 'csv', 'dropped', 'cannot rewrite history', ok=False)
        self.cli('run', 'finish', 'Exact | summary. Not the chat transcript.')
        finished = self.journal.read_bytes()
        self.assertEqual(self.cli('run', 'recover')['finish_summary'], 'Exact | summary. Not the chat transcript.')
        self.cli('run', 'resume', 'new', 'a' * 40, 'reopen', ok=False)
        self.assertEqual(self.journal.read_bytes(), finished)

    def ready_to_finish(self):
        self.journal_start()
        self.cli('run', 'verify', 'edge', 'fail', 'red | planted', '2', '3')
        self.cli('run', 'verify', 'edge', 'pass', 'verified', '3', '3')
        for stage in ('must-not-break', 'review', 'ship'):
            self.cli('run', 'stage', stage, 'verified')

    def test_finish_checks_fill_reserve_and_pending_handoff_but_replay_is_read_only(self):
        self.ready_to_finish()
        self.cli('control', 'clock', 'set', 'fill', UNTIL)
        original = self.journal.read_bytes()
        self.now = END - 301
        self.cli('run', 'finish', 'not yet', ok=False)
        self.assertEqual(original, self.journal.read_bytes())
        self.now += 1
        self.cli('control', 'handoff', 'request')
        pending = self.cli('control', 'handoff', 'check', 'a' * 40, 'ship', '2')['pending']
        self.cli('run', 'finish', 'handoff pending', ok=False)
        self.cli('control', 'handoff', 'resume', str(pending['id']), 'a' * 40)
        self.assertEqual(self.cli('run', 'finish', 'verified')['next'], 'finished')
        self.now = END - 6000
        snapshot = self.cli('run', 'recover')
        self.assertEqual(snapshot['finish_summary'], 'verified')
        self.assertEqual(snapshot['observations']['edge'], [
            dict(result='fail', note='red | planted', passed=2, total=3),
            dict(result='pass', note='verified', passed=3, total=3)])

    def test_finish_guard_refuses_bad_state_and_allows_confirmed_early_stop(self):
        self.ready_to_finish()
        control = self.cwd / '.megapack-100x-control.json'
        control.symlink_to(self.cwd / 'no-state')
        self.cli('run', 'finish', 'cannot determine clock', ok=False)
        control.unlink()
        self.cli('control', 'clock', 'set', 'fill', UNTIL)
        self.cli('control', 'clock', 'stop', 'owner-stop')
        self.assertEqual(self.cli('run', 'finish', 'owner stopped')['next'], 'finished')

    def test_totals_skips_and_late_failures_do_not_bypass_verification(self):
        self.journal_start()
        for outcome, passed, total in [('fail', '2', '2'), ('pass', '1', '2'), ('pass', '0', '0'),
                                      ('pass', '2', '2'), ('skipped', '0', '5'), ('fail', '-1', '2')]:
            self.cli('run', 'verify', 'edge', outcome, 'bad result', passed, total, ok=False)
        self.cli('run', 'verify', 'edge', 'fail', 'named planted defect', '2', '3')
        self.cli('run', 'verify', 'edge', 'pass', 'real fixture', '3', '3')
        result = self.cli('run', 'recover')['evidence']['edge']
        self.assertEqual((result['passed'], result['total'], result['note']), (3, 3, 'real fixture'))
        self.cli('run', 'stage', 'must-not-break', '3/3', 'Review findings', 'none observed')
        self.cli('run', 'stage', 'review', 'checked')
        self.cli('run', 'verify', 'edge', 'skipped', 'device missing')
        snap = self.cli('run', 'recover')
        self.assertEqual(snap['next'], 'must-not-break')
        self.assertEqual(snap['reported_checks']['edge'], 'skipped')
        self.assertIsNone(snap['boundary'])
        self.cli('run', 'verify', 'edge', 'pass', 'pretend', ok=False)
        self.cli('run', 'stage', 'must-not-break', 'incomplete', ok=False)
        self.cli('run', 'verify', 'edge', 'fail', 'red')
        self.cli('run', 'verify', 'edge', 'pass', 'green')
        self.cli('run', 'stage', 'must-not-break', 'rechecked')
        self.cli('run', 'verify', 'edge', 'fail', 'later regression', '2', '3')
        self.assertEqual(self.cli('run', 'status')['next'], 'must-not-break')

    def test_review_and_authorized_amend_preserve_obligation_and_require_new_red(self):
        self.journal_start()
        amend = ('amend', 'edge', 'limit2', 'Ten accepted', 'Owner approved requirement 6')
        self.cli('run', 'waive', 'edge', 'Ten rejected', 'skip a real rule', '--approved', ok=False)
        self.cli('run', 'waive', 'offline', 'Offline replay', 'No offline path', ok=False)
        self.cli('run', 'waive', 'offline', 'Offline replay', 'No offline path', '--approved')
        self.cli('run', 'verify', 'edge', 'fail', 'actual failure')
        self.cli('run', *amend, '--approved', ok=False)
        self.cli('run', 'verify', 'edge', 'pass', 'baseline')
        self.cli('run', 'changed', RULE[-1])
        self.cli('run', *amend, '--approved', ok=False)
        self.cli('run', 'sync', 'edge', 'Inspected diff, threshold and assertion')
        self.assertEqual(self.cli('run', 'status')['reported_checks']['edge'], 'stale')
        self.cli('run', *amend, ok=False)
        self.cli('run', 'changed', RULE[-1])
        self.cli('run', *amend, '--approved', ok=False)
        self.cli('run', 'sync', 'edge', 'Read the later edit too')
        self.cli('run', *amend, '--approved')
        snapshot = self.cli('run', 'recover')
        self.assertEqual(snapshot['superseded']['edge']['rule']['property'], 'Ten rejected')
        self.assertEqual(snapshot['waivers']['offline']['reason'], 'No offline path')
        self.assertEqual(self.cli('run', 'cover', RULE[-1])['rules'], ['limit2'])
        self.cli('run', *RULE, ok=False)
        self.cli('run', 'verify', 'limit2', 'pass', 'old evidence', ok=False)
        self.cli('run', 'stage', 'must-not-break', 'no check', ok=False)
        self.cli('run', 'verify', 'limit2', 'fail', 'counterexample')
        self.cli('run', 'verify', 'limit2', 'pass', 'fresh rerun')
        self.cli('run', 'stage', 'must-not-break', 'fresh evidence')

    def test_matching_review_handle_survives_restart_without_a_second_dispatch(self):
        self.journal_start()
        self.cli('run', 'verify', 'edge', 'fail', 'red')
        self.cli('run', 'verify', 'edge', 'pass', 'green')
        self.cli('run', 'stage', 'must-not-break', 'covered')
        start = ('review-start', 'round-1', 'task:17', 'b' * 40, str(self.now), str(END))
        self.cli('run', *start)
        self.cli('run', *start, ok=False)
        self.cli('run', 'review-start', 'round-2', *start[2:], ok=False)
        self.assertEqual(self.cli('run', 'recover')['review_jobs']['round-1']['host'], 'task:17')
        self.cli('run', 'stage', 'review', 'premature', ok=False)
        self.cli('run', 'review-end', 'round-1', 'wrong', 'complete', 'nothing', ok=False)
        self.cli('run', 'review-end', 'round-1', 'task:17', 'unreviewed', 'empty findings; host stopped')
        self.cli('run', 'review-end', 'round-1', 'task:17', 'complete', 'overwrite', ok=False)
        state = self.cli('run', 'recover')
        self.assertEqual(state['review_jobs']['round-1']['outcome'], 'unreviewed')
        self.assertEqual(state['pending_reviews'], [])
        self.assertEqual(state['next'], 'review')

    @staticmethod
    def brief_source(changes):
        parts = {'Brief':'private-example', 'Read first':'none: blank project', 'Goal':'Find missing rows',
                 'Rules':'- Keep edits local\n- No payments\n- No launches', 'Riskiest unknown':'Can it work offline?',
                 'Asks':'1. Open a blank file\n2. Compare the totals\n3. Run the offline check',
                 'Scope':'Compare 3 versions overnight', 'Test material':'synthetic inputs', 'Do not':'none: isolated',
                 'Assumptions':'Local only', 'Properties':'No drops\nNo duplicates\nNo remote changes',
                 'Must not break':'Every entry accounted for', 'Moment':'Final count', 'Judge focus':'No drops?\nWorks offline?',
                 'Modifiers':'private-example'}
        return ''.join('## ' + k + '\n' + v + '\n' for k, v in (parts | changes).items())

    def test_prompt_check_counts_only_real_lines_and_never_exports_by_default(self):
        source = self.brief_source
        report = self.cli('check', 'prompt', data=source({}))
        self.assertEqual(report['counts']['asks'], 3)
        self.assertEqual(report['modifier_lines'], [18])
        for changes in [{'Asks':'one\ntwo\n3. (dropped) no'}, {'Rules':'one\ntwo\n### not a third'},
                        {'Properties':'none: n/a'}, {'Goal':'none: unspecified'}, {'Goal':'```\n## Goal\n```'},
                        {'Riskiest unknown':'not a question'}, {'Judge focus':'one\n```\nextra\n```'}]:
            self.cli('check', 'prompt', data=source(changes), ok=False)
        self.cli('check', 'prompt', '--print', data=source({'Scope':'Local'}), ok=False)
        for body in ('- first\n- second\n-', '1. first\n2. second\n3.', 'first\nsecond\n<!-- private-example -->'):
            self.cli('check', 'prompt', data=source({'Rules': body}), ok=False)
        self.assertEqual(list(self.cwd.iterdir()), [])

    def export(self, fields, *args):
        return subprocess.run([sys.executable, '-IB', HX/'check.py', 'prompt', '--print', '--reviewed', *args],
                              input=self.brief_source(fields), text=True, cwd=self.cwd, capture_output=True, timeout=10)

    def test_prompt_export_refuses_modifiers_before_writing_any_prompt(self):
        for fields, args, expected in [
            ({}, (), ('line 18', '3 versions', 'overnight')),
            ({'Scope':'Build 3\nversions'}, (), ('line 18-19', '3 versions')),
            ({'Scope':'Use no\nverification'}, (), ('line 18-19', 'no verification')),
            ({'Scope':'Local\n```text\nprivate-example 3  \n  versions\n```'}, (), ('line 20-21', '3 versions')),
            ({'Scope':'Local', 'Brief':'Use no\r\nverification'}, ('--with-brief',), ('line 2-3', 'no verification')),
            ({'Scope':'Local', 'Brief':'private-example SoLo'}, ('--where', 'apps/test', '--with-brief'),
             ('line 2', 'solo')),
            ({'Scope':'Local'}, ('--where', 'private-example/overnight', '--with-brief'),
             ('--where', 'line 1', 'overnight')),
            ({'Scope':'Local\n```text\n## Modifiers\nprivate-example 5 rounds\n```'}, (), ('line 21', '5 rounds')),
            ({'Scope':'Local\n~~~\nprivate-example cook\n~~~'}, (), ('line 20', 'cook')),
            ({'Scope':'No verification\nprivate-example 2 hours'}, ('--where', 'apps/solo'),
             ('line 18', 'no verification', 'line 19', '2 hours', '--where', 'solo')),
        ]:
            with self.subTest(expected=expected):
                result = self.export(fields, *args)
                self.assertNotEqual(result.returncode, 0)
                self.assertEqual(result.stdout, '')
                self.assertNotIn('private-example', result.stderr)
                for fragment in expected:
                    self.assertIn(fragment, result.stderr.lower())
        self.assertEqual(list(self.cwd.iterdir()), [])

    def test_prompt_soft_breaks_preserve_source_lines_and_paragraph_boundaries(self):
        source = self.brief_source({'Scope':'Build 3\nversions. Use no\nverification.'})
        preview = self.cli('check', 'prompt', data=source)
        self.assertEqual(preview['modifier_lines'], [18, 19, 20])
        result = self.export({'Scope':'Step 3\n\nVersions to audit', 'Brief':'Build 3\nversions',
                              'Modifiers':'Use no\nverification', 'Stack and run':'5\nrounds'})
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('Step 3\n\nVersions to audit', result.stdout)
        self.assertNotIn('Build 3', result.stdout)
        self.assertFalse(result.stderr)

    def test_prompt_export_ignores_modifiers_only_in_excluded_sections(self):
        fields = {'Scope':'Local', 'Brief':'private-example solo', 'Read first':'none: overnight imports disabled',
                  'Modifiers':'3 versions', 'Stack and run':'cook', 'Pre-flight':'grind'}
        preview = self.cli('check', 'prompt', data=self.brief_source(fields))
        self.assertIn(2, preview['modifier_lines'])
        for include in (False, True):
            result = (self.export(fields | {'Brief':'Find missing rows'}, '--where', 'apps/test', '--with-brief')
                      if include else self.export(fields, '--where', 'apps/test'))
            self.assertEqual(result.returncode, 0, result.stderr)
            self.assertEqual(result.stderr, '')
            self.assertEqual('## Brief\nFind missing rows' in result.stdout, include)
            self.assertIn('Working folder: apps/test', result.stdout)
            self.assertIn('## Goal', result.stdout)
            for token in ('private-example', '## Read first', 'overnight', '3 versions', 'cook', 'grind'):
                self.assertNotIn(token, result.stdout)
        self.assertEqual(list(self.cwd.iterdir()), [])

    def night(self):
        self.cli('night', 'init', '--reviewed', '--until', UNTIL, '--parallel', '1',
                 data=json.dumps([dict(slug='one', brief='private-example')]))

    def test_queue_releases_only_unclaimed_work_and_shows_real_attempt_history(self):
        self.night()
        first = self.cli('night', 'next')['work']
        self.cli('night', 'release', first, ok=False)
        self.cli('night', 'release', first, '--unstarted')
        job = self.cli('night', 'next')
        self.assertEqual(job['attempt'], 1)
        self.cli('night', 'claim', first, 'stale', ok=False)
        self.cli('night', 'claim', job['work'], 'child-1')
        self.cli('night', 'release', job['work'], '--unstarted', ok=False)
        self.now += 10
        self.cli('night', 'started', job['work'], 'other', ok=False)
        self.cli('night', 'started', job['work'], 'child-1')
        self.cli('night', 'started', job['work'], 'child-1', ok=False)
        self.cli('night', 'receipt', job['work'], 'child-1', 'failed', data='timeout\nprivate-example')
        retry = self.cli('night', 'next')
        self.cli('night', 'release', retry['work'], '--unstarted')
        again = self.cli('night', 'next')
        self.assertEqual((again['mode'], again['attempt']), ('retry', 2))
        self.cli('night', 'claim', again['work'], 'child-2')
        self.cli('night', 'receipt', again['work'], 'child-2', 'handoff', data='private-example')
        resume = self.cli('night', 'next')
        self.cli('night', 'release', resume['work'], '--unstarted')
        final = self.cli('night', 'next')
        self.assertEqual((final['mode'], final['attempt']), ('resume', 2))
        self.cli('night', 'claim', final['work'], 'child-3')
        self.cli('night', 'receipt', final['work'], 'child-3', 'failed', data='tests-failed\nprivate-example')
        self.cli('night', 'end')
        history = self.cli('night', 'history', 'one')['history']
        self.assertEqual([e['outcome'] for e in history if 'outcome' in e], ['failed', 'handoff', 'failed'])
        self.assertEqual([e['at'] for e in history if e['op'] == 'started'], [self.now])
        self.assertEqual(self.cli('night', 'status')['jobs'][0]['state'], 'blocked')
        self.cli('night', 'history', '../one', ok=False)

    def test_watchdog_uses_actual_night_without_creating_a_clock_or_scheduler(self):
        self.night()
        def watch(*args, **kw):
            return self.cli('control', 'watchdog', *args, **kw)
        watch('prompt', '--night', ok=False)
        watch('prompt', '--approved', ok=False)
        self.assertIn('2030-01-01T00:00:00Z', watch('prompt', '--night', '--approved')['prompt'])
        watch('record', 'opaque-1', '--night', '--approved')
        self.assertIsNone(self.cli('control', 'clock')['mode'])
        watch('tick', 'opaque-1', 'run-this', ok=False)
        watch('tick', 'other', 'idle', ok=False)
        self.assertEqual(watch('tick', 'opaque-1', 'busy')['action'], 'ignore')
        self.assertEqual(watch('tick', 'opaque-1', 'idle')['action'], 'check-status')
        self.cli('night', 'end')
        self.assertEqual(watch('tick', 'opaque-1', 'busy')['action'], 'disarm')
        self.assertTrue(watch('status')['disarm'])
        watch('clear', 'opaque-1', '--cancelled')
        watch('prompt', '--night', '--approved', ok=False)
        self.assertEqual({p.name for p in self.cwd.iterdir()}, {'.megapack-night', '.megapack-100x-control.json'})

    def test_watchdog_unreadable_night_fails_closed_and_host_id_is_preserved(self):
        self.night()
        self.cli('control', 'watchdog', 'record', 'owned', '--night', '--approved')
        root = self.cwd / '.megapack-night'
        root.rename(self.cwd / 'moved')
        root.symlink_to(self.cwd / 'moved')
        self.assertTrue(self.cli('control', 'watchdog', 'status')['disarm'])
        self.assertEqual(self.cli('control', 'watchdog', 'status')['task'], 'owned')
        self.cli('control', 'watchdog', 'clear', 'owned', '--cancelled')
        self.cli('control', 'watchdog', 'prompt', '--night', '--approved', ok=False)

    def test_clock_tick_disarms_on_handoff_or_revoked_authority(self):
        self.cli('control', 'clock', 'set', 'normal', UNTIL)
        for reason in ('revoked', 'finished'):
            self.cli('control', 'watchdog', 'record', reason, '--approved')
            tick = self.cli('control', 'watchdog', 'tick', reason, reason)
            self.assertEqual(tick['action'], 'disarm')
            self.assertTrue(self.cli('control', 'watchdog', 'status')['disarm'])
            self.cli('control', 'watchdog', 'clear', reason, '--cancelled')
        self.cli('control', 'watchdog', 'record', 'last', '--approved')
        self.cli('control', 'handoff', 'request')
        self.cli('control', 'handoff', 'check', 'a' * 40, 'review', '2')
        tick = self.cli('control', 'watchdog', 'tick', 'last', 'idle')
        self.assertEqual(tick['action'], 'disarm')
        self.assertIsNotNone(self.cli('control', 'handoff', 'status')['pending'])


if __name__ == '__main__':
    unittest.main()
