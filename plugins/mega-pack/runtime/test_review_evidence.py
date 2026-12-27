"""Run the stdin-only checks against synthetic reports; never launch a scanner."""
import json
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).with_name('review_evidence.py')


class ReviewEvidence(unittest.TestCase):
    def check(self, kind, report, expected):
        data = report if isinstance(report, str) else json.dumps(report)
        result = subprocess.run([sys.executable, '-IB', str(SCRIPT), kind],
                                input=data, capture_output=True, text=True)
        self.assertEqual(result.returncode, expected, result.stderr or result.stdout)
        if expected == 2:
            self.assertFalse(result.stdout)
            self.assertIn('invalid', result.stderr)
            self.assertNotIn('private-example', result.stderr)
            return
        return json.loads(result.stdout)

    def test_axe_counts_all_pages_and_rejects_error_pages(self):
        page = {'url': 'https://example.org/', 'violations': [{'impact': 'moderate'}]}
        self.assertEqual(self.check('axe', [page], 0)['blocking'], 0)
        bad = dict(page, violations=[{'impact': 'serious'}, {'impact': 'critical'}])
        out = self.check('axe', [page, bad], 1)
        self.assertEqual((out['findings'], out['blocking']), (3, 2))
        for report in ([], [{}], [page, dict(page, url='chrome-error://failed/')],
                       [dict(page, url='https:///')], [dict(page, violations=[{}])],
                       [dict(page, errors=['page failed'])], [dict(page, url='https://example.org:invalid/')],
                       [bad, dict(page, violations=[{'impact': 'private-example'}])]):
            with self.subTest(report=report):
                self.check('axe', report, 2)

    def test_semgrep_requires_scan_evidence_even_when_no_findings(self):
        clean = {'paths': {'scanned': ['demo.py']}, 'errors': [], 'results': []}
        self.assertEqual(self.check('semgrep', clean, 0)['findings'], 0)
        results = [{'extra': {'severity': level}} for level in
                   ('INFO', 'LOW', 'MEDIUM', 'WARNING', 'ERROR', 'HIGH', 'CRITICAL')]
        self.assertEqual(self.check('semgrep', dict(clean, results=results), 1)['blocking'], 3)
        for report in ({}, dict(clean, paths={'scanned': []}), dict(clean, errors=['private-example']),
                       dict(clean, results=[{'extra': {}}]), dict(clean, results=[None])):
            with self.subTest(report=report):
                self.check('semgrep', report, 2)

    def test_skipped_files_cannot_be_treated_as_a_complete_scan(self):
        scan = {'paths': {'scanned': ['a.py'], 'skipped': []}, 'errors': [], 'results': []}
        self.check('semgrep', scan, 0)
        scan['paths']['skipped'] = [{'path': 'b.py', 'reason': 'Too_big'}]
        self.check('semgrep', scan, 2)

    def test_axe_manual_checks_across_pages_are_not_a_clean_result(self):
        page = {'url': 'https://example.org/', 'violations': [], 'incomplete': []}
        result = self.check('axe', [page, dict(page, incomplete=[{'impact': 'critical'}])], 1)
        self.assertEqual((result['manual_checks'], result['blocking']), (1, 0))
        self.check('axe', [dict(page, incomplete=None)], 2)

    def test_ambiguous_or_broken_input_never_returns_clean(self):
        for data in ('', 'private-example', 'null', '[{"url":"https://example.org/",'
                     '"violations":[{"impact":"critical"}],"violations":[]}]'):
            self.check('axe', data, 2)

    def matrix(self):
        return {'machine': 'requests', 'kinds': ['remove', 'suspend'], 'actions': ['yes', 'no'],
                'cells': [{'kind': kind, 'action': action, 'row': row, 'test': f'tests/check.py:{line}'}
                          for line, (kind, action, row) in enumerate([
                              ('remove', 'yes', 'gone, accepted'), ('remove', 'no', 'kept, refused'),
                              ('suspend', 'yes', 'disabled, accepted'), ('suspend', 'no', 'kept, refused')], 1)]}

    def test_matrix_reports_missing_and_untested_pairs_separately(self):
        matrix = self.matrix()
        self.assertEqual(self.check('matrix', matrix, 0)['pairs'], 4)
        matrix['cells'].pop()
        matrix['cells'][0]['test'] = None
        out = self.check('matrix', matrix, 1)
        self.assertEqual(out['blocking'], 2)
        self.assertEqual(out['missing'], [['suspend', 'no']])
        self.assertEqual(out['untested'], [['remove', 'yes']])

    def test_matrix_rejects_inconsistent_axes_and_dubious_evidence(self):
        original = self.matrix()
        for matrix in (dict(original, kinds=[]), dict(original, actions=['yes', 'yes']),
                       dict(original, cells=original['cells'] * 2)):
            self.check('matrix', matrix, 2)
        for update in ({'row': '  '}, {'kind': 'unlisted'}, {'test': 'tests/check.py:0'},
                       {'test': '../outside.py:1'}, {'test': 3}):
            matrix = self.matrix()
            matrix['cells'][0].update(update)
            self.check('matrix', matrix, 2)


if __name__ == '__main__':
    unittest.main()
