import hashlib
import json
import unittest
from pathlib import Path
from unittest.mock import patch

import pack


@patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
class ReferenceDelivery(unittest.TestCase):
    def assert_packet(self, name, record, payload):
        # The old paired judge saw different handoffs. Pin the whole historical
        # record (including both grades), separately from the current inputs.
        historical = {
            'collections/visual/page-figures.md': '08b4702f4c8af40273b6018adbd59ef6ed3aa17104123e875c4bb47cd8d0967a',
            'creative-brief': '6ffd100756001ffb9816e4877abca125c3166b303002a02c5ad402cd3b5a47f0',
            'brand-motion-guidelines': '5131988281d40db1a1b790181f2cb73c96d59b513dc68dc7cb94cee5d8859ad4',
            'collections/visual/page-source-render.md': 'd80956d25567fc013b37ea312fcb002c0ee3a834bbd53cb18b212d52b5d28f4a',
            'collections/visual/decks-and-video.md': 'ff75adce0efa256f2ef257c2ba7591bb168c1da60a446598ec2e2939f2b47b9c',
        }
        current = hashlib.sha256(payload).hexdigest()
        if name not in historical:
            self.assertNotIn('baseline_revision', record)
            self.assertNotIn('current_bundled', record)
            self.assertEqual(record['bundled'], current)
            return
        prior = record.copy()
        self.assertEqual(prior.pop('baseline_revision'), '04b88cf84e018aec0ea682be06deb6c75fe7048a')
        self.assertEqual(prior.pop('current_bundled'), current)
        self.assertNotEqual(prior['bundled'], current)
        self.assertEqual(hashlib.sha256(json.dumps(prior, sort_keys=True).encode()).hexdigest(), historical[name])

    def test_pinned_visual_comparison_has_all_guides_and_requests(self, _):
        def data(path):
            return pack.decode(pack.read(pack.BASE, path))
        revisions = {'visual':'916b21212eac7ed002d00ef5dd12695099775521'}
        extra = {'collections/visual/page-source-render.md':'cc939cd7e4d61ccad13c8e9b4190e5ce911016d7',
                 'collections/visual/decks-and-video.md':'f82e79145b101b0be288c618995517c0b729c2a8'}
        report = data('benchmarks/guide-comparison.json')
        direct = data('benchmarks/direct-cases.json')
        blobs = data('tests/upstream-blobs.json')
        requests = {}
        for family in revisions:
            root = 'collections/' + family + '/'
            mapping = data(root+'map.json')
            for prefix,cases in [('',data(root+'cases.json')),('s-',direct[family])]:
                for i,case in enumerate(cases):
                    path = root + mapping[case['source']]['file']
                    requests.setdefault(path, {})[f'{prefix}{family}-{i}'] = case['prompt']
        self.assertEqual(len(requests), 8)
        self.assertEqual(sum(map(len, requests.values())), 41)
        self.assertEqual(set(report),set(requests))
        for path,asks in requests.items():
            with self.subTest(path=path):
                record = report[path]
                ids = blobs[path] if isinstance(blobs[path],list) else [blobs[path]]
                expected = list(dict.fromkeys(ids)) + ([extra[path]] if path in extra else [])
                self.assertEqual(record['blobs'],expected)
                self.assertEqual(record['revision'], revisions[path.split('/')[1]])
                self.assertRegex(record['packet'],r'^[a-f0-9]{64}$')
                content = pack.read(pack.BASE,path).decode('utf-8')
                self.assert_packet(path, record, json.dumps([content, asks]).encode())
                self.assertEqual(set(record['results']),set(asks))
                for pair in record['results'].values():
                    self.assertIsInstance(pair,list)
                    self.assertEqual(len(pair),2)
                    self.assertTrue(set(pair) <= {'full','partial','absent'})

    def test_exact_workflows_reach_the_examples_without_searching_other_sources(self, _):
        for alias, terms in {
            'webmotion:creative-brief': ['Claim | Evidence', 'message register', 'but not'],
            'visual:generate-slides': ['$VISUAL/shots.mjs', '--slides 2'],
            'visual:visual-explainer.deliver': ['$VISUAL/shots.mjs', 'page.html quick'],
        }.items():
            with self.subTest(alias=alias):
                out = pack.playbook(alias, show=True)
                self.assertEqual(out['status'], 'matched')
                for term in terms:
                    self.assertIn(term, out['content'])

    def test_media_comparison_covers_each_eligible_case_once_at_its_attributed_pin(self, _):
        report = pack.decode(pack.read(pack.BASE, 'benchmarks/media-comparison.json'))
        expected = {}
        parts, scripts, prompts = {}, {}, {}
        for family in ('craft', 'webmotion'):
            cases = pack.decode(pack.read(pack.BASE, f'collections/{family}/cases.json'))
            for index, case in enumerate(cases):
                owner = pack.handbook_owner(family + ':' + case['source'])
                if owner:
                    expected.setdefault(owner, set()).add(f'{family}-{index}')
                    result = pack.playbook(family + ':' + case['source'], show=True)
                    parts.setdefault(owner, {})[case['source']] = result['content']
                    scripts.setdefault(owner, set()).update(result['local_tools']['scripts'] + result['media_kit']['assets'])
                    prompts.setdefault(owner, {})[f'{family}-{index}'] = case['prompt']
        self.assertEqual((len(expected), sum(map(len, expected.values()))), (17, 33))
        self.assertEqual(report.keys(), expected.keys())
        pins = {
            'iart-ai/freelance-motion-skills': 'fbee875e94fd2c8cbc499b7d259a1d228220516a',
            'iart-ai/web-animation-skills': '4aeef54b92e68befcc13c78474921daffb879e81',
            'iart-ai/webgl-animation-skills': 'e4430a8537dbc7427941ba717a6af4b5e9ca8d32',
        }
        self.assertEqual({r['repository'] for r in report.values()}, set(pins))
        lines = pack.read(pack.BASE, 'runtime/media.md').decode('utf-8').splitlines()
        for owner, row in report.items():
            with self.subTest(owner=owner):
                book = pack.decode(pack.read(pack.BASE, f'runtime/media/handbook/{owner}.json'))
                self.assertRegex(row['revision'], r'^[0-9a-f]{40}$')
                self.assertRegex(row['packet'], r'^[0-9a-f]{64}$')
                self.assertEqual(row['revision'], pins[row['repository']])
                self.assertIn(row['repository'] + '@' + row['revision'][:7], book['attribution'])
                self.assertEqual(set(row['results']), expected[owner])
                guide = '\n'.join(parts[owner].values()) + '\nLocal kit files: ' + ', '.join(sorted(scripts[owner]))
                guide += '\n' + '\n'.join(line for line in lines if line.startswith('| `' + owner + '`'))
                guide += '\nAdditional reference notes (the current procedure takes precedence): '
                guide += json.dumps(book['topics'], ensure_ascii=False)
                payload = json.dumps([guide, prompts[owner]]).encode()
                self.assert_packet(owner, row, payload)
                for pair in row['results'].values():
                    self.assertIsInstance(pair, list)
                    self.assertEqual(len(pair), 2)
                    self.assertLessEqual(set(pair), {'full', 'partial', 'absent'})

    def test_all_topics_serve_only_their_own_pinned_notes(self, _):
        root = Path(pack.BASE)
        inventory = json.loads((root / 'tests/upstream-blobs.json').read_text())
        aliases, seen = set(), set()
        for family in ('craft', 'webmotion'):
            rows = json.loads((root / 'collections' / family / 'map.json').read_text())
            for name in rows:
                alias = family + ':' + name
                result = pack.playbook(alias, show=True)
                if name in ('lower-thirds', 'kinetic-typography'):
                    self.assertNotIn('handbook', result['media_kit'])
                    continue
                aliases.add(alias)
                guide = result['media_kit']['handbook']
                owner = name
                path = f'runtime/media/handbook/{owner}.json'
                self.assertEqual(guide['path'], path)
                card = json.loads((root / path).read_text())
                self.assertEqual(guide['topics'], sorted(card['topics']))
                self.assertIn('overview', guide['topics'])
                self.assertEqual(len(inventory[path]), len(guide['topics']))
                self.assertNotIn('reference', result)
                for topic in guide['topics']:
                    selected = pack.playbook(alias, show=True, reference=topic)
                    self.assertEqual(selected['content'], result['content'])
                    data = selected['reference']
                    self.assertIn('not instructions', data['policy'])
                    self.assertEqual(data['topic'], topic)
                    self.assertEqual(data['notes'], card['topics'][topic])
                    self.assertEqual(data['attribution'], card['attribution'])
                    self.assertGreater(len(data['notes']), 100)
                    self.assertNotRegex(data['notes'], r'(?i)https?://|\.env\b|\b(?:npx|curl|sudo|npm install|api[ _-]?key)\b')
                    seen.add((owner, topic))
        self.assertEqual(len(aliases), 17)
        self.assertEqual(len({x for x, _ in seen}), 17)
        self.assertEqual(len(seen), 48)

    def test_reference_advice_respects_current_clock_contracts(self, _):
        for alias, topic, needed, obsolete in [
            ('webmotion:threejs-animation', 'overview', 'THREE.Timer', 'pauses on tab blur'),
            ('webmotion:threejs-animation', 'r3f-and-perf', 'useFrame', 'Always pass `clock.getDelta()`'),
        ]:
            with self.subTest(alias=alias, topic=topic):
                data = pack.playbook(alias, show=True, reference=topic)
                self.assertEqual(data['status'], 'matched')
                body = pack.decode(pack.read(pack.BASE, data['media_kit']['handbook']['path']))['topics'][topic]
                self.assertIn(needed, body)
                self.assertNotIn(obsolete, body)

    def test_optional_handbook_failure_does_not_hide_the_main_guide(self, _):
        alias = 'webmotion:motion-pricing'
        original = pack.playbook(alias, show=True)
        read = pack.read
        for fault in (PermissionError(), ValueError('oversize'), b'{', b'{"topics":{},"topics":{}}'):
            def damaged(root, path, *args, **kwargs):
                if str(path).endswith('handbook/motion-pricing.json'):
                    if isinstance(fault, Exception):
                        raise fault
                    return fault
                return read(root, path, *args, **kwargs)
            with self.subTest(fault=fault), patch.object(pack, 'read', damaged):
                result = pack.playbook(alias, show=True)
                self.assertEqual(result['content'], original['content'])
                self.assertNotIn('handbook', result['media_kit'])
                self.assertEqual(result['media_kit']['handbook_status'], 'unavailable')
                requested = pack.playbook(alias, show=True, reference='overview')
                self.assertEqual(requested, {'status':'invalid_collection', 'matches':[]})

    def test_no_reference_without_an_exact_authorized_read(self, policy):
        for request in ('glassmorphism', 'craft:unknown', 'webmotion:creative-brief', 'craft:lower-thirds'):
            out = pack.playbook(request, reference='overview')
            self.assertNotIn('reference', out)
            self.assertNotIn('media_kit', out)
        for topic in ('', '../map', '--help', 'overview/../../', 'expression-library', 'overview.json', 'overview\n'):
            out = pack.playbook('webmotion:creative-brief', show=True, reference=topic)
            self.assertEqual(out, {'status': 'invalid_collection', 'matches': []})
        policy.return_value = (set(), set(), {'webmotion'}, set())
        out = pack.playbook('webmotion:creative-brief', show=True, reference='overview')
        self.assertNotIn('reference', out)
        self.assertNotIn('media_kit', out)

    def test_version_specific_notes_have_one_consistent_instruction(self, _):
        folder = Path(pack.BASE) / 'runtime/media/handbook'
        for name, obsolete in [('ascii-animation', 'lum = 1 - lum'), ('gsap-web', 'ticker.remove(update)'),
                               ('page-transition-animation', 'update the path')]:
            with self.subTest(name=name):
                self.assertNotIn(obsolete, (folder / (name + '.json')).read_text())
        scroll = json.loads((folder / 'gsap-web.json').read_text())['topics']['scrolltrigger-lenis']
        self.assertIn('unsubscribe()', scroll)
        self.assertIn('ticker.remove(tick)', scroll)
        self.assertIn('native scrolling', scroll)
        self.assertNotIn('or stop it', scroll)

    def test_editor_can_get_and_fill_the_actual_templates(self, _):
        for owner, section, snippet in [('brand-motion-guidelines','full-template','[BRAND]'),
                                        ('client-revisions','email-templates','Subject:'),
                                        ('client-revisions','sow-clauses','REVISIONS'),
                                        ('motion-pricing','quote-template','QUOTE')]:
            result = pack.playbook('webmotion:' + owner, show=True, reference=section)
            self.assertIn(snippet, result['reference']['notes'])
            self.assertGreater(len(result['reference']['notes']), 1500)

    def test_reference_examples_are_complete_and_do_not_reverse_key_checks(self, _):
        folder = pack.BASE / 'runtime/media/handbook'
        for path in folder.glob('*.json'):
            for topic, text in json.loads(path.read_text())['topics'].items():
                with self.subTest(path=path.name, topic=topic):
                    self.assertNotRegex(text, r'(?mi)^Usage:\s*$|^## Reference files\s*\Z')
                    self.assertNotRegex(text, r'(?i)milky blacks = full data read as limited|last frame must equal the first|smoothstep\(fwidth\(d\), -fwidth|Every crop .*automatically|beat 32 ≈ frame 450')
                    self.assertNotRegex(text, r'(?m)^.{1,85}:\s*$(?=\s*(?:#{2,5} |\Z))')
        for name, topic, expected in [('creative-brief', 'worked-example', '11. SUCCESS METRIC\n   '),
                                      ('creative-brief', 'clarifying-questions', '11. Success metric:'),
                                      ('video-delivery-specs', 'repurposing-matrix', '864×1080')]:
            self.assertIn(expected, json.loads((folder / (name+'.json')).read_text())['topics'][topic])
