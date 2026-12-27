"""Exercise the local receipt examples operators can copy from the guides."""
import json
from pathlib import Path
import shlex
import subprocess
import sys
import tempfile
import unittest


PACK = Path(__file__).resolve().parents[1]
GUIDES = PACK / 'collections' / 'hundredx'
OPERATOR = PACK / 'toolkit' / 'hundredx' / '100x.py'


class OperatorGuidance(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.cwd = folder.name

    def local(self, *args, refused=None):
        result = subprocess.run([sys.executable, '-IB', OPERATOR, *args], cwd=self.cwd,
                                capture_output=True, text=True, timeout=10)
        if refused:
            self.assertNotEqual(result.returncode, 0)
            self.assertIn(refused, result.stderr)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def example(self, guide, prefix):
        # Never execute guide text as shell code. Only parse the argument list
        # of a literal invocation of the bundled operator, without expansions.
        text = (GUIDES / (guide + '.md')).read_text(encoding='utf-8')
        commands = [shlex.split(line)[3:] for line in text.replace('\\\n', ' ').splitlines()
                    if line.startswith('python3 -IB "$HX/100x.py" ' + prefix)]
        self.assertEqual(len(commands), 1, (guide, prefix))
        return commands[0]

    def test_declined_reminder_has_a_no_journal_fallback_and_a_working_log_path(self):
        guide = (GUIDES / 'ref-watchdog.md').read_text(encoding='utf-8')
        self.assertIn('preflight itself is the log', guide)
        self.local('watchdog', 'prompt', '--approved', refused='no declared clock')
        self.assertEqual(self.local('watchdog', 'status'), {'recorded': False})
        self.assertEqual(list(Path(self.cwd).iterdir()), [])
        self.local('init', 'Offline sample')
        lines = [shlex.split(line)[3:] for line in guide.splitlines()
                 if line.startswith('python3 -IB "$HX/run.py" log ')]
        self.assertEqual(len(lines), 2)
        for (command, note), phrase in zip(lines, ('no watchdog', 'ignored')):
            self.assertEqual(command, 'log')
            self.assertIn(phrase, note)
            subprocess.run([sys.executable, '-IB', OPERATOR.with_name('run.py'), 'log', note],
                           cwd=self.cwd, capture_output=True, check=True, timeout=10)
        journal = (Path(self.cwd) / '.megapack-100x.jsonl').read_text(encoding='utf-8')
        self.assertEqual([json.loads(line) for line in journal.splitlines()][1:], lines)
        self.assertEqual(self.local('watchdog', 'status'), {'recorded': False})

    def test_zero_broken_advances_one_pass_without_closing_the_run(self):
        self.local(*self.example('ref-decisions', 'log ops '))
        args = self.example('ref-polish', 'log polish ')
        self.local(*args)
        status = self.local('log', 'status')
        self.assertEqual((status['open_rows'], status['reported_screen_passes']), (1, 1))
        self.assertFalse(status['decisions_closed'])
        self.local(*args, refused='next screen pass')

    def test_money_check_records_observations_separately_from_the_decision(self):
        self.local('init', 'Checkout')
        self.local('verify', 'add', 'tax', '--kind', 'numbers', '--property', 'Round once',
                   '--level', 'bounded', '--command', 'tax cases', '--covers', 'checkout.py')
        green = self.example('ref-must-not-break', 'verify run tax --reported pass')
        self.local(*green, refused='failing check before a pass')
        self.local(*self.example('ref-must-not-break', 'verify run tax --reported fail'))
        self.local(*self.example('ref-must-not-break', 'log must-not-break '))
        self.assertEqual(self.local('verify', 'status')['reported_checks']['tax'], 'fail')
        self.local(*green)
        observations = self.local('verify', 'status')['observations']['tax']
        self.assertEqual([(row['passed'], row['total']) for row in observations], [(18, 20), (20, 20)])

    def test_feature_receipt_needs_the_actual_before_and_after(self):
        def feature(command):
            return self.example('ref-modes', 'proof ' + command)

        self.local(*feature('start feature '))
        close = feature('done --review ')
        self.local(*feature('try --before invoices '))
        self.local(*close, refused='passing after observation')
        self.local(*feature('try --after invoices '))
        self.local(*close)
        self.assertEqual(self.local('proof', 'status')['proof']['status'], 'reported-done')

    def test_five_round_plan_skips_clean_lenses_not_the_ship_test(self):
        self.local(*self.example('judge', 'config set review.rounds '))
        call = self.example('judge', 'review-call --plan --loop pass-2')
        for history, lens in [((), 'code'), (('clean',), 'ui'), (('clean', 'clean'), 'ship')]:
            plan = self.local(*call, *history)
            self.assertEqual((plan['lens'], plan['launched']), (lens, False))
            self.assertEqual(plan['ask'], '.100x/loops/pass-2/ask.md')
        self.assertFalse((Path(self.cwd) / '.100x').exists())


if __name__ == '__main__':
    unittest.main()
