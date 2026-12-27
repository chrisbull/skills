"""Exercise the build guide examples offline. All projects and host events are synthetic."""
import datetime as dt
import json
from pathlib import Path
import re
import runpy
import shlex
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
GUIDES = PACK / 'collections/hundredx'
HX = PACK / 'toolkit/hundredx'
# Reuse the private object fixture: no Git mutations, host jobs or actual model calls.
fixture = runpy.run_path(str(PACK / 'runtime/test_bakeoff_init.py'))['fixture']
# Freeze time only inside the native helper's subprocess, never in the host or production code.
CLOCK = runpy.run_path(str(PACK / 'runtime/test_run_contracts.py'))['CLOCK']


def guide(name):
    return (GUIDES / (name + '.md')).read_text(encoding='utf-8')


class BuildFlow(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.end = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=4)).replace(microsecond=0).isoformat()

    def call(self, *args, tool='100x.py', data=None, refused=None, cwd=None, now=None):
        env = dict(PATH='/usr/bin:/bin', HOME=str(self.root), TMPDIR=str(self.root))
        raw = data if isinstance(data, str) else json.dumps(data)
        clock = [] if now is None else ['-c', CLOCK, str(now)]
        result = subprocess.run([sys.executable, '-IB', *clock, HX / tool, *args], env=env, cwd=cwd or self.root,
                                input=raw, capture_output=True, text=True, timeout=15)
        self.assertNotIn('Traceback', result.stderr)
        if refused:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(refused, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def example(self, name, prefix, *, tool='100x.py', values=None, **kwargs):
        # Parse just the documented argv for a fixed helper. Never evaluate the shell,
        # open a redirection from a guide, or pass a trust flag to a browser.
        start = f'python3 -IB "$HX/{tool}" {prefix}'
        lines = [line.strip() for line in guide(name).splitlines() if line.strip().startswith(start)]
        self.assertEqual(len(lines), 1, start)
        tokens = shlex.split(lines[0].partition(' < ')[0])[3:]
        args = [re.sub(r'\$(\w+)', lambda m: (values or {})[m[1]], token) for token in tokens]
        return self.call(*args, tool=tool, **kwargs)

    def test_ten_hour_fill_four_hours_left_refuses_finish_until_last_five_minutes(self):
        deadline = dt.datetime(2030, 1, 1, 18, tzinfo=dt.timezone.utc)
        end = int(deadline.timestamp())
        self.call('init', 'Export invoices')
        self.call('clock', 'set', 'fill', deadline.isoformat(), tool='control.py', now=end-36000)
        self.call('ask', 'export', 'Export March only', tool='run.py')
        self.call('rule', 'month', 'logic', 'Exclude April', 'bounded', 'month fixture', 'export.py', tool='run.py')
        for outcome in ('fail', 'pass'):
            self.call('verify', 'month', outcome, 'Fixture ' + outcome, tool='run.py')
        for stage in ('core', 'build', 'depth', 'polish', 'must-not-break', 'review'):
            self.call('stage', stage, 'Fixture ' + stage)
        self.example('build', 'resolve export ', tool='run.py')
        self.example('build', 'stage ship ')
        clock = self.example('build', 'clock', tool='control.py', now=end-14400)
        self.assertEqual((clock['remaining_seconds'], clock['reserve_seconds'], clock['review_seconds']),
                         (14400, 300, 14100))
        journal = self.root / '.megapack-100x.jsonl'
        original = journal.read_bytes()
        for remaining in (14400, 301):
            self.example('build', 'finish ', tool='run.py', values=dict(summary='Not yet'), now=end-remaining,
                         refused='Error: fill work time remains; inspect the clock before closing')
            self.assertEqual(journal.read_bytes(), original)
            status = self.call('recover')
            self.assertEqual((status['boundary']['stage'], status['next'], status['finish_summary']),
                             ('ship', 'finish', None))
        result = self.example('build', 'finish ', tool='run.py', values=dict(summary='Verified fixture'), now=end-300)
        self.assertEqual(result['next'], 'finished')

    def test_needs_work_note_and_clock_stop_cannot_green_a_failed_check(self):
        self.call('init', 'Export invoices')
        self.call('clock', 'set', self.end, '--fill')
        self.call('ask', 'export', 'Export March only', tool='run.py')
        self.call('rule', 'month', 'logic', 'Exclude April', 'bounded', 'month fixture', 'export.py', tool='run.py')
        for stage in ('core', 'build', 'depth', 'polish'):
            self.call('stage', stage, 'Fixture ' + stage)
        for attempt in (1, 2):
            self.call('verify', 'month', 'fail', f'Fixture attempt {attempt}: March includes April', tool='run.py')
        self.example('build-rules', 'verify month fail ', tool='run.py')
        self.example('build-rules', 'log ', tool='run.py')
        row = json.loads((self.root / '.megapack-100x.jsonl').read_text().splitlines()[-1])
        self.assertEqual(row[0], 'log')
        self.assertIn('needs work', row[1].lower())
        self.assertIn('3/3', row[1])
        self.call('clock', 'stop', 'finished', refused='owner-stop, blocked or safety')
        self.assertTrue(self.call('clock', 'stop', 'blocked')['expired'])
        self.call('stage', 'must-not-break', 'Blocked', refused='still failing: month')
        self.call('finish', 'Blocked', refused='still failing: month')
        state = self.example('build-rules', 'recover', tool='run.py')
        self.assertEqual([obs['result'] for obs in state['observations']['month']], ['fail'] * 3)
        self.assertEqual((state['next'], state['open_asks']), ('must-not-break', ['export']))

    def test_ship_note_matches_real_boundary_and_cannot_bypass_fill_or_pending_transfer(self):
        notes = re.findall(r'^```text\n(Stage: ship\n.*?)\n```', guide('build'), re.M | re.S)
        self.assertEqual(len(notes), 1, 'missing complete handoff note')
        commit = fixture(self.root)['revision']
        (self.root / '.git/info').mkdir()
        (self.root / '.git/info/exclude').write_text('/.gitignore\n/.megapack-*\n')
        self.call('init', 'Export invoices')
        self.call('clock', 'set', self.end, '--fill')
        self.call('ask', 'export', 'Export March only', tool='run.py')
        self.call('rule', 'month', 'logic', 'Exclude April', 'bounded', 'month fixture', 'export.py', tool='run.py')
        for result, detail in [('fail', 'April included'), ('pass', 'Only March')]:
            self.call('verify', 'run', 'month', '--reported', result, '--evidence', detail)
        for stage in ('core', 'build', 'depth', 'polish', 'must-not-break', 'review'):
            self.call('stage', stage, 'Synthetic ' + stage)
        self.call('handoff', 'request')
        self.example('build', 'resolve export ', tool='run.py')
        self.example('build', 'stage ship ')
        run = self.call('recover')
        self.assertEqual((run['open_asks'], run['next']), ([], 'finish'))
        state = 'Stage: {stage}\nNext: {next}\nOpen risks: {risks}'.format(**run['boundary'])
        self.assertEqual(notes[0].splitlines()[:3], state.splitlines())
        log = self.call('decision', 'ship', 'Local only', 'Preview', 'No approval', 'No deploy',
                        'measured. Local fixture only', 'keep', tool='receipts.py')
        pending = self.example('build', 'handoff check ', values=dict(commit=commit, rows=str(log['decision_rows'])))['pending']
        packet = dict(pending=pending, state=state, note=notes[0])
        self.call('handoff', 'done', data=dict(packet, state=state + '!'), refused='Invalid input')
        self.assertTrue(self.example('build', 'handoff done', data=packet)['clean'])
        self.call('finish', 'Premature', refused='pending handoff')
        self.call('handoff', 'resume', str(pending['id']), commit)
        self.call('finish', 'Premature', refused='fill work time remains')
        self.call('clock', 'stop', 'owner-stop')
        self.assertEqual(self.call('finish', 'Stopped by fixture owner')['next'], 'finished')
        self.call('finish', 'Duplicate', refused='already finished')
        self.assertEqual(self.call('recover')['finish_summary'], 'Stopped by fixture owner')

    def test_separate_checkout_gate_cannot_attest_to_the_live_pending_record(self):
        checkout = self.root / 'checkout'
        checkout.mkdir()
        commit = fixture(checkout)['revision']
        (checkout / '.git/info').mkdir()
        (checkout / '.git/info/exclude').write_text('/.gitignore\n')
        self.call('init', 'Export invoices')  # Private records outside Git.
        self.call('handoff', 'request')
        pending = self.example('build', 'handoff check ', values=dict(commit=commit, rows='1'))['pending']
        note = re.search(r'^```text\n(Stage: ship\n.*?)\n```', guide('build'), re.M | re.S)[1]
        packet = dict(pending=pending, state='\n'.join(note.splitlines()[:3]), note=note)
        self.call('handoff', 'done', cwd=checkout, data=packet, refused='expected the current pending handoff')
        status = 'python3 -IB "$HX/100x.py" handoff status'
        gate = 'python3 -IB "$HX/../../runtime/release_check.py" handoff "$commit" < "$private/packet.json"'
        text = guide('build')
        self.assertIn('handoff done < "$private/packet.json"', text)
        self.assertIn(gate, text)
        before, after = text.split(gate)
        self.assertIn(status, before)
        self.assertIn(status, after)
        self.assertEqual(self.call('handoff', 'status')['pending'], packet['pending'])
        result = self.example('build', 'handoff "$commit" ', tool='../../runtime/release_check.py',
                              cwd=checkout, values=dict(commit=commit), data=packet)
        self.assertEqual(result, dict(clean=True, head=commit, id=pending['id']))
        # Simulate another session consuming the ID between the two status reads.
        self.call('handoff', 'resume', str(pending['id']), commit)
        self.assertNotEqual(self.call('handoff', 'status')['pending'], packet['pending'])
        self.assertTrue(self.call('handoff', commit, tool='../../runtime/release_check.py',
                                  cwd=checkout, data=packet)['clean'])
        self.assertFalse((checkout / '.megapack-100x-control.json').exists())

    def test_summary_only_keeps_named_failures_without_claiming_firsthand_proof(self):
        report = guide('resume').split('## Check status')[0]
        self.assertNotIn('Then replace the last line', report)
        self.assertRegex(report, r'(?im)^> Summary only: month .*April.*(?:missing|unavailable)')
        self.assertIn('only when the surviving records give no name', report)

    def test_empty_file_timeout_and_report_distinguish_stale_and_failed_checks(self):
        self.call('init', 'Export')
        for key in ('month', 'header'):
            self.call('rule', key, 'logic', key, 'bounded', 'export fixture', key + '.py', tool='run.py')
            self.call('verify', 'run', key, '--reported', 'fail', '--evidence', key + ' | wrong output')
        self.call('verify', 'run', 'month', '--reported', 'pass', '--evidence', 'Two invoices')
        self.call('verify', 'changed', 'month.py')
        self.call('review-start', 'fill-1', 'fixture-1', 'a' * 40, '10', '70', tool='run.py')
        self.call('review-end', 'fill-1', 'wrong', 'unreviewed', 'Empty file', tool='run.py', refused='matching open')
        self.example('judge', 'review-end ', tool='run.py', values=dict(round='fill-1', host_id='fixture-1'))
        report = self.example('resume', 'recover')
        self.assertEqual(report['review_jobs']['fill-1']['outcome'], 'unreviewed')
        self.assertEqual(report['reported_checks'], {'month': 'stale', 'header': 'fail'})
        self.assertEqual(report['observations']['month'][-1]['result'], 'pass')
        self.assertEqual(report['evidence']['header']['note'], 'header | wrong output')
        self.assertFalse((self.root / '.100x').exists())

    def test_one_resume_preserves_partial_file_and_prior_run(self):
        previous = self.root / '.100x'
        previous.mkdir()
        (previous / 'STATE.md').write_text('Next: export')
        self.call('init', '--fresh', refused='unknown journal option')
        self.example('build-details', 'handoff status')
        self.assertEqual(list(self.root.iterdir()), [previous])
        owned = self.root / 'isolated'
        owned.mkdir()
        self.example('build-details', 'init ', values=dict(goal='Export'), cwd=owned)
        (owned / 'export.py').write_text('incomplete')
        for _ in range(2):
            self.example('resume', 'resume ', tool='run.py', cwd=owned,
                         values=dict(interruption='e1', commit='b' * 40))
        self.call('resume', 'e1', 'b' * 40, 'Different account', tool='run.py', cwd=owned, refused='conflicting')
        self.assertEqual(list(self.call('recover', cwd=owned)['resumes']), ['e1'])
        self.assertEqual((owned / 'export.py').read_text(), 'incomplete')
        self.assertEqual((previous / 'STATE.md').read_text(), 'Next: export')

    def test_overnight_rules_and_permission_gate_precedes_any_writes(self):
        before, after = guide('overnight').split('python3 -IB "$HX/100x.py" night start ')
        self.assertRegex(before, r'(?i)read-only.*every brief')
        self.assertIn('AGENTS.md', before)
        self.assertIn('authorization', before)
        self.assertNotIn('night.py" init', before)
        self.assertIn('steps 4–10 once', after)
        # An unresolved brief must be able to stop intake without creating a run.
        self.example('overnight', 'config print')
        self.assertFalse(list(self.root.iterdir()))

    def test_parent_limit_does_not_change_queue_or_disclose_failure_note(self):
        self.example('build-rules', 'config set subagents.atOnce ')
        cap = self.example('build-rules', 'helpers ', tool='control.py', values=dict(host_ceiling='4'))
        self.assertEqual(cap, {'child_limit': 4})
        queue = self.example('overnight', 'night start ', values=dict(end=self.end))
        self.assertEqual((len(queue['jobs']), queue['parallel']), (3, 2))
        self.assertFalse(self.call('watchdog', 'status')['recorded'])
        first = self.call('night', 'next')
        self.call('night', 'next')
        self.assertEqual(self.call('night', 'next')['reason'], 'capacity')
        note = 'incomplete\nFixture stopped before saving the first habit.'
        for attempt in (1, 2):
            job = first if attempt == 1 else self.call('night', 'next')
            self.assertEqual((job['slug'], job['attempt']), (first['slug'], attempt))
            if attempt == 2:
                self.assertEqual(job['mode'], 'retry')
                self.assertNotEqual(job['work'], first['work'])
            ids = (job['work'], f'synthetic-{attempt}')
            self.call('night', 'claim', *ids)
            self.call('night', 'started', *ids)
            self.call('night', 'receipt', *ids, 'failed', data=note)
        history = self.call('night', 'history', first['slug'])['history']
        report = self.call('night', 'report')['jobs'][0]
        self.assertEqual((report['state'], report['reason']), ('blocked', 'incomplete'))
        self.assertEqual(report['last_receipt'], history[-1]['index'])
        self.assertNotIn('Fixture stopped', str((report, history)))
        self.call('night', 'receipt', *ids, 'failed', data=note, refused='matching running work')

    def test_local_profile_checks_actual_inventory_not_custom_command_or_plan_name(self):
        inventory = json.loads(guide('setup-details').split('```json\n', 1)[1].split('```', 1)[0])
        self.call('config', 'unset', 'review.command', '--global', refused='unsupported form')
        self.assertFalse(list(self.root.iterdir()))
        self.example('setup-details', 'config role review --provider fixture --model judge-v2 --context 200000 '
                     '--option reasoning_effort=high --reviewed', tool='control.py', data=inventory)
        before = self.call('config', 'get', 'review.target')
        self.call('config', 'preset', 'lite', tool='control.py')
        self.assertEqual(self.call('config', 'get', 'review.target'), before)
        for index, error in [(1, 'does not match'), (0, None)]:
            packet = dict(inventory, observed=inventory['models'][index])
            observed = self.example('setup', 'config match review ', tool='control.py', data=packet, refused=error)
            if not error:
                self.assertTrue(observed['matched'])

    def test_mockup_plan_uses_device_scale_without_producing_capture_evidence(self):
        plan = self.example('quick', 'shots --plan ')
        self.assertEqual(list(zip(plan['sizes'], plan['scales'])), [('390x844', 3), ('1440x900', 1)])
        self.assertEqual(plan['label'], 'mockup')
        self.call('shots', 'index.html', '--matrix', 'mockup', refused='Check the local HTML')
        self.assertFalse(list(self.root.iterdir()))

    def test_solo_late_gap_cannot_create_a_green_check_or_independent_review(self):
        values = dict(goal='Filter invoices', model='fixture-model')
        self.example('quick', 'init ', values=values)
        self.example('quick', 'log ', tool='run.py', values=values)
        self.call('rule', 'header', 'logic', 'Keep header', 'bounded', 'header probe', 'header.py', tool='run.py')
        for outcome in ('fail', 'pass'):
            self.call('verify', 'run', 'header', '--reported', outcome, '--evidence', 'Fixture ' + outcome)
        for stage in ('core', 'build', 'depth', 'polish', 'must-not-break'):
            self.call('stage', stage, 'Fixture ' + stage)
        self.example('quick', 'verify cover ', refused='NO RULE')
        self.call('rule', 'month', 'logic', 'Exclude April', 'bounded', 'month probe', 'export.py',
                  tool='run.py', refused='before closing verification')
        snapshot = self.example('quick', 'recover')
        self.assertEqual((snapshot['next'], snapshot['review_jobs']), ('review', {}))
        self.assertNotIn('month', snapshot['reported_checks'])
        self.call('verify', 'changed', 'export.py')
        self.call('rule', 'month', 'logic', 'Exclude April', 'bounded', 'month probe', 'export.py', tool='run.py')
        self.call('verify', 'run', 'month', '--reported', 'pass', '--evidence', 'No red control',
                  refused='failing check before a pass')
        self.assertEqual(self.call('recover')['next'], 'must-not-break')

    def test_only_a_new_clock_and_completed_ship_reviews_count(self):
        clock = self.example('cook-wrapup', 'clock set ', values=dict(end=self.end))
        self.assertEqual((clock['mode'], clock['deadline']), ('normal', self.end))
        self.call('clock', 'set', self.end, refused='already set')
        history = dict(rounds=[dict(round=i, builder='builder', reviewer=f'judge-{i}', lens='ship',
                                    status='complete', no_findings=True, findings=[], decisions=[], ready=False)
                               for i in range(1, 5)])
        plan = self.example('cook-wrapup', 'review-call --plan --grind', data=history)
        self.assertEqual((plan['decision'], plan['launched']), ('stalled', False))
        history['rounds'][-1]['reviewer'] = 'judge-1'
        self.call('review-call', '--plan', '--grind', data=history, refused='fresh reviewer')

    def test_four_decisive_pairs_do_not_prove_a_win_or_an_early_stop(self):
        pairs = [dict(brief=f'b{i}', first_on=True, votes=['A', 'B'] if i < 4 else ['tie', 'tie'])
                 for i in range(20)]
        data = dict(model='fixture-builder', controls=[True, True], pairs=pairs)
        score = self.example('bakeoff', 'eval bakeoff score', data=data)
        self.assertEqual((score['decisive'], score['verdict']), (4, 'not shown'))
        self.assertIn('fewer than six decisive pairs', score['reasons'])
        self.assertNotIn('stopped', score)
        self.assertFalse((self.root / 'report.md').exists())
        self.example('bakeoff', 'eval bakeoff score', data=dict(data, pairs=pairs[:4]),
                     refused='three pilot or twenty full pairs')

    def test_pilot_replacement_cannot_discard_evidence_or_reuse_a_stop_receipt(self):
        plan = fixture(self.root)
        pilot = self.example('bakeoff', 'eval bakeoff init ', data=plan)
        self.assertEqual(pilot['estimate'], dict(arms=6, judges=8, usd_cents=1000, serial_minutes=360))
        self.assertFalse(pilot['launched'])
        values = dict(seal=pilot['seal'])
        for i in range(7):
            values['job'] = pilot['next']
            request = self.example('bakeoff', 'eval bakeoff request trial "$seal" "$job"', values=values)
            self.assertFalse(request['launched'])
            req = request['request']
            self.assertEqual(req['role'], 'arm' if i < 6 else 'judge')
            output = dict(sha256=str(i) * 64) if i < 6 else dict(vote='B', why='Preserved order', blind=True)
            stop = dict(mission=request['mission'], actual=req, session=f's{i}', receipt=f'r{i}',
                        started=2*i, stopped=2*i+1, result='ok', submission=output)
            pilot = self.example('bakeoff', 'eval bakeoff submit trial "$seal" "$job"', values=values, data=stop)
        values.update(judge_job=values['job'], receipt_id=stop['receipt'])
        ledger = self.root / 'trial/receipts.jsonl'
        before = ledger.read_bytes()
        void = self.example('bakeoff', 'eval bakeoff invalidate ', values=values, data=dict(reason='Blind lost'))
        self.assertEqual(void['state'], 'needs-rejudge')
        self.assertTrue(ledger.read_bytes().startswith(before))
        self.call('eval', 'bakeoff', 'ballots', 'trial', values['seal'], refused='cannot export')
        fresh = self.example('bakeoff', 'eval bakeoff request trial "$seal" "$judge_job"', values=values)
        self.assertNotEqual(fresh['request']['cwd'], req['cwd'])
        retry = dict(stop, mission=fresh['mission'], actual=fresh['request'], session='new', started=15, stopped=16)
        self.example('bakeoff', 'eval bakeoff submit trial "$seal" "$judge_job"', values=values,
                     data=retry, refused='fresh session and receipt')
        retry['receipt'] = 'new-stop'
        result = self.example('bakeoff', 'eval bakeoff submit trial "$seal" "$judge_job"', values=values, data=retry)
        self.assertEqual((result['quarantined'], result['outstanding']), (1, None))
        self.assertFalse((self.root / '.worktrees').exists())


if __name__ == '__main__':
    unittest.main()
