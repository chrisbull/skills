"""Offline contract tests for the four built-in playbook collections."""
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pack', HERE / 'pack.py')
pack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)


class Lookup(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.base = root / 'plugins/mega-pack'
        self.folder = self.base / 'collections/methods'
        self.folder.mkdir(parents=True)
        (self.base / 'runtime').mkdir()
        self.config = self.base / 'runtime/activation.json'
        self.mapping = {'trace': {'file': 'fix.md', 'domain': 'build', 'heading': 'Isolate a failing job',
                                  'retain': False, 'reason': 'Handled by bundled notes'},
                        'hidden': {'retain': True, 'reason': 'excluded'}}
        self.index = self.folder / 'map.json'
        self.index.write_text(json.dumps(self.mapping))
        self.notes = self.folder / 'fix.md'
        self.notes.write_text('# Runbook\n## Isolate a failing job\nCompare worker inputs.\n## Other\nUnrelated.\n')
        for name, value in [('BASE', self.base), ('BOOKS', {'superpowers': 'methods'})]:
            ctx = patch.object(pack, name, value)
            ctx.start()
            self.addCleanup(ctx.stop)

    def test_explicit_owner_is_not_an_invocation(self):
        self.assertEqual(pack.route('superpowers:trace')['domains'], ['build'])
        self.assertEqual(pack.playbook('superpowers:trace', show=True)['content'], 'Compare worker inputs.')
        self.assertNotIn('content', pack.playbook('trace'))
        self.assertEqual(pack.playbook('failing job', 'build')['matches'][0]['id'], 'superpowers:trace')
        self.assertEqual(pack.playbook('failing job', 'data')['matches'], [])
        self.assertEqual(pack.playbook('failing job', show=True)['status'], 'specify_id')
        self.assertEqual(pack.playbook('superpowers:hidden', show=True)['matches'], [])
        self.assertEqual(pack.playbook('superpowers:unknown', show=True)['matches'], [])
        self.assertEqual(pack.playbook('Jira trace')['matches'], [])
        self.assertEqual(pack.playbook('a'*8500)['status'], 'too_long')

    def test_disable_and_invalid_policy_fail_closed(self):
        for config in ({'disabled': ['build']}, {'disabled_groups': ['engineering']},
                       {'disabled_playbooks': ['superpowers:trace']}, {'disabled_collections': ['superpowers']},
                       {'disabled_collections': ['misspelling']}):
            with self.subTest(config=config):
                self.config.write_text(json.dumps(config))
                self.assertFalse(pack.playbook('superpowers:trace', show=True)['matches'])
                self.assertFalse(pack.route('superpowers:trace')['domains'])
        self.config.write_text('{')
        self.assertEqual(pack.playbook('trace')['status'], 'invalid_policy')

    def test_disabled_section_cannot_return_via_another_alias(self):
        self.mapping['duplicate'] = self.mapping['trace']
        self.index.write_text(json.dumps(self.mapping))
        self.assertEqual(len(pack.playbook('failing job')['matches']), 1)
        self.config.write_text(json.dumps({'disabled_playbooks': ['superpowers:trace']}))
        self.assertFalse(pack.playbook('superpowers:duplicate', show=True)['matches'])
        self.assertFalse(pack.playbook('failing job')['matches'])
        self.config.write_text(json.dumps({'disabled_playbooks': ['superpowers:trcae']}))
        self.assertEqual(pack.playbook('trace')['status'], 'invalid_policy')

    def test_control_sections_do_not_send_router_to_itself(self):
        self.mapping['trace']['domain'] = 'router'
        self.index.write_text(json.dumps(self.mapping))
        result = pack.route('superpowers:trace')
        self.assertEqual(result['domains'], [])
        self.assertEqual(result['status'], 'selection_aid')

    def test_secondary_map_damage_is_reported_not_global(self):
        with patch.object(pack, 'BOOKS', {'missing': 'absent', 'superpowers': 'methods'}):
            result = pack.playbook('failing job')
            self.assertEqual(result['status'], 'matched')
            self.assertEqual(result['unavailable'], ['missing'])
            self.assertEqual(pack.playbook('missing:trace')['status'], 'invalid_collection')

    def test_indented_boundaries_and_code_examples(self):
        self.notes.write_text('## Isolate a failing job\nNormal\n~~~sh\n## sample\n~~~\n  ## Other\nUnrelated.')
        result = pack.playbook('superpowers:trace', show=True)
        self.assertIn('## sample', result['content'])
        self.assertNotIn('Unrelated', result['content'])
        self.notes.write_text(self.notes.read_text() + '\n  ##\nNo name')
        self.assertEqual(pack.playbook('superpowers:trace', show=True)['status'], 'invalid_collection')

    def test_doctor_flags_lost_entries_and_missing_fixtures(self):
        issues = []
        (self.folder / 'cases.json').write_text('[]')
        pack.inspect_books({}, lambda *args: issues.append(args[1]))
        self.assertIn('untested_playbook', issues)
        self.assertIn('collection_drift', issues)
        self.assertIn('missing_trials', issues)
        self.assertNotIn('stale_trials', issues)

    def test_corrupt_and_unsafe_inputs(self):
        for k, value in [('file', '../fix.md'), ('file', 'bad.txt'), ('reason', 'excluded'), ('file', 'FIX.md'), ('domain', 'missing'),
                         ('heading', 'Missing'), ('retain', 'yes')]:
            with self.subTest(field=k, value=value):
                row = dict(self.mapping['trace'], **{k: value})
                self.index.write_text(json.dumps({'trace': row}))
                self.assertEqual(pack.playbook('superpowers:trace', show=True)['status'], 'invalid_collection')
        self.index.write_text(json.dumps(self.mapping))
        self.notes.write_text(self.notes.read_text()+'\n## Isolate a failing job\nOther answer\n')
        self.assertEqual(pack.playbook('superpowers:trace', show=True)['status'], 'invalid_collection')
        self.notes.unlink()
        self.notes.symlink_to(self.index)
        self.assertEqual(pack.playbook('superpowers:trace', show=True)['status'], 'invalid_collection')


if __name__ == '__main__':
    unittest.main()
