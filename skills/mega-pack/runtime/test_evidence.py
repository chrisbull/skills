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
