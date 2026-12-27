"""Exercise the examples readers actually receive, without a renderer, project or network."""
import re
import subprocess
import unittest
from unittest.mock import patch

import pack


class CraftRecipes(unittest.TestCase):
    def recipe(self, name):
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            return pack.playbook('craft:' + name, show=True)['content']

    def example(self, name, marker, checks):
        # Only the reviewed JS examples in this repository, never an input page or source kit.
        blocks = re.findall(r'^```js\n(.*?)^```', self.recipe(name), re.M | re.S)
        found = [block for block in blocks if marker in block]
        self.assertEqual(len(found), 1, f'Expected one {marker} example in {name}')
        program = 'const assert = require("node:assert/strict");\n' + found[0] + '\n' + checks
        result = subprocess.run(['node', '--input-type=commonjs', '-'], cwd=pack.BASE,
                                input=program, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_export_is_version_aware_and_pairs_real_alpha_sources(self):
        body = self.recipe('after-effects')
        self.assertNotIn('H.264 and MP4 cannot store alpha', body)
        self.assertIn('installed version', body)
        self.assertIn('ProRes 4444 XQ', body)
        self.assertIn('ProRes 422 HQ', body)
        self.assertIn('mathematically lossless', body)
        video = re.search(r'<video\b[^>]*>.*?</video>', body, re.S)
        self.assertIsNotNone(video)
        for item in ('playsinline', 'muted', 'video/quicktime', 'video/webm', '.webm', '.mov'):
            self.assertIn(item, video[0])
        self.assertIn('yuva420p', body)
        self.assertIn('Straight', body)
        self.assertIn('Premultiplied', body)

    def test_ae_only_bounces_after_last_key_and_returns_to_keyed_motion(self):
        self.example('after-effects-rigging', 'function settle', '''
          assert.equal(settle(90, 120, -0.01), 90);
          assert.equal(settle(90, 120, 0), 90);
          assert.equal(settle(90, 0, 0.04), 90);
          assert.equal(settle(90, 120, 2), 90);
          const p = settle([8,9,10], [120,-120,0], 0.04);
          assert(p[0] > 8 && p[1] < 9 && p[2] === 10);
          assert(Math.abs(p[0] + p[1] - 17) < 1e-8);
        ''')
        body = self.recipe('after-effects-rigging')
        for term in ('key(numKeys)', 'velocityAtTime', 'valueAtTime', 'Media Replacement',
                     'Bodymovin', 'Value Graph', 'Speed Graph', 'fromComp', 'toComp'):
            self.assertIn(term, body)

    def test_project_routes_the_three_real_batches_without_elevating_access(self):
        body = self.recipe('after-effects-project')
        self.assertNotIn('not carried into this collection', body)
        paths = re.findall(r'\$media/(after-effects/scripts/[\w-]+\.jsx)', body)
        folder = pack.BASE / 'runtime/media'
        self.assertEqual(len(paths), 3)
        self.assertEqual({folder / f for f in paths}, set((folder / 'after-effects/scripts').glob('*.jsx')))
        for term in ('OFFSET_FRAMES', 'EFFECT_MATCHNAME', 'BASE_NAME', 'finally', 'selection'):
            self.assertIn(term, body)
        self.assertNotIn('Scripts that save or render need Preferences', body)

    def test_performance_requires_a_measured_comparison_and_final_proxy_check(self):
        body = self.recipe('after-effects-performance').lower()
        for term in ('cold', 'warm', 'same frame range', 'proxy use', 'alpha', 'restore'):
            self.assertIn(term, body)

    def test_timing_and_direction_produce_a_budget_that_fits(self):
        self.example('animation-principles', 'function cascade', '''
          assert.equal(cascade(5, 240, 60, 600), 60);
          assert.equal(cascade(21, 240, 60, 600), 18);
          assert.equal(cascade(1, 240, 60, 600), 0);
          assert.throws(() => cascade(5, 800, 60, 600));
        ''')
        body = self.recipe('motion-art-direction')
        self.assertIn('6.8 s', body)
        self.assertNotIn('card lands on the 6.4 s', body)
        self.assertIn('frames', body)

    def test_dolly_zoom_holds_projected_subject_size(self):
        self.example('shot-composition', 'function dollyFov', '''
          const size = d => d * Math.tan(dollyFov(d) * Math.PI / 360);
          for (const d of [7.2, 6, 4]) assert(Math.abs(size(d)-size(8)) < 1e-9);
          assert(dollyFov(4) > dollyFov(8));
          assert.throws(() => dollyFov(0));
        ''')

    def test_retime_integrates_speed_without_a_source_jump(self):
        self.example('beat-sync-editing', 'function sourceFrame', '''
          assert.equal(sourceFrame(20), 20);
          assert.equal(sourceFrame(28), 25);
          assert.equal(sourceFrame(34), 28.75);
          assert.equal(sourceFrame(40), 34.75);
          const slope = f => (sourceFrame(f+0.001)-sourceFrame(f-0.001))/0.002;
          for (const f of [20,34]) assert(Math.abs(slope(f)-1) < 1e-6);
          assert(Math.abs(slope(28)-0.25) < 1e-6);
          for(let f=1; f<42; f++) assert(sourceFrame(f) > sourceFrame(f-1));
        ''')

    def test_palette_outputs_real_srgb_and_flags_out_of_gamut(self):
        self.example('color-motion', 'function swatch', '''
          assert.equal(swatch(0,0,0), '#000000');
          assert.equal(swatch(1,0,0), '#ffffff');
          assert.equal(swatch(0.5,0,0), '#636363');
          assert.equal(swatch(0.627955,0.257683,29.2339), '#ff0000');
          assert.equal(swatch(0.95,0.3,270), null);
          for (const [l,c,h,hex] of palette) assert.equal(swatch(l,c,h), hex);
        ''')
        self.assertNotIn('Milky blacks: full-range data read as limited', self.recipe('color-motion'))

    def test_logo_seek_preserves_stagger_and_never_indexes_past_last_frame(self):
        self.example('logo-animation', 'function logoPose', '''
          const middle = logoPose(0.5, 3, 42, 30, false);
          assert(middle.offsets[0] < middle.offsets[1] && middle.offsets[1] < middle.offsets[2]);
          assert.equal(middle.frame, 15);
          assert.deepEqual(logoPose(0,3,42,30,false).offsets, [1,1,1]);
          assert.deepEqual(logoPose(100,3,42,30,false), {offsets:[0,0,0],frame:41});
          assert.deepEqual(logoPose(0,3,42,30,true), logoPose(1.4,3,42,30,false));
          assert.deepEqual(logoPose(0.5,3,42,30,false), middle);
        ''')

    def test_hash_matches_brute_force_and_closes_a_seeded_loop(self):
        self.example('motion-background', 'function links', '''
          const points = [[-1,0],[0,0],[119,1],[120,1],[120,121],[120,121]];
          for (let i=0;i<300;i++) points.push(dot(i, 3, 800, 450));
          assert.deepEqual(dot(6,0,800,450), dot(6,12,800,450));
          assert.notDeepEqual(dot(6,0,800,450), dot(6,6,800,450));
          const expected = [], actual = [];
          points.forEach(([x,y],i) => points.slice(0,i).forEach(([u,v],j) => {
            const d = Math.hypot(x-u,y-v);
            if(d < 120) expected.push([j,i,1-d/120]);
          }));
          links(points,120,(i,j,alpha) => actual.push([i,j,alpha]));
          const order = (a,b) => a[0]-b[0] || a[1]-b[1];
          assert.deepEqual(actual.sort(order),expected.sort(order));
        ''')

    def test_constellation_density_tracks_css_area_not_screen_dpr(self):
        self.example('motion-background', 'function draw(seconds)', '''
          let w = 320, h = 100, dots = 0;
          const pointer = null, ctx = {clearRect(){dots=0}, fillRect(){dots++}};
          function dot(){return [0,0]}
          function links(){}
          draw(0); assert(dots > 0 && dots <= 12);
          w = 800; h = 450; draw(0); assert(dots >= 60 && dots <= 100);
          w = 3840; h = 2160; draw(0); assert(dots <= 120);
        ''')

    def test_background_pause_is_reversible_and_does_not_spin_offscreen(self):
        self.example('motion-background', 'function motionClock', '''
          const pending = new Map(), drawn = [];
          let id = 0;
          const clock = motionClock(t => drawn.push(t), f => (pending.set(++id,f),id), k => pending.delete(k));
          const tick = now => {const f = pending.get(id); pending.delete(id); f(now)};
          clock.update(true,false); clock.update(true,false);
          assert.equal(pending.size,1); tick(1000); tick(1500);
          clock.update(false,false); assert.equal(pending.size,0);
          clock.update(true,false); tick(20000); tick(20500);
          assert.deepEqual(drawn,[0,0.5,0.5,1]);
          clock.update(true,true); assert.equal(pending.size,0); assert.equal(drawn.at(-1),0);
          clock.update(true,false); assert.equal(pending.size,1);
          clock.update(false,false); assert.equal(pending.size,0);
        ''')

    def test_batch_checks_exact_props_and_never_encodes_an_unapproved_row(self):
        self.example('remotion-video', 'async function renderRow', '''
          (async () => {
            const log = [], props = {name:'Label',figure:'0.00',accent:'#008080'};
            const api = {
              selectComposition: async opts => {log.push(opts);return {durationInFrames:105}},
              renderStill: async opts => log.push(opts), renderMedia: async opts => log.push(opts)
            };
            await renderRow(api, 'local', props, 'preview', false);
            assert.deepEqual(log.slice(1).map(o => o.frame), [0,52,104]);
            await renderRow(api, 'local', props, 'final', true);
            assert.equal(log.at(-1).codec,'h264'); assert.equal(log.at(-1).crf,18);
            assert(log.every(o => o.inputProps === props && o.serveUrl === 'local'));
            assert.deepEqual(log.filter(o => o.output).map(o => o.output),
              ['preview-0.png','preview-52.png','preview-104.png']);
            assert.equal(log.at(-1).outputLocation, 'final.mp4');
            assert(log.filter(o => o.outputLocation || o.output).every(o => o.overwrite === false));
            await assert.rejects(renderRow(api,'local',props,'../bad',true));
          })().catch(e => {console.error(e); process.exitCode = 1});
        ''')
