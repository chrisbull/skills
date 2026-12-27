"""Exercise the operator entry point against the actual bundled helpers."""
import datetime as dt
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest


HX = Path(__file__).resolve().parents[1] / 'toolkit/hundredx'
ENTRY = '100x.py'
BRIEF = {
    'Brief': 'Private original', 'Read first': 'none: empty folder', 'Goal': 'Count rows',
    'Rules': 'Local only\nNo uploads\nDo not deploy', 'Riskiest unknown': 'Can rows be lost?',
    'Asks': 'Import\nCount\nShow total', 'Scope': 'CSV', 'Test material': 'Fixture',
    'Do not': 'Delete input', 'Assumptions': 'One file', 'Properties': 'No loss\nNo duplicates\nStable order',
    'Must not break': 'Opening files', 'Moment': 'Show total', 'Judge focus': 'Count\nOrder',
}


class Compatibility(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.cwd = Path(temporary.name)
        self.env = dict(PATH=os.environ['PATH'], HOME=temporary.name, TMPDIR=temporary.name)
        self.until = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=3)).isoformat(timespec='seconds')

    def cli(self, *args, script=ENTRY, data='', code=0):
        result = subprocess.run([sys.executable, '-IB', HX / script, *args], input=data, text=True,
                                cwd=self.cwd, env=self.env, capture_output=True, timeout=15)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(result.returncode, code, result.stderr)
        return result.stdout

    def read(self, *args, **kwargs):
        return json.loads(self.cli(*args, **kwargs))

    def reject(self, *args, data=''):
        result = subprocess.run([sys.executable, '-IB', HX / ENTRY, *args], input=data, text=True,
                                cwd=self.cwd, env=self.env, capture_output=True, timeout=15)
        self.assertNotEqual(result.returncode, 0)
        self.assertTrue(result.stderr)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(result.stdout, '')
        return result.stderr

    def test_exact_proof_preserves_empty_and_padded_observations_only_for_literal_mode(self):
        self.cli('proof', 'start', 'fix', 'line', 'Empty result', 'Saved')
        self.reject('proof', 'try', '--before', 'line', 'fail', 'r1', '')
        self.reject('proof', 'try', '--before', 'line', 'r1', 'Saved\n', '--expect', 'Saved')
        self.cli('proof', 'try', '--before', 'line', 'r1', '', '--expect', 'Saved')
        self.cli('proof', 'try', '--after', 'line', 'r2', ' Saved ', '--expect', 'Saved', code=1)
        self.cli('proof', 'try', '--after', 'line', 'r3', 'Saved', '--expect', 'Saved')
        self.assertEqual([row['observed'] for row in self.read('proof', 'report')['events'][1:]],
                         ['', ' Saved ', 'Saved'])

    def test_plan_named_review_loop_without_dispatch_or_untrusted_paths(self):
        self.cli('config', 'set', 'review.rounds', '5', '--local')
        plan = self.read('review-call', '--plan', '--loop', 'polish-2', 'clean')
        self.assertEqual((plan['decision'], plan['lens'], plan['seconds']), ('budget', 'ui', 1200))
        self.assertEqual(plan['ask'], '.100x/loops/polish-2/ask.md')
        self.assertFalse(plan['launched'])
        self.assertFalse((self.cwd / '.100x').exists())
        self.reject('review-call', '--loop', 'polish-2')
        for label in ('../outside', 'a/b', 'x' * 65, '--launch', ''):
            self.reject('review-call', '--plan', '--loop', label)
        self.reject('review-call', '--plan', '--loop', 'a', '--launch')
        self.cli('config', 'set', 'review.enabled', 'false', '--local')
        self.assertEqual(self.read('review-call', '--plan', '--loop', 'fill-1')['decision'], 'disabled')

    def test_incompatible_saved_settings_allow_inspection_stop_and_repair(self):
        self.cli('config', 'set', 'review.rounds', '16', '--local')
        self.cli('clock', 'set', self.until)
        path = self.cwd / '.megapack-100x-control.json'
        state = json.loads(path.read_text())
        state['settings']['review.grind'] = ['true']
        path.write_text(json.dumps(state))
        self.assertEqual(self.read('config', 'get', 'review.rounds'), 16)
        self.reject('config', 'validate')
        self.reject('review-call', '--plan', '--loop', 'conflict')
        self.cli('ship-budget', script='control.py', code=2)
        self.cli('clock', 'stop', 'owner-stop')
        self.cli('config', 'unset', 'review.grind', '--local')
        self.assertIs(self.read('config', 'get', 'review.grind'), False)
        self.cli('config', 'validate')

    def test_grind_reserves_the_ship_slot_before_the_fifteen_round_stop(self):
        self.cli('config', 'set', 'review.rounds', '16', '--local')
        self.reject('config', 'set', 'review.grind', 'true', '--local')
        self.assertIs(self.read('config', 'get', 'review.grind'), False)
        self.cli('config', 'set', 'review.rounds', '15', '--local')
        self.cli('config', 'set', 'review.grind', 'true', '--local')
        self.reject('config', 'set', 'review.rounds', '16', '--local')
        self.assertEqual(self.read('config', 'get', 'review.rounds'), 15)
        self.assertEqual(self.read('review-call', '--plan', '--loop', 'final', *(['findings'] * 14))['lens'], 'ship')
        self.cli('config', 'set', 'review.grind', 'false', '--local')
        self.cli('config', 'set', 'review.rounds', '32', '--local')

    def test_ship_extension_requires_opt_in_complete_history_and_time(self):
        def plan(ready=False, lens='ship'):
            row = dict(round=1, builder='build', reviewer='judge', lens=lens, ready=ready,
                       status='complete', no_findings=True, findings=[], decisions=[])
            return self.read('review-call', '--plan', '--grind', data=json.dumps(dict(rounds=[row])))

        self.assertIs(self.read('config', 'get', 'review.grind'), False)
        self.assertEqual(plan()['decision'], 'disabled')
        self.reject('config', 'set', 'review.grind', 'yes', '--local')
        self.cli('config', 'set', 'review.grind', 'true', '--local')
        self.reject('review-call', '--plan', '--grind', data='{"rounds":[]}')
        self.assertEqual(plan(lens='code')['decision'], 'ordinary-review')
        self.assertEqual(plan(ready=True)['decision'], 'green')
        self.assertEqual(plan()['decision'], 'budget')
        self.assertFalse(plan()['launched'])
        self.cli('clock', 'set', self.until)
        self.cli('clock', 'stop', 'owner-stop')
        self.assertEqual(plan()['decision'], 'expired')
        self.cli('config', 'set', 'review.grind', 'false', '--local')
        self.assertEqual(plan()['decision'], 'disabled')

    def test_grind_replays_reviewed_rounds_without_launch_or_self_approval(self):
        def row(index, ready=False, severity='major', lens='ship'):
            item = dict(round=index, builder='writer', reviewer='fresh-' + str(index), lens=lens,
                        status='complete', ready=ready, findings=[], decisions=[], no_findings=not severity)
            if severity:
                item['findings'].append(dict(id='F1', severity=severity))
                item['decisions'].append(dict(id='F1', action='reject', reason='Label fits', proof='nav.png'))
            return item

        def replay(*items):
            return self.read('triage', '--grind', data=json.dumps(dict(rounds=items)))['result']

        self.assertEqual(replay(row(1, True, 'major')), 'continue')
        self.assertEqual(replay(row(1, True, None, 'code')), 'continue')
        self.assertEqual(replay(row(1, True, 'minor')), 'green')
        fixed = row(1, True, 'minor')
        fixed['decisions'][0].update(action='accept', passed=True, recheck='Inspected corrected focus ring')
        self.assertEqual(replay(fixed), 'continue')
        self.assertEqual(replay(fixed, row(2, True, None)), 'green')
        history = [row(1, severity='minor'), row(2), row(3, lens='ui'), row(4, severity='minor'), row(5)]
        stop = self.read('triage', '--grind', data=json.dumps(dict(rounds=history)))
        self.assertEqual((stop['result'], stop['stalled_tests']), ('stalled', 3))
        history[-1] = row(5, severity=None)
        improved = self.read('triage', '--grind', data=json.dumps(dict(rounds=history)))
        self.assertEqual((improved['result'], improved['stalled_tests']), ('continue', 0))
        self.assertEqual(replay(row(1, True, None)), 'green')
        self.assertEqual(replay(*(row(i) for i in range(1, 5))), 'stalled')
        self.assertEqual(replay(row(1), row(2), row(3), row(4, severity='minor')), 'continue')
        self.assertEqual(replay(*(row(i, lens='code') for i in range(1, 16))), 'limit')
        for rows in [[], [row(2)], [row(1, True, None), row(2)], [row(1), row(1)],
                     [row(1), dict(row(2), reviewer='fresh-1')], [dict(row(1), status='partial')],
                     [dict(row(1), reviewer='writer')], [dict(row(1), ready='no')], [dict(row(1), decisions=[])]]:
            self.reject('triage', '--grind', data=json.dumps(dict(rounds=rows)))
        self.assertEqual(list(self.cwd.iterdir()), [])

    def test_triage_requires_a_real_decision_and_concrete_evidence_per_finding(self):
        row = dict(id='F2', action='reject', reason='Label fits in focused state', proof='nav.png')
        report = dict(status='complete', builder='writer', reviewer='reader', findings=[dict(id='F2')], decisions=[row])
        self.assertIn('1 findings', self.cli('triage', data=json.dumps(report)))
        for change in [dict(proof=''), dict(reason='ok'), dict(reason='blah'), dict(reason='Looks fine to me.'),
                       dict(reason='I disagree'), dict(id='F1')]:
            self.reject('triage', data=json.dumps(dict(report, decisions=[dict(row, **change)])))
        self.reject('triage', '--run', data=json.dumps(report))

    def test_exact_output_proof_computes_the_result_and_binds_the_same_check(self):
        self.cli('proof', 'start', 'fix', 'cart', 'Rows missing after save', '2 rows')
        before = ('proof', 'try', '--before', 'cart', 'r1')
        self.reject(*before, '2 rows', '--expect', '2 rows')
        self.reject(*before, '0 rows', '--expect', '1 row')
        self.cli(*before, '0 rows', '--expect', '2 rows')
        after = ('proof', 'try', '--after', 'cart')
        self.reject(*after, 'pass', 'r2', '1 row')
        self.reject(*after, 'r2', '1 row', '--expect', '1 row')
        self.reject(*after, 'r2', '2 rows', '--run', '2 rows')
        self.assertEqual(self.read(*after, 'r2', '1 row', '--expect', '2 rows', code=1)['proof']['status'], 'failed')
        self.cli(*after, 'r3', '2 rows', '--expect', '2 rows')
        status = self.read('proof', 'report')
        self.assertEqual(status['proof']['status'], 'reported-pass')
        self.assertEqual([x['outcome'] for x in status['events'][1:]], ['fail', 'fail', 'pass'])
        self.assertNotIn('2 rows', self.cli('proof', 'status'))

    def test_config_is_bounded_local_and_distinct_from_parallelism(self):
        self.cli('init', 'Compare directions')
        self.assertEqual(self.read('config', 'get', 'variants.count'), 1)
        self.assertEqual(self.read('config', 'set', 'variants.count', '3', '--local'), 3)
        self.assertEqual(self.read('config', 'get', 'variants.count', script='control.py'), 3)
        self.assertEqual(self.read('config', 'get', 'subagents.atOnce'), 1)
        for suffix in [('5000', '--local'), ('3', '--global'), ('3', '--local', '--local'), ('3',)]:
            self.reject('config', 'set', 'variants.count', *suffix)
        self.assertEqual(self.read('config', 'get', 'variants.count'), 3)
        self.assertEqual(self.read('config', 'unset', 'variants.count', '--local'), 1)

    def test_handoff_done_checks_live_boundary_note_and_clean_git_head_without_consuming(self):
        def git(*args):
            return subprocess.check_output(['git', *args], cwd=self.cwd, env=self.env, text=True).strip()
        git('init','-q')
        (self.cwd / '.gitignore').write_text('.megapack-100x-*\n')
        git('add','.gitignore')
        git('-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','test boundary')
        head = git('rev-parse','HEAD')
        self.cli('handoff','request')
        pending = self.read('handoff','check', head, 'build','4')['pending']
        state = 'Stage: build\nNext: Check status\nOpen risks: Pending owner review'
        note = state + '\n## What changed\nBuilt\n## First action\n`git status`\n## Read first\nREADME.md\n## Tried and failed\nNone\n## Evidence\nstatus'
        packet = dict(state=state, note=note, pending=pending)
        for wrong in (dict(rows=5),dict(reason='tokens'),dict(stage='ship'),dict(id=True)):
            self.cli('handoff','done',data=json.dumps(packet | {'pending':pending | wrong}),code=2)
        self.cli('handoff','done',data=json.dumps(packet | {'note':'missing'}), code=2)
        result = self.read('handoff','done',data=json.dumps(packet))
        self.assertEqual(result,dict(clean=True,head=head,id=pending['id']))
        (self.cwd / 'dirty.txt').write_text('pending edit')
        self.cli('handoff','done',data=json.dumps(packet),code=1)
        self.assertEqual(self.read('handoff','status')['pending'],pending)

    def test_handoff_and_score_only_supply_local_receipts(self):
        self.cli('init', 'Compare directions')
        self.assertFalse(self.read('handoff', 'status')['requested'])
        self.assertTrue(self.read('handoff', 'request')['requested'])
        self.reject('handoff', 'done')
        votes = dict(model='local-id', controls=[True, True], pairs=[
            dict(brief=key, first_on=True, votes=['A','B']) for key in ('one','two','three')])
        score = self.read('eval', 'bakeoff', 'score', data=json.dumps(votes))
        self.assertEqual(score['decisive'], 3)
        self.assertEqual(score['verdict'], 'not shown')
        self.assertIn('pilot', score['reasons'])
        self.reject('eval', 'bakeoff', 'score', '--launch', data=json.dumps(votes))

    def test_log_requires_the_real_choice_and_change_and_persists_screen_counts(self):
        args = ('log', 'polish', 'Stack filters', 'Preserve width', 'measured. phone capture', 'keep')
        self.reject(*args)
        self.reject('log', '--start')
        self.assertEqual(list(self.cwd.iterdir()), [])
        result = self.read(*args, '--alternate', 'Hide labels', '--change', 'Stack at 390',
                           '--screens', '1', '3', '2', '0', '1')
        self.assertEqual(result['reported_screen_passes'], 1)
        actual = self.read('report', script='receipts.py')
        self.assertEqual(self.read('log', 'report'), actual)
        self.assertEqual(actual['events'][0]['alternate'], 'Hide labels')
        self.assertEqual(actual['events'][0]['screens']['weak_after'], 1)
        self.assertEqual(actual['events'][0]['rationale'], 'Preserve width')

    def test_real_proof_records_attempts_without_executing_commands(self):
        self.cli('proof', 'start', 'fix', 'save', 'Save rows', 'Two rows saved')
        self.reject('proof', 'try', '--run', 'touch executed', '--shot', 'page.html')
        self.reject('proof', 'try', '--before', 'save', 'pass', 'r1', 'already works')
        self.cli('proof', 'try', '--before', 'save', 'fail', 'r1', 'zero rows')
        failed = self.read('proof', 'try', '--after', 'save', 'fail', 'r2', 'one row', code=1)
        self.assertEqual(failed['proof']['failed_attempts'], 1)
        self.cli('proof', 'try', '--after', 'save', 'pass', 'r3', 'two rows')
        self.reject('proof', 'done', '--not-checked', 'Other devices')
        self.cli('proof', 'done', '--review', 'Read both outputs', '--not-checked', 'Other devices')
        self.assertEqual(self.read('status', script='receipts.py')['proof']['status'], 'reported-done')
        self.assertEqual(len(self.read('proof', 'report')['events']), 5)
        self.assertFalse((self.cwd / 'executed').exists())

    def test_proof_pair_validates_stdin_and_drop_requires_a_reason(self):
        self.cli('proof', 'start', 'feature', 'import', 'Import CSV', 'Rows show up')
        pair = dict(target='import', tests=2, before_failed=['import'], after_failed=['neighbor'],
                    before_sha256='a' * 64, after_sha256='b' * 64, blocking=True)
        self.reject('proof', 'pair', data=json.dumps(pair | {'blocking': False}))
        outcome = self.read('proof', 'pair', data=json.dumps(pair), code=1)
        self.assertEqual(outcome['proof']['failed_attempts'], 1)
        self.reject('proof', 'drop')
        self.cli('proof', 'drop', 'Parser changes break existing imports')
        self.assertEqual(self.read('proof', 'status')['proof']['status'], 'dropped')

    def register(self):
        self.cli('init', 'Count CSV rows')
        self.cli('verify', 'add', 'rows', '--kind', 'state', '--property', 'No loss', '--level', 'bounded',
                 '--command', 'touch executed', '--covers', 'src/read.py', 'src/count.py')

    def check_rows(self):
        for outcome, count in [('fail', '1'), ('pass', '2')]:
            self.cli('verify', 'run', 'rows', '--reported', outcome, '--evidence', f'Saved {count} rows',
                     '--counts', count, '2')

    def test_verify_red_green_staleness_review_and_explicit_approvals(self):
        self.register()
        self.assertEqual(self.read('verify', 'cover', 'src/read.py')['rules'], ['rows'])
        self.reject('verify', 'run', 'rows')
        self.reject('verify', 'run', 'rows', '--reported', 'pass', '--evidence', 'no baseline')
        self.check_rows()
        self.cli('verify', 'changed', 'src/count.py')
        self.assertEqual(self.read('verify', 'status')['reported_checks']['rows'], 'stale')
        self.cli('verify', 'sync', 'rows', '--note', 'Read the new parser')
        amend = ('verify', 'amend', 'rows', '--new-id', 'rows2', '--property', 'Preserve empty lines',
                 '--evidence', 'Read the new CSV contract')
        waive = ('verify', 'waive', 'json', '--property', 'JSON support', '--reason', 'Out of scope')
        for args in [amend, waive]:
            self.reject(*args)
            self.reject(*args, '--approv')
            self.cli(*args, '--approved')
        actual = self.read('recover', script='run.py')
        self.assertEqual(actual, self.read('verify', 'status'))
        self.assertEqual(actual['reported_checks'], {'rows2': 'untested'})
        self.assertEqual(actual['waived_proposals'], ['json'])
        self.assertEqual(actual['observations']['rows'][1]['passed'], 2)
        self.assertFalse((self.cwd / 'executed').exists())

    def test_finish_show_only_reads_the_actual_closed_run(self):
        self.register()
        self.reject('finish', '--show')
        self.check_rows()
        for stage in 'core build depth polish must-not-break review ship'.split():
            self.cli('stage', stage, 'Reviewed results')
        self.reject('finish', '--unknown')
        self.reject('finish', '--show', 'close instead')
        summary = 'Saved two rows | no remote tests.'
        self.cli('finish', summary)
        journal = self.cwd / '.megapack-100x.jsonl'
        original = journal.read_bytes()
        self.assertEqual(self.cli('finish', '--show'), summary + '\n')
        self.assertEqual(self.read('recover', script='run.py')['finish_summary'], summary)
        self.reject('finish', 'close again')
        self.assertEqual(original, journal.read_bytes())

    def test_shots_uses_node_plan_and_never_grants_page_trust(self):
        plan = self.read('shots', '--plan', '--matrix', 'mockup', '--label', 'pass-1')
        self.assertEqual(plan, dict(sizes=['390x844', '1440x900'], scales=[3, 1], rotate=False, label='pass-1'))
        self.assertTrue(self.read('shots', '--plan', '--matrix', 'all-rotate', '--resize-test')['rotate'])
        self.assertEqual(self.read('shots', '--plan', '--matrix', 'pilot')['scales'], [3])
        self.reject('shots', '--plan', '--matrix', 'quick', '--seed', 'seed.json')
        self.reject('shots', '--plan', '--matrix', 'quick', '--resize-test')
        self.reject('shots', '--plan', '--label', '../escape')
        self.reject('shots', '--plan', '--matrix', 'quick', '--steps', 'test.json')
        self.reject('shots', 'local.html', '--label', 'must-not-break')
        self.assertEqual(list(self.cwd.iterdir()), [])

        page = self.cwd / 'local.html'
        page.write_text('<!doctype html><title>Row count</title><p>Two rows saved.</p>')
        # Fail safely before any browser could launch, even if the trust check regresses.
        package = self.cwd / 'playwright-core'
        package.mkdir()
        (package / 'index.js').write_text("require('node:fs').writeFileSync('browser-loaded', 'yes');"
                                          "throw new Error('Unexpected browser load');")
        error = self.reject('shots', page.name, '--label', 'must-not-break', '--playwright', str(package))
        self.assertIn('Set MEGAPACK_TRUST_PAGE=1 only for this reviewed capture.', error)
        self.assertEqual(set(self.cwd.iterdir()), {page, package})

    def test_shots_ignores_absolute_project_node_even_for_a_plan(self):
        local = self.cwd / 'node_modules/.bin'
        local.mkdir(parents=True)
        fake = local / 'node'
        fake.write_text('#!/bin/sh\n: > local-node-ran\nexit 89\n')
        fake.chmod(0o700)
        self.env['PATH'] = str(local) + os.pathsep + self.env['PATH']
        plan = self.read('shots', '--plan', '--matrix', 'quick')
        self.assertEqual(plan['sizes'], ['390x844', '1440x900'])
        self.assertFalse((self.cwd / 'local-node-ran').exists())

    def test_node_lookup_validates_the_resolved_target_not_just_the_link(self):
        resolve = runpy.run_path(str(HX / ENTRY))['resolve_node']
        root = self.cwd.resolve(strict=True)
        alias = root / 'node'
        project_node = root / 'local-node'
        project_node.write_text('#!/bin/sh\nexit 89\n')
        project_node.chmod(0o700)
        alias.symlink_to(project_node)
        resolved = resolve.__globals__
        original = resolved['NODE_PATHS']
        try:
            resolved['NODE_PATHS'] = (alias,)
            self.assertIsNone(resolve(alias))
            resolved['NODE_PATHS'] = (alias, project_node)
            self.assertEqual(resolve(alias), project_node)
        finally:
            resolved['NODE_PATHS'] = original
        self.assertIsNone(resolve(alias))
        # Also check the real installed target, including versioned Homebrew Cellar paths.
        installed = next(p for p in map(Path, ('/opt/homebrew/bin/node', '/usr/local/bin/node', '/usr/bin/node'))
                         if p.is_file() and os.access(p, os.X_OK))
        self.assertEqual(resolve(installed), installed.resolve(strict=True))

    def test_night_start_review_is_explicit_and_dispatch_is_only_a_reservation(self):
        args = ('night', 'start', '--until', self.until, '--parallel', '1',
                '--brief', 'first', 'Read local docs', '--brief', 'second', 'Read local tests')
        self.reject(*args)
        self.reject(*args, '--review')
        self.assertEqual(list(self.cwd.iterdir()), [])
        queue = self.read(*args, '--reviewed')
        self.assertEqual(len(queue['jobs']), 2)
        job = self.read('night', 'next')
        self.assertEqual(job['state'], 'reserved')
        self.reject('night', 'next', '--retry', 'first')
        self.cli('night', 'claim', job['work'], 'child')
        self.cli('night', 'started', job['work'], 'child')
        self.cli('night', 'receipt', job['work'], 'child', 'done', data='Read both sections.')
        actual = self.read('status', script='night.py')
        self.assertEqual(actual['jobs'][0]['state'], 'done')
        self.assertEqual(actual['jobs'][1]['state'], 'waiting')

    def test_reviewed_stdin_binds_watchdog_to_queue_not_an_invented_clock(self):
        args = ('night', 'start', '--reviewed', '--until', self.until)
        self.reject(*args, data='not a JSON array')
        self.cli(*args, data=json.dumps([{'slug': 'docs', 'brief': 'Read local notes'}]))
        self.reject('watchdog', 'prompt', '--night')
        self.assertIn('prompt', self.read('watchdog', 'prompt', '--night', '--approved'))
        self.assertIsNone(self.read('clock')['mode'])
        self.assertFalse(self.read('watchdog', 'status')['recorded'])

    def test_clock_and_reminder_require_absolute_time_and_real_attestations(self):
        self.reject('clock', 'set', 'by five', '--fill')
        self.cli('clock', 'set', self.until, '--fill')
        self.assertEqual(self.read('clock', script='control.py')['mode'], 'fill')
        self.reject('watchdog', 'prompt')
        self.assertIn('prompt', self.read('watchdog', 'prompt', '--approved'))
        self.reject('watchdog', 'record', 'task-1')
        self.cli('watchdog', 'record', 'task-1', '--approved')
        self.assertEqual(self.read('watchdog', 'tick', 'task-1', 'busy')['action'], 'ignore')
        self.reject('watchdog', 'clear', 'task-1')
        self.reject('clock', 'stop')
        self.cli('clock', 'stop', 'owner-stop')
        self.assertTrue(self.read('watchdog', 'status')['disarm'])
        self.assertEqual(self.read('watchdog', 'tick', 'task-1', 'idle')['action'], 'disarm')
        self.assertFalse(self.read('watchdog', 'clear', 'task-1', '--cancelled')['recorded'])

    def test_prompt_checks_before_exporting_and_requires_review(self):
        source = ''.join(f'## {heading}\n{body}\n' for heading, body in BRIEF.items())
        preview = self.cli('prompt', 'check', data=source)
        self.assertNotIn('Private original', preview)
        self.assertEqual(json.loads(preview)['counts']['asks'], 3)
        self.reject('prompt', data=source)
        self.reject('prompt', '--review', data=source)
        self.reject('prompt', '--reviewed', data=source.replace('CSV', 'Build 3\nversions'))
        default = self.cli('prompt', '--reviewed', data=source)
        self.assertNotIn('Private original', default)
        self.assertNotIn('## Brief', default)
        self.assertIn('## Goal\nCount rows', default)
        self.assertIn('## Asks\nImport\nCount\nShow total', default)
        exported = self.cli('prompt', '--reviewed', '--where', 'apps/csv', '--with-brief', data=source)
        self.assertTrue(exported.startswith('Working folder: apps/csv\n\n## Brief\nPrivate original'))
        self.assertEqual(list(self.cwd.iterdir()), [])


if __name__ == '__main__':
    unittest.main()
