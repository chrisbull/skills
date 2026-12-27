"""Run only the local dispatcher, in private synthetic projects and fresh processes."""
import concurrent.futures
import json
from pathlib import Path
import runpy
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
CLI = str(PACK / 'toolkit' / 'hundredx' / 'night.py')
UNTIL = '2030-01-01T02:00:00+02:00'
DEADLINE = 1893456000
BRIEFS = [{'slug': name, 'brief': 'private-example ' + name} for name in ('one', 'two', 'three')]
# Keep clock control out of the shipped CLI. Each call still reloads state from disk.
CLOCK = '''import runpy, sys, time
now = int(sys.argv[1])
time.time = lambda: now
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")'''


class Night(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=PACK / 'tests')
        self.addCleanup(temp.cleanup)
        self.project = Path(temp.name)
        self.root = self.project / '.megapack-night'
        self.now = DEADLINE - 7200

    def cli(self, *args, data='', ok=True):
        p = subprocess.run([sys.executable, '-IB', '-c', CLOCK, str(self.now), CLI, *args],
                           cwd=self.project, text=True, capture_output=True, input=data, timeout=15)
        self.assertNotIn('Traceback', p.stderr)
        self.assertNotIn('private-example', p.stdout + p.stderr)
        self.assertNotIn(str(self.project), p.stdout + p.stderr)
        self.assertEqual(p.returncode, 0 if ok else 2, p.stderr or p.stdout)
        if ok:
            return json.loads(p.stdout)
        self.assertFalse(p.stdout)
        self.assertTrue(p.stderr)

    def init(self, *args, briefs=BRIEFS, ok=True):
        return self.cli('init', '--reviewed', '--until', UNTIL, *args, data=json.dumps(briefs), ok=ok)

    def claim(self, child):
        job = self.cli('next')
        self.cli('claim', job['work'], child)
        return job

    def test_reviewed_bounded_input_private_isolated_folders_and_no_reset(self):
        self.cli('init', '--until', UNTIL, data=json.dumps(BRIEFS), ok=False)
        self.cli('init', '--reviewed', '--until', '2030-01-01T00:00', data=json.dumps(BRIEFS), ok=False)
        self.init('--parallel', '0', ok=False)
        for bad in ([], BRIEFS * 2, [{'slug': '../escape', 'brief': 'test'}],
                    [{'slug': 'one', 'brief': 'x' * 100000}], [dict(BRIEFS[0], run='private-example')]):
            self.init(briefs=bad, ok=False)
        self.assertFalse(self.root.exists())
        self.assertEqual(self.init()['parallel'], 2)
        self.init(ok=False)
        for brief in BRIEFS:
            folder = self.root / brief['slug']
            self.assertEqual((folder / 'brief.txt').read_text().strip(), brief['brief'])
            self.assertEqual(folder.stat().st_mode & 0o077, 0)
        self.assertEqual((self.root / 'state.json').stat().st_mode & 0o077, 0)

    def test_reservation_survives_restart_and_exact_receipts_only(self):
        self.init('--parallel', '1')
        job = self.cli('next')
        work = job['work']
        self.assertEqual(self.project / job['folder'], self.root / 'one')
        self.assertEqual(self.cli('status')['jobs'][0]['work'], work)
        self.assertIsNone(self.cli('next')['work'])
        self.cli('receipt', work, 'worker', 'done', data='premature', ok=False)
        self.cli('claim', work, 'worker')
        self.cli('claim', work, 'different', ok=False)
        self.cli('receipt', work, 'different', 'done', data='bad child', ok=False)
        self.cli('receipt', '0' * 32, 'worker', 'done', data='bad work', ok=False)
        self.cli('receipt', work, 'worker', 'done', data='   ', ok=False)
        self.assertEqual(self.cli('status')['jobs'][0]['state'], 'running')
        self.cli('receipt', work, 'worker', 'done', data='private-example proof')
        self.cli('receipt', work, 'worker', 'failed', data='stale', ok=False)
        self.assertEqual(self.cli('report')['jobs'][0]['state'], 'done')
        self.assertEqual(self.cli('next')['slug'], 'two')

    def test_handoff_and_one_retry_then_block_with_reason(self):
        self.init('--parallel', '1')
        first = self.claim('a')
        self.cli('receipt', first['work'], 'a', 'failed', data='timeout')
        retry = self.claim('b')
        self.assertEqual((retry['slug'], retry['mode'], retry['attempt']), ('one', 'retry', 2))
        self.cli('receipt', retry['work'], 'b', 'handoff', data='private-example checkpoint')
        resume = self.claim('c')
        self.assertEqual((resume['slug'], resume['mode'], resume['attempt']), ('one', 'resume', 2))
        self.assertEqual(len({x['work'] for x in (first, retry, resume)}), 3)
        event = json.loads((self.root / 'state.json').read_text())[resume['last_receipt']]
        self.assertEqual((event['child'], event['note']), ('b', 'private-example checkpoint'))
        self.cli('receipt', retry['work'], 'b', 'done', data='stale', ok=False)
        self.cli('receipt', resume['work'], 'c', 'failed', data='tests-failed\nprivate-example')
        job = self.cli('report')['jobs'][0]
        self.assertEqual((job['state'], job['reason']), ('blocked', 'tests-failed'))
        self.assertEqual(self.cli('next')['slug'], 'two')

    def test_final_hour_allows_only_continuations_and_deadline_freezes_results(self):
        self.init()
        first = self.claim('a')
        second = self.cli('next')
        self.now = DEADLINE - 3600
        self.cli('claim', second['work'], 'b', ok=False)
        self.assertIsNone(self.cli('next')['work'])
        self.cli('receipt', first['work'], 'a', 'handoff', data='resume locally')
        resumed = self.claim('replacement')
        self.assertEqual(resumed['attempt'], 1)
        self.now = DEADLINE
        self.assertEqual(self.cli('next')['reason'], 'deadline')
        self.cli('receipt', resumed['work'], 'replacement', 'done', data='late', ok=False)
        report = self.cli('report')
        self.assertEqual([j['state'] for j in report['jobs']], ['unfinished', 'not_started', 'not_started'])
        self.assertFalse(report['all_done'])
        self.assertEqual([j['attempt'] for j in report['jobs']], [1, 0, 0])
        self.assertEqual(self.cli('end'), report)
        self.assertEqual(self.cli('status'), report)

    def test_null_end_timestamp_is_rejected_as_an_invalid_record(self):
        self.init()
        night = runpy.run_path(CLI)
        queue = night['Queue'](json.loads((self.root / 'state.json').read_text())[0])
        with self.assertRaises(night['Invalid']):
            queue.apply({'op': 'end', 'at': None}, 1)

    def test_invalid_timestamps_or_backdated_events_never_reopen_a_queue(self):
        self.init()
        self.now += 10
        self.claim('a')
        self.now += 10
        self.cli('end')
        path = self.root / 'state.json'
        original = path.read_text()
        invalid = (None, True, False, float('nan'), float('inf'), float('-inf'))
        cases = [(index, key, value) for index, key in ((-1, 'at'), (1, 'at'), (0, 'until'), (0, 'at'))
                 for value in invalid]
        cases += [(0, 'at', DEADLINE), (1, 'at', self.now - 21), (2, 'at', self.now - 11),
                  (2, 'at', DEADLINE), (-1, 'at', self.now - 11)]
        for index, key, value in cases:
            with self.subTest(index=index, field=key, value=value):
                events = json.loads(original)
                events[index][key] = value
                corrupt = json.dumps(events)
                path.write_text(corrupt)
                self.cli('next', ok=False)
                self.assertEqual(path.read_text(), corrupt)

    def test_direct_deadline_end_cannot_be_backdated_into_unmarked_final_hour(self):
        self.init()
        self.now = DEADLINE
        self.assertEqual(self.cli('status')['closed'], 'deadline')
        self.assertEqual(self.cli('report')['closed'], 'deadline')
        path = self.root / 'state.json'
        events = json.loads(path.read_text())
        self.assertEqual([event['op'] for event in events[1:]], ['end'])
        events[-1]['at'] = DEADLINE - 1
        path.write_text(json.dumps(events))
        self.cli('status', ok=False)

    def test_final_hour_receipt_requires_the_recorded_cutoff(self):
        self.init()
        work = self.claim('a')['work']
        self.now = DEADLINE - 3600
        self.cli('receipt', work, 'a', 'done', data='reviewed')
        self.assertEqual(self.cli('end')['closed'], 'ended')
        self.assertEqual(self.cli('report')['closed'], 'ended')
        path = self.root / 'state.json'
        events = json.loads(path.read_text())
        path.write_text(json.dumps([e for e in events if e.get('op') != 'cutoff']))
        self.cli('report', ok=False)

    def test_initialising_in_the_final_hour_permits_early_end_without_a_marker(self):
        self.now = DEADLINE - 3600
        self.init()
        self.now += 10
        self.assertEqual(self.cli('end')['closed'], 'ended')
        self.assertEqual(self.cli('status')['closed'], 'ended')

    def test_clock_rollback_cannot_revive_an_expired_reservation_or_reopen_at_deadline(self):
        self.init()
        worker = self.claim('a')
        reservation = self.cli('next')
        self.now = DEADLINE - 3600
        self.assertEqual(self.cli('status')['jobs'][1]['state'], 'not_started')
        self.now -= 300
        self.cli('claim', reservation['work'], 'b', ok=False)
        self.assertEqual(self.cli('next')['reason'], 'final_hour')
        self.now = DEADLINE
        self.assertEqual(self.cli('next')['reason'], 'deadline')
        self.now -= 7200
        self.assertEqual(self.cli('report')['closed'], 'deadline')
        self.cli('receipt', worker['work'], 'a', 'done', data='late', ok=False)

    def test_refused_claim_also_remembers_the_final_hour(self):
        self.init()
        reservation = self.cli('next')
        self.now = DEADLINE - 3600
        self.cli('claim', reservation['work'], 'a', ok=False)
        self.now -= 1
        self.cli('claim', reservation['work'], 'a', ok=False)

    def test_early_end_is_durable_and_does_not_pass_pending_jobs(self):
        self.init()
        work = self.claim('a')['work']
        self.cli('receipt', work, 'a', 'done', data='verified locally')
        self.claim('b')
        report = self.cli('end')
        self.assertEqual([j['state'] for j in report['jobs']], ['done', 'unfinished', 'not_started'])
        self.assertEqual(self.cli('next')['reason'], 'ended')
        self.assertEqual(self.cli('end'), report)
        self.assertEqual(self.cli('report'), report)

    def test_racing_reservations_claims_and_receipts_are_serialized(self):
        self.init()
        with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
            jobs = list(pool.map(lambda _: self.cli('next'), range(6)))
            active = [j for j in jobs if j['work']]
            self.assertEqual(sorted(j['slug'] for j in active), ['one', 'two'])
            first, second = active
            self.cli('claim', first['work'], 'same')
            self.cli('claim', second['work'], 'same', ok=False)
            self.cli('claim', second['work'], 'other')
            def finish(job, child):
                return self.cli('receipt', job['work'], child, 'done', data='local result')
            list(pool.map(finish, [first, second], ['same', 'other']))
        self.assertEqual([j['state'] for j in self.cli('status')['jobs']], ['done', 'done', 'waiting'])

    def test_changed_reviewed_text_or_queue_order_cannot_redirect_a_receipt(self):
        self.init()
        job = self.cli('next')
        brief = self.root / 'one' / 'brief.txt'
        brief.write_text('not reviewed')
        self.cli('claim', job['work'], 'a', ok=False)
        brief.write_text(BRIEFS[0]['brief'])
        self.cli('claim', job['work'], 'a')
        state = self.root / 'state.json'
        events = json.loads(state.read_text())
        events[0]['briefs'] = dict(reversed(list(events[0]['briefs'].items())))
        state.write_text(json.dumps(events))
        self.cli('receipt', job['work'], 'a', 'done', data='wrong project', ok=False)

    def test_only_all_finished_reports_success(self):
        self.init(briefs=BRIEFS[:1])
        job = self.claim('a')
        self.cli('receipt', job['work'], 'a', 'done', data='local evidence')
        self.assertTrue(self.cli('end')['all_done'])

    def test_refuses_linked_folders_and_corrupt_state(self):
        self.root.symlink_to(self.project)
        self.init(ok=False)
        self.cli('status', ok=False)
        self.root.unlink()
        self.init()
        folder = self.root / 'one'
        folder.rename(self.root / 'old')
        folder.symlink_to(self.project)
        self.cli('next', ok=False)
        state = self.root / 'state.json'
        state.write_text('private-example')
        self.cli('status', ok=False)
        self.assertEqual(state.read_text(), 'private-example')


if __name__ == '__main__':
    unittest.main()
