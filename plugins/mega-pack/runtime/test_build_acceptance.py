"""Public build CLI acceptance checks. Only private synthetic projects and receipts."""
import argparse
import csv
import fcntl
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch


HX = Path(__file__).resolve().parents[1] / 'toolkit/hundredx'
fixture = runpy.run_path(str(Path(__file__).with_name('test_bakeoff_init.py')))['fixture']


class BuildAcceptance(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.env = dict(HOME=folder.name, TMPDIR=folder.name, PATH='/usr/bin:/bin')
        self.journal = self.root / '.megapack-100x.jsonl'

    def cli(self, *args, script='100x.py', data=None, rejected=None, code=0):
        p = subprocess.run([sys.executable, '-IB', HX / script, *args], cwd=self.root, env=self.env,
                           input=json.dumps(data) if data is not None else '', text=True, capture_output=True, timeout=15)
        self.assertNotIn('Traceback', p.stderr)
        if rejected:
            self.assertNotEqual(p.returncode, 0, args)
            self.assertIn(rejected, p.stderr)
            self.assertFalse(p.stdout)
            return
        self.assertEqual(p.returncode, code, p.stderr)
        return p.stdout if args == ('state',) else json.loads(p.stdout)

    def test_boundary_closes_only_named_asks_in_one_replayable_record(self):
        legacy = self.root / '.100x'
        legacy.mkdir()
        (legacy / 'STATE.md').write_text('Prior project')
        self.cli('init', 'Export')
        for key in ('month', 'title', 'sort'):
            self.cli('ask', key, 'Review ' + key, script='run.py')
        stage = ('stage', 'core', 'March only', 'Test quoting', 'Time zones')
        first = ('--resolve', 'month', 'done', 'Only March rows in fixture')
        second = ('--resolve', 'title', 'dropped', 'Owner excluded branding')
        before = self.journal.read_bytes()
        for invalid in (first, ('--resolve', 'other', 'done', 'Unknown ask'),
                        ('--resolve', 'sort', 'done', ' '), ('--resolve', 'sort', 'open', 'Unsatisfied')):
            self.cli(*stage, *first, *invalid, rejected='Error:')
            self.assertEqual(self.journal.read_bytes(), before)
        self.assertEqual(self.cli(*stage, *first, *second)['open_asks'], ['sort'])
        self.assertEqual(len(self.journal.read_bytes()[len(before):].splitlines()), 1)
        saved = self.journal.read_bytes()
        self.cli(*stage, *first, *second, rejected='expected build')
        self.assertEqual(self.cli('state'), 'Stage: core\nNext: Test quoting\nOpen risks: Time zones\n')
        self.assertEqual(self.cli('recover')['asks'], {
            'month': dict(request='Review month', status='done', evidence=first[-1]),
            'title': dict(request='Review title', status='dropped', evidence=second[-1]),
            'sort': dict(request='Review sort', status='open')})
        self.assertEqual(self.journal.read_bytes(), saved)
        self.assertEqual((legacy / 'STATE.md').read_text(), 'Prior project')

    def test_state_cannot_export_a_missing_or_rewound_boundary(self):
        self.cli('init', 'Review totals')
        self.cli('rule', 'tax', 'logic', 'Round once', 'unit', 'fixture', 'tax.py', script='run.py')
        for stage in ('core', 'build', 'depth', 'polish'):
            self.cli('stage', stage, 'Checked')
        self.cli('state', rejected='no detailed stage')
        self.cli('ask', 'amount', 'Check final amount', script='run.py')
        row = ('stage', 'must-not-break', 'Amounts checked', 'Review rates', 'New currencies',
               '--resolve', 'amount', 'done', 'Rounded once')
        self.cli(*row, rejected='still failing: tax')
        self.assertEqual(self.cli('recover')['open_asks'], ['amount'])
        for result in ('fail', 'pass'):
            self.cli('verify', 'tax', result, 'Tax fixture ' + result, script='run.py')
        self.cli(*row)
        self.assertEqual(self.cli('state'), 'Stage: must-not-break\nNext: Review rates\nOpen risks: New currencies\n')
        self.cli('verify', 'changed', 'tax.py')
        self.cli('state', rejected='no detailed stage')
        self.assertEqual(self.cli('recover')['next'], 'must-not-break')

    def handoff(self, *, solo=False):
        head = fixture(self.root)['revision']
        (self.root / '.git/info').mkdir()
        (self.root / '.git/info/exclude').write_text('/.gitignore\n/.megapack-*\n')
        if solo:
            stage = 'must-not-break'
            concerns = self.review_stage()
            self.cli('solo', '1', 'start', head, 'Bookkeeper', *concerns)
        else:
            stage = 'core'
            self.cli('init', 'Export invoices')
            self.cli('stage', stage, 'March fixture', 'Inspect columns', 'Quoting not checked')
        self.cli('decision', 'core', 'Export CSV', 'PDF', 'Importable', 'Added export',
                 'measured. March rows matched', 'keep', script='receipts.py')
        self.cli('handoff', 'request')
        pending = self.cli('handoff', 'check', head, stage, '1')['pending']
        state = f'Stage: {stage}\nNext: Inspect columns\nOpen risks: Quoting not checked'
        note = (state + '\n## What changed\nMarch export\n## First action\n`git status`\n## Read first\nexport.py'
                '\n## Tried and failed\nPDF was not importable\n## Evidence\nTwo invoice fixture')
        return dict(pending=pending, state=state, note=note)

    def test_handoff_refuses_a_consistent_note_that_contradicts_the_journal(self):
        packet = self.handoff()
        before = self.journal.read_bytes()
        self.assertTrue(self.cli('handoff', 'done', data=packet)['clean'])
        for change in ('Inspect columns', 'Quoting not checked'):
            wrong = {k: v.replace(change, 'Ready to ship') if k != 'pending' else v for k, v in packet.items()}
            self.cli('handoff', 'done', data=wrong, rejected='journal boundary')
        self.assertEqual(self.cli('state'), packet['state'] + '\n')
        expected = dict(clean=True, head=packet['pending']['commit'], id=packet['pending']['id'])
        self.assertEqual(self.cli('handoff', 'done', '--journal', data=packet), expected)
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertEqual(self.cli('handoff', 'status')['pending'], packet['pending'])

    def test_handoff_next_note_must_agree_with_the_detailed_boundary(self):
        packet = self.handoff()
        self.cli('handoff', 'Skip inspection', script='run.py')
        self.cli('handoff', 'done', '--journal', data=packet, rejected='handoff next')
        self.cli('handoff', 'done', data=packet, rejected='handoff next')
        self.cli('handoff', 'Inspect columns', script='run.py')
        self.assertTrue(self.cli('handoff', 'done', '--journal', data=packet)['clean'])
        self.assertEqual(self.cli('handoff', 'status')['pending'], packet['pending'])

    def test_handoff_refuses_unsettled_review_and_changed_decision_count(self):
        packet = self.handoff()
        self.cli('review-start', 'fill-1', 'fixture', packet['pending']['commit'], '10', '70', script='run.py')
        self.cli('handoff', 'done', data=packet, rejected='pending reviews')
        self.cli('review-end', 'fill-1', 'fixture', 'unreviewed', 'Cancelled, no findings', script='run.py')
        self.assertTrue(self.cli('handoff', 'done', '--journal', data=packet)['clean'])
        self.cli('decision', 'ops', 'Local only', 'Publish', 'Not approved', 'No upload',
                 'inferred. No release approval', 'open', script='receipts.py')
        self.cli('handoff', 'done', data=packet, rejected='decision count')
        self.assertEqual(self.cli('handoff', 'status')['pending'], packet['pending'])

    def test_handoff_requires_settled_solo_review_without_consuming_transfer(self):
        packet = self.handoff(solo=True)
        self.cli('handoff', 'done', '--journal', data=packet, rejected='pending self-review')
        self.assertEqual(self.cli('recover')['pending_self_review'], '1')
        self.cli('solo', '1', 'probe', '1', 'broken', 'feb.csv', 'Extra invoice', 'blocker')
        for i in range(2, 9):
            self.cli('solo', '1', 'probe', str(i), 'holds', f'case{i}.csv', 'Matches fixture')
        self.cli('solo', '1', 'freeze', 'February leak')
        self.cli('solo', '1', 'decide', 'F1', 'accept', 'Remove February row', 'feb.csv')
        self.cli('solo', '1', 'recheck', 'F1', 'b'*40, 'fail', 'again.csv', 'Leak remains')
        self.cli('handoff', 'done', data=packet, rejected='pending self-review')
        self.assertEqual(self.cli('status')['pending_self_review'], '1')
        def git(*args):
            return subprocess.check_output(['git', *args], cwd=self.root, env=self.env, text=True).strip()
        (self.root / 'fixed.csv').write_text('month,amount\nMarch,100\n')
        git('add', 'fixed.csv')
        git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Restrict to March')
        repair = git('rev-parse', 'HEAD')
        self.cli('solo', '1', 'recheck', 'F1', repair, 'pass', 'fixed.csv', 'March only')
        self.assertIsNone(self.cli('recover')['pending_self_review'])
        old = packet['pending']
        git('checkout', '-q', '--detach', old['commit'])
        self.cli('handoff', 'done', '--journal', data=packet, rejected='self-review revision')
        self.assertEqual(self.cli('handoff', 'status')['pending'], old)
        git('checkout', '-q', '--detach', repair)
        self.assertTrue(self.cli('handoff', 'resume', str(old['id']), repair)['stale'])
        self.cli('handoff', 'request')
        packet['pending'] = self.cli('handoff', 'check', repair, old['stage'], str(old['rows']))['pending']
        self.assertTrue(self.cli('handoff', 'done', '--journal', data=packet)['clean'])
        self.assertEqual(self.cli('handoff', 'status')['pending'], packet['pending'])

    def test_strict_handoff_never_falls_back_to_an_unbound_packet(self):
        packet = self.handoff()
        ledger = self.root / '.megapack-100x-receipts.jsonl'
        ledger.unlink()
        self.cli('handoff', 'done', data=packet, rejected='decision count')
        self.journal.unlink()
        self.cli('handoff', 'done', '--journal', data=packet, rejected='journal')
        self.assertTrue(self.cli('handoff', 'done', data=packet)['clean'])  # Standalone controller compatibility.
        self.journal.symlink_to('missing')
        self.cli('handoff', 'done', data=packet, rejected='Error:')
        self.assertTrue(self.journal.is_symlink())
        self.assertEqual(self.cli('handoff', 'status')['pending'], packet['pending'])

    def test_wrapup_stages_only_the_cut_and_blocks_a_dirty_handoff(self):
        packet = self.handoff()

        def git(*args):
            return subprocess.check_output(['/usr/bin/git', *args], cwd=self.root, text=True, timeout=10,
                                           env=self.env | {'GIT_CONFIG_NOSYSTEM': '1', 'GIT_ALLOW_PROTOCOL': ''}).strip()

        # Apply the operator's path-specific staging step in the disposable repository only.
        git('switch', '-q', '-c', 'task/wrapup')
        owner = self.root / 'draft.txt'
        owner.write_text('unrelated WIP')
        (self.root / 'routes.json').write_text(json.dumps({'total': True, 'payments': False}))
        git('add', '--', 'routes.json')
        self.assertEqual(git('diff', '--cached', '--name-only'), 'routes.json')
        self.assertEqual(json.loads(git('show', ':routes.json')), {'total': True, 'payments': False})
        self.cli('handoff', 'done', '--journal', data=packet, rejected='Blocked:')
        self.assertEqual(git('branch', '--show-current'), 'task/wrapup')
        self.assertEqual(git('rev-parse', 'HEAD'), packet['pending']['commit'])
        self.assertEqual(git('ls-files', '--others', '--exclude-standard'), 'draft.txt')
        self.assertEqual(owner.read_text(), 'unrelated WIP')
        self.assertEqual(self.cli('handoff', 'status')['pending'], packet['pending'])

    def test_solo_option_is_not_a_goal_at_either_entry_point(self):
        for script, error in (('100x.py', 'option'), ('run.py', 'init GOAL')):
            self.cli('init', '--solo', script=script, rejected=error)
            self.cli('init', '--solo', '--solo', script=script, rejected=error)
            self.assertEqual(list(self.root.iterdir()), [])

    def contend_init(self):
        # Try to initialize from a separate process while the durable operation is in flight.
        self.cli('init', 'Interleaving run', '--solo', script='run.py', rejected='Error:')
        self.assertFalse(self.journal.exists())

    def test_solo_init_cannot_split_night_check_from_queue_write(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        night = runpy.run_path(str(HX / 'night.py'))
        writes = []
        def save(root, events):
            writes.append(events[-1].get('op', 'init'))
            self.contend_init()
            night['save'](root, events)
        data = io.BytesIO(b'[{"slug":"one","brief":"Inspect the export"}]')
        with patch.dict(night['dispatch'].__globals__, save=save), patch.object(sys, 'stdin', io.TextIOWrapper(data)):
            night['dispatch'](argparse.Namespace(op='init', until='2099-01-01T00:00:00Z', parallel=1))
            job = night['dispatch'](argparse.Namespace(op='next'))
            night['dispatch'](argparse.Namespace(op='claim', work=job['work'], child='one'))
        self.assertEqual(writes, ['init', 'next', 'claim'])
        self.assertEqual(os.listdir(), ['.megapack-night'])
        self.cli('init', 'New solo run', '--solo')
        self.cli('night', 'next', rejected='solo')
        self.cli('night', 'claim', job['work'], 'two', rejected='solo')
        self.cli('night', 'started', job['work'], 'one')  # Prior work still reconciles.
        self.assertEqual(self.cli('night', 'history', 'one')['history'][-1]['op'], 'started')

    def test_solo_init_cannot_split_comparison_check_from_issuance(self):
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        compare = runpy.run_path(str(HX / 'bakeoff.py'))
        plan = fixture(self.root)
        issued = []
        def encode(row):
            if isinstance(row, dict) and row.get('op') == 'request':
                issued.append(row['mission'])
                self.contend_init()
            return compare['encode'](row)
        with patch.dict(compare['operate'].__globals__, encode=encode):
            for directory in ('trial', 'bakeoff'):
                pilot = self.cli('eval', 'bakeoff', 'init', directory, '--first', '3', '--pin', data=plan)
                job = (directory, pilot['seal'], pilot['next'])
                if directory == 'trial':
                    compare['operate']('request', *job)
                else:
                    preview = compare['operate']('preview', *job)
                    # Issuance is durable and the directory lock released before entering adapter code.
                    start = Mock(side_effect=lambda *a, **kw: self.cli('init', 'New solo run', '--solo'))
                    compare['start_approved'](*job, approved_mission=preview['mission'],
                                              approved_usd_cents=preview['usd_cents'], start=start)
                    start.assert_called_once()
                self.assertEqual(compare['operate']('status', *job[:2])['outstanding']['mission'], issued[-1])
        self.assertEqual(len(issued), 2)
        self.assertEqual(compare['operate']('request', *job)['mission'], issued[-1])  # Inspect, never reissue.

    def test_solo_init_cannot_interrupt_review_binding_or_reservation(self):
        import hashlib
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        controls = runpy.run_path(str(HX / 'control.py'))
        profiles = runpy.run_path(str(Path(__file__).with_name('test_profiles.py')))
        profile = profiles['CURSOR']
        self.cli('config', *profiles['role_args']('review', profile), '--reviewed',
                 script='control.py', data=profiles['LIST'])
        def bind(**kwargs):
            self.contend_init()
            return dict(profile=profile, session='r1', has_command=False, max_mode=False)
        def reservation(session):
            self.contend_init()
            return controls['reservation_name'](session)
        adapter = Mock()
        adapter.bind_review_once.side_effect = bind
        adapter.start_review_once.side_effect = lambda **kw: self.cli('init', 'New solo run', '--solo')
        bound = controls['bind_review_once'](adapter, snapshot=dict(session='r1', revision='s1', has_command=False),
            approval=dict(profile=profile, session='r1', revision='s1', replace_command=False))
        task = b'Check an export'
        grant = dict(profile=profile, session='r1', task_sha256=hashlib.sha256(task).hexdigest(), lens='ship')
        with patch.dict(controls['start_review_once'].__globals__, reservation_name=reservation):
            controls['start_review_once'](adapter, bound=bound, approval=grant, task=task, history=[])
        adapter.start_review_once.assert_called_once()
        self.assertEqual((self.root / controls['reservation_name']('r1')).read_text().strip(), grant['task_sha256'])

    def test_host_channel_cannot_send_while_init_owns_the_directory(self):
        import socket
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        controls = runpy.run_path(str(HX / 'control.py'))
        folder = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
        self.addCleanup(os.close, folder)
        fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        client, peer = socket.socketpair()
        with client, peer:
            peer.shutdown(socket.SHUT_WR)  # A mistaken send cannot hang awaiting a response.
            peer.setblocking(False)
            host = controls['LocalHost'](client)
            profile = runpy.run_path(str(Path(__file__).with_name('test_profiles.py')))['CURSOR']
            with self.assertRaises(BlockingIOError):
                host.bind_review_once(session='r1', expected_revision='s1', replace_command=False,
                                      profile=profile, max_mode=False)
            with self.assertRaises(BlockingIOError):
                peer.recv(1)
        self.assertEqual(os.listdir(), [])

    def test_solo_is_an_init_choice_and_blocks_local_dispatch_not_recovery(self):
        self.cli('init', 'Month export', '--solo')
        self.assertEqual(self.cli('recover')['mode'], 'solo')
        before = self.journal.read_bytes()
        self.cli('init', 'Retry without solo', rejected='File exists')
        self.cli('review-start', 'one', 'host', 'a'*40, '10', '70', script='run.py', rejected='solo')
        self.assertEqual(self.cli('helpers', '5', script='control.py'), {'child_limit': 0})
        self.assertEqual(self.cli('review-call', '--plan', '--loop', 'fill-1')['decision'], 'solo')
        review = dict(builder='a', reviewer='b', status='complete', no_findings=True, findings=[], decisions=[])
        self.cli('triage', data=review, rejected='solo')
        history = dict(rounds=[dict(review, round=1, lens='ship', ready=True)])
        self.cli('review-call', '--plan', '--grind', data=history, rejected='solo')
        self.cli('night', 'start', '--reviewed', '--until', '2030-01-01T00:00:00Z',
                 '--brief', 'app', 'Do not launch', rejected='solo')
        self.assertFalse((self.root / '.megapack-night').exists())
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertEqual(self.cli('recover')['review_jobs'], {})
        self.cli('resume', 'i1', 'a'*40, 'Keep partial file', script='run.py')
        self.assertEqual(self.cli('recover')['mode'], 'solo')

    def test_solo_prevents_even_prepared_review_and_comparison_reservations(self):
        # Both directory-scoped Python bridges are exercised with recording adapters, never a service.
        self.addCleanup(os.chdir, os.getcwd())
        os.chdir(self.root)
        controls = runpy.run_path(str(HX / 'control.py'))
        compare = runpy.run_path(str(HX / 'bakeoff.py'))
        profiles = runpy.run_path(str(Path(__file__).with_name('test_profiles.py')))
        profile = profiles['CURSOR']
        pilot = self.cli('eval', 'bakeoff', 'init', 'trial', '--first', '3', '--pin', data=fixture(self.root))
        job = ('trial', pilot['seal'], pilot['next'])
        preview = self.cli('eval', 'bakeoff', 'preview', *job)
        self.cli('config', *profiles['role_args']('review', profile), '--reviewed',
                 script='control.py', data=profiles['LIST'])
        self.cli('init', 'Solo export', '--solo')
        class RecordingAdapter:
            # A custom adapter may run code even when looking up a method.
            def __getattr__(self, key):
                lookups.append(key)
                return getattr(adapter, key)
        adapter, lookups = Mock(), []
        recording = RecordingAdapter()
        bound = dict(profile=profile, session='r1', has_command=False, max_mode=False)
        approval = dict(profile=profile, session='r1', revision='s1', replace_command=False)
        with self.assertRaisesRegex(controls['Invalid'], 'solo'):
            controls['bind_review_once'](recording, snapshot=dict(session='r1', revision='s1', has_command=False),
                                         approval=approval)
        import hashlib
        task = b'Check an export'
        grant = dict(profile=profile, session='r1', task_sha256=hashlib.sha256(task).hexdigest(), lens='ship')
        with self.assertRaisesRegex(controls['Invalid'], 'solo'):
            controls['start_review_once'](recording, bound=bound, approval=grant, task=task, history=[])
        self.assertEqual(lookups, [])
        self.cli('eval', 'bakeoff', 'request', *job, rejected='solo')
        with self.assertRaisesRegex(compare['Invalid'], 'solo'):
            compare['start_approved'](*job, approved_mission=preview['mission'],
                                      approved_usd_cents=preview['usd_cents'], start=adapter.compare)
        self.assertEqual(adapter.mock_calls, [])
        self.assertEqual(list(self.root.glob('.megapack-issued-*')), [])
        self.assertEqual((self.root / 'trial/receipts.jsonl').read_bytes(), b'')
        self.assertIsNone(self.cli('eval', 'bakeoff', 'status', *job[:2])['outstanding'])

    def review_stage(self):
        self.cli('init', 'March export', '--solo')
        self.cli('rule', 'month', 'logic', 'March only', 'unit', 'fixture', 'month.py', script='run.py')
        for result in ('fail', 'pass'):
            self.cli('verify', 'month', result, 'Month ' + result, script='run.py')
        for name in ('core', 'build', 'depth', 'polish'):
            self.cli('stage', name, 'Checked ' + name)
        self.cli('stage', 'must-not-break', 'March fixture', 'Inspect columns', 'Quoting not checked')
        return ('February leaks', 'April leaks', 'Header missing', 'Names truncated', 'Missing cents',
                'Duplicate row', 'Line break splits a name', 'Empty month fails')

    def test_solo_rejects_eight_suspicions_with_a_case_and_space_duplicate(self):
        concerns = self.review_stage()
        before = self.journal.read_bytes()
        self.cli('solo', '1', 'start', 'a'*40, 'Owner', *concerns[:-1], '  fEBRUARY   LEAKS ',
                 rejected='distinct suspicions')
        self.assertEqual(self.journal.read_bytes(), before)
        self.assertEqual(self.cli('recover')['self_reviews'], [])

    def test_solo_freezes_proof_then_triages_every_break_before_rechecks(self):
        concerns = self.review_stage()
        def solo(*args, **kwargs):
            return self.cli('solo', '1', *args, **kwargs)
        self.cli('stage', 'review', 'Bypass', rejected='self-review')
        solo('start', 'a'*40, 'Bookkeeper', *concerns[:-1], rejected='suspicions')
        solo('start', 'a'*40, 'Bookkeeper', *concerns)
        solo('freeze', 'Ready', rejected='missing probe')
        solo('probe', '1', 'broken', 'blah', 'Extra row', 'blocker', rejected='proof')
        for i in range(1, 9):
            if i < 3:
                solo('probe', str(i), 'broken', f'case{i}.csv', 'Extra row', 'blocker')
            else:
                solo('probe', str(i), 'holds', f'case{i}.csv', 'Matches fixture')
        solo('decide', 'F1', 'accept', 'Extra row', 'case1.csv', rejected='freeze')
        solo('freeze', 'Two leaks')
        solo('probe', '2', 'holds', 'edited.csv', 'Attempted rewrite', rejected='frozen')
        solo('decide', 'F1', 'accept', 'Extra February invoice', 'case1.csv')
        solo('decide', 'F2', 'defer', 'Later', 'case2.csv', 'Missing April guard', rejected='blocker')
        solo('recheck', 'F1', 'b'*40, 'pass', 'fixed.csv', 'March only', rejected='triage')
        solo('decide', 'F2', 'reject', 'Timezone fixture not UTC', 'timezone.csv')
        solo('recheck', 'F1', 'a'*40, 'pass', 'fixed.csv', 'March only', rejected='revision')
        solo('recheck', 'F1', 'b'*40, 'fail', 'again.csv', 'February still present')
        self.cli('stage', 'review', 'Skip fix', rejected='self-review')
        solo('recheck', 'F1', 'b'*40, 'pass', 'fixed.csv', 'March only', rejected='revision')
        solo('recheck', 'F1', 'c'*40, 'pass', 'fixed.csv', 'March only')
        self.cli('stage', 'review', 'Self-review only')
        state = self.cli('recover')
        result, = state['self_reviews']
        self.assertFalse(result['independent'])
        self.assertEqual(result['suspicions'], list(concerns))
        self.assertEqual(result['probes']['2']['observation'], 'Extra row')
        self.assertEqual([x['result'] for x in result['rechecks']['F1']], ['fail', 'pass'])
        self.assertEqual((state['next'], state['review_jobs']), ('ship', {}))
        self.cli('verify', 'changed', 'month.py')
        self.cli('verify', 'month', 'pass', 'Changed and checked', script='run.py')
        self.cli('stage', 'must-not-break', 'Fresh test')
        self.cli('stage', 'review', 'Reuse prior self-review', rejected='self-review')

    def test_clean_solo_round_needs_another_seat_and_no_orphans(self):
        concerns = self.review_stage()
        self.cli('solo', '1', 'start', 'a'*40, 'Product Owner', *concerns)
        for i in range(1, 9):
            self.cli('solo', '1', 'probe', str(i), 'holds', f'check{i}.csv', 'Fixture matched')
        before = self.journal.read_bytes()
        self.cli('solo', '1', 'freeze', 'Looks good', rejected='second seat')
        for seat in ('product owner', 'Product  OWNER'):
            self.cli('solo', '1', 'freeze', 'Looks good', seat, 'june.csv', 'Empty month', rejected='second seat')
        self.assertEqual(self.journal.read_bytes(), before)
        self.cli('solo', '1', 'freeze', 'No breaks', 'Auditor', 'june.csv', 'Empty month kept header')
        self.cli('solo', '1', 'decide', 'F1', 'reject', 'Not found', 'check1.csv', rejected='finding')
        self.cli('stage', 'review', 'Checked from two seats')
        self.assertEqual(self.cli('recover')['self_reviews'][0]['second_seat']['proof'], 'june.csv')

    def test_gallery_matches_complete_score_and_never_infers_a_stop(self):
        pairs = [dict(brief=f'b{i}', first_on=True, votes=['A','B'] if i < 4 else ['tie','tie']) for i in range(20)]
        ballots = dict(model='fixture-v1', controls=[True, True], pairs=pairs)
        score = self.cli('eval', 'bakeoff', 'score', data=ballots)
        export = ('eval', 'bakeoff', 'gallery', '2026-12-27')
        target = self.root / 'bakeoff-2026-12-27.md'
        packet = dict(ballots=ballots, score=score)
        self.cli(*export, data=dict(packet, score=dict(score, verdict='ahead')), rejected='score')
        self.cli(*export, data=dict(packet, stop={'reason':'ahead-unreachable'}), rejected='gallery')
        self.assertFalse(target.exists())
        result = self.cli(*export, data=packet)
        self.assertEqual(result['file'], target.name)
        self.assertEqual(target.stat().st_mode & 0o777, 0o600)
        text = target.read_text()
        self.assertIn('Verdict: not shown\n', text)
        self.assertIn('Decisive pairs: 4', text)
        self.assertIn('Stop: not recorded', text)
        self.assertNotIn('ahead-unreachable', text)
        self.assertEqual(json.loads(text.split('```json\n')[1].split('\n```')[0]), packet)
        self.cli(*export, data=packet, rejected='exists')
        self.assertEqual(target.read_text(), text)
        self.assertEqual(list(self.root.iterdir()), [target])

    def test_partial_gallery_requires_explicit_stop_and_refuses_padding_or_false_limit(self):
        rows = [dict(brief=f'b{i}', first_on=True, votes=['A','B'] if i < 4 else ['tie','tie']) for i in range(19)]
        ballots = dict(model='fixture-v1', controls=[True,True], pairs=rows)
        stop = dict(reason='ahead-unreachable', planned=20, receipt='stop-17')
        packet = dict(ballots=ballots, stop=stop)
        export = ('eval', 'bakeoff', 'gallery')
        self.cli(*export, '2025-02-29', data=packet, rejected='date')
        for bad in [dict(ballots=ballots), dict(packet, stop=dict(stop,receipt='')),
                    dict(packet, ballots=dict(ballots, pairs=rows[:4])),
                    dict(packet, ballots=dict(ballots, pairs=rows+[rows[0]])),
                    dict(packet, ballots=dict(ballots, pairs=rows[:-1]+[rows[0]]))]:
            self.cli(*export, '2026-12-27', data=bad, rejected='FAIL:')
        self.assertFalse(list(self.root.iterdir()))
        self.cli(*export, '2026-12-27', data=packet)
        text = (self.root / 'bakeoff-2026-12-27.md').read_text()
        self.assertIn('Incomplete: 19 of 20 pairs', text)
        self.assertIn('Stop: ahead-unreachable (stop-17)', text)
        self.assertIn('Decisive pairs: 4', text)
        self.assertNotIn('Verdict:', text)
        self.assertNotIn('two_sided_p', text)
        self.assertEqual(json.loads(text.split('```json\n')[1].split('\n```')[0]), packet)
        self.cli('eval', 'bakeoff', 'score', data=ballots, rejected='three pilot or twenty')

    def test_fix_checks_status_and_response_body_without_touching_owner_edits(self):
        draft = self.root / 'handler.py'
        draft.write_text('unfinished owner edit')
        self.assertEqual(self.cli('proof', 'status')['proof']['status'], 'not-started')
        self.assertEqual(list(self.root.iterdir()), [draft])
        expected = '401:expired'
        self.cli('proof', 'start', 'fix', 'checkout', 'Show expired session', expected)
        for i, (status, body) in enumerate([(500, '{"error":"null"}'), (401, '{"error":"null"}'),
                                            (401, '{"error":"expired"}')]):
            observed = f"{status}:{json.loads(body)['error']}"
            self.cli('proof', 'try', '--after' if i else '--before', 'checkout', f'v{i}', observed,
                     '--expect', expected, code=int(i == 1))
        events = self.cli('proof', 'report')['events']
        self.assertEqual([(e['observed'], e['outcome']) for e in events[1:]],
                         [('500:null', 'fail'), ('401:null', 'fail'), ('401:expired', 'pass')])
        self.assertEqual(draft.read_text(), 'unfinished owner edit')
        self.assertEqual({p.name for p in self.root.iterdir()}, {'handler.py', '.megapack-100x-receipts.jsonl'})

    def test_export_receipt_compares_supplied_rows_after_offline_csv_parsing(self):
        path = self.root / 'invoices.csv'
        expected = 'March, Ltd:125;Beta:250'
        self.cli('proof', 'start', 'feature', 'invoices', 'Export March invoices', expected)
        self.cli('proof', 'try', '--before', 'invoices', 'base', 'No download', '--expect', expected)
        good = 'name,cents\n"March, Ltd",125\nBeta,250\n'
        for i, content in enumerate((good + 'April,400\n', good)):
            path.write_text(content)
            with path.open(newline='') as stream:
                observed = ';'.join(f"{row['name']}:{row['cents']}" for row in csv.DictReader(stream))
            result = self.cli('proof', 'try', '--after', 'invoices', f'edit{i}', observed,
                              '--expect', expected, code=1-i)
            self.assertEqual(result['proof']['status'], 'failed' if i == 0 else 'reported-pass')
        self.assertEqual(self.cli('proof', 'report')['events'][-2]['observed'], expected + ';April:400')
        self.assertEqual(path.read_text(), good)


if __name__ == '__main__':
    unittest.main()
