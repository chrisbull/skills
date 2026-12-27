"""The paired score is a computation over supplied evidence, never authentication."""
import json
from pathlib import Path
import subprocess
import sys
import unittest

CHECK = Path(__file__).resolve().parents[1] / 'toolkit/hundredx/check.py'


class BlindScore(unittest.TestCase):
    @staticmethod
    def sample(count=20):
        return {'model': 'model-id', 'controls': [True, True], 'pairs': [
            {'brief': f'b{i}', 'first_on': i % 2 == 0, 'votes': ['A', 'B'] if i % 2 == 0 else ['B', 'A']}
            for i in range(count)]}

    def score(self, data, ok=True):
        result = subprocess.run([sys.executable, '-IB', CHECK, 'paired'], input=json.dumps(data),
                                text=True, capture_output=True, timeout=10)
        if not ok:
            self.assertNotEqual(result.returncode, 0)
            self.assertFalse(result.stdout)
            return
        self.assertEqual(result.returncode, 0, result.stderr)
        return json.loads(result.stdout)

    def test_counts_every_brief_and_requires_power_and_controls(self):
        data = self.sample()
        for i, row in enumerate(data['pairs'][6:]):
            row['votes'] = [['tie', 'A'], ['A', 'A'], ['failed', 'B'], ['B', 'failed']][i % 4]
        result = self.score(data)
        self.assertEqual(result['counts'], dict(on=6, off=0, ties=4, flips=4, failed=6))
        self.assertEqual(result['two_sided_p'], 0.03125)
        self.assertEqual(result['verdict'], 'ahead')
        data['controls'][1] = False
        self.assertEqual(self.score(data)['verdict'], 'not shown')
        data['controls'][1] = True
        data['pairs'][5]['votes'] = ['A', 'B']
        self.assertEqual(self.score(data)['verdict'], 'not shown')

    def test_pilot_and_reverse_preference_never_win(self):
        self.assertEqual(self.score(self.sample(3))['verdict'], 'not shown')
        data = self.sample()
        for row in data['pairs']:
            row['votes'].reverse()
        result = self.score(data)
        self.assertEqual(result['counts']['off'], 20)
        self.assertEqual(result['verdict'], 'not shown')
        for row in data['pairs']:
            row['votes'] = ['tie', 'tie']
        self.assertEqual(self.score(data)['two_sided_p'], 1)

    def test_rejects_partial_or_ambiguous_ballots(self):
        self.score(self.sample(19), False)
        for key, value in [('brief', 'b0'), ('first_on', 1), ('votes', ['A']), ('votes', ['A', 'on']),
                           ('model', 'substitute')]:
            data = self.sample()
            data['pairs'][1][key] = value
            self.score(data, False)
        data = self.sample()
        data['controls'] = [1, True]
        self.score(data, False)
