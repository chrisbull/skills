"""Offline guide contracts, not a simulation of native skill selection."""
import importlib.util
from pathlib import Path
import unittest


HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pack', HERE / 'pack.py')
pack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)


def guide(suffix):
    path = HERE.parent / ('megapack-' + suffix) / 'SKILL.md'
    return pack.guide_fields(path.read_text(encoding='utf-8'))


class Priority(unittest.TestCase):
    def test_direct_entry_without_router_context(self):
        self.assertEqual(len(pack.SKILLS), 24)
        for suffix in pack.SKILLS:
            with self.subTest(suffix=suffix):
                fields, _, body = guide(suffix)
                self.assertEqual(fields['name'], suffix)
                folder = 'megapack-' + suffix
                self.assertFalse(fields.get('disable-model-invocation'))
                meta = HERE.parent / folder / 'agents/openai.yaml'
                self.assertTrue(pack.implicit_invocation(meta.read_text(encoding='utf-8')))
                self.assertLessEqual(len(fields['description']), 105)
                self.assertTrue(pack.links_ok(folder, body))
                self.assertIn('user choices', body)
                self.assertIn('process rules', body)
                self.assertIn('Report-only', body)
                if suffix in pack.DOMAINS:
                    self.assertIn('one owner', body)
                    self.assertIn('projects-task-router', body)
                    self.assertIn('concrete gap', body)
                    self.assertIn('hidden', body)
                    self.assertIn('disabled', body)
                    self.assertIn('../README.md#specialist-gaps', body)
                    self.assertIn('pixel-audit', body)
                    self.assertIn('mixed or ambiguous', body)

    def test_dispatch_boundaries(self):
        fields, _, router = guide('router')
        for cue in ('ambiguous', 'multi-domain'):
            self.assertIn(cue, fields['description'])
        for rule in ('primary', 'directly', 'projects-task-router', 'at most three',
                     'never re-enter', 'routing-only', 'model-invocable'):
            self.assertIn(rule, router)
        index = (HERE.parent / 'README.md').read_text(encoding='utf-8')
        self.assertIn('## Specialist gaps', index)
        for name in ('engineering', 'web-stack', 'mobile', 'design', 'writing', 'research'):
            self.assertIn('`' + name + '-router`', index)
        self.assertIn('Skill tool', index)
        self.assertIn('Codex', index)

    def test_direct_ui_edits_keep_the_audit_gate(self):
        for suffix in ('build', 'frontend', 'mobile'):
            with self.subTest(suffix=suffix):
                body = guide(suffix)[2]
                self.assertNotIn('_chrisbull__plugins__', body)
                for rule in ('each batch', 'Skill tool',
                             'megapack:pixel-audit', 'Codex', '`pixel-audit`', 'unavailable',
                             'render', 'gaps'):
                    self.assertIn(rule, body)

    def test_regression_versus_characterization_and_report_only(self):
        self.assertIn('the goal is', guide('testing')[0]['description'])
        for suffix in ('build', 'frontend', 'testing'):
            body = guide(suffix)[2]
            self.assertIn('pure refactor', body)
            self.assertIn('pass before and after', body)
            self.assertIn('fail', body)
        self.assertIn('Do not change files', guide('review')[2])
        self.assertIn('No writes by default', guide('doctor')[2])


if __name__ == '__main__':
    unittest.main()
