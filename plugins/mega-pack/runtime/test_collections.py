"""Validate the bundled release, not any machine's source catalog or activations."""
import importlib.util
import json
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location('pack', HERE / 'pack.py')
pack = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pack)

# A change to a case count needs a deliberate update in the release inventory.
INVENTORY = {
    'superpowers': (15, 15), 'gstack': (77, 77), 'taste': (17, 21),
    'mattpocock': (40, 11), 'addyosmani': (12, 12), 'motion': (26, 47),
    'craft': (2, 6), 'webmotion': (17, 33), 'visual': (33, 31),
}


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
    def test_browser_motion_discovery(self, _):
        for topic, name in [
            ('layout thrashing FLIP', '60fps-animation'),
            ('backdrop-filter', 'glassmorphism'),
            ('hero scrolling Lenis', 'gsap-web'),
            ('image to characters', 'ascii-animation'),
            ('spatial hash neighbors', 'particle-system'),
            ('GLSL black canvas', 'shader-glsl'),
            ('spring button feedback', 'micro-interaction'),
            ('reduced motion carousel', 'accessible-animation'),
            ('SVG path morph', 'svg-animation'),
            ('Lottie player', 'lottie-animation'),
            ('App Router exit animation', 'page-transition-animation'),
            ('Three.js instanced mesh', 'threejs-animation'),
        ]:
            owner = 'design' if name == 'glassmorphism' else 'frontend'
            for domain in (None, owner):
                for query in (topic, name):
                    with self.subTest(query=query, domain=domain):
                        ids = [item['id'] for item in pack.playbook(query, domain)['matches']]
                        self.assertEqual(ids[:1], ['webmotion:' + name])

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_browser_hints_respect_search_boundaries(self, policy):
        for query, alias in [('SVG animation', 'webmotion:svg-animation'),
                             ('image generation', 'taste:image-direction'),
                             ('code review feedback', 'superpowers:receiving-code-review')]:
            with self.subTest(query=query):
                self.assertEqual(pack.playbook(query)['matches'][0]['id'], alias)
        self.assertEqual(pack.playbook('SEO backdrop-filter')['status'], 'blocked')
        self.assertFalse(pack.playbook('backdrop-filter', 'frontend')['matches'])
        policy.return_value = (set(), set(), {'webmotion'}, set())
        self.assertFalse(pack.playbook('backdrop-filter')['matches'])
        section = next(item for item in pack.book_entries('webmotion') if item['id'] == 'webmotion:gsap-web')
        policy.return_value = (set(), set(), set(), {(section['path'], section['heading'])})
        self.assertFalse(pack.playbook('hero scrolling Lenis', 'frontend')['matches'])
        self.assertEqual(pack.playbook('webmotion:gsap-web', show=True)['status'], 'disabled')

    def test_method_names_resolve_to_the_same_local_handoff(self):
        with patch.object(pack, 'policy', side_effect=lambda include_books=False:
                          tuple(set() for _ in range(4 if include_books else 2))):
            for item in pack.book_entries('superpowers'):
                alias = item['id']
                name = alias.split(':')[1]
                for query in (alias, '/' + alias, name, name.replace('-', ' ').title()):
                    with self.subTest(query=query):
                        result = pack.route(query)
                        self.assertEqual(result.get('playbook'), item)
                        self.assertEqual(result['domains'], [item['domain']])
                        self.assertEqual(pack.playbook(query)['matches'], [item])
                        self.assertNotIn('content', result)
                        self.assertNotIn('local_tools', result)
                        if query != alias:
                            self.assertEqual(pack.playbook(query, show=True),
                                             {'status': 'specify_id', 'matches': []})
                self.assertTrue(pack.playbook(alias, show=True)['content'])
            self.assertNotIn('playbook', pack.route('Do not use brainstorming'))
            self.assertEqual(pack.route('/superpowers:unknown-review')['status'], 'unknown')
            self.assertEqual(pack.playbook('/superpowers:unknown-review')['matches'], [])

    def test_method_shortcuts_cannot_bypass_disables(self):
        read = pack.read

        def configured(base, path, *args):
            if path == '.skillignore':
                return b''
            if path == 'runtime/activation.json':
                return json.dumps({field: [value]}).encode()
            return read(base, path, *args)

        for field, value in [('disabled', 'build'), ('disabled_collections', 'superpowers'),
                             ('disabled_playbooks', 'superpowers:writing-plans')]:
            with patch.object(pack, 'read', side_effect=configured), self.subTest(field=field):
                alias = 'superpowers:writing-plans'
                self.assertEqual(pack.playbook(alias, show=True), {'status': 'disabled', 'matches': []})
                for query in (alias, 'writing-plans', 'writing plans', 'Writing Plans', '/' + alias):
                    self.assertEqual(pack.route(query)['status'], 'disabled')
                    self.assertEqual(pack.playbook(query), {'status': 'disabled', 'matches': []})
                    if query != alias:
                        self.assertEqual(pack.playbook(query, show=True),
                                         {'status': 'specify_id', 'matches': []})

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_contextual_discovery(self, _):
        alias = 'webmotion:lottie-animation'
        for scope in (None, 'frontend'):
            for query in ('Lottie iOS playback', 'Lottie Android playback', 'playback for Lottie',
                          'iOS Lottie', alias, 'lottie-animation'):
                with self.subTest(query=query, scope=scope):
                    ids = [item['id'] for item in pack.playbook(query, scope)['matches']]
                    self.assertEqual(ids[:1], [alias])

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_contextual_hints_stay_narrow(self, policy):
        for query, alias in [('narrated explainer', 'motion:explainer-video'),
                             ('render a video', 'motion:ad-creative-video'),
                             ('iOS crash', 'gstack:ios-fix'), ('iOS playback', 'gstack:ios-qa'),
                             ('set up browser cookies', 'gstack:setup-browser-cookies'),
                             ('independent code review', 'superpowers:receiving-code-review')]:
            with self.subTest(query=query):
                self.assertEqual(pack.playbook(query)['matches'][0]['id'], alias)
        self.assertEqual(pack.playbook('SEO Lottie playback')['status'], 'blocked')
        policy.return_value = ({'frontend'}, set(), {'craft'}, set())
        for query, alias in [('Lottie iOS playback', 'webmotion:lottie-animation'),
                             ('kinetic typography', 'craft:kinetic-typography')]:
            with self.subTest(query=query):
                self.assertNotIn(alias, [item['id'] for item in pack.playbook(query)['matches']])
                self.assertEqual(pack.playbook(alias, show=True)['status'], 'disabled')

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_contextual_hints_respect_domain_and_blocked_sections(self, policy):
        alias = 'webmotion:lottie-animation'
        query = 'Lottie iOS playback'
        self.assertEqual(pack.playbook(query, 'frontend')['matches'][0]['id'], alias)
        self.assertNotIn(alias, [item['id'] for item in pack.playbook(query, 'design')['matches']])
        item = next(row for row in pack.book_entries('webmotion') if row['id'] == alias)
        policy.return_value = (set(), set(), set(), {(item['path'], item['heading'])})
        self.assertNotIn(alias, [row['id'] for row in pack.playbook(query)['matches']])
        self.assertEqual(pack.playbook(query, 'frontend'), {'status': 'unknown', 'matches': []})
        for topic in (None, 'overview'):
            self.assertEqual(pack.playbook(alias, show=True, reference=topic), {'status': 'disabled', 'matches': []})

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
        self.assertEqual(issues, [])
        self.assertEqual(set(INVENTORY), set(pack.BOOKS))
        for family, (count, case_count) in INVENTORY.items():
            prefix = 'collections/' + pack.BOOKS[family] + '/'
            rows = pack.decode(pack.read(pack.BASE, prefix + 'map.json'))
            cases = pack.decode(pack.read(pack.BASE, prefix + 'cases.json'))
            self.assertEqual(len(rows), count)
            self.assertEqual(len(cases), case_count)
            self.assertEqual(report['playbooks'][family]['cases'], len(cases))
            self.assertEqual(len(set(c['prompt'] for c in cases)), case_count)
            # Some aliases intentionally share a section. Never count exclusions as tested.
            aliases = {k: (v['file'], v['heading']) for k, v in rows.items() if v['reason'] != 'excluded'}
            proposals = {k for k, row in rows.items() if not row['retain']}
            self.assertFalse(proposals - {case['source'] for case in cases})
            self.assertEqual({aliases[c['source']] for c in cases}, set(aliases.values()))
            if family in ('superpowers', 'taste', 'gstack'):
                self.assertEqual({c['source'] for c in cases}, set(rows))
            self.assertTrue(all(row['retain'] for row in rows.values() if row['reason'] == 'excluded'))
            self.assertFalse(any(row['reason'].startswith(pack.UNVERIFIED) for row in rows.values()))

    def test_all_scored_workflows_have_fresh_trials(self):
        scores = pack.decode(pack.read(pack.BASE, 'benchmarks/workflows.json'))
        self.assertEqual(set(scores), set(pack.BOOKS))
        for key in pack.BOOKS:
            prefix = 'collections/' + pack.BOOKS[key] + '/'
            rows = pack.decode(pack.read(pack.BASE, prefix + 'map.json'))
            cases = pack.decode(pack.read(pack.BASE, prefix + 'cases.json'))
            records = scores[key]
            self.assertEqual(len(records), len(cases))
            for record, case in zip(records, cases):
                row = rows[case['source']]
                body = pack.sections(prefix + row['file'])[row['heading']]
                with self.subTest(family=key, source=case['source']):
                    self.assertFalse(row['reason'].startswith(pack.UNVERIFIED))
                    self.assertTrue(pack.current_trial(record, body, case))
                    if 'F' in record[1]:
                        self.assertTrue(row['retain'], 'Do not propose retiring a source with a failing scenario')
                        self.assertTrue(row['reason'].startswith(pack.PARTIAL))
                    elif row['reason'].startswith(pack.PARTIAL):
                        self.assertTrue(any(r[0] == case['source'] and 'F' in r[1] for r in records))

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_shared_sections_disclose_the_supplemental_outcome(self, _):
        supplemental, records = pack.supplemental_trials()
        for family, folder in pack.BOOKS.items():
            prefix = 'collections/' + folder + '/'
            cases = pack.decode(pack.read(pack.BASE, prefix + 'cases.json'))
            tested = {c['source'] for c in cases}
            for item in pack.book_entries(family):
                if item['id'].split(':', 1)[1] not in tested:
                    with self.subTest(key=item['id']):
                        match = pack.playbook(item['id'], show=True)['matches'][0]
                        alias = item['id'].split(':', 1)[1]
                        result = next(r for r in records[family] if r[0] == alias)
                        self.assertNotIn('no scenario for this alias', match.get('note', ''))
                        self.assertEqual('F' in result[1], match.get('note') == pack.PARTIAL)
                        self.assertIn(alias, {case['source'] for case in supplemental[family]})

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_lookup_discloses_partial_trials(self, _):
        scores = pack.decode(pack.read(pack.BASE, 'benchmarks/workflows.json'))
        for family, trials in scores.items():
            for name in {source for source, mask, _ in trials if 'F' in mask}:
                alias = f'{family}:{name}'
                with self.subTest(alias=alias):
                    item = pack.playbook(alias, show=True)['matches'][0]
                    self.assertIn('incomplete scenario', item.get('note', ''))

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_approved_workflows_and_resources_match_release(self, _):
        self.assertEqual(set(pack.BOOKS), set(pack.RELEASE_KEYS))
        self.assertEqual(set(pack.ACCEPTANCE_PINS), {'webmotion', 'visual'})
        approved = {entry['id'] for family in pack.BOOKS for entry in pack.book_entries(family)}
        self.assertEqual(len(approved), 212)
        self.assertEqual({key for key in approved if key.startswith('craft:')},
                         {'craft:lower-thirds', 'craft:kinetic-typography'})
        self.assertFalse((pack.MEDIA_KITS.keys() | pack.HINTS.keys()) - approved)
        self.assertFalse((pack.KIT_ASSETS.keys() | pack.KIT_COMMANDS.keys()) - set(pack.MEDIA_KITS.values()))
        handbooks = {key for key in approved if pack.handbook_owner(key)}
        self.assertEqual(handbooks, {key for key in approved if key.startswith('webmotion:')})

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_exact_visual_delivery_uses_local_tools_only_after_permission(self, _):
        for entry in pack.book_entries('visual'):
            alias = entry['id']
            with self.subTest(alias=alias):
                self.assertNotIn('apply', pack.playbook(alias))
                with patch.object(pack, 'policy', return_value=(set(), set(), {'visual'}, set())):
                    self.assertNotIn('apply', pack.playbook(alias, show=True))
                result = pack.playbook(alias, show=True)
                self.assertIn('not executable', result['apply']['policy'])
                self.assertIn('toolkit/visual/shots.mjs', result['local_tools']['scripts'])
                self.assertIn('toolkit/visual/evidence.mjs', result['local_tools']['support'])
                actions = result['apply']['alternatives']
                self.assertIn('render.py page.html < page.src.html', actions['render'])
                self.assertIn('MEGAPACK_TRUST_PAGE=1 node toolkit/visual/shots.mjs', actions['inspect'])
                if alias in ('visual:pptx', 'visual:templates.slide-deck.html'):
                    self.assertIn('deck.py --figures', actions['slides'])
                    self.assertIn('--slides', actions['slides'])
                if alias == 'visual:video':
                    self.assertIn('animate.mjs', actions['video'])
                    self.assertIn('movie.py', actions['video'])
        self.assertNotIn('apply', pack.playbook('visual:not-real', show=True))
        usage = pack.read(pack.BASE, 'toolkit/visual/USAGE.md').decode()
        for cue in ('--steps', 'stepsSha256', '--slides', '--seed', 'MEGAPACK_TRUST_PAGE=1'):
            self.assertIn(cue, usage)

    def test_local_guides_do_not_send_readers_to_missing_installers(self):
        for guide in (pack.BASE / 'collections/visual').glob('*.md'):
            with self.subTest(guide=guide.name):
                body = guide.read_text(encoding='utf-8')
                self.assertNotRegex(body, r'(?i)install the pinned release|scripts/install[.]sh|npx -y|--save-storage|load (?:and run )?the visual-explainer skill|git worktree remove --force|consent for children|copy the stepper CSS block')
        source = (pack.BASE / 'collections/visual/page-source-render.md').read_text(encoding='utf-8')
        self.assertIn('deliver the `.src.html`', source)
        self.assertIn('neither rendering nor visual checking ran', source)

    def test_studio_sections_use_packaged_tools(self):
        for name in ('direction', 'identity', 'tasks', 'material', 'drawing'):
            body = pack.read(pack.BASE, f'collections/studio/{name}.md').decode()
            self.assertIn('runtime/studio.py', body)
            self.assertNotIn("the kit's", body.lower())

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_lookup_reports_fresh_and_unverified_guides(self, _):
        family = 'addyosmani'
        rows = pack.decode(pack.read(pack.BASE, 'collections/lifecycle/map.json'))
        for name, row in rows.items():
            with self.subTest(source=name):
                self.assertTrue(row['retain'])
                item = pack.playbook(f'{family}:{name}', show=True)['matches'][0]
                self.assertNotIn('note', item)
                pending = dict(row, reason=pack.UNVERIFIED + '. Pending review.')
                flagged, = pack.book_entries(family, {name: pending})
                self.assertEqual(flagged.get('note'), pack.UNVERIFIED)
                with patch.object(pack, 'book_entries', return_value=[flagged]):
                    lookup = pack.playbook(f'{family}:{name}', show=True)
                    self.assertEqual(lookup['matches'][0].get('note'), pack.UNVERIFIED)

    @patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
    def test_standalone_tools_only_follow_a_permitted_exact_read(self, _):
        for family, folder in pack.BOOKS.items():
            key = next(pack.book_entries(family))['id']
            with self.subTest(family=family):
                self.assertNotIn('local_tools', pack.playbook(key))
                tools = pack.playbook(key, show=True)['local_tools']
                self.assertTrue(tools['usage'])
                if family == 'visual':
                    self.assertIn('toolkit/visual/animate.mjs', tools['scripts'])
                    self.assertIn('toolkit/visual/deck.py', tools['scripts'])
                for name in [tools['guide'], *tools['scripts'], *tools.get('support', ())]:
                    self.assertFalse(Path(name).is_absolute() or '..' in Path(name).parts)
                    self.assertTrue((pack.BASE / name).is_file(), name)
                with patch.object(pack, 'policy', return_value=(set(), set(), {family}, set())):
                    self.assertNotIn('local_tools', pack.playbook(key, show=True))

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
