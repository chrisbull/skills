import hashlib
import json
import re
import shlex
import unittest
from pathlib import Path
from unittest.mock import patch

import pack


@patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
class ReferenceDelivery(unittest.TestCase):
    def test_pinned_build_and_visual_comparison_has_all_guides_and_requests(self, _):
        def data(path):
            return pack.decode(pack.read(pack.BASE, path))
        revisions = {'hundredx':'37ee2d690fa77baa732ebc6daa8e8fe3b3090eea',
                     'visual':'916b21212eac7ed002d00ef5dd12695099775521'}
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
        self.assertEqual(len(requests),56)
        self.assertEqual(sum(map(len, requests.values())),152)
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
                self.assertEqual(record['bundled'],hashlib.sha256(json.dumps([content,asks]).encode()).hexdigest())
                self.assertEqual(set(record['results']),set(asks))
                for pair in record['results'].values():
                    self.assertIsInstance(pair,list)
                    self.assertEqual(len(pair),2)
                    self.assertTrue(set(pair) <= {'full','partial','absent'})

    def test_operator_notes_do_not_reintroduce_missing_legacy_steps(self, _):
        root = pack.BASE / 'collections/hundredx'
        for name, phrase in [('ref-screens','seed-localstorage.js'),('ref-ship-finish','It is not a bundled command'),
                             ('ref-prompt-examples','Include both this liveness check and the earnings invariant on the must-not-break line'),
                             ('ref-principle-details','8, 12 and 15 have no stage pointer')]:
            with self.subTest(name=name):
                self.assertNotIn(phrase, (root/(name+'.md')).read_text())

    def test_exact_workflows_reach_the_examples_without_searching_other_sources(self, _):
        for alias, terms in {
            'hundredx:100x-ref-fix': ['--expect', 'Cart updated', 'literal'],
            'hundredx:100x-judge': ['triage < round.json', '"proof":"nav.png"', 'review-call --plan --loop', '100x.py" config set review.rounds 5 --local'],
            'hundredx:100x-grind': ['triage --grind', 'stalled_tests', 'review-call --plan --grind', 'config set review.grind false --local'],
            'craft:generative-illustration': ['000374.png', 'bed.py', 'frame count', 'sidechaincompress'],
            'craft:javascript-animation-characters': ['reference log', 'recognizable likeness', 'release review'],
            'craft:beat-sync-editing': ['time-remap keys', 'Bezier', 'sourceFrame(28)'],
            'webmotion:creative-brief': ['Claim | Evidence', 'message register', 'but not'],
        }.items():
            with self.subTest(alias=alias):
                out = pack.playbook(alias, show=True)
                self.assertEqual(out['status'], 'matched')
                for term in terms:
                    self.assertIn(term, out['content'])

    def test_illustration_encoder_hands_its_actual_output_to_the_mixer(self, _):
        body = pack.playbook('craft:generative-illustration', show=True)['content']
        commands = [shlex.split(line) for line in body.splitlines() if line.startswith('ffmpeg ')]
        encoder, = [c for c in commands if '-framerate' in c]
        mixer, = [c for c in commands if '-filter_complex' in c]
        self.assertEqual(encoder[-1], mixer[mixer.index('-i') + 1])
        self.assertIn('probe-mp4.sh" ' + mixer[-1], body)
        self.assertIn('probe-mp4.sh" ' + encoder[-1], body)
        probes = [shlex.split(line) for line in body.splitlines() if line.startswith('"$media/scripts/probe-mp4.sh" ')]
        self.assertCountEqual(probes, [['$media/scripts/probe-mp4.sh', name, '1080x1350', '30']
                                       for name in (encoder[-1], mixer[-1])])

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
        self.assertEqual((len(expected), sum(map(len, expected.values()))), (29, 84))
        self.assertEqual(report.keys(), expected.keys())
        pins = {
            'iart-ai/freelance-motion-skills': 'fbee875e94fd2c8cbc499b7d259a1d228220516a',
            'iart-ai/generative-illustration-skills': '0663e9c405ebb3d9f06bdfbe212ab977a096ddd5',
            'iart-ai/javascript-animation-skills': '096fc18e7db291ea4e00f124df5da370113156b6',
            'iart-ai/motion-design-skills': '1af52293e16d104cf95e2f56f8b13b73a1e5d476',
            'iart-ai/web-animation-skills': '4aeef54b92e68befcc13c78474921daffb879e81',
            'iart-ai/webgl-animation-skills': 'e4430a8537dbc7427941ba717a6af4b5e9ca8d32',
        }
        self.assertEqual(len({r['repository'] for r in report.values()}), 6)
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
                self.assertEqual(row['bundled'], hashlib.sha256(payload).hexdigest())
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
                    continue
                aliases.add(alias)
                guide = result['media_kit']['handbook']
                owner = re.sub(r'^(javascript-animation|after-effects)-.*', r'\1', name)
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
        self.assertEqual(len(aliases), 35)
        self.assertEqual(len({x for x, _ in seen}), 29)
        self.assertEqual(len(seen), 85)

    def test_reference_advice_respects_current_artwork_export_and_clock_contracts(self, _):
        for alias, topic, needed, obsolete in [
            ('craft:generative-illustration', 'overview', 'approved backing', 'viewBox and delete it'),
            ('craft:after-effects', 'overview', '23.0', 'always fills with black'),
            ('craft:after-effects', 'export-recipes', '23.0', 'H.264 in the RQ is gone'),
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
        for request in ('glassmorphism', 'craft:unknown', 'webmotion:creative-brief', 'craft:after-effects'):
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

    def test_illustration_hands_off_only_permitted_export_and_audio_scripts(self, policy):
        render = 'runtime/media/javascript-animation/scripts/render.mjs'
        bed = 'runtime/media/soundtrack/scripts/bed.py'
        def scripts():
            return pack.playbook('craft:generative-illustration', show=True)['local_tools']['scripts']
        self.assertIn(render, scripts())
        self.assertIn(bed, scripts())
        capture = 'runtime/media/soundtrack/scripts/import-audio.mjs'
        self.assertIn(capture, scripts())
        for name, blocked, allowed in [('javascript-animation', render, bed), ('soundtrack', bed, render),
                                       ('soundtrack', capture, render), ('javascript-animation', render, capture)]:
            policy.return_value = (set(), set(), set(), set())
            row = pack.playbook('craft:' + name, show=True)['matches'][0]
            policy.return_value = (set(), set(), set(), {(row['path'], row['heading'])})
            self.assertNotIn(blocked, scripts())
            self.assertIn(allowed, scripts())

    def test_version_specific_notes_have_one_consistent_instruction(self, _):
        folder = Path(pack.BASE) / 'runtime/media/handbook'
        for name, obsolete in [('ascii-animation', 'lum = 1 - lum'), ('gsap-web', 'ticker.remove(update)'),
                               ('color-motion', 'confirms a washed-out gamma shift'), ('logo-animation', 'width:full'),
                               ('page-transition-animation', 'update the path')]:
            with self.subTest(name=name):
                self.assertNotIn(obsolete, (folder / (name + '.json')).read_text())
        self.assertIn('CSS transitions', (folder / 'color-motion.json').read_text())
        colour = json.loads((folder / 'color-motion.json').read_text())['topics']
        freeze = colour['overview'].split('**Freeze harness')[1].split('\n')[0]
        for term in ('keyframes', 'CSS transitions do not use this delay', 'currentTime'):
            self.assertIn(term, freeze)
        self.assertNotIn('~1.96', ''.join(colour.values()))
        self.assertNotIn('This isolates whether the shift', colour['color-management'])
        self.assertIn('black, mid-grey, white and representative chromatic patches', colour['color-management'])
        scroll = json.loads((folder / 'gsap-web.json').read_text())['topics']['scrolltrigger-lenis']
        self.assertIn('unsubscribe()', scroll)
        self.assertIn('ticker.remove(tick)', scroll)
        self.assertIn('native scrolling', scroll)
        self.assertNotIn('or stop it', scroll)
        for phrase in ('almost always a mismatch', 'tag* is what fixes', 'comes from untagged files'):
            self.assertNotIn(phrase, ''.join(colour.values()))

    def test_shared_notes_do_not_reveal_a_blocked_sibling(self, policy):
        private = pack.playbook('craft:after-effects-rigging', show=True)['matches'][0]
        policy.return_value = (set(), set(), set(), {(private['path'], private['heading'])})
        parent = pack.playbook('craft:after-effects', show=True)
        self.assertEqual(parent['status'], 'matched')
        self.assertNotIn('handbook', parent['media_kit'])
        result = pack.playbook('craft:after-effects', show=True, reference='expressions')
        self.assertNotIn('reference', result)
        self.assertNotIn('content', result)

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
        example = json.loads((folder/'beat-sync-editing.json').read_text())['topics']['overview'].split('### GOOD')[1].split('### ANTI-PATTERN')[0]
        for term in ('[0,56)', '[56,113)', 'offset zero', 'onset 1 at frame 0', 'onset 33 at frame 450', 'rounded half up',
                     '0, 56, 113, 169, 225, 281, 338, 394, 450', '[113,450)', '[450,675)', '[675,900)'):
            self.assertIn(term, example)
        for name, topic, expected in [('creative-brief', 'worked-example', '11. SUCCESS METRIC\n   '),
                                      ('creative-brief', 'clarifying-questions', '11. Success metric:'),
                                      ('video-delivery-specs', 'repurposing-matrix', '864×1080'),
                                      ('beat-sync-editing', 'overview', '14.0625'),
                                      ('motion-background', 'background-recipes', 'tile period')]:
            self.assertIn(expected, json.loads((folder / (name+'.json')).read_text())['topics'][topic])

    def test_build_handoff_advertises_bundled_front_end_and_not_path_lookup(self, _):
        for name in ('100x-ref-polish','100x-ref-fix','100x-ref-finish','100x-ref-properties','100x-overnight'):
            result = pack.playbook('hundredx:' + name, show=True)
            self.assertIn('toolkit/hundredx/100x.py', result['local_tools']['scripts'])
            self.assertIn('toolkit/hundredx/COMPAT.md', result['apply']['compatibility'])
            self.assertIn('100x.py', result['content'])
