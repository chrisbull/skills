"""Exercise the same read-only task selection used by the domain guides."""
from pathlib import Path
import subprocess
import sys
import unittest


SCRIPT = Path(__file__).with_name('task_brief.py')


class TaskBrief(unittest.TestCase):
    def brief(self, task, plan, expected=None):
        result = subprocess.run([sys.executable, '-IB', str(SCRIPT), task],
                                input=plan, text=True, capture_output=True)
        self.assertEqual(result.returncode, 0 if expected else 2, result.stderr)
        self.assertEqual(result.stdout, expected or '')
        if expected is None:
            self.assertIn('task-brief:', result.stderr)
            self.assertNotIn('private-example', result.stderr)

    def test_exact_id_preserves_nested_steps_not_siblings(self):
        subtask = '#### Task 1.1: count\n- [ ] measure\n'
        card = '### Task 1: choice\n#### Task notes\nold\n' + subtask + '#### Task 1b\nnew\n'
        plan = '## Goal\ncontext\n' + card + '#### Task 10: next\nelse\n'
        self.brief('1', plan, card)
        self.brief('1.1', plan, subtask)
        self.brief('10', plan, '#### Task 10: next\nelse\n')

    def test_fenced_headings_are_data_and_fence_width_matters(self):
        card = ('## Task A2. work\n````md\n```\n## Task 3\n````\n'
                '  ~~~txt\n## Task A2\n  ~~~\nfinish\n')
        self.brief('A2', card + '## Review Focus\nunrelated\n', card)

    def test_control_sequences_are_rejected_before_any_output(self):
        for control in ('\x1b[2J\x1b[H', '\x9b2J', '\rspoof', '\x7f'):
            with self.subTest(control=repr(control)):
                self.brief('3', '## Task 3\nhello' + control + 'world\n')
        self.brief('3', '## Task 3\r\n\ttext\r\n', '## Task 3\n\ttext\n')

    def test_no_partial_output_for_ambiguous_absent_empty_or_unclosed_cards(self):
        card = '### Task 3: first\nprivate-example\n'
        for plan in (card + card, '### Task 3a: other\nprivate-example',
                     '### Task 3: empty\n\n### Task 4: next\nprivate-example',
                     card + '```\n### Task 4: hidden\n'):
            with self.subTest(plan=plan):
                self.brief('3', plan)
        self.brief('3.*', card)
        self.brief('3', card + 'x' * (2 * 1024 * 1024))


if __name__ == '__main__':
    unittest.main()
