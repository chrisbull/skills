"""Synthetic homes only; never consult a real installation during tests."""
import csv
import importlib.util
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('inventory', ROOT / 'inventory.py')
inv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(inv)


class CatalogTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=ROOT)
        self.addCleanup(scratch.cleanup)
        self.home = Path(scratch.name)
        self.share = self.home / '.config/skillshare/skills'

    def file(self, path, body=''):
        path = self.home / path
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(body)
        return path

    def skill(self, name, body=None):
        return self.file(self.share / name / 'SKILL.md', body or f'---\nname: {name.split("/")[-1]}\n---\n')

    def scan(self, state=None):
        return inv.scan(self.home, state)

    def test_aliases_and_activation(self):
        p = self.skill('pack/skills/typing')
        self.file('.codex/plugins/cache/market/pack/1/skills/typing/SKILL.md', p.read_text())
        link = self.home / '.claude/skills/typing'
        link.parent.mkdir(parents=True)
        link.symlink_to(p.parent)
        self.skill('stopped')
        self.skill('unlinked')
        self.file('.agents/skills/manual/SKILL.md', 'manual')
        result = self.scan({'stopped': True, 'unlinked': False})
        rows = {r['name']: r for r in result['sources.json']}
        self.assertEqual(len(rows), 4)
        self.assertEqual(rows['typing']['targets'], ['claude'])
        self.assertEqual(rows['typing']['state'], 'linked')
        self.assertEqual(rows['stopped']['state'], 'disabled')
        self.assertEqual(rows['unlinked']['state'], 'unknown')
        self.assertEqual(rows['manual']['state'], 'unknown')
        self.assertEqual(result['baseline.json']['duplicates'], 1)
        self.assertEqual(result['baseline.json']['links'], 1)
        self.assertEqual(self.scan({'pack/skills/typing': True})['baseline.json']['states']['conflict'], 1)

    def test_never_open_excluded_descriptors_or_inherited_code(self):
        for name in ['test/fixtures/example', 'context7/skills/demos', 'anthropic/skills/widget',
                     'reverse-engineer-anything', 'firecrawl/skills/short', 'jira', 'kotlin-patterns',
                     'django-tdd', 'healthcare-emr', 'seo', 'cryptanalysis', 'exploit-development',
                     'pathogen-engineering', 'red-team', 'disabled/credential-attack']:
            self.skill(name)
        for name in ['firecrawl', 'other']:
            self.file(f'.codex/plugins/cache/sample-market/app-abc/1/skills/{name}/SKILL.md')
        self.file('.claude/plugins/synced/group/bundle/skills/skill-creator/SKILL.md')
        self.file('.claude/skills/synced/group/deep-research/SKILL.md')
        self.file('.claude/plugins/cache/sample-market/automation/1/hooks/hooks.json', 'not a manifest')
        self.file('.claude/plugins/cache/sample-market/automation/1/scripts/demo.sh', 'not a script')
        self.file(self.share / 'react/.env')
        self.file(self.share / 'react/credentials.json')
        self.file(self.share / 'react/scripts/demo.py', 'raise Exception()')
        ok = self.skill('react', 'UI uses Kotlin, Django or SEO as examples. Private prose.')
        with mock.patch.object(inv, '_read_descriptor', wraps=inv._read_descriptor) as read:
            result = self.scan()
            read.assert_called_once_with(self.home, inv.SHARE, (ok.parent.name,))
        self.assertEqual(len(result['sources.json']), 1)
        self.assertEqual(result['sources.json'][0]['mixed'], ['django', 'kotlin', 'seo'])
        self.assertEqual(result['sources.json'][0]['domain'], 'frontend')
        self.assertEqual(result['baseline.json']['plugin_only'], 1)
        self.assertEqual(result['baseline.json']['assets']['hook'], 1)
        self.assertNotIn('Private prose', str(result))
        self.assertNotIn('credentials.json', str(result))
        self.assertNotIn(str(self.home), str(result))

    def test_no_symlink_escape_or_recursive_walk(self):
        outside = self.file('private/SKILL.md', 'never open')
        p = self.skill('legit')
        (self.share / 'elsewhere').symlink_to(outside.parent)
        (p.parent / 'loop').symlink_to(self.share)
        (self.share / 'other').mkdir()
        (self.share / 'other/SKILL.md').symlink_to(outside)
        (self.home / '.codex').symlink_to(self.home / 'private')
        self.file('private/skills/untrusted/SKILL.md')
        result = self.scan()
        self.assertEqual(len(result['sources.json']), 1)
        self.assertEqual(result['sources.json'][0]['path'], p.relative_to(self.home).as_posix())
        self.assertEqual(result['baseline.json']['excluded']['unreadable-or-linked'], 1)

    def test_overlapping_holds_never_disclose_paths_even_via_target_alias(self):
        self.skill('fixtures/secret/alpha')
        self.skill('firecrawl/cryptanalysis')
        self.skill('anthropic/credential-attack')
        self.skill('jira/skills/passwords')
        valid = self.skill('valid')
        alias = self.home / '.claude/skills/secret-alias'
        alias.parent.mkdir(parents=True)
        alias.symlink_to(valid.parent)
        result = self.scan({'valid': True})
        self.assertEqual(result['sources.json'][0]['state'], 'conflict')
        self.assertEqual(result['sources.json'][0]['targets'], ['claude'])
        self.assertIsNone(result['aliases.json']['links'][0]['path'])
        self.assertEqual(sum(result['exclusions.json']['counts'].values()), 4)
        self.assertEqual(result['exclusions.json']['entries'], [])
        for term in ('secret', 'cryptanalysis', 'credential-attack', 'passwords'):
            self.assertNotIn(term, str(result))

    def test_blocked_origin_before_sibling_discovery_and_topic_ancestors(self):
        for root, marker in [('.codex/plugins/cache/market/app-test/1', 'firecrawl'),
                             ('.claude/plugins/synced/group/plugin', 'skill-creator')]:
            self.file(f'{root}/SKILL.md', 'root')
            self.file(f'{root}/a-earlier/other/SKILL.md', 'sibling')
            self.file(f'{root}/skills/{marker}/SKILL.md', 'excluded')
        self.skill('jira/skills/helper')
        self.skill('pack/django-patterns/subskills/extra')
        self.skill('seo/skills/marketing')
        self.skill('jira-and-slack/skills/helper')
        with mock.patch.object(inv, '_read_descriptor', wraps=inv._read_descriptor) as read:
            result = self.scan()
            read.assert_called_once_with(self.home, inv.SHARE, ('jira-and-slack', 'skills', 'helper'))
        self.assertEqual(result['sources.json'][0]['mixed'], ['jira'])
        self.assertEqual(sum(result['exclusions.json']['counts'].values()), 9)
        self.assertEqual(result['baseline.json']['plugin_packages'], 0)

    def test_no_follow_on_directory_and_leaf_even_if_swapped_after_discovery(self):
        original = self.skill('safe')
        outside = self.file('outside/SKILL.md', 'other')
        open_fd = os.open
        def swap_leaf(path, flags, **kwargs):
            if path == 'SKILL.md':
                original.unlink()
                original.symlink_to(outside)
            return open_fd(path, flags, **kwargs)
        with mock.patch.object(os, 'open', swap_leaf):
            self.assertEqual(self.scan()['sources.json'], [])
        original.unlink()
        self.skill('safe')
        def swap_parent(path, flags, **kwargs):
            if path == 'safe':
                original.parent.rename(self.share / 'detached')
                original.parent.symlink_to(outside.parent)
            return open_fd(path, flags, **kwargs)
        with mock.patch.object(os, 'open', swap_parent):
            self.assertEqual(self.scan()['sources.json'], [])

    def test_reject_nonregular_oversized_and_multiply_linked_files(self):
        src = self.skill('first')
        os.link(src, self.home / 'second')
        fifo = self.share / 'pipe' / 'SKILL.md'
        fifo.parent.mkdir()
        os.mkfifo(fifo)
        self.skill('large', 'x' * (4 * 1024 * 1024 + 1))
        result = self.scan()
        self.assertEqual(result['sources.json'], [])
        self.assertEqual(result['baseline.json']['excluded']['unreadable-or-linked'], 3)

    def test_disabled_requires_unanimous_explicit_evidence(self):
        self.skill('one', 'same')
        self.skill('two', 'same')
        self.assertEqual(self.scan({'one': True})['sources.json'][0]['state'], 'conflict')
        self.assertEqual(self.scan({'one': True, 'two': True})['sources.json'][0]['state'], 'disabled')
        self.file('.codex/plugins/cache/sample-market/pkg/1/skills/two/SKILL.md', 'same')
        self.assertEqual(self.scan({'one': True, 'two': True})['sources.json'][0]['state'], 'conflict')

    def test_only_body_matches_collapse_and_translation_is_a_variant(self):
        self.skill('skills/review', 'first')
        self.skill('docs/ja-JP/skills/review', 'second')
        self.skill('apps/review', 'first')
        result = self.scan()
        self.assertEqual(len(result['sources.json']), 2)
        self.assertEqual(result['baseline.json']['duplicates'], 1)
        self.assertEqual(result['baseline.json']['variants']['translation'], 1)
        self.assertEqual(result['baseline.json']['overlapping_names'], 1)
        self.assertEqual(len(result['coverage.csv'].splitlines()), 3)
        self.assertTrue(all('unverified' in s for s in result['coverage.csv'].splitlines()[1:]))

    def test_drift_in_content_state_and_asset_metadata(self):
        p = self.skill('unit-testing')
        asset = self.file(p.parent / 'references/guide.md', 'abc')
        original = self.scan({})
        out = self.home / 'out'
        out.mkdir()
        inv.save(out, original)
        self.assertEqual(inv.changed(out, self.scan({})), [])
        self.assertTrue(inv.changed(out, self.scan({'unit-testing': True})))
        asset.write_text('abcd')
        self.assertIn('packages.json', inv.changed(out, self.scan({})))
        p.write_text('changed')
        current = self.scan({})
        self.assertEqual(original['sources.json'][0]['id'], current['sources.json'][0]['id'])
        self.assertIn('sources.json', inv.changed(out, current))
        self.assertNotEqual(original['sources.json'][0]['sha256'], current['sources.json'][0]['sha256'])
        self.assertEqual(json.loads((out/'sources.json').read_text()), original['sources.json'])

    def test_mixed_compounds_fences_and_review_queue(self):
        self.skill('django-and-fastapi', '---\nname: compare\nhooks: []\n---\n# One\n```sh\n# Example\n```\n## Two\nOther')
        self.skill('unknown-subject', '# A\njava\n### B\ntext')
        result = self.scan()
        sources = {r['name']: r for r in result['sources.json']}
        mixed = sources['django-and-fastapi']
        self.assertEqual(mixed['mixed'], ['django'])
        self.assertTrue(mixed['declares_hooks'])
        self.assertIn('shell', mixed['signals'])
        queue = list(csv.DictReader(result['review.csv'].splitlines()))
        self.assertEqual([(r['first_line'], r['last_line']) for r in queue if r['status'] == 'scope-review'],
                         [('5', '8'), ('9', '10')])
        self.assertIn('needs-routing', result['coverage.csv'])
        self.assertEqual(result['baseline.json']['unresolved'], 1)
        self.assertEqual(result['baseline.json']['review_ranges'], len(queue))
        self.assertEqual(result['migration.json']['safe_to_disable'], [])

    def test_private_outputs_are_documented_ignored_and_readable_only_by_owner(self):
        self.skill('build')
        result = self.scan()
        ig = (ROOT / '.gitignore').read_text().splitlines()
        docs = (ROOT / 'README.md').read_text()
        inv.save(self.home, result)
        for name in result:
            self.assertIn('/' + name, ig)
            self.assertIn('`' + name + '`', docs)
            self.assertEqual((self.home / name).stat().st_mode & 0o077, 0)
        for option in ('--write', '--check', '--no-skillshare'):
            self.assertIn(option, docs)
        self.assertEqual(len(inv.ROUTES), 22)

    def test_collection_specific_intents_precede_generic_keywords(self):
        for name in ('space', 'photographic', 'data-picture', 'illustrate'):
            self.assertEqual(inv.domain(name, '_example-taste-skill')[0], 'design')
        self.assertEqual(inv.domain('taste-copywriting', '_example-taste-skill')[0], 'writing')
        self.assertEqual(inv.domain('organize-space', 'pages')[0], 'productivity')
        self.assertEqual(inv.domain('write-skill', '_gstack')[0], 'agents')
        self.assertEqual(inv.domain('writing-skills', 'misc')[0], 'agents')
        self.assertEqual(inv.domain('digital-twin', '_gstack')[0], 'testing')

    def test_activation_does_not_change_id_and_registry_only_entries_are_visible(self):
        self.skill('pack/skills/review', 'same')
        other = self.skill('elsewhere/review', 'same')
        before = self.scan({'_chrisbull/skills/old': False})
        alias = self.home / '.agents/skills/review'
        alias.parent.mkdir(parents=True)
        alias.symlink_to(other.parent)
        after = self.scan({'_chrisbull/skills/old': False})
        self.assertEqual(before['sources.json'][0]['id'], after['sources.json'][0]['id'])
        self.assertEqual(after['baseline.json']['skillshare']['registry_only'], {'own-source': 1})
        self.assertEqual(after['sources.json'][0]['state'], 'linked')

    def test_local_generation_reconciles_counts_and_ignores_missing_status(self):
        self.skill('pack/skills/first', 'first')
        self.skill('pack/skills/second', 'first')
        self.skill('pack/examples/topic')
        self.skill('pack/skills/seo')
        self.file('.codex/skills/.system/skill-creator/SKILL.md', 'creator')
        self.file('.claude/skills/unmanaged/SKILL.md', 'unmanaged')
        result = self.scan()
        baseline = result['baseline.json']
        self.assertEqual(baseline['observed'], baseline['distinct'] + baseline['duplicates'] + sum(baseline['excluded'].values()))
        self.assertEqual(baseline['states'], {'unknown': 3})
        self.assertIsNone(baseline['skillshare'])
        self.assertEqual({r['id'] for r in result['sources.json']}, {r['source_id'] for r in csv.DictReader(result['coverage.csv'].splitlines())})

    def test_state_reader_drops_unrelated_metadata_and_fails_closed(self):
        with mock.patch.object(inv.subprocess, 'run') as run:
            run.return_value.stdout = '[{"relPath":"pack/name","disabled":true,"unrelated":"private"}]'
            self.assertEqual(inv.skillshare_state(), {'pack/name': True})
            run.return_value.stdout = 'invalid'
            self.assertIsNone(inv.skillshare_state())
            run.side_effect = FileNotFoundError()
            self.assertIsNone(inv.skillshare_state())


if __name__ == '__main__':
    unittest.main()
