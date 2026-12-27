"""Validate the bundled release, not any machine's source catalog or activations."""
import importlib.util
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pack', HERE / 'pack.py')
pack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)

# The addyosmani collection has no model trials yet. Its map marks every section
# "Unverified, text new". After trials are recorded, remove this and the marks in the map.
UNTRIED = 'addyosmani'
# The five families added in 0.13.0 have no model trials yet, so the score record has no entry for them
# and their maps only warn. After trials are recorded, remove them from this list.
NO_TRIALS = ('motion', 'craft', 'webmotion', 'hundredx', 'visual')


class Release(unittest.TestCase):
    def test_direct_guides_discover_bundled_workflows_first(self):
        for domain in pack.DOMAINS + ('router',):
            text = pack.read(pack.BASE, f'megapack-{domain}/SKILL.md').decode()
            with self.subTest(domain=domain):
                self.assertIn('pack.py playbook', text)
                self.assertIn('playbook --show --', text)
                if domain != 'router':
                    self.assertIn(f'playbook --domain {domain} --', text)
                    self.assertLess(text.index('pack.py playbook'), text.index('pack.py sources'))

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_plain_language_discovery(self, _):
        for query, domain, alias in [
            ('wordmark', 'design', 'taste:brand-mark'), ('branding', 'design', 'taste:brand-mark'),
            ('debug', 'build', 'superpowers:systematic-debugging'),
            ('TDD', 'testing', 'superpowers:test-driven-development'),
            ('worktree', 'tools', 'superpowers:using-git-worktrees'),
            ('read only QA', 'testing', 'gstack:qa-only'),
            ('issue triage', 'product', 'mattpocock:triage'),
            ('PRD to issues', 'product', 'mattpocock:to-tickets'),
            ('domain model', 'architecture', 'mattpocock:domain-modeling'),
            ('observability', 'infrastructure', 'addyosmani:observability-and-instrumentation'),
            ('deprecation', 'architecture', 'addyosmani:deprecation-and-migration')]:
            with self.subTest(query=query):
                ids = [i['id'] for i in pack.playbook(query, domain)['matches']]
                self.assertEqual(ids[:1], [alias])

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_taste_skill_names_find_their_own_section(self, _):
        names = {'design-taste-frontend': 'taste-skill', 'taste-illustrate': 'illustrate', 'taste-mascot': 'mascot'}
        names.update({'taste-style-' + n: n for n in (
            'index', 'type', 'print', 'photographic', 'space', 'objects', 'character', 'workspace',
            'operations', 'signal')})
        for query, name in names.items():
            with self.subTest(query=query):
                ids = [i['id'] for i in pack.playbook(query, 'design')['matches']]
                self.assertEqual(ids[:1], ['taste:' + name])

    def test_release_inventory_and_fixtures(self):
        report, issues = {}, []
        pack.inspect_books(report, lambda *args: issues.append(args))
        # Only the warnings for sections changed since their last trials are allowed.
        allowed = ('mattpocock', UNTRIED) + NO_TRIALS
        self.assertEqual([i for i in issues if not (i[1] == 'stale_trials' and i[2] in allowed)], [])
        for family, count in [('taste', 17), ('superpowers', 15), ('gstack', 77), ('mattpocock', 40), (UNTRIED, 12)]:
            prefix = 'collections/' + pack.BOOKS[family] + '/'
            rows = pack.decode(pack.read(pack.BASE, prefix + 'map.json'))
            cases = pack.decode(pack.read(pack.BASE, prefix + 'cases.json'))
            self.assertEqual(len(rows), count)
            self.assertEqual(report['playbooks'][family]['cases'], len(cases))
            proposals = {name for name, r in rows.items() if not r['retain']}
            self.assertFalse(proposals - {c['source'] for c in cases})
            self.assertEqual(len(set(c['prompt'] for c in cases)), len(cases))

    def test_untried_collection_is_marked_and_keeps_every_original(self):
        rows = pack.decode(pack.read(pack.BASE, f'collections/{pack.BOOKS[UNTRIED]}/map.json'))
        self.assertNotIn(UNTRIED, pack.decode(pack.read(pack.BASE, 'benchmarks/workflows.json')))
        for name, row in rows.items():
            with self.subTest(source=name):
                self.assertTrue(row['retain'])
                self.assertTrue(row['reason'].startswith('Unverified, text new.'))

    def test_all_scored_workflows_have_fresh_trials(self):
        scores = pack.decode(pack.read(pack.BASE, 'benchmarks/workflows.json'))
        for key in ('superpowers', 'taste', 'gstack'):
            prefix = 'collections/' + pack.BOOKS[key] + '/'
            rows = pack.decode(pack.read(pack.BASE, prefix + 'map.json'))
            cases = pack.decode(pack.read(pack.BASE, prefix + 'cases.json'))
            records = scores[key]
            self.assertEqual({c['source'] for c in cases}, set(rows))
            self.assertEqual(len(records), len(cases))
            for record, case in zip(records, cases):
                row = rows[case['source']]
                body = pack.sections(prefix + row['file'])[row['heading']]
                with self.subTest(family=key, source=case['source']):
                    self.assertFalse(row['reason'].startswith(pack.UNVERIFIED))
                    self.assertTrue(pack.current_trial(record, body, case))

    def test_studio_sections_use_packaged_tools(self):
        for name in ('direction', 'identity', 'tasks', 'material', 'drawing'):
            body = pack.read(pack.BASE, f'collections/studio/{name}.md').decode()
            self.assertIn('runtime/studio.py', body)
            self.assertNotIn("the kit's", body.lower())

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_lookup_reports_fresh_and_unverified_guides(self, _):
        for family in ('superpowers', UNTRIED):
            rows = pack.decode(pack.read(pack.BASE, f'collections/{pack.BOOKS[family]}/map.json'))
            for name in rows:
                with self.subTest(family=family, source=name):
                    item = pack.playbook(f'{family}:{name}', show=True)['matches'][0]
                    self.assertEqual(item.get('note'), pack.UNVERIFIED if family == UNTRIED else None)

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_every_exact_alias_returns_its_own_section(self, _):
        for family, folder in pack.BOOKS.items():
            rows = pack.decode(pack.read(pack.BASE, f'collections/{folder}/map.json'))
            for name, row in rows.items():
                alias = family + ':' + name
                with self.subTest(alias=alias):
                    result = pack.playbook(alias, show=True)
                    if row['reason'] == 'excluded':
                        self.assertFalse(result['matches'])
                        self.assertNotIn('content', result)
                        continue
                    self.assertEqual(result['status'], 'matched')
                    self.assertEqual(len(result['matches']), 1)
                    item = result['matches'][0]
                    self.assertEqual((item['id'], item['domain'], item['heading']),
                                     (alias, row['domain'], row['heading']))
                    self.assertGreater(len(result['content']), 150)


if __name__ == '__main__':
    unittest.main()
