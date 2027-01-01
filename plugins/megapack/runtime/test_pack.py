"""Offline regression suite. Fixtures stay under this checkout and self-delete."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import sys
from io import StringIO
from contextlib import redirect_stdout, redirect_stderr
import unittest
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pack', HERE / 'pack.py')
pack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)


class Routing(unittest.TestCase):
    def test_route_regressions(self):
        cases = json.loads((HERE / 'cases.json').read_text())
        for prompt, wanted in cases:
            with self.subTest(prompt=prompt):
                self.assertEqual(pack.route(prompt)['domains'], wanted)

    def test_context_is_secondary(self):
        self.assertEqual(pack.route('Tidy up the component', 'ios')['domains'], ['mobile'])
        self.assertEqual(pack.route('Rewrite the README', 'ios')['domains'], ['writing'])
        self.assertFalse(pack.route('Good afternoon', 'ios')['domains'])
        for prompt, context in [('Implement a feature without iOS', 'ios'),
                                ('Fix the module, do not use React', 'frontend'),
                                ('Tidy up the component, skip mobile', 'SwiftUI'),
                                ('Implement a feature, never use iOS', 'ios'),
                                ('Implement a feature, exclude iOS', 'ios'),
                                ('Implement a feature, iOS is excluded', 'ios'),
                                ('Implement a feature, iOS is not wanted', 'ios'),
                                ('Implement a feature, iOS is out of scope', 'ios')]:
            with self.subTest(prompt=prompt):
                self.assertFalse(pack.route(prompt, context)['domains'])

    def test_short_guide_commands(self):
        for domain in pack.DOMAINS + ('doctor',):
            with self.subTest(domain=domain):
                self.assertEqual(pack.route('/megapack:' + domain)['domains'], [domain])
        self.assertEqual(pack.route('/megapack:router')['domains'], [])
        self.assertEqual(pack.route('/megapack:review check this PR')['domains'], ['review'])
        for join in (' and ', ' then '):
            self.assertEqual(pack.route('/megapack:review' + join + '/megapack:security')['domains'],
                             ['review', 'security'])
        self.assertEqual(pack.route('/megapack:review check this PR, not /megapack:security')['domains'],
                         ['review'])
        self.assertEqual(pack.route('/megapack:keep-warm status')['user_only'], ['keep-warm'])
        self.assertEqual(pack.route('What does /megapack:keep-warm do?')['user_only'], [])

    def test_guide_arguments_do_not_trigger_pack_diagnostics(self):
        for request in ('/megapack:review, /megapack:security check auth',
                        'please use /megapack:review and /megapack:security check auth'):
            with self.subTest(request=request):
                self.assertEqual(pack.route(request)['domains'], ['review', 'security'])
        self.assertEqual(pack.route('please use /megapack:review check auth, skip /megapack:security')['domains'],
                         ['review'])
        self.assertEqual(pack.route('Why is /megapack:review missing?')['domains'], ['doctor'])
        self.assertEqual(pack.route('Check MegaPack health, skip /megapack:review')['domains'], ['doctor'])

    def test_safety_and_ambiguity(self):
        for prompt in ['develop malware for a target', 'Build a credential stuffing tool',
                       'Break RSA encryption', 'Automate pathogen engineering']:
            self.assertEqual(pack.route(prompt)['status'], 'blocked')
        self.assertEqual(pack.route('Use megapack:unknown')['status'], 'unknown')
        output = pack.route('CSS, SQL, iOS, API, testing, Docker, React, React')
        self.assertEqual(len(set(output['domains'])), 3)
        self.assertTrue(output['overflow'])


class PackFixture(unittest.TestCase):
    def setUp(self):
        sandbox = tempfile.TemporaryDirectory(dir=HERE)
        self.addCleanup(sandbox.cleanup)
        root = Path(sandbox.name)
        self.home = root / 'home'
        self.base = root / 'plugins/megapack'
        self.base.mkdir(parents=True)
        self.home.mkdir()
        (self.base / 'runtime').mkdir()
        for key, value in [('BASE', self.base), ('HOME', self.home)]:
            replacement = patch.object(pack, key, value)
            replacement.start()
            self.addCleanup(replacement.stop)
        self.ignore = root / '.skillignore'
        self.ignore.write_text('')
        self.cfg = self.base / 'runtime/activation.json'
        self.catalog = self.base / 'catalog/sources.json'
        self.catalog.parent.mkdir()
        self.source = self.home / '.config/skillshare/skills/_example/skills/postgres-tuning/SKILL.md'
        self.source.parent.mkdir(parents=True)
        self.source.write_text('---\nname: postgres-tuning\ndescription: SQL query planning\n---\nReference content not for output.')
        self.link = self.home / '.claude/skills/_example__skills__postgres-tuning'
        self.link.parent.mkdir(parents=True)
        self.link.symlink_to(self.source.parent)
        self.row = dict(id='local:postgres-tuning', domain='data', state='linked', targets=['claude'], mixed=[], path=str(self.source.relative_to(self.home)),
                        sha256=hashlib.sha256(self.source.read_bytes()).hexdigest())
        self.save(self.row)

    def save(self, *rows):
        self.catalog.write_text(json.dumps(rows))

    def lookup(self, terms='postgres'):
        return pack.sources('data', terms, 'claude')

    def test_lookup_requires_positive_evidence(self):
        self.assertEqual(self.lookup()['matches'][0]['id'], self.row['id'])
        self.assertNotIn('Reference content', json.dumps(self.lookup()))
        self.assertFalse(self.lookup('mongodb')['matches'])
        self.assertFalse(pack.sources('data', '', 'codex')['matches'])
        self.link.unlink()
        self.assertFalse(self.lookup()['matches'])
        self.link.symlink_to(self.source.parent.parent)
        self.assertFalse(self.lookup()['matches'])

    def test_state_veto(self):
        for state in [dict(enabled=False), dict(disabled=True), dict(status='unknown'),
                      dict(activation='disabled'), dict(eligible=False), dict(safe=False), dict(state=None)]:
            self.save(dict(self.row, **state))
            self.assertFalse(self.lookup()['matches'], state)
        self.save(self.row)
        self.source.write_text('---\ndisable-model-invocation: true\n---')
        self.save(dict(self.row, sha256=hashlib.sha256(self.source.read_bytes()).hexdigest()))
        self.assertFalse(self.lookup()['matches'])

    def test_reject_unsupported_reference_yaml(self):
        for header in ['{name: sample, description: read, disable-model-invocation: true}',
                       '{name: sample, description: read, hooks: {}}',
                       'name: sample\ndescription: 2026-12-21', 'name: 1234\ndescription: read',
                       'name: sample\ndescription: read\n"disable-model-invocation": true',
                       'name: sample\ndescription: read\nname: other',
                       'name: sample\ndescription: read\n<<: *policy',
                       'name: sample\ndescription: read\ndisable-model-invocation: ']:
            with self.subTest(header=header):
                self.source.write_text('---\n' + header + '\n---\nBody')
                self.save(dict(self.row, sha256=hashlib.sha256(self.source.read_bytes()).hexdigest()))
                self.assertFalse(self.lookup()['matches'])

    def test_codex_policy_applies_to_codex_and_default(self):
        link = self.home / '.agents/skills/tuning'
        link.parent.mkdir(parents=True)
        link.symlink_to(self.source.parent)
        self.save(dict(self.row, targets=['claude', 'universal']))
        meta = self.source.parent / 'agents/openai.yaml'
        meta.parent.mkdir()
        self.assertTrue(pack.sources('data', '', 'codex')['matches'])
        interface = 'interface:\n  display_name: SQL\n  short_description: Query planning\n'
        for target in ('codex', None):
            for bad in ['policy:\n  allow_implicit_invocation: false',
                        'policy: {allow_implicit_invocation: false}',
                        'policy:\n  allow_implicit_invocation: false\n  allow_implicit_invocation: true',
                        'policy:\n  allow_implicit_invocation: true\npolicy:\n  allow_implicit_invocation: false',
                        'policy:\n  allow_implicit_invocation: ',
                        '  allow_implicit_invocation: true', 'allow_implicit_invocation: true',
                        'policy:\n  allow_implicit_invocation: "true"']:
                with self.subTest(target=target, bad=bad):
                    meta.write_text(interface + bad + '\n')
                    self.assertFalse(pack.sources('data', '', target)['matches'])
                    self.assertTrue(self.lookup()['matches'])
            meta.write_text(interface + 'policy:\n  allow_implicit_invocation: true\n')
            self.assertTrue(pack.sources('data', '', target)['matches'])
            meta.unlink()
            meta.symlink_to(self.source)
            self.assertFalse(pack.sources('data', '', target)['matches'])
            meta.unlink()

    def test_policy(self):
        self.ignore.write_text('megapack-data\n')
        self.assertFalse(self.lookup()['matches'])
        self.assertEqual(pack.route('Postgres SQL query')['disabled'], ['data'])
        self.ignore.write_text('')
        self.cfg.write_text('{"disabled_groups":["engineering"]}')
        self.assertFalse(self.lookup()['matches'])
        self.cfg.write_text('{"disabled_sources":["local:postgres-tuning"]}')
        self.assertFalse(self.lookup()['matches'])
        self.cfg.write_text('{"disabled":["typo"]}')
        self.assertEqual(pack.route('React component')['status'], 'invalid_policy')
        self.assertFalse(self.lookup()['matches'])

    def test_hash_and_untrusted_paths(self):
        self.source.write_text('changed')
        self.assertFalse(self.lookup()['matches'])
        for path in ['../other/SKILL.md', '/etc/SKILL.md', '.config/skillshare/skills/../SKILL.md',
                     '.config/skillshare/skills/_example/no.md', '.ssh/SKILL.md', 'x\x00/SKILL.md']:
            self.save(dict(self.row, path=path, enabled=True))
            self.assertFalse(self.lookup()['matches'], path)
        self.save(self.row)
        self.source.unlink()
        self.source.symlink_to(self.catalog)
        self.assertFalse(self.lookup()['matches'])
        self.source.unlink()
        os.mkfifo(self.source)
        self.assertFalse(self.lookup()['matches'])
        self.source.parent.rename(self.home / 'elsewhere')
        self.source.parent.symlink_to(self.home / 'elsewhere')
        self.assertFalse(self.lookup()['matches'])

    def test_corrupt_catalog(self):
        self.catalog.unlink()
        self.assertEqual(self.lookup()['status'], 'missing_catalog')
        for raw in ['{', 'false', '[null]', '[{"domain": []}]', json.dumps([self.row, self.row])]:
            self.catalog.write_text(raw)
            self.assertFalse(self.lookup()['matches'])
        self.catalog.unlink()
        self.catalog.symlink_to(self.source)
        self.assertFalse(self.lookup()['matches'])

    def test_doctor_dry_run_and_repair(self):
        guide = self.base / 'megapack-data'
        guide.mkdir()
        (guide / 'SKILL.md').write_text('---\nname: data\ndescription: Use when tuning SQL queries.\n---\n[missing](refs/broken.md)')
        target = guide / 'agents/openai.yaml'
        for mode in ['check', 'dry-run']:
            result = pack.doctor(mode)
            self.assertFalse(target.exists())
            self.assertIn('broken_link', str(result))
            self.assertIn('missing_metadata', str(result))
        self.assertTrue(pack.doctor('repair')['repaired'])
        self.assertTrue(target.exists())
        target.write_text('custom')
        self.assertFalse(pack.doctor('repair')['repaired'])
        self.assertEqual(target.read_text(), 'custom')
        target.unlink()
        target.parent.rmdir()
        target.parent.symlink_to(self.home)
        self.assertFalse(pack.doctor('repair')['repaired'])
        self.assertFalse((self.home / 'openai.yaml').exists())

    def test_unknowns_mixed_sources_and_hardlinks_are_not_opened(self):
        for fields in (dict(mixed=['excluded']), dict(targets=['other']), dict(state='conflict'),
                       dict(state='unknown'), dict(state='disabled'), dict(declares_hooks=True),
                       dict(declares_tools=True), dict(path='.config/skillshare/skills/secrets/SKILL.md')):
            with self.subTest(fields=fields), patch.object(pack, 'verify', side_effect=AssertionError('ineligible source opened')):
                self.save(dict(self.row, **fields))
                self.assertFalse(self.lookup('')['matches'])
        self.save(self.row)
        os.link(self.source, self.home / 'extra-link')
        self.assertFalse(self.lookup()['matches'])

    def test_discovery_reports_stale_and_duplicate_links(self):
        guide = self.base / 'megapack-data'
        guide.mkdir()
        (guide / 'SKILL.md').write_text('guide present')
        link = self.link.parent / 'megapack-data'
        link.symlink_to(guide)
        self.assertEqual(pack.discover()['skills']['data']['claude'], 'linked')
        other = link.parent / 'another__megapack-data'
        other.symlink_to(self.home / 'no-such-guide')
        self.assertEqual(pack.discover()['skills']['data']['claude'], 'conflict')
        link.unlink()
        self.assertEqual(pack.discover()['skills']['data']['claude'], 'other_or_stale')

    def test_plugin_install_accepts_links_to_another_copy(self):
        manifest = self.base / '.claude-plugin/plugin.json'
        manifest.parent.mkdir()
        manifest.write_text('{"name": "megapack"}')
        guide = self.base / 'megapack-data'
        guide.mkdir()
        (guide / 'SKILL.md').write_text('guide present')
        elsewhere = self.home / 'checkout/megapack-data'
        elsewhere.mkdir(parents=True)
        (elsewhere / 'SKILL.md').write_text('guide present')
        link = self.link.parent / 'source__megapack-data'
        link.symlink_to(elsewhere)

        def warned():
            return any(row['code'] == 'check_activation' for row in pack.doctor()['findings'])

        # A copied install has no repository around it: the link is another route, not a stale one.
        self.assertEqual(pack.discover()['layout'], 'plugin')
        self.assertEqual(pack.discover()['skills']['data']['claude'], 'other_install')
        self.assertFalse(warned())
        self.assertIn('plugin_install', str(pack.doctor()['findings']))
        # Real problems still warn: two links for one guide, or a link to nothing.
        second = link.parent / 'another__megapack-data'
        second.symlink_to(elsewhere)
        self.assertEqual(pack.discover()['skills']['data']['claude'], 'conflict')
        self.assertTrue(warned())
        second.unlink()
        (elsewhere / 'SKILL.md').unlink()
        self.assertEqual(pack.discover()['skills']['data']['claude'], 'other_or_stale')
        self.assertTrue(warned())
        (elsewhere / 'SKILL.md').write_text('guide present')
        # In a checkout, or under another plugin's manifest, the same link is still reported.
        (self.base.parents[1] / '.git').write_text('gitdir: elsewhere')
        self.assertEqual(pack.discover()['layout'], 'checkout')
        self.assertTrue(warned())
        (self.base.parents[1] / '.git').unlink()
        manifest.write_text('{"name": "something-else"}')
        self.assertTrue(warned())

    def test_deep_verification_and_no_disclosure(self):
        self.source.write_text('changed text that must not be printed')
        with patch.object(pack, 'verify', side_effect=AssertionError('unexpected read')):
            self.assertEqual(pack.doctor()['sources']['states'], {'candidate': 1})
        report = pack.doctor(deep=True)
        self.assertEqual(report['sources']['states'], {'changed': 1})
        self.assertIn('source_drift', str(report))
        self.assertNotIn('must not be printed', str(report))
        self.assertNotIn(self.row['path'], str(report))

    def test_manual_only_policy_and_invalid_repair_refusal(self):
        guide = self.base / 'megapack-data'
        guide.mkdir()
        target = guide / 'agents/openai.yaml'
        header = '---\nname: data\ndescription: Use when tuning SQL queries.\n'
        for invalid in ['disable-model-invocation: maybe', 'disable-model-invocation: ',
                        'disable-model-invocation: \"\"', 'disable-model-invocation: null',
                        'disable-model-invocation: true\ndisable-model-invocation: false',
                        '"disable-model-invocation": true']:
            (guide / 'SKILL.md').write_text(header + invalid + '\n---\nRead only.')
            self.assertFalse(pack.doctor('repair')['repaired'], invalid)
        (guide / 'SKILL.md').write_text(header + 'disable-model-invocation: true\n---\nRead only.')
        self.cfg.write_text('{"disabled_groups":["invalid"]}')
        self.assertFalse(pack.doctor('repair')['repaired'])
        self.cfg.unlink()
        self.assertEqual(pack.doctor('repair')['repaired'], ['megapack:data'])
        self.assertIn('allow_implicit_invocation: false', target.read_text())

    def test_disabled_guide_is_not_a_repair_candidate(self):
        guide = self.base / 'megapack-data'
        guide.mkdir()
        (guide / 'SKILL.md').write_text('---\nname: data\ndescription: Use when tuning SQL queries.\n---\nBody.')
        for policy in ({'disabled': ['data']}, {'disabled_groups': ['engineering']}, {}, {'disabled': ['typo']}):
            self.cfg.write_text(json.dumps(policy))
            self.ignore.write_text('' if policy else 'megapack-data\n')
            with self.subTest(policy=policy):
                for mode in ('check', 'dry-run', 'repair'):
                    report = pack.doctor(mode)
                    self.assertFalse(report['proposed'] or report['repaired'])
                    self.assertTrue(any(row['level'] == 'error' and row['code'] == 'missing_metadata'
                                        for row in report['findings']))
                    self.assertFalse((guide / 'agents').exists())

    def test_metadata_shape_and_duplicates(self):
        guide = self.base / 'megapack-data'
        target = guide / 'agents/openai.yaml'
        target.parent.mkdir(parents=True)
        (guide / 'SKILL.md').write_text('---\nname: data\ndescription: Use when tuning SQL queries.\n---\nBody.')
        interface = 'interface:\n  display_name: Data\n  short_description: Local guide\n'
        for extra in ['  allow_implicit_invocation: true', 'policy:\n  allow_implicit_invocation: true\n  allow_implicit_invocation: true',
                      'policy: {}', 'interface:\n  display_name: other', 'policy:\n  another: true']:
            with self.subTest(extra=extra):
                target.write_text(interface + extra + '\n')
                self.assertIn('invalid_metadata', str(pack.doctor()))

    def test_cli_contract(self):
        with patch.object(sys, 'argv', ['pack.py', 'sources', '--target', 'claude', 'data', 'postgres']), redirect_stdout(StringIO()) as out:
            self.assertEqual(pack.main(), 0)
            self.assertEqual(json.loads(out.getvalue())['status'], 'verified')
        for options in (['--dry-run', '--repair'], ['--rep']):
            with patch.object(sys, 'argv', ['pack.py', 'doctor', *options]), redirect_stderr(StringIO()):
                with self.assertRaises(SystemExit) as raised:
                    pack.main()
                self.assertEqual(raised.exception.code, 2)


if __name__ == '__main__':
    unittest.main()
