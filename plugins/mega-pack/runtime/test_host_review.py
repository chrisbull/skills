"""A disposable local reviewer, not a live model or a scheduler."""
import json
import os
from pathlib import Path
import select
import signal
import subprocess
import sys
import tempfile
import time
import unittest


HX = Path(__file__).resolve().parents[1] / 'toolkit/hundredx'
# A real process examines the exact Git revision. In the first run it stalls after
# reporting its observations to stdout but before it can write its findings file.
REVIEW = '''
import pathlib, subprocess, sys
result = subprocess.run(['git', 'show', '--check', '--format=', sys.argv[1]],
                        capture_output=True, text=True, timeout=5)
if result.returncode not in (0, 2):
    sys.exit(4)
print(result.stdout, end='', flush=True)
if sys.argv[2] == 'stall':
    sys.stdin.buffer.read(1)
else:
    with pathlib.Path(sys.argv[2]).open('x') as output:
        output.write(result.stdout)
'''


class HostReview(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)
        self.options = dict(cwd=self.root, env=dict(HOME=folder.name, TMPDIR=folder.name,
                           GIT_CONFIG_NOSYSTEM='1', PATH='/usr/bin:/bin', LC_ALL='C'))
        self.cli('init', 'Review formatting')

    def cli(self, *args, script='100x.py', reject=None, data=None):
        run = subprocess.run([sys.executable, '-IB', HX / script, *args], **self.options,
                             input=json.dumps(data) if data else '', text=True, capture_output=True, timeout=15)
        if reject:
            self.assertNotEqual(run.returncode, 0)
            self.assertIn(reject, run.stderr)
            self.assertNotIn('Traceback', run.stderr)
            self.assertFalse(run.stdout)
            return
        self.assertEqual(run.returncode, 0, run.stderr)
        return run.stdout if args[0] == 'triage' else json.loads(run.stdout)

    def test_timeout_requires_an_elapsed_deadline_matching_id_and_operator_confirmation(self):
        self.cli('review-start', 'judge', 'job1', 'a'*40, '1', '2', script='run.py')
        self.cli('review-start', 'future', 'job2', 'a'*40, '1', str(int(time.time()) + 600), script='run.py')
        journal = self.root / '.megapack-100x.jsonl'
        original = journal.read_bytes()
        self.cli('review-timeout', 'judge', 'job1', reject='--cancelled')
        self.cli('review-timeout', 'judge', 'job2', '--cancelled', reject='matching open review')
        self.cli('review-timeout', 'future', 'job2', '--cancelled', reject='deadline')
        self.assertEqual(journal.read_bytes(), original)
        self.cli('review-timeout', 'judge', 'job1', '--cancelled')
        closed = journal.read_bytes()
        self.cli('review-timeout', 'judge', 'job1', '--cancelled', reject='matching open review')
        self.assertEqual(journal.read_bytes(), closed)
        self.assertEqual(self.cli('recover')['pending_reviews'], ['future'])

    def test_cancel_owned_reviewer_preserve_empty_findings_and_recheck_in_new_round(self):
        def git(*args):
            return subprocess.check_output(['git', *args], **self.options, text=True, timeout=10).strip()

        def commit(text):
            (self.root / 'labels.txt').write_text(text)
            git('add', 'labels.txt')
            git('-c', 'user.name=Fixture', '-c', 'user.email=fixture@example.invalid', 'commit', '-qm', 'Labels')
            return git('rev-parse', 'HEAD')

        def launch(name, destination):
            now = int(time.time())
            worker = subprocess.Popen([sys.executable, '-IBc', REVIEW, revision, destination],
                                      stdin=subprocess.PIPE, stdout=subprocess.PIPE, **self.options)
            def cleanup():
                if worker.poll() is None:
                    worker.kill()
                worker.wait(timeout=5)
                worker.stdin.close()
                worker.stdout.close()
            self.addCleanup(cleanup)
            handle = f'{name}-{worker.pid}'
            deadline = now + (1 if destination == 'stall' else 60)
            self.cli('review-start', name, handle, revision, str(now), str(deadline), script='run.py')
            return worker, handle, deadline

        git('init', '-q')
        labels = ['March', 'April', 'May']
        revision = commit(''.join(label + '  \n' for label in labels))
        empty = self.root / '.100x/review/findings.md'
        empty.parent.mkdir(parents=True)
        empty.touch()
        before = empty.stat()
        worker, handle, deadline = launch('judge', 'stall')
        self.assertTrue(select.select([worker.stdout], [], [], 10)[0], 'reviewer did not report observations')
        with self.assertRaises(subprocess.TimeoutExpired):
            worker.wait(timeout=max(0, deadline - time.time()))
        self.cli('stage', 'core', 'Pending', reject='reconcile pending reviews')
        # Only this test owns and cancels this subprocess. The tool has no process-control API.
        worker.terminate()
        self.assertEqual(worker.wait(timeout=5), -signal.SIGTERM)
        observations = worker.stdout.read()
        self.assertEqual(observations.count(b'trailing whitespace'), 3)
        self.cli('review-timeout', 'judge', handle, '--cancelled')
        job = self.cli('recover')['review_jobs']['judge']
        self.assertEqual(job['outcome'], 'unreviewed')
        self.assertEqual(job['host'], handle)
        self.assertEqual(job['commit'], revision)
        self.cli('triage', data={'status': job['outcome']}, reject='partial or unreviewed')

        plan = self.cli('review-call', '--plan', '--loop', 'fill-1')
        self.assertFalse(plan['launched'])
        ask = self.root / plan['ask']
        ask.parent.mkdir(parents=True)
        ask.write_text('Check the committed labels for trailing whitespace.\n')
        judge = ask.with_name('judge.md')
        fresh, new_handle, end = launch('fill-1', str(judge))
        output = fresh.communicate(timeout=10)[0]
        self.assertEqual(fresh.returncode, 0)
        self.assertLess(time.time(), end)
        self.assertEqual(judge.read_bytes(), output)
        issues = [s for s in output.decode().splitlines() if 'trailing whitespace' in s]
        self.assertEqual(len(issues), 3)
        self.cli('review-end', 'fill-1', new_handle, 'complete', 'Formatting only: judge.md', script='run.py')
        repaired = commit(''.join(label + '\n' for label in labels))
        self.assertNotEqual(revision, repaired)
        self.assertEqual(git('show', '--check', '--format=', repaired), '')
        # Checking a patch alone misses a bad line that the repair never touched.
        blob = subprocess.check_output(['git', 'show', f'{repaired}:labels.txt'], **self.options, timeout=5)
        self.assertEqual(blob, ('\n'.join(labels) + '\n').encode())
        packet = dict(status='complete', builder='fixture', reviewer=new_handle,
                      findings=[dict(id=f'F{i}', severity='minor') for i in range(1, 4)],
                      decisions=[dict(id=f'F{i}', action='accept', reason=issue, proof=repaired,
                                      passed=True, recheck='git show --check had no warnings')
                                 for i, issue in enumerate(issues, 1)])
        ask.with_name('answers.md').write_text(json.dumps(packet['decisions']))
        self.assertIn('complete record: 3 findings', self.cli('triage', data=packet))
        self.assertEqual(self.cli('recover')['review_jobs']['judge'], job)
        self.assertTrue(os.path.samestat(before, empty.stat()))
        self.assertEqual(empty.stat().st_mtime_ns, before.st_mtime_ns)
        self.assertEqual(empty.read_bytes(), b'')
