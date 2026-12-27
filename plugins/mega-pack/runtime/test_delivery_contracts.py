"""Historical commands and successful sibling trials aren't evidence of a working replacement."""
import unittest
from unittest.mock import patch
import pack


@patch.object(pack, 'policy', return_value=(set(), set(), set(), set()))
class DeliveryContracts(unittest.TestCase):
    def test_format_plan_starts_with_observable_claims(self, _):
        plan = pack.playbook('visual:generate-visual-plan', show=True)['content'].split('**Plan a change**')[-1]
        self.assertNotIn('Research first', plan)
        self.assertLess(plan.index('1. **Write the level-1 claims'), plan.index('2. **Research'))

    def test_format_diagram_labels_survive_scaling(self, _):
        slides = pack.playbook('visual:references.slides.md', show=True)['content']
        self.assertIn('getScreenCTM()', slides)
        self.assertIn('rendered CSS pixels', slides)
        self.assertIn('live diagrams', slides)

    def test_format_audio_window_uses_the_same_clock_before_and_after_loading(self, _):
        text = pack.playbook('motion:audiogram', show=True)['content']
        self.assertNotIn('useWindowedAudioData(src, fps, windowInSeconds)', text)
        self.assertIn('useWindowedAudioData({', text)
        self.assertIn('staticFile, useCurrentFrame, useVideoConfig', text)
        self.assertIn('audioData, dataOffsetInSeconds, numberOfSamples', text)
        for hook in ('useCurrentFrame()', 'useVideoConfig()', 'useWindowedAudioData({'):
            self.assertLess(text.index(hook), text.index('if (!audioData) return null'))

    def test_format_countdown_carry_and_rewind(self, _):
        timer = pack.playbook('motion:countdown-video', show=True)['content']
        for term in ('split-flap', '00:59', 'odometer', 'seek backwards'):
            self.assertIn(term, timer)

    def test_templated_video_uses_row_timing_and_the_right_frame_clock(self, _):
        body = pack.playbook('craft:remotion-video', show=True)['content']
        self.assertNotIn('use `useVideoConfig().durationInFrames` for absolute timing', body)
        self.assertIn('absoluteFrame', body)
        self.assertIn('calculateMetadata={({props})', body)
        self.assertIn('durationInFrames: framesFor(props)', body)
        self.assertNotIn('rows.length', body)
        self.assertNotIn('durationInFrames={150}', body)
        self.assertNotIn("`extrapolate: 'wrap'`", body)

    def test_supplement_matches_the_untested_aliases_exactly(self, _):
        direct = pack.decode(pack.read(pack.BASE, 'benchmarks/direct-cases.json'))
        results = pack.decode(pack.read(pack.BASE, 'benchmarks/direct-results.json'))
        self.assertEqual(set(direct), set(results))
        missing = set()
        for family, folder in pack.BOOKS.items():
            cases = pack.decode(pack.read(pack.BASE, f'collections/{folder}/cases.json'))
            names = {c['source'] for c in cases}
            for row in pack.book_entries(family):
                if row['id'].split(':', 1)[1] not in names:
                    missing.add(row['id'])
        seen = set()
        for family, cases in direct.items():
            self.assertEqual(len(cases), len(results[family]))
            for case, record in zip(cases, results[family]):
                ident = family + ':' + case['source']
                self.assertNotIn(ident, seen)
                seen.add(ident)
                with self.subTest(alias=ident):
                    self.assertGreaterEqual(len(case['assertions']), 3)
                    self.assertTrue(pack.current_trial(record, pack.playbook(ident, show=True)['content'], case))
        self.assertEqual(seen, missing)
        self.assertEqual(len(seen), 14)

    def test_direct_results_must_be_current_and_accounted_for(self, _):
        cases, results = pack.supplemental_trials()
        report, issues = {}, []
        pack.inspect_books(report, lambda *args: issues.append(args))
        self.assertFalse(issues)
        counts = report['playbooks'].values()
        self.assertEqual(sum(c['additional_direct_cases'] for c in counts), 14)
        self.assertEqual(sum(c['cases'] for c in counts), 414)
        self.assertEqual(sum(c['additional_full_passes'] for c in counts),
                         sum('F' not in row[1] for rows in results.values() for row in rows))
        cases['visual'][0]['prompt'] += ' changed'
        with patch.object(pack, 'supplemental_trials', return_value=(cases, results)):
            pack.inspect_books({}, lambda *args: issues.append(args))
        self.assertEqual([issue[1:3] for issue in issues], [('stale_direct_trials', 'visual')])

    def test_ad_delivery_rows_are_not_a_controlled_hook_test(self, _):
        text = pack.playbook('motion:ad-creative-video', show=True)['content']
        self.assertNotIn('form one test cell', text)
        rows = [line.strip('|').split('|') for line in text.splitlines() if line.startswith('| v')]
        self.assertEqual(len(rows), 5)
        for number, row in enumerate(rows, 1):
            ident, hook, cta, *exports = map(str.strip, row)
            self.assertEqual(ident, f'v{number}')
            self.assertTrue(hook and cta)
            self.assertEqual(exports, [f'{ident}-{ar}.mp4' for ar in ('9x16', '4x5', '1x1')])
        self.assertIn('centre square', text)
        self.assertIn('15 files', text)
        self.assertIn('cannot isolate the hook', text)
        hooks = text.index('Test hooks first')
        ctas = text.index('Test CTAs second')
        for term in ('promise group', 'one truthful CTA', 'alternative phrasing', 'layout, motion and timing'):
            self.assertIn(term, text[hooks:ctas])
        self.assertIn('winning hook fixed', text[ctas:])
        self.assertIn('additional exports', text)

    def test_launch_reframes_protect_whole_elements_on_one_sheet(self, _):
        text = pack.playbook('motion:launch-video', show=True)['content']
        self.assertNotIn('fit text within', text)
        self.assertNotIn('Tile each aspect separately', text)
        self.assertNotIn('Compare all three sheets', text)
        self.assertRegex(text, r'16:9 master first.*reframe the same project.*never letterbox')
        for term in ('1:1 centre square', 'centre 80% of the height', 'top 12%', 'bottom 18%',
                     '231 ≤ y < 1574', 'one tiled contact sheet', 'every beat in every crop'):
            self.assertIn(term, text)
        self.assertRegex(text, r'(?i)all key content.*hero.*logo.*CTA.*12%–82%')
        self.assertRegex(text, r'(?i)rows.*beats.*columns.*crops')

    def test_lower_thirds_handoff_is_separate_and_respects_disabled_lookups(self, _):
        handoff = pack.playbook('motion:lower-thirds', show=True)
        captions = pack.playbook('motion:caption-animation', show=True)['content']
        self.assertEqual(captions, pack.playbook('motion:audiogram', show=True)['content'])
        self.assertIn('word-level timing', captions)
        self.assertNotIn('deprecated duplicate', captions)
        body = handoff['content']
        self.assertNotIn('visualizeAudio', body)
        self.assertNotEqual(handoff['matches'][0]['heading'],
                            pack.playbook('motion:caption-animation', show=True)['matches'][0]['heading'])
        for term in ('name lower thirds', 'not covered', 'deprecated duplicate was skipped', 'maintained',
                     "playbook --show -- 'craft:lower-thirds'", 'disabled', 'stop'):
            self.assertIn(term, body.lower())
        self.assertIn('not checked', body)
        self.assertIn('firstFrame,lastFrameInclusive', body)
        self.assertIn('60–149', body)
        entry = handoff['matches'][0]
        section = (entry['path'], entry['heading'])
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), {section})):
            self.assertEqual(pack.playbook('motion:lower-thirds', show=True)['status'], 'disabled')
            self.assertEqual(pack.playbook('motion:caption-animation', show=True)['content'], captions)
        with patch.object(pack, 'policy', return_value=(set(), set(), {'craft'}, set())):
            self.assertEqual(pack.playbook('craft:lower-thirds', show=True)['status'], 'disabled')
            self.assertEqual(pack.playbook('motion:lower-thirds', show=True)['content'], body)

    def test_local_preparation_exposes_only_the_consent_form(self, _):
        body = pack.playbook('motion:talking-head', show=True)['content']
        examples = [line for line in body.splitlines() if 'prepare-person ' in line]
        self.assertTrue(examples)
        for line in examples:
            self.assertIn('--consent', line)
        self.assertIn('fresh', body)

    def test_media_procedures_do_not_route_to_uninstalled_helpers(self, _):
        for family in ('motion', 'craft', 'webmotion'):
            for doc in (pack.BASE / 'collections' / family).glob('*.md'):
                with self.subTest(doc=doc.name):
                    for line in doc.read_text(encoding='utf-8').splitlines():
                        if 'upstream' in line.lower():
                            self.assertNotRegex(line, r'(?:scripts/|references/|\.sh\b|helpers|recipes|runnable|reference notes)')
        for item in ('seek-shot.sh', 'contact-sheet.sh', 'probe-mp4.sh'):
            self.assertTrue((pack.BASE / 'runtime/media/scripts' / item).is_file())

    def test_illustrations_use_the_bundled_player_and_safe_outputs(self, _):
        result = pack.playbook('craft:generative-illustration', show=True)
        self.assertIn('toolkit/visual/animate.mjs', result['local_tools']['scripts'])
        text = result['content']
        for phrase in ('window.seek', 'window.ready', 'MEGAPACK_TRUST_PAGE=1', '--frames', 'silent by default'):
            self.assertIn(phrase, text)
        for unsafe in ('ffmpeg -y', 'Clear the `frames` folder', 'so it is royalty-free'):
            self.assertNotIn(unsafe, text)
        self.assertNotIn('Take the key from the environment', pack.playbook('craft:soundtrack', show=True)['content'])

    def test_countdown_does_not_drop_the_last_tick_to_fit_zero(self, _):
        text = pack.playbook('motion:countdown-video', show=True)['content']
        self.assertNotIn('The last frame must read 00:00', text)
        self.assertIn('Math.max(0, Math.ceil(duration - frame / fps))', text)
        for frame, label in ((0, '05:00'), (4500, '02:30'), (8999, '00:01'), (9000, '00:00')):
            self.assertIn(f'{frame} → {label}', text)

    def test_media_has_verifiable_delivery_steps(self, _):
        for alias, terms in {
            'motion:product-demo-video': ('shot manifest', 'demo.json'),
            'craft:motion-background': ('repeat length', 'seam'),
            'craft:after-effects': ('ProRes 422 HQ', 'mathematically lossless'),
            'webmotion:particle-system': ('1,999,000', '120'),
            'webmotion:shader-glsl': ('getShaderInfoLog', 'getProgramInfoLog'),
            'webmotion:motion-pricing': ('broadcast', 'territory', 'renewal'),
        }.items():
            with self.subTest(alias=alias):
                text = pack.playbook(alias, show=True)['content']
                for term in terms:
                    self.assertIn(term.lower(), text.lower())

    def test_visual_guides_do_not_require_a_separate_renderer(self, _):
        for path in (pack.BASE / 'collections/visual').glob('*.md'):
            with self.subTest(path=path.name):
                self.assertNotRegex(path.read_text(), r'visual_explainer_render_html|<skill dir>/kit|plan/render\.mjs|~/\.agents/diagrams/')

    def test_suggestions_are_not_reader_consent(self, _):
        for alias in ('visual:compare', 'visual:plan'):
            text = pack.playbook(alias, show=True)['content']
            self.assertIn('"suggested":', text)
            self.assertIn('not preselected', text)
            self.assertNotIn('✎ (was: …)` means changed: apply it', text)

    def test_visual_and_build_expose_executable_paths_on_exact_reads_only(self, _):
        for alias, script, command in [('visual:compare', 'toolkit/visual/start.py', 'start.py'),
                                       ('hundredx:100x-ref-decisions', 'toolkit/hundredx/receipts.py', 'receipts.py')]:
            result = pack.playbook(alias, show=True)
            self.assertIn(script, result['local_tools']['scripts'])
            self.assertTrue((pack.BASE / script).is_file())
            self.assertIn(command, result['content'])
            self.assertNotIn('local_tools', pack.playbook(alias))
            self.assertIn(command, str(result['apply']['alternatives']))
            with patch.object(pack, 'policy', return_value=(set(), set(), {alias.split(':')[0]}, set())):
                self.assertNotIn('local_tools', pack.playbook(alias, show=True))
