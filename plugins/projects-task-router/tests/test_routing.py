"""Contract checks for the instructions a router and its workers actually receive."""
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
PLUGIN = json.loads((ROOT / '.claude-plugin/plugin.json').read_text())
SKILL = (ROOT / PLUGIN['skills'][0] / 'SKILL.md').read_text()


class Routing(unittest.TestCase):
    def test_entry_points_route_before_discovery(self):
        description = next(s for s in SKILL.splitlines() if s.startswith('description:'))
        coordinator = (ROOT / 'PROJECT_INSTRUCTIONS.md').read_text().split('```text')[1].split('```')[0]
        for entry, text in [('description', description), ('coordinator', coordinator),
                            ('router', SKILL.split('## 1.')[0].split('---')[-1])]:
            with self.subTest(entry=entry):
                self.assertRegex(text.lower(), r'dispatch[^.\n]*before [^.\n]*repo')
                self.assertIn('explicit delegation', text.lower())
                self.assertIn('standalone questions', text.lower())
                self.assertRegex(text.lower(), r'trivial direct edits[^.\n]*inline verification')

    def test_review_does_not_take_execution_back(self):
        for old_instruction in ('Read what you need to understand the request', 'Show the plan compactly',
                                'prepare separate worktrees before dispatch', 'worker or router',
                                'Re-run the verification yourself'):
            self.assertNotIn(old_instruction, SKILL)
        self.assertIn('actual diff', SKILL)
        self.assertRegex(SKILL.lower(), r'(?:resume|send)[^.\n]*same worker[^.\n]*delivery')
        self.assertIn('no polling', SKILL.lower())

    def test_native_brief_and_inline_checks_keep_the_same_gates(self):
        brief = next(line.lower() for line in SKILL.splitlines() if line.startswith('> '))
        with self.subTest(entry='native worker'):
            self.assertRegex(brief, r'(?:stop|return)[^.]*scope or design[^.]*before implementation')
        checks = next(line.lower() for line in SKILL.splitlines() if line.startswith('**Verification:'))
        for requirement in ('inline', 'documentation-only', 'affected callers', 'no test matches'):
            with self.subTest(requirement=requirement):
                self.assertIn(requirement, checks)
        self.assert_review_policy(checks)

    def assert_review_policy(self, text):
        self.assertRegex(text, r'independent review[^.]*evidence[^.]*authorized read-only reviewer '
                               r'independent of every implementer')
        self.assertRegex(text, r'unavailable[^.]*fallback[^.]*explicitly permitted by the controlling '
                               r'review policy for that situation')
        self.assertRegex(text, r'label it as a fallback, never as independent[^.]*evidence of what ran')
        self.assertIn('otherwise block', text)

    def test_every_registered_worker_owns_the_lifecycle(self):
        self.assertEqual(set(ROOT.glob('agents/worker-*.md')), {ROOT / p for p in PLUGIN['agents']})
        for path in PLUGIN['agents']:
            with self.subTest(worker=path):
                body = (ROOT / path).read_text().split('---', 2)[2].lower()
                self.assertIn('do not delegate', body)
                for step in ('worktree', 'investigation', 'build', 'evidence', 'cleanup'):
                    self.assertIn(step, body)
                self.assertRegex(body, r'after [^.\n]*acceptance[^.\n]*authoriz')
                self.assertIn('full suite requires an explicit user request', body)
                self.assert_review_policy(body)


if __name__ == '__main__':
    unittest.main()
