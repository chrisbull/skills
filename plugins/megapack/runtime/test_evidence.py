"""Fixtures for fingerprints of no-action collection trials."""
import importlib.util
from pathlib import Path
import unittest

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pack', HERE / 'pack.py')
pack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)


class Evidence(unittest.TestCase):
    def test_changed_inputs_and_grading_shape_are_not_valid_passes(self):
        case = {'source': 'trace', 'prompt': 'Explain the error.', 'assertions': ['trace', 'check']}
        record = ['trace', 'PF', pack.trial_hash('body', case)]
        self.assertTrue(pack.current_trial(record, 'body', case))
        self.assertFalse(pack.current_trial(record, 'other', case))
        self.assertFalse(pack.current_trial(record, 'body', dict(case, prompt='A new case')))
        for grades in ['P', 'PPP', 'PX', None]:
            self.assertFalse(pack.current_trial(['trace', grades, record[2]], 'body', case))
        self.assertFalse(pack.current_trial(['other', 'PP', record[2]], 'body', case))
        self.assertFalse(pack.current_trial({}, 'body', case))

    def test_reviewed_handoff_requires_the_exact_replacement_input(self):
        rows = pack.decode(pack.read(pack.BASE, 'benchmarks/workflows.json'))['visual']
        case = pack.decode(pack.read(pack.BASE, 'collections/visual/cases.json'))[2]
        body = pack.playbook('visual:project-recap', show=True)['content']
        self.assertEqual(rows[2][1], 'FFPP')  # the rename must not clear the historical miss
        self.assertIn(rows[2][2], pack.REVIEWED_HANDOFFS)
        self.assertTrue(pack.current_trial(rows[2], body, case))
        self.assertFalse(pack.current_trial(rows[2], body.replace('AGENTS.md:40', 'AGENTS.md:41'), case))
        self.assertFalse(pack.current_trial(rows[2], body, dict(case, prompt='Changed task')))
