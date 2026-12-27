"""Synthetic offline bake-off, through the real compatibility entry point."""
import hashlib
import io
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import zlib


PACK = Path(__file__).resolve().parents[1]
ENTRY = PACK / 'toolkit/hundredx/100x.py'
INIT = ('init', 'trial', '--first', '3', '--pin')


def digest(value):
    return hashlib.sha256(value.encode()).hexdigest()


def fixture(root):
    # Private, synthetic Git objects. Don't read the checkout, use its configuration or commit anything.
    git = root / '.git'
    (git / 'refs').mkdir(parents=True)

    def obj(kind, data):
        raw = f'{kind} {len(data)}\0'.encode() + data
        oid = hashlib.sha1(raw).hexdigest()
        path = git / 'objects' / oid[:2] / oid[2:]
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(zlib.compress(raw))
        return oid

    tree = obj('tree', b'')
    revision = obj('commit', f'tree {tree}\n\nfixture\n'.encode())
    (git / 'HEAD').write_text(revision + '\n')
    (root / '.gitignore').write_text('trial/\nbakeoff/\n.worktrees/\n')
    return dict(reviewed=True, revision=revision, seed=42, host='offline-fixture', environment='test-v1',
                tools=['read', 'edit'], guidance='Private treatment text', allow_rejudge=True,
                builder=dict(model='test-builder-v1', effort='max', context='300k', max_mode=False),
                judge=dict(model='test-judge-v1', effort='high', context='300k', max_mode=False),
                usd_cents=dict(arm=100, judge=50, total=1000),
                briefs=[dict(id=f'b{i}', brief=f'Count {i} rows', checks=['Keep order']) for i in range(20)],
                controls=[dict(brief=f'Sum {i} rows', checks=['Correct sum'], A=digest(f'a{i}'),
                               B=digest(f'b{i}'), expected='AB'[i]) for i in range(2)])


class Bakeoff(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.plan = fixture(self.root)
        self.env = dict(HOME=temp.name, TMPDIR=temp.name, PATH=temp.name, GIT_DIR='not-a-repo')
        self.number = 0

    def cli(self, *args, data=None, code=0):
        raw = data if isinstance(data, str) else json.dumps(data)
        result = subprocess.run([sys.executable, '-IB', ENTRY, 'eval', 'bakeoff', *args],
                                cwd=self.root, env=self.env, input=raw, text=True, capture_output=True, timeout=10)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(result.returncode, code, result.stderr)
        if code:
            self.assertTrue(result.stderr)
            self.assertFalse(result.stdout)
            self.assertNotIn('Private treatment', result.stderr)
        else:
            return json.loads(result.stdout)

    def init(self):
        self.status = self.cli(*INIT, data=self.plan)
        self.run_id = ('trial', self.status['seal'])
        return self.status

    def request(self, *flags):
        return self.cli('request', *self.run_id, self.status['next'], *flags)

    def envelope(self, job):
        self.number += 1
        req = job['request']
        submission = (dict(sha256=digest(req['job'])) if req['role'] == 'arm' else
                      dict(vote='A', why='The first build kept row order.', blind=True))
        return dict(mission=job['mission'], actual=req, session=f's-{self.number}', receipt=f'r-{self.number}',
                    started=self.number * 60, stopped=self.number * 60 + 30, result='ok', submission=submission)

    def submit(self, envelope, *flags, code=0):
        status = self.cli('submit', *self.run_id, self.status['next'], *flags, data=envelope, code=code)
        if code == 0:
            self.status = status

    def test_pilot_pins_three_private_pairs_and_checks_each_host_request(self):
        status = self.init()
        self.assertEqual(status['briefs'], ['b0', 'b1', 'b2'])
        self.assertEqual(status['estimate'], dict(arms=6, judges=8, usd_cents=1000, serial_minutes=360))
        self.assertEqual(status['decisive_pairs'], dict(minimum=0, maximum=3, minimum_for_ahead=6, required_briefs=20))
        self.assertFalse(status['launched'])
        self.assertNotIn('Private treatment', json.dumps(status))
        self.assertFalse((self.root / '.worktrees').exists())
        self.assertEqual(status, self.cli('status', *self.run_id))
        self.cli(*INIT, data=self.plan, code=2)
        self.cli('ballots', *self.run_id, code=2)
        self.cli('request', *self.run_id, 'other', code=2)
        self.cli('status', 'trial', '0' * 64, code=2)
        tasks, folders = {}, set()
        for _ in range(6):
            job = self.request()
            req = job['request']
            self.assertFalse(job['launched'])
            self.assertEqual(job, self.request())
            for k, v in self.plan['builder'].items():
                self.assertEqual(req[k], v)
            self.assertEqual(req['revision'], self.plan['revision'])
            self.assertEqual(req['timeout_seconds'], 1200)
            self.assertTrue(req['cwd'].startswith('.worktrees/'))
            folders.add(req['cwd'])
            path = self.root / req['task_file']
            self.assertEqual(path.parent, self.root / 'trial')
            self.assertFalse(path.stat().st_mode & 0o077)
            self.assertEqual(digest(path.read_text()), req['task_sha256'])
            task = json.loads(path.read_text())
            self.assertNotIn('first_on', task)
            tasks.setdefault(task['brief'], []).append(task)
            self.submit(self.envelope(job))
        self.assertEqual(len(folders), 6)
        self.assertEqual(len(tasks), 3)
        for pair in tasks.values():
            self.assertCountEqual([t.pop('guidance', None) for t in pair], [None, self.plan['guidance']])
            self.assertEqual(pair[0], pair[1])

    def test_documented_synthetic_plan_runs_with_fixture_revision(self):
        guide = ENTRY.with_name('COMPAT.md').read_text()
        plan = json.loads(guide.split('**Plan example, synthetic values only.**')[1].split('```json')[1].split('```')[0])
        plan['revision'] = self.plan['revision']
        status = self.cli(*INIT, data=plan)
        self.assertEqual(status['estimate']['usd_cents'], 1000)
        self.assertFalse(status['launched'])

    def test_twenty_and_default_directory(self):
        self.plan['usd_cents']['total'] = 6100
        info = self.cli('init', '--first', '20', '--pin', data=self.plan)
        self.assertTrue((self.root / 'bakeoff/frozen.json').is_file())
        self.assertEqual(info['estimate'], dict(arms=40, judges=42, usd_cents=6100, serial_minutes=2060))
        self.assertEqual(info['decisive_pairs'], dict(minimum=0, maximum=20, minimum_for_ahead=6, required_briefs=20))
        self.assertEqual(len(info['briefs']), 20)

    def test_invalid_plan_paths_and_partial_or_unchecked_estimates_write_nothing(self):
        plan = self.plan
        for args in [INIT[:-1], (*INIT, '--launch'), (*INIT, '--pin'), ('init', 'trial', '--first', '4', '--pin'),
                     *(('init', name, '--first', '3', '--pin') for name in ('../trial', 'x/y', '.git', 'unignored'))]:
            self.cli(*args, data=plan, code=2)
        for patch in [dict(reviewed=False), dict(seed=True), dict(revision='0' * 40), dict(briefs=plan['briefs'][:2]),
                      dict(briefs=[plan['briefs'][0]] * 3), dict(tools=['read', 'read']), dict(command='touch file'),
                      dict(controls=plan['controls'][:1]), dict(judge=dict(plan['judge'], context='1m')),
                      dict(builder=dict(plan['builder'], model='test-1m')), dict(builder=dict(plan['builder'], max_mode=True)),
                      dict(usd_cents=dict(arm=100, judge=50, total=999)), dict(usd_cents=dict(arm=True, judge=50, total=406)),
                      dict(usd_cents=dict(arm=-1, judge=50, total=394)), dict(usd_cents=dict(arm=100, judge=50))]:
            self.cli(*INIT, data=dict(plan, **patch), code=2)
        for raw in ['[' * 2000, 'x' * 1048577, '{"reviewed":true,' + json.dumps(plan)[1:]]:
            self.cli(*INIT, data=raw, code=2)
        self.assertFalse((self.root / 'trial').exists())
        self.assertFalse((self.root / 'unignored').exists())

    def test_duplicate_work_unsafe_workspace_and_changed_head_fail_closed(self):
        repeated = [dict(self.plan['briefs'][0], id=f'copy-{i}') for i in range(3)]
        self.cli(*INIT, data=dict(self.plan, briefs=repeated), code=2)
        link = self.root / '.worktrees'
        link.symlink_to(self.root)
        self.cli(*INIT, data=self.plan, code=2)
        link.unlink()
        self.init()
        link.symlink_to(self.root)
        self.cli('request', *self.run_id, self.status['next'], code=2)
        link.unlink()
        job = self.request()
        link.mkdir()
        cwd = self.root / job['request']['cwd']
        cwd.symlink_to(self.root)
        self.cli('request', *self.run_id, self.status['next'], code=2)
        cwd.unlink()
        (self.root / '.git/HEAD').write_text('a' * 40 + '\n')
        self.cli('request', *self.run_id, self.status['next'], code=2)

    def test_links_and_changes_are_never_trusted(self):
        directory = self.root / 'trial'
        directory.symlink_to(self.root)
        self.cli(*INIT, data=self.plan, code=2)
        directory.unlink()
        self.init()
        job = self.request()
        task = self.root / job['request']['task_file']
        text = task.read_text()
        task.write_text('edited')
        self.cli('request', *self.run_id, self.status['next'], code=2)
        self.submit(self.envelope(job), code=2)
        task.write_text(text)
        alias = directory / 'alias'
        task.rename(alias)
        task.symlink_to(alias)
        self.cli('request', *self.run_id, self.status['next'], code=2)
        task.unlink()
        task.hardlink_to(alias)
        self.cli('request', *self.run_id, self.status['next'], code=2)
        alias.unlink()
        frozen = directory / 'frozen.json'
        frozen.write_bytes(frozen.read_bytes() + b' ')
        self.cli('status', *self.run_id, code=2)

    def test_mission_result_envelope_and_replay(self):
        self.init()
        original = self.envelope(self.request())
        for patch in [dict(mission=digest('stale')), dict(submission=None), dict(submission={'sha256': '../bad'}),
                      dict(submission={'vote': 'A'}), dict(stopped=20), dict(stopped=1300), dict(started=True),
                      dict(approved=True), dict(result='timeout'), dict(session=''), dict(receipt='../../file'),
                      dict(actual=dict(original['actual'], cwd='other'))]:
            self.submit(dict(original, **patch), code=2)
        self.submit(original)
        self.submit(original, code=2)
        fresh = self.envelope(self.request())
        for key in ('session', 'receipt', 'started'):
            self.submit(dict(fresh, **{key: original[key]}), code=2)
        self.submit(fresh)
        self.assertEqual(self.status, self.cli('status', *self.run_id))

    def test_model_substitution_stops_the_queue(self):
        self.init()
        receipt = self.envelope(self.request())
        receipt['actual']['model'] = 'other-model'
        self.submit(receipt, code=3)
        self.assertEqual(self.cli('status', *self.run_id)['state'], 'identity-mismatch')
        self.cli('request', *self.run_id, self.status['next'], code=2)
        self.cli('ballots', *self.run_id, code=2)

    def test_missing_or_substituted_actual_identity_is_never_accepted(self):
        for key, value in [('context', '1m'), ('max_mode', 0), ('effort', 'low'), ('host', 'other'), ('model', None)]:
            with self.subTest(field=key), tempfile.TemporaryDirectory(dir=self.root) as folder:
                parent, self.root = self.root, Path(folder)
                try:
                    self.plan = fixture(self.root)
                    self.init()
                    receipt = self.envelope(self.request())
                    if value is None:
                        del receipt['actual'][key]
                    else:
                        receipt['actual'][key] = value
                    self.submit(receipt, code=3)
                    self.assertEqual(self.cli('status', *self.run_id)['state'], 'identity-mismatch')
                finally:
                    self.root = parent

    def test_broken_blind_without_permission_blocks_export(self):
        self.plan['allow_rejudge'] = False
        self.init()
        for _ in range(6):
            self.submit(self.envelope(self.request()))
        bad = self.envelope(self.request())
        for patch in [dict(vote='on'), dict(blind=1), dict(why=''), dict(sha256=digest('wrong'))]:
            self.submit(dict(bad, submission=dict(bad['submission'], **patch)), code=2)
        bad['submission']['blind'] = False
        self.submit(bad)
        self.assertEqual(self.status['state'], 'broken-blind')
        self.assertIsNone(self.status['next'])
        self.cli('ballots', *self.run_id, code=2)

    def accepted_jobs(self, count):
        records = []
        for _ in range(count):
            packet = self.request()
            row = self.envelope(packet)
            self.submit(row)
            records.append((packet, row))
        return records

    def invalidate(self, packet, receipt, code=0):
        result = self.cli('invalidate', *self.run_id, packet['request']['job'], '--receipt', receipt,
                          data={'reason': 'The rationale links to an identifying artifact.'}, code=code)
        if not code:
            self.status = result

    def test_reconcile_issued_judgment_before_invalidating_a_previous_vote(self):
        self.init()
        original, accepted = self.accepted_jobs(7)[-1]
        journal = self.root / 'trial/receipts.jsonl'
        for outcome in ('ok', 'failed', 'timeout'):
            packet = self.request()
            row = self.envelope(packet)
            if outcome != 'ok':
                row.update(result=outcome, submission=None)
            if outcome == 'timeout':
                row['stopped'] = row['started'] + 1800
            before = journal.read_bytes()
            self.invalidate(original, accepted['receipt'], code=2)
            self.submit(dict(row, mission=digest('wrong mission')), code=2)
            self.assertEqual(self.request(), packet)
            self.assertEqual(before, journal.read_bytes())
            status = self.cli('status', *self.run_id)
            self.assertEqual(status['outstanding'], dict(job=packet['request']['job'], mission=row['mission']))
            self.cli('ballots', *self.run_id, code=2)
            self.submit(row)
            self.assertIsNone(self.status['outstanding'])
        pending = self.status['next']
        self.invalidate(original, accepted['receipt'])
        self.assertEqual(self.status['state'], 'needs-rejudge')
        self.number += 30  # Keep the fresh session after the reported timeout.
        self.submit(self.envelope(self.request('--approved-rejudge')), '--approved-rejudge')
        self.assertEqual(self.status['next'], pending)
        self.assertEqual(self.status['failed'], 2)
        self.assertEqual(self.cli('status', *self.run_id), self.status)

    def reconcile_once(self, outcome):
        self.init()
        original, accepted = self.accepted_jobs(7)[-1]
        row = self.envelope(self.request())
        self.invalidate(original, accepted['receipt'], code=2)
        if outcome != 'ok':
            row.update(result=outcome, submission=None)
        if outcome == 'timeout':
            row['stopped'] = row['started'] + 1800
            self.number += 30
        self.submit(row)
        pending = self.status['next']
        self.invalidate(original, accepted['receipt'])
        self.assertEqual(self.status['state'], 'needs-rejudge')
        self.submit(self.envelope(self.request('--approved-rejudge')), '--approved-rejudge')
        self.assertEqual(self.status['next'], pending)
        self.assertEqual(self.status['failed'], int(outcome != 'ok'))
        self.assertEqual(self.cli('status', *self.run_id), self.status)

    def test_void_immediately_after_success(self):
        self.reconcile_once('ok')

    def test_void_immediately_after_failure(self):
        self.reconcile_once('failed')

    def test_void_immediately_after_timeout(self):
        self.reconcile_once('timeout')

    def check_terminal_void(self, state):
        identity = state == 'identity-mismatch'
        self.plan['allow_rejudge'] = identity
        self.init()
        original, accepted = self.accepted_jobs(7)[-1]
        row = self.envelope(self.request())
        if identity:
            row['actual']['model'] = 'other-model'
        else:
            row['submission']['blind'] = False
        self.submit(row, code=3 if identity else 0)
        status = self.cli('status', *self.run_id)
        self.assertEqual(status['state'], state)
        self.assertIsNone(status['outstanding'])
        self.invalidate(original, accepted['receipt'])
        self.assertEqual(self.status, dict(status, quarantined=status['quarantined'] + 1))
        self.assertEqual(self.cli('status', *self.run_id), self.status)
        self.assertIsNone(self.status['next'])
        self.invalidate(original, accepted['receipt'], code=2)
        self.cli('request', *self.run_id, original['request']['job'], '--approved-rejudge', code=2)
        self.cli('ballots', *self.run_id, code=2)

    def test_void_after_identity_halt_does_not_restart_run(self):
        self.check_terminal_void('identity-mismatch')

    def test_void_after_disclosure_halt_does_not_restart_run(self):
        self.check_terminal_void('broken-blind')

    def test_unissued_or_forged_request_cannot_authorize_a_submission(self):
        self.init()
        api = runpy.run_path(str(ENTRY.with_name('bakeoff.py')))
        frozen = json.loads((self.root / 'trial/frozen.json').read_text())
        with patch('os.getcwdb', return_value=os.fsencode(self.root)):
            run = api['Run'](frozen, self.status['seal'], 'trial')
        job = self.status['next']
        row = self.envelope(run.request(job, False))
        self.submit(row, code=2)
        journal = self.root / 'trial/receipts.jsonl'
        self.assertEqual(journal.read_bytes(), b'')
        record = dict(op='request', job=job, approved_rejudge=False, mission=digest('forged'))
        journal.write_text(json.dumps(record) + '\n')
        self.cli('status', *self.run_id, code=2)
        self.submit(row, code=2)

    def test_retroactive_invalidation_after_later_judgments_replays_exact_receipt(self):
        self.init()
        records = self.accepted_jobs(9)
        previous_next = self.status['next']
        original, row = records[6]
        journal = self.root / 'trial/receipts.jsonl'
        before = journal.read_bytes()
        self.invalidate(records[0][0], records[0][1]['receipt'], code=2)  # never a builder
        self.invalidate(original, records[7][1]['receipt'], code=2)  # different judge
        self.invalidate(original, 'unknown', code=2)
        self.assertEqual(before, journal.read_bytes())
        self.invalidate(original, row['receipt'])
        self.assertTrue(journal.read_bytes().startswith(before))
        self.assertEqual(self.status['state'], 'needs-rejudge')
        self.assertEqual(self.status['next'], original['request']['job'])
        self.assertEqual(self.status, self.cli('status', *self.run_id))
        self.invalidate(original, row['receipt'], code=2)
        self.cli('ballots', *self.run_id, code=2)
        again = self.request('--approved-rejudge')
        fresh = self.envelope(again)
        fresh['submission']['vote'] = 'B'
        self.submit(fresh, '--approved-rejudge')
        self.assertEqual(previous_next, self.status['next'])
        self.assertEqual(self.status['quarantined'], 1)
        self.invalidate(original, row['receipt'], code=2)  # a stale receipt cannot void its replacement
        self.invalidate(again, fresh['receipt'])
        self.assertEqual(self.cli('status', *self.run_id)['state'], 'broken-blind')

    def test_completed_run_can_be_reopened_only_to_remove_a_compromised_judgment(self):
        self.init()
        records = self.accepted_jobs(14)
        before = self.cli('ballots', *self.run_id)
        target = next((job, row) for job, row in records[6:]
                      if json.loads((self.root / job['request']['task_file']).read_text())['brief'] == 'Count 0 rows')
        self.invalidate(target[0], target[1]['receipt'])
        self.assertEqual('needs-rejudge', self.cli('status', *self.run_id)['state'])
        self.cli('ballots', *self.run_id, code=2)
        self.cli('request', *self.run_id, self.status['next'], code=2)
        fresh = self.envelope(self.request('--approved-rejudge'))
        fresh['submission']['vote'] = 'B'
        self.submit(fresh, '--approved-rejudge')
        self.assertEqual(self.status['state'], 'complete')
        before['pairs'][0]['votes'][0] = 'B'
        self.assertEqual(before, self.cli('ballots', *self.run_id))

    def test_one_replacement_across_different_judges_then_permanent_halt(self):
        self.init()
        self.accepted_jobs(6)
        for i in range(2):
            job = self.request()
            row = self.envelope(job)
            row['submission']['blind'] = False
            self.submit(row)
            if not i:
                self.submit(self.envelope(self.request('--approved-rejudge')), '--approved-rejudge')
        self.assertEqual(self.status['quarantined'], 2)
        self.assertEqual(self.status['state'], 'broken-blind')
        self.assertIsNone(self.status['next'])
        self.assertEqual(self.status, self.cli('status', *self.run_id))
        self.cli('request', *self.run_id, job['request']['job'], '--approved-rejudge', code=2)
        self.cli('ballots', *self.run_id, code=2)

    def test_replacement_mission_refuses_reuse_and_existing_workspace(self):
        self.init()
        self.accepted_jobs(6)
        original = self.request()
        original_dir = self.root / original['request']['cwd']
        original_dir.mkdir(parents=True)
        (original_dir / 'notes').write_text('private')
        row = self.envelope(original)
        row['submission']['blind'] = False
        self.submit(row)
        new_dir = original_dir.with_name(original_dir.name + '-replacement')
        new_dir.mkdir()
        self.cli('request', *self.run_id, self.status['next'], '--approved-rejudge', code=2)
        new_dir.rmdir()
        fresh = self.request('--approved-rejudge')
        self.assertEqual(self.root / fresh['request']['cwd'], new_dir)
        self.assertNotEqual(original_dir, new_dir)
        self.assertEqual(fresh, self.request('--approved-rejudge'))
        self.assertNotEqual(fresh['mission'], original['mission'])
        journal = self.root / 'trial/receipts.jsonl'
        before = journal.read_bytes()
        new_dir.symlink_to(original_dir, target_is_directory=True)
        self.cli('request', *self.run_id, self.status['next'], '--approved-rejudge', code=2)
        new_dir.unlink()
        new_dir.mkdir()
        self.assertEqual(self.request('--approved-rejudge'), fresh)
        self.assertEqual(journal.read_bytes(), before)
        fresh_row = self.envelope(fresh)
        self.submit(dict(fresh_row, actual=original['request']), '--approved-rejudge', code=2)
        self.submit(fresh_row, '--approved-rejudge')
        self.assertEqual('private', (original_dir / 'notes').read_text())

    def test_first_on_and_vote_order_follow_observed_artifacts_not_the_key(self):
        # Fix only randomness in the synthetic freeze to guarantee both orientations in every test run.
        api = runpy.run_path(str(ENTRY.with_name('bakeoff.py')))
        plan = io.TextIOWrapper(io.BytesIO(json.dumps(self.plan).encode()))
        cwd = Path.cwd()
        try:
            os.chdir(self.root)
            with patch('secrets.randbits', side_effect=[1, 0, 1]), patch.object(sys, 'stdin', plan):
                self.status = api['main'](list(INIT))
        finally:
            os.chdir(cwd)
            plan.close()
        self.run_id = ('trial', self.status['seal'])
        arms, views = {}, {}
        patterns = {brief['brief']: pattern for brief, pattern in
                    zip(self.plan['briefs'][:3], [('A', 'B'), ('B', 'A'), ('tie', 'A')])}
        for _ in range(14):
            packet = self.request()
            req = packet['request']
            task = json.loads((self.root / req['task_file']).read_text())
            row = self.envelope(packet)
            if req['role'] == 'arm':
                arms.setdefault(task['brief'], {})[row['submission']['sha256']] = 'guidance' in task
            elif task['brief'] in arms:
                pair = views.setdefault(task['brief'], [])
                self.assertEqual(set(req['inputs'].values()), set(arms[task['brief']]))
                row['submission']['vote'] = patterns[task['brief']][len(pair)]
                pair.append((arms[task['brief']][req['inputs']['A']], row['submission']['vote']))
            self.submit(row)
        self.assertEqual({pair[0][0] for pair in views.values()}, {False, True})
        expected = []
        for brief in self.plan['briefs'][:3]:
            (first, vote1), (second, vote2) = views[brief['brief']]
            self.assertNotEqual(first, second)
            expected.append(dict(brief=brief['id'], first_on=first, votes=[vote1, vote2]))
        self.assertEqual(len({tuple(row['votes']) for row in expected}), 3)
        self.assertEqual(expected, self.cli('ballots', *self.run_id)['pairs'])

    def test_swapped_blind_tasks_quarantine_and_balanced_ballots(self):
        self.init()
        for _ in range(6):
            self.submit(self.envelope(self.request()))
        orientations = {}
        for i in range(8):
            job = self.request()
            req = job['request']
            self.assertEqual((req['role'], req['timeout_seconds']), ('judge', 1800))
            self.assertEqual(req['model'], self.plan['judge']['model'])
            task = json.loads((self.root / req['task_file']).read_text())
            for key in ('guidance', 'expected', 'first_on', 'control'):
                self.assertNotIn(key, task)
            orientations.setdefault(task['brief'], []).append(req['inputs'])
            receipt = self.envelope(job)
            if i == 0:
                receipt['submission']['why'] = 'the skill-on arm looked better'
                self.submit(receipt)
                self.assertEqual(self.status['quarantined'], 1)
                self.cli('request', *self.run_id, self.status['next'], code=2)
                again = self.request('--approved-rejudge')
                self.assertEqual(again['request'], dict(req, cwd=req['cwd'] + '-replacement'))
                self.assertNotEqual(again['mission'], job['mission'])
                fresh = self.envelope(again)
                self.submit(dict(fresh, session=receipt['session']), '--approved-rejudge', code=2)
                self.submit(fresh, '--approved-rejudge')
            else:
                self.submit(receipt)
        self.assertEqual(self.status['state'], 'complete')
        self.assertEqual(self.status['quarantined'], 1)
        for name, views in orientations.items():
            if name.startswith('Count'):
                a, b = views
                self.assertEqual(a, dict(A=b['B'], B=b['A']))
        ballots = self.cli('ballots', *self.run_id)
        self.assertEqual(ballots['model'], 'test-builder-v1')
        self.assertEqual(sorted(ballots['controls']), [False, True])
        self.assertEqual([p['votes'] for p in ballots['pairs']], [['A', 'A']] * 3)
        self.assertTrue(all(type(p['first_on']) is bool for p in ballots['pairs']))
        self.assertEqual([p['brief'] for p in ballots['pairs']], self.status['briefs'])

    def test_explicit_failures_are_not_retried_or_omitted(self):
        self.init()
        while self.status['next']:
            receipt = self.envelope(self.request())
            if self.number == 1:
                receipt.update(result='missing-output', submission=None)
            self.submit(receipt)
            self.assertLessEqual(self.number, 14)
        ballots = self.cli('ballots', *self.run_id)
        self.assertEqual(self.number, 12)
        self.assertEqual(self.status['failed'], 1)
        self.assertEqual(len(ballots['pairs']), 3)
        self.assertEqual(sum(p['votes'] == ['failed', 'failed'] for p in ballots['pairs']), 1)


if __name__ == '__main__':
    unittest.main()
