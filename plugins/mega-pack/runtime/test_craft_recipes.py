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

    def test_crash_before_project_access_and_memory_starvation_have_safe_branches(self):
        s = self.recipe('after-effects-performance')
        self.assertIn('without opening the failing project', s)
        self.assertIn('defer project-only steps', s)
        self.assertIn('16 GB', s)
        self.assertIn('start with MFR off', s)
        self.assertNotIn('It is the largest render speed-up', s)

    def example(self, name, marker, checks):
        # Only the reviewed JS examples in this repository, never an input page or source kit.
        blocks = re.findall(r'^```js\n(.*?)^```', self.recipe(name), re.M | re.S)
        found = [block for block in blocks if marker in block]
        self.assertEqual(len(found), 1, f'Expected one {marker} example in {name}')
        program = 'const assert = require("node:assert/strict");\n' + found[0] + '\n' + checks
        result = subprocess.run(['node', '--input-type=commonjs', '-'], cwd=pack.BASE,
                                input=program, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_export_starts_with_the_output_and_failure_mode(self):
        first = self.recipe('after-effects').split('###', 1)[0]
        for term in ('Render Queue', 'AME', 'H.264', 'black', 'matte', 'RGB + Alpha', '4444'):
            self.assertIn(term, first)

    def test_keyed_repeat_preserves_the_base_then_samples_once(self):
        self.example('after-effects-rigging', 'function repeatKeys', '''
          let value = 63, numKeys = 1, time = 9, reads = 0;
          const key = i => ({time: i}), loopOut = mode => {
            assert.equal(mode,'cycle'); reads++; return 17;
          };
          assert.equal(repeatKeys(),63);
          numKeys = 2; time = 2; assert.equal(repeatKeys(),63);
          time = 2.01; assert.equal(repeatKeys(),17);
          assert.equal(reads,1);
        ''')

    def test_selected_effect_is_one_undo_even_on_partial_failure(self):
        self.example('after-effects-project', 'function applySelected', '''
          class CompItem {}
          const events = [], app = {beginUndoGroup(){events.push('begin')},endUndoGroup(){events.push('end')}};
          const comp = new CompItem(), stack = {canAddProperty: key => key === 'test',
            addProperty: key => events.push(key)};
          const layer = {property: key => key === 'ADBE Effect Parade' ? stack : null};
          applySelected({}, 'test'); comp.selectedLayers=[]; applySelected(comp,'test');
          assert.deepEqual(events,[]);
          comp.selectedLayers = [layer, {locked:true}, {property:()=>null}, layer];
          applySelected(comp,'test'); assert.deepEqual(events,['begin','test','test','end']);
          applySelected(comp,'unknown'); assert.deepEqual(events.slice(-2),['begin','end']);
          stack.addProperty = () => { throw Error('unsupported') };
          assert.throws(() => applySelected(comp,'test'), /unsupported/);
          assert.deepEqual(events.slice(-2),['begin','end']);
        ''')

    def test_export_is_version_aware_and_pairs_real_alpha_sources(self):
        body = self.recipe('after-effects')
        self.assertNotIn('H.264 and MP4 cannot store alpha', body)
        self.assertIn('installed version', body)
        self.assertIn('ProRes 4444 XQ', body)
        self.assertIn('ProRes 422 HQ', body)
        self.assertIn('mathematically lossless', body)
        video = re.search(r'<video\b[^>]*>.*?</video>', body, re.S)
        self.assertIsNotNone(video)
        for item in ('controls', 'playsinline', 'muted', 'video/quicktime', 'video/webm', '.webm', '.mov'):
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

    def test_cta_clamps_the_whole_path_not_just_its_landing(self):
        self.example('shot-composition', 'function fitCta', '''
          const safe = [65,250,950,1555];
          const enter = [[540,1640],[540,1410],[540,1456]];
          const fit = p => fitCta(p,360,96,1.125,safe);
          assert.deepEqual(fit(enter), [[540,1501],[540,1271],[540,1317]]);
          // The endpoints fit but the overshoot violates the right rail and bottom.
          const adjusted = fit([[540,1400],[800,1510],[600,1490]]);
          assert.deepEqual(adjusted[1],[747.5,1501]);
          for (const [x,y] of adjusted) {
            assert(x-202.5 >= 65 && x+202.5 <= 950 && y-54 >= 250 && y+54 <= 1555);
          }
          assert.deepEqual(fit(adjusted),adjusted);
          assert.throws(() => fit([[200,1200],[900,1300]]));
        ''')

    def test_reveal_chooses_index_or_slot_without_erasing_keyed_opacity(self):
        self.example('after-effects-rigging', 'function revealOpacity', '''
          let index = 3, time = 1, value = 70;
          const framesToTime = f => f/30, clamp = (x,a,b) => Math.min(b,Math.max(a,x));
          const calls = [], master = {valueAtTime(t){calls.push(t);return 50}};
          assert.equal(revealOpacity(master,null,false),35);
          index = 17;
          assert.equal(revealOpacity(master,2,false),35);
          assert.equal(revealOpacity(master,0,true),50);
          assert.deepEqual(calls,[0.8,0.8,1]);
        ''')

    def test_export_and_script_scopes_are_not_interchangeable(self):
        master = self.recipe('after-effects')
        self.assertRegex(master, r'production master.*422 HQ.*4444')
        project = self.recipe('after-effects-project')
        self.assertIn('File.open', project)
        self.assertIn('Render Queue', project)
        self.assertIn('Allow Scripts to Write Files and Access Network', project)

    def test_all_neutral_roles_follow_the_primary_even_on_a_dark_ground(self):
        body = self.recipe('color-motion')
        starters = [line for line in body.splitlines() if line.count('`oklch(') == 4]
        self.assertGreaterEqual(len(starters), 3)
        for line in starters:
            primary, accent, ground, text = [tuple(map(float, v.split())) for v in
                                             re.findall(r'`oklch\(([^)]+)\)`', line)]
            for _, chroma, hue in (ground, text):
                self.assertEqual(hue, primary[2], line)
                self.assertTrue(.005 <= chroma <= .02, line)

    def test_starter_palettes_convert_and_a_locked_plate_has_a_distinct_alternative(self):
        rows = [list(map(float, token.split()))
                for line in self.recipe('color-motion').splitlines() if line.count('`oklch(') == 4
                for token in re.findall(r'`oklch\(([^)]+)\)`', line)]
        self.example('color-motion', 'function swatch', f'''
          for (const token of {rows}) assert(swatch(...token), 'Out of gamut: ' + token);
          const locked = [0.25,0.08,240];
          const alternative = neutral(locked, 165);
          assert.deepEqual(locked,[0.25,0.08,240]);
          assert.deepEqual(alternative,[0.25,0.02,165]);
          assert.deepEqual(neutral([0.86,0,0],165),[0.86,0.005,165]);
        ''')

    def test_color_routes_web_motion_separately_from_output_management(self):
        text = self.recipe('color-motion')
        sections = text.split('### ')
        web = next(s for s in sections if '```css' in s)
        self.assertIn('screensaver', web)
        css = web.split('```css',1)[1].split('```',1)[0]
        self.assertRegex(css, r'@property\s+--ink\s*\{\s*syntax:\s*"<color>"')
        self.assertRegex(css, r'transition:\s*--ink\s+(?:1[5-9]\d|2\d\d|300)ms')
        self.assertRegex(css, r'animation:\s*pan\s+(?:[89]|1\d|20)s ease-in-out infinite alternate')
        self.assertRegex(css, r'prefers-reduced-motion:\s*reduce[^\n]*animation:\s*none')
        check = next(s for s in sections if 'Project Settings' in s)
        for item in ('Chrome', 'QuickTime', '1.96', 'Rec.709 Gamma 2.4', '16 bpc'):
            self.assertIn(item, check)

    def test_camera_plan_includes_an_arrival_and_preserves_clearance(self):
        sections = self.recipe('shot-composition').split('### ')
        example = next(s for s in sections if 'no pan' in s and 'push' in s)
        self.assertRegex(example, 'from (?:the right|below)')
        self.assertIn('negative space', example)

    def test_loop_sampling_closes_even_at_fractional_rates(self):
        self.example('logo-animation', 'function idlePose', '''
          for (const fps of [24, 25, 30000/1001, 60]) {
            const n = 2*Math.round(1.4*fps);
            assert.deepEqual(loaderFrame(0,fps,false),loaderFrame(n,fps,false));
            const last = loaderFrame(n-1,fps,false);
            assert(Math.abs(1 - last.turn - 2/n) < 1e-9);
            assert.deepEqual(loaderFrame(3,fps,true),{turn:0,opacity:1});
            assert.equal(loaderFrame(0,fps,true,true).turn,0);
            assert.notEqual(loaderFrame(0,fps,true,true).opacity,loaderFrame(n/2,fps,true,true).opacity);
          }
        ''')

    def test_grid_budget_counts_candidates_not_drawn_links(self):
        self.example('motion-background', 'function links', '''
          for(const [cols,rows,budget,drawn] of [[12,10,852,416],[20,15,2351,1097]]) {
            const p = Array.from({length:cols*rows},(_,i)=>[80*(i%cols),80*Math.floor(i/cols)]);
            let edges = 0;
            assert.equal(links(p,120,()=>edges++),budget);
            assert.equal(edges,drawn);
          }
          assert.equal(links(Array(120).fill([0,0]),120,()=>{}),7140);
        ''')

    def test_idle_seam_advances_and_reduced_motion_defaults_to_a_still(self):
        self.example('logo-animation', 'function idlePose', '''
          const at = i => idlePose(i/30,false);
          assert.deepEqual(at(0),at(84));
          const step = i => (at(i+1).turn - at(i).turn + 1) % 1;
          for (const i of [0,41,82,83]) assert(Math.abs(step(i) - 1/42) < 1e-9);
          assert.equal(at(0).opacity,.85); assert.equal(at(42).opacity,1);
          for (const t of [0,0.5,1.4,2.8]) {
            assert.deepEqual(idlePose(t,true),{turn:0,opacity:1});
            assert.equal(idlePose(t,true,true).turn,0);
          }
          assert.notEqual(idlePose(0,true,true).opacity,idlePose(1.4,true,true).opacity);
        ''')

    def test_edit_decisions_capture_why_direct_cuts_would_fail(self):
        text = self.recipe('beat-sync-editing')
        self.assertIn('Why a hard cut fails', text)
        self.assertIn('hard cut', text.split('Why a hard cut fails', 1)[-1])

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
          assert.equal(logoPose(2.05,3,180,60,false).frame,123);
          assert.equal(logoPose(2.05 - 1e-8,3,180,60,false).frame,122);
          for (const fps of [24, 30, 60, 30000/1001]) {
            for (let i=0; i<500; i++) assert.equal(logoPose(i/fps,3,500,fps,false).frame,i);
          }
          assert.throws(() => logoPose(0,3,42,Infinity,false));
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
        self.example('motion-background', 'function draw(seconds', '''
          let w = 320, h = 100, dots = 0;
          const pointer = null, ctx = {clearRect(){dots=0}, fillRect(){dots++}};
          function dot(i){return [i*200,0]}
          function links(){}
          draw(0); assert(dots > 0 && dots <= 12);
          w = 800; h = 450; draw(0); assert(dots >= 60 && dots <= 100);
          w = 3840; h = 2160; draw(0); assert(dots <= 120);
        ''')

    def test_explicit_density_survives_and_switches_search_strategy(self):
        self.example('motion-background', 'function draw(seconds', '''
          const w=800, h=450, pointer=null, selected = [];
          let dots = 0, strokes = 0;
          const ctx = {clearRect(){dots=strokes=0}, fillRect(){dots++}, beginPath(){},
                       moveTo(){}, lineTo(){}, stroke(){strokes++}};
          function dot(i){return [i*100,0]}
          function links(points, radius) {selected.push([points.length,radius])}
          draw(0,120); assert.equal(dots,120); assert.equal(strokes,119); assert.deepEqual(selected,[]);
          draw(0,300); assert.equal(dots,300); assert.deepEqual(selected,[[300,120]]);
          for (const bad of [0, 2.5, 50000]) assert.throws(() => draw(0,bad), RangeError);
          assert.equal(dots,300);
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
