"""Exercise the JS actually returned to a playbook reader, without a browser or package install."""
import re
import subprocess
import unittest
from unittest.mock import patch

import pack


class WebRecipes(unittest.TestCase):
    def recipe(self, name):
        with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
            result = pack.playbook('webmotion:' + name, show=True)
        self.assertEqual(result['status'], 'matched')
        return result['content']

    def exercise(self, name, function, checks, *, reference=None, setup=''):
        text = self.recipe(name)
        if reference:
            path = f'runtime/media/{name}/references/{reference}.md'
            self.assertIn(path, text)
            text = (pack.BASE / path).read_text(encoding='utf-8')
        blocks = re.findall(r'^```js\n(.*?)^```$', text, re.M | re.S)
        examples = [block for block in blocks if f'function {function}(' in block]
        self.assertEqual(len(examples), 1, f'{name}: missing or ambiguous {function} example')
        # A pending Promise alone does not keep Node alive. Require the checks to finish.
        script = '\n'.join(['const assert = require("node:assert/strict");',
                            'async function runChecks() {', setup, examples[0], checks, '}',
                            'runChecks().then(() => console.log("CHECKS_COMPLETE"),',
                            '  error => { console.error(error); process.exitCode = 1; });'])
        result = subprocess.run(['node', '-e', script], cwd=pack.BASE, timeout=10,
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn('CHECKS_COMPLETE', result.stdout.splitlines(), f'{name}: checks did not complete')

    def test_unresolved_example_is_not_a_successful_node_exit(self):
        with self.assertRaisesRegex(AssertionError, 'did not complete'):
            self.exercise('page-transition-animation', 'exitNavigator', 'await new Promise(() => {});')

    def test_accordion_uses_one_hiding_mechanism_and_restores_focus(self):
        self.exercise('60fps-animation', 'wirePanel', '''
          for (const supportsInert of [true, false]) {
            let toggle, focused = false, expanded;
            const button = {setAttribute(k,v){if (k==='aria-expanded') expanded=v},
              addEventListener(k,f){toggle=f}, focus(){focused=true}};
            const panel = {hidden:false, inertAttribute:true, contains(){return true},
              removeAttribute(name){if (name==='inert') this.inertAttribute=false}};
            if (supportsInert) panel.inert = true;
            wirePanel(button,panel);
            assert.equal(expanded,'false'); assert.equal(panel.hidden,!supportsInert);
            if (!supportsInert) assert.equal(panel.inertAttribute,false);
            toggle(); assert.equal(expanded,'true'); assert.equal(panel.hidden,false);
            if (supportsInert) assert.equal(panel.inert,false);
            focused=false; toggle(); assert(focused); assert.equal(expanded,'false');
            assert.equal(panel.hidden,!supportsInert);
            if (supportsInert) assert.equal(panel.inert,true);
            else assert.equal('inert' in panel,false);
          }
        ''', setup='const document = {activeElement:{}};')
        self.assertRegex(self.recipe('60fps-animation'), r'\.panel\[hidden\]\s*\{\s*display:\s*none')

    def test_unknown_popover_selector_cannot_invalidate_dialog_open_or_start(self):
        css = next(b for b in re.findall(r'^```css\n(.*?)^```$', self.recipe('micro-interaction'),
                                        re.M | re.S) if ':popover-open' in b)
        self.assertNotRegex(css, r'[^{}]*:popover-open[^{}]*,|,[^{}]*:popover-open')
        self.assertRegex(css, r'dialog\[open\]\s*\{\s*opacity:\s*1')
        for selector in ('dialog[open]', '[popover]:popover-open'):
            self.assertRegex(css, r'@starting-style\s*\{\s*' + re.escape(selector) + r'\s*\{\s*opacity:\s*0')
        self.assertIn('@supports selector(:popover-open)', css)

    def test_flip_reads_all_final_rects_before_play_and_does_not_scale_text(self):
        self.exercise('60fps-animation', 'reorder', '''
          const events = [];
          let direction = 1;
          const nodes = [1, -1].map(i => ({
            getBoundingClientRect() { events.push('read'); return {left:i*direction, top:4}; },
            animate(frames) { events.push(frames[0].transform); return {cancel(){}}; }
          }));
          const change = () => { events.push('change'); direction *= -1; };
          reorder(nodes, change, false);
          assert.deepEqual(events, ['read','read','change','read','read',
            'translate(2px, 0px)','translate(-2px, 0px)']);
          events.length = 0;
          reorder(nodes, change, true);
          assert.deepEqual(events, ['change']);
        ''')

    def test_layer_hint_restores_the_previous_value_on_finish_cancel_or_unmount(self):
        self.exercise('60fps-animation', 'hintedMove', '''
          const style = {willChange:'opacity'};
          const node = {style, animate(){return {cancel(){this.oncancel?.()}}}};
          const first = hintedMove(node,8);
          assert.equal(style.willChange,'transform'); first.onfinish();
          assert.equal(style.willChange,'opacity');
          hintedMove(node,4).cancel(); assert.equal(style.willChange,'opacity');
          node.animate = () => {throw new Error('unavailable')};
          assert.throws(() => hintedMove(node,2), /unavailable/);
          assert.equal(style.willChange,'opacity');
        ''')

    def test_loading_status_does_not_depend_on_motion_end_events(self):
        self.exercise('accessible-animation', 'showActivity', '''
          const region = {setAttribute(k,v){this[k]=v}}, label = {}, spinner = {};
          showActivity(region,label,spinner,true,true);
          assert.equal(region['aria-busy'],'true'); assert.equal(label.textContent,'Loading');
          assert.equal(spinner.hidden,true);
          showActivity(region,label,spinner,false,true);
          assert.equal(region['aria-busy'],'false'); assert.equal(label.textContent,'Loaded');
        ''')

    def test_reduced_motion_changes_live_without_leaving_a_second_loop(self):
        self.exercise('accessible-animation', 'watchMotion', '''
          const calls = [], listeners = new Set();
          const media = {matches:true, addEventListener(event,f){listeners.add(f)},
            removeEventListener(event,f){listeners.delete(f)}};
          const stop = watchMotion(media, reduce => {
            calls.push(reduce); return () => calls.push('dispose');
          });
          media.matches = false; listeners.forEach(f => f()); stop();
          assert.equal(listeners.size, 0);
          assert.deepEqual(calls, [true, 'dispose', false, 'dispose']);
        ''')

    def test_single_scroll_clock_and_exact_unsubscription(self):
        self.exercise('gsap-web', 'driveScroll', '''
          const ticks = new Set(), events = new Map(), times = [];
          const ticker = {add:f => ticks.add(f), remove:f => ticks.delete(f)};
          const lenis = {on:(k,f) => events.set(k,f), off:(k,f) => {
            assert.equal(events.get(k),f); events.delete(k);
          }, raf:t => times.push(t), destroy:() => times.push('destroy')};
          const update = () => times.push('update');
          const detach = driveScroll(lenis, ticker, update);
          events.get('scroll')(); ticks.forEach(f => f(1.25)); detach();
          assert.equal(ticks.size + events.size, 0);
          assert.deepEqual(times, ['update', 1250, 'destroy']);
        ''')

    def test_hero_does_not_start_after_unmount_and_resplits_new_lines(self):
        self.exercise('gsap-web', 'mountHero', '''
          const calls = [], root = {querySelector:() => ({}), querySelectorAll:() => []};
          let fontsLoaded, cleanup;
          const document = {fonts:{ready:{then(fn){fontsLoaded=fn}}}};
          const gsap = {
            context(fn, scope) {
              assert.equal(scope, root); calls.push('scope'); fn();
              return {revert(){calls.push('restore')}};
            },
            matchMedia(){return {add(query,fn){cleanup=fn()}, revert(){cleanup()}}},
            timeline(){return {from(lines){calls.push(lines)},addLabel(){}}}
          };
          const SplitText = {create(title,options){
            options.onSplit({lines:'wide'}); options.onSplit({lines:'narrow'});
            return {revert(){calls.push('revert')}};
          }};
          const leave = mountHero(root); leave(); fontsLoaded();
          assert.deepEqual(calls,[]);
          const stop = mountHero(root); fontsLoaded(); stop();
          assert.deepEqual(calls,['scope','wide','narrow','restore','revert']);
        ''')

    def test_product_morph_requires_browser_support_and_a_commit_aware_router(self):
        self.exercise('page-transition-animation', 'openProduct', '''
          const routes = [];
          const router={push:href=>routes.push('normal '+href)};
          const enhanced={push:href=>routes.push('morph '+href)};
          const document={};
          openProduct(router,enhanced,'/a',false);
          document.startViewTransition=()=>assert.fail('router owns the snapshot');
          openProduct(router,null,'/b',false);
          openProduct(router,enhanced,'/c',true);
          openProduct(router,enhanced,'/d',false);
          assert.deepEqual(routes,['normal /a','normal /b','normal /c','morph /d']);
        ''')

    def test_card_and_glass_move_the_surface_without_animating_dimensions_or_blur(self):
        def css(name):
            return '\n'.join(re.findall(r'^```css\n(.*?)^```$', self.recipe(name), re.M | re.S))
        card, glass = css('60fps-animation'), css('glassmorphism')
        self.assertRegex(card, r'\.card:[^{}]+::before\s*\{[^{}]*transform:\s*scale\(')
        self.assertNotRegex(card, r'transition:[^;]*(width|height)')
        self.assertIn('background-color',glass)
        self.assertNotRegex(glass, r'transition:[^;]*(backdrop-filter|blur)')
        self.assertIn('prefers-reduced-transparency',glass)

    def test_route_commit_is_awaitable_and_fallback_does_not_push_twice(self):
        name = 'page-transition-animation'
        self.assertNotIn('next/dist/', self.recipe(name))
        self.exercise(name, 'swapView', '''
          const commits = [], done = Promise.resolve('committed');
          const commit = () => { commits.push(1); return done; };
          let complete, observed=false;
          const change = new Promise(r=>{complete=r});
          const api = { startViewTransition(fn) {
            commits.push('snapshot');
            const updateCallbackDone = Promise.resolve().then(fn);
            return {updateCallbackDone, finished:updateCallbackDone.then(()=>{})};
          }};
          const swapped=Promise.resolve(swapView(api,false,()=>{commits.push(1);return change})).then(()=>{observed=true});
          await new Promise(r=>setImmediate(r)); assert.equal(observed,false);
          complete();await swapped;assert.ok(observed);
          assert.equal(swapView(api, true, commit), done);
          assert.equal(swapView({}, false, commit), done);
          assert.deepEqual(commits, ['snapshot', 1, 1, 1]);
        ''')

    def test_card_entrance_waits_for_the_preference_before_moving(self):
        self.assertIn('mountCards(root.current, !allowTravel), [allowTravel]', self.recipe('gsap-web'))

    def test_exit_holds_the_last_frame_until_commit_and_restores_on_failure(self):
        self.exercise('page-transition-animation','exitNavigator','''
          for (const outcome of ['commit','failure','cancel']) {
            let resolve, reject, releases=0;
            const pending = new Promise((res,rej)=>{resolve=res;reject=rej});
            const nav = exitNavigator({push:()=>pending});
            const go = nav.go('/later',()=>({finished:Promise.resolve(),cancel(){ releases++ }}));
            await new Promise(r=>setImmediate(r)); assert.equal(releases,0);
            if (outcome==='cancel') { nav.cancel(); assert.equal(releases,1); }
            if (outcome==='failure') { reject(Error('not committed')); await assert.rejects(go,/not committed/); }
            else { resolve(); await go; }
            assert.equal(releases,1);
          }
        ''')
        self.assertIn("fill:'forwards'", self.recipe('page-transition-animation'))

    def test_context_is_scoped_and_reverted_on_unmount(self):
        self.exercise('gsap-web', 'mountCards', '''
          const calls = [], root = {};
          const gsap = {context(fn,scope){ assert.equal(scope,root); fn();
            return {revert(){calls.push('revert')}}; }, from(selector){calls.push(selector)}};
          const stop = mountCards(root, false); stop();
          assert.deepEqual(calls,['.card','revert']);
        ''')

    def test_superseded_exit_never_navigates_even_when_its_completion_arrives_late(self):
        self.exercise('page-transition-animation', 'exitNavigator', '''
          let finish; const paths=[];
          const nav=exitNavigator({push:path => paths.push(path)});
          const pending=nav.go('/old', () => ({cancel(){},finished:new Promise(r => {finish=r})}));
          const latest = nav.go('/new'); finish();
          await Promise.all([pending, latest]);
          assert.deepEqual(paths,['/new']);
          await nav.go('/plain', () => {throw new Error('no animation')});
          assert.deepEqual(paths,['/new','/plain']);
        ''')

    def test_interpolation_is_optional_and_endpoints_are_exact(self):
        self.exercise('svg-animation', 'morphPath', '''
          const at=morphPath('A','B',(a,b) => p => `${a}${p}${b}`);
          assert.deepEqual([at(0),at(.5),at(1)],['A','A0.5B','B']);
          assert.equal(morphPath('A','B',null)(1),'B');
          const drawn=[];
          const path={setAttribute:(k,v)=>{assert.equal(k,'d');drawn.push(v)}};
          let builds=0;
          const Flubber={interpolate(a,b){ builds++; return p=>`${a}-${p}-${b}`; }};
          const update=iconMorph(path,'A','B',Flubber,false);
          update(0); update(.25); update(1);
          iconMorph(path,'B','A',Flubber,true);
          assert.deepEqual(drawn,['A','A-0.25-B','B','A']);
          assert.equal(builds,1);
        ''')

    def test_explicit_budget_examples_and_safe_shader_inputs(self):
        expected = {
          'micro-interaction': ('input latency', '400 ms'),
          'lottie-animation': ('Brotli', 'cold load'),
          'ascii-animation': ('textContent', '33.3 ms'),
          'particle-system': ('3,998,000', 'THREE.AdditiveBlending'),
          'shader-glsl': ('pow(max(', 'log(max(', 'white pixels'),
        }
        for name,terms in expected.items():
            with self.subTest(name=name):
                text = self.recipe(name)
                for term in terms:
                    self.assertTrue(term in text, f'{name} missing {term}')

    def test_keyboard_reorder_preserves_ids_and_bounds(self):
        self.exercise('micro-interaction', 'moveRow', '''
          const rows = Object.freeze(['a','b','c']);
          assert.deepEqual(moveRow(rows,'a',1), ['b','a','c']);
          assert.deepEqual(moveRow(rows,'c',-1), ['a','c','b']);
          for (const [id,n] of [['x',1],['a',-1],['c',1]]) assert.deepEqual(moveRow(rows,id,n),rows);
        ''')

    def test_glass_freezes_smil_and_css_in_their_own_time_units(self):
        self.exercise('glassmorphism', 'freezeGlass', '''
          let seconds, paused = false;
          const svg = {pauseAnimations(){paused=true}, setCurrentTime(t){assert(paused);seconds=t}};
          const css = {pause(){this.paused=true}};
          freezeGlass(svg, [css], 0.75);
          assert(css.paused); assert.equal(css.currentTime, 750); assert.equal(seconds, 0.75);
        ''')

    def test_scroll_drawing_handles_zero_length_and_reverse_scroll(self):
        self.exercise('svg-animation', 'drawProgress', '''
          const path = {style:{}};
          for (const [p,expected] of [[-1,90],[0.25,67.5],[1.2,0],[0,90]]) {
            drawProgress(path, 90, p); assert.equal(Number(path.style.strokeDashoffset),expected);
          }
          drawProgress(path, 0, 0.5); assert.equal(Number(path.style.strokeDashoffset),0);
        ''')

    def test_lottie_uses_loaded_frame_count_and_clamps_both_ends(self):
        self.exercise('lottie-animation', 'scrollFrame', '''
          assert.equal(scrollFrame(0, 500, 500, 0), null);
          for (const [top,frame] of [[750,0],[0,20],[-700,40]])
            assert.equal(scrollFrame(top, 500, 500, 41),frame);
          assert.equal(scrollFrame(-500, 500, 500, 1),0);
        ''')

    def test_ascii_ramp_maps_channels_and_corrects_cell_aspect(self):
        self.exercise('ascii-animation', 'glyphGrid', '''
          const px = [0,0,0,255, 0,255,0,255, 255,255,255,255];
          assert.equal(gridRows(400,200,80,8,16),20);
          assert.equal(gridRows(4000,1,1,8,16),1);
          assert.equal(glyphGrid(px, 3, ' .:+#'), ' +#');
          assert.equal(glyphGrid(px, 3, ' .:+#', true), '#. ');
        ''')

    def test_grid_matches_brute_force_across_cells_and_coincident_points(self):
        self.exercise('particle-system', 'connect', '''
          const nodes = [[0,0],[0,0],[3,4],[-2,1],[4,4],[5,5],[-6,-6],[-5,-5],[9,4]]
            .map(([x,y]) => ({x,y}));
          const found = [], expected = [];
          connect(nodes,5,(i,j,alpha) => found.push([i,j,alpha]));
          for (let i=0;i<nodes.length;i++) for(let j=i+1;j<nodes.length;j++) {
            const d = Math.hypot(nodes[i].x-nodes[j].x,nodes[i].y-nodes[j].y);
            if(d<5) expected.push([i,j,1-d/5]);
          }
          assert.deepEqual(found.sort(),expected.sort());
        ''')

    def test_particle_reference_draws_each_edge_once_even_for_a_one_cell_canvas(self):
        self.exercise('particle-system', 'renderNodes', '''
          nodes.splice(0,nodes.length, {x:1,y:1},{x:3,y:1},{x:8,y:5});
          renderNodes();
          assert.equal(links.length,3);
          assert.equal(new Set(links).size,3);
          assert.equal(ctx.globalAlpha,1);
        ''', reference='particle-recipes', setup='''
          const DPR=1, W=10, H=10, links=[];
          const ctx={clearRect(){},beginPath(){},arc(){},fill(){},stroke(){},
            moveTo(x,y){this.from=[x,y]},lineTo(x,y){links.push(`${this.from},${x},${y}`)}};
        ''')

    def test_particle_replay_restarts_randomness_and_rebuilds_trails(self):
        self.exercise('particle-system', 'replay', '''
          function run(t) {
            const ticks = [];
            const value = replay(15,t,r => [r()],(s,dt,i,r) => s.push(r()+i*dt),
              (s,tick) => ticks.push(tick));
            return [value,ticks];
          }
          assert.deepEqual(run(0)[1], []);
          assert.deepEqual(run(0.05)[1], [1,2,3]);
          const original = run(.5); run(1);
          assert.deepEqual(run(.5), original);
          assert.throws(() => run(Infinity), RangeError);
        ''')

    def test_shader_reference_separates_colour_and_displacement_and_cleans_failed_load(self):
        self.exercise('shader-glsl', 'loadMaps', '''
          const freed = [];
          const loader = {async loadAsync(url) {
            if (url==='bad') throw new Error('decode');
            return {colorSpace:'data',dispose(){freed.push(url)}};
          }};
          const [a,b,disp] = await loadMaps(loader,['a','b','d'],'srgb');
          assert.deepEqual([a.colorSpace,b.colorSpace,disp.colorSpace],['srgb','srgb','data']);
          assert.deepEqual(freed,[]);
          await assert.rejects(loadMaps(loader,['a','bad','d'],'srgb'),/decode/);
          assert.deepEqual(freed.sort(),['a','d']);
        ''', reference='glsl-cookbook')

    def test_snow_draws_one_buffer_with_optional_additive_glow_and_no_depth_writes(self):
        self.exercise('particle-system', 'snowCloud', '''
          const THREE = {NormalBlending:1, AdditiveBlending:2,
            Points:class {constructor(geometry,material){Object.assign(this,{geometry,material})}},
            ShaderMaterial:class {constructor(options){Object.assign(this,options)}}};
          const buffer = {}, shaders={vertexShader:'vert',fragmentShader:'frag',uniforms:{}};
          for (const glow of [false,true]) {
            const points = snowCloud(THREE,buffer,shaders,glow);
            assert.equal(points.geometry,buffer);
            assert.equal(points.material.blending,glow ? 2 : 1);
            assert.equal(points.material.depthWrite,false);
            assert.equal(points.material.transparent,true);
            assert.equal(points.material.uniforms,shaders.uniforms);
            assert.equal(points.material.vertexShader,'vert');
          }
        ''')

    def test_dissolve_converts_after_linear_mix_for_three_display(self):
        text = self.recipe('shader-glsl')
        fragment, = [block for block in re.findall(r'^```glsl\n(.*?)^```$', text, re.M | re.S)
                     if 'vec4 dissolve(' in block]
        self.assertRegex(fragment, r'gl_FragColor\s*=\s*dissolve\([^;]*;\s*#include <colorspace_fragment>')
        self.assertEqual(fragment.count('#include <colorspace_fragment>'), 1)

    def test_ascii_field_at_30_fps_skips_intermediate_refreshes_and_stops_for_reduce(self):
        self.assertIn('<button type="button" id="motion">Pause</button>', self.recipe('ascii-animation'))
        self.exercise('ascii-animation', 'field', '''
          await document.fonts.ready;
          function advance(ms) {
            assert.equal(frames.size,1);
            const [id,draw] = frames.entries().next().value;
            frames.delete(id); draw(ms);
          }
          advance(2000); advance(2016); advance(2032); advance(2034);
          assert.equal(writes.length,2);
          const lines = writes[1].split('\\n');
          assert.equal(lines.length,60); assert.ok(lines.every(line=>line.length===120));
          playButton.dispatchEvent(new Event('click'));
          assert.equal(frames.size,0);
          assert.equal(playButton.textContent,'Resume');
          assert.equal(writes.at(-1)===writes[1],true,'Pause must hold the last visible frame');
          setting.matches=true; setting.dispatchEvent(new Event('change'));
          setting.matches=false; setting.dispatchEvent(new Event('change'));
          assert.equal(frames.size,0);
          playButton.dispatchEvent(new Event('click')); advance(9000);
          assert.equal(writes.at(-1),writes[1]);
          advance(9050); assert.notEqual(writes.at(-1),writes[1]);
          setting.matches=true; setting.dispatchEvent(new Event('change'));
          assert.equal(frames.size,0);
        ''', setup='''
          const setting=new EventTarget(), frames=new Map(), writes=[];
          const out={set textContent(value){writes.push(value)}};
          const playButton=new EventTarget();
          const document={fonts:{ready:Promise.resolve()},querySelector:s=>s==='pre'?out:s==='#motion'?playButton:null};
          const location={search:''}, window={}, matchMedia=()=>setting;
          let seq=0;
          const requestAnimationFrame=fn=>{frames.set(++seq,fn); return seq;};
          const cancelAnimationFrame=id=>frames.delete(id);
        ''')

    def test_shader_checks_stage_and_link_status_not_pixel_color_or_warning(self):
        name = 'shader-glsl'
        self.assertNotIn('black or blank canvas is a shader compile', self.recipe(name))
        self.exercise(name, 'checkProgram', '''
          const gl = {COMPILE_STATUS:1, LINK_STATUS:2,
            getShaderParameter:(s,k) => k===1 && s.ok, getShaderInfoLog:s => s.log,
            getProgramParameter:(p,k) => k===2 && p.ok, getProgramInfoLog:p => p.log};
          const good = {ok:true,log:'warning'}, bad = {ok:false,log:'specific error'};
          checkProgram(gl,good,good,good);
          assert.throws(()=>checkProgram(gl,good,bad,good),/fragment.*specific error/i);
          assert.throws(()=>checkProgram(gl,bad,good,good),/vertex.*specific error/i);
          assert.throws(()=>checkProgram(gl,good,good,bad),/link.*specific error/i);
        ''')

    def test_three_disposes_owned_resources_once_and_leaves_shared_maps_live(self):
        self.exercise('threejs-animation', 'releaseRoot', '''
          const gone = [];
          const resource = name => ({dispose(){gone.push(name)}});
          const shared = {isTexture:true,...resource('shared')};
          const t = {isTexture:true,...resource('texture')};
          const u = {isTexture:true,...resource('uniform')};
          const mat = {map:t,normalMap:shared,uniforms:{source:{value:[u,t]}},...resource('mat')};
          const node = {geometry:resource('geo'), material:[mat,mat], skeleton:resource('bones')};
          const root = {traverse(fn){fn(node);fn(node)},removeFromParent(){gone.push('detach')}};
          releaseRoot(root,new Set([node.geometry,mat,t,u,node.skeleton]));
          assert.deepEqual(gone.sort(), ['bones','detach','geo','mat','texture','uniform']);
        ''')


if __name__ == '__main__':
    unittest.main()
