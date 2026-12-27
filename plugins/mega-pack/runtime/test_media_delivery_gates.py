"""Cross-check worked examples in the delivered guides against the local demos."""
import math
import re
import subprocess
import unittest
from unittest.mock import patch

import pack


def guide(alias):
    with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
        return pack.playbook(alias, show=True)['content']


class MediaDeliveryGates(unittest.TestCase):
    def test_spring_presets_map_period_and_damping_not_duration(self):
        text = guide('craft:animation-principles')
        rows = re.findall(r'\| `config\.(\w+)` \| (\d+) \| (\d+) \| ([.\d]+) \| ([.\d]+) \|', text)
        self.assertTrue(rows, 'No named react-spring presets found')
        self.assertCountEqual([(n, int(k), int(c)) for n, k, c, _, _ in rows], [
            ('default', 170, 26), ('gentle', 120, 14), ('wobbly', 180, 12), ('stiff', 210, 20),
        ])
        for name, tension, friction, response, fraction in rows:
            omega = math.sqrt(int(tension))  # unit mass
            self.assertAlmostEqual(float(response), 2 * math.pi / omega, places=3, msg=name)
            self.assertAlmostEqual(float(fraction), int(friction) / (2 * omega), places=3, msg=name)
        firm = next(row for row in rows if row[0] == 'stiff')
        swift = next(src for src in re.findall(r'^```swift\n(.*?)^```', text, re.M | re.S)
                     if 'struct SpringPin' in src)
        self.assertIn(f'.spring(response: {firm[3]}, dampingFraction: {firm[4]}', swift)
        self.assertIn(r'@Environment(\.accessibilityReduceMotion)', swift)
        self.assertRegex(swift, r'\.animation\(reduce \? nil : (?:Animation)?\.spring\(')

    def run_component(self, alias, component, checks):
        # Exercise the delivered code with minimal in-memory hook fixtures. No framework or DOM.
        blocks = re.findall(r'^```js\n(.*?)^```', guide(alias), re.M | re.S)
        matches = [s for s in blocks if f'export function {component}(' in s]
        self.assertEqual(len(matches), 1, component)
        source = re.sub(r'^import .*? from [^\n]+;\n', '', matches[0], flags=re.M)
        setup = '''import assert from 'node:assert/strict';
          const h = (type, props, ...children) => ({type, props, children});
        '''
        out = subprocess.run(['node', '--input-type=module', '-'], cwd=pack.BASE,
                             input=setup + source + checks, capture_output=True, text=True, timeout=10)
        self.assertEqual(out.returncode, 0, out.stderr)

    def test_pin_updates_without_waiting_for_the_spring_and_reduces_live(self):
        self.run_component('craft:animation-principles', 'SpringPin', '''
          const config = {stiff: {}}, animated = {span: 'span'};
          let pinned = false, motion;
          const useState = () => [pinned, update => {pinned = update(pinned)}];
          const useSpring = options => {motion = options; return {scale: options.scale}};
          const button = SpringPin({reduce:false});
          assert.equal(button.type, 'button'); assert.equal(motion.scale, 1);
          assert.equal(button.props.style.color, 'CanvasText');
          assert.equal(button.props.style.backgroundColor, 'Canvas');
          button.props.onClick(); assert.equal(pinned, true);
          const active = SpringPin({reduce:false});
          assert.equal(active.props['aria-pressed'], true); assert.equal(motion.config, config.stiff);
          assert.equal(motion.immediate, false); assert.equal(motion.scale, 1.06);
          assert.equal(active.children[0].props.style.scale, motion.scale);
          const quiet = SpringPin({reduce:true});
          assert.equal(quiet.props['aria-pressed'], true);
          assert.equal(motion.scale, 1); assert.equal(motion.immediate, true);
          quiet.props.onClick(); assert.equal(SpringPin({}).props['aria-pressed'], false);
        ''')

    def test_follower_uses_delta_clamps_input_and_resets_before_demand_render(self):
        self.run_component('webmotion:threejs-animation', 'PointerScene', '''
          const Canvas = Symbol(), position = {x:0,y:0,z:7};
          const ref = {current:{position}}, useRef = () => ref;
          let frame, layout, redraws = 0;
          const useThree = select => select({invalidate(){redraws++}});
          const useFrame = run => {frame = run};
          const useLayoutEffect = effect => {layout = effect};
          function mount(reduce) {
            const scene = PointerScene({reduce});
            assert.equal(scene.type, Canvas);
            assert.equal(scene.props.frameloop, reduce ? 'demand' : 'always');
            const child = scene.children[0];
            const mesh = child.type(child.props); assert.equal(mesh.props.ref, ref); layout();
            assert.equal(scene.children[1].props.attach, 'background');
            assert.equal(mesh.children[1].props.toneMapped, false);
          }
          const tick = (x,y,dt) => frame({pointer:{x,y}},dt);
          const near = (a,b) => assert(Math.abs(a-b)<1e-12, `${a} != ${b}`);
          mount(false);
          for (const fps of [30,60,120]) {
            position.x = position.y = 0;
            for (let i=0;i<fps;i++) tick(1,-1,1/fps);
            near(position.x, .6*(1-Math.exp(-10))); near(position.y, -.4*(1-Math.exp(-10)));
            assert.equal(position.z, 7);
          }
          position.x = position.y = 0;
          for (const dt of [-1, NaN, Infinity, 0]) tick(1,1,dt);
          near(position.x,0); near(position.y,0);
          tick(-8,4,20); near(position.x,-.6*(1-Math.exp(-.5))); near(position.y,.4*(1-Math.exp(-.5)));
          tick(NaN,Infinity,.01); assert(Number.isFinite(position.x + position.y));
          mount(true); assert.equal(redraws,1); near(position.x,0); near(position.y,0);
          tick(1,1,.04); near(position.x,0); near(position.y,0);
          mount(false); tick(.5,-.5,.02); near(position.x,.3*(1-Math.exp(-.2)));
          ref.current = null; tick(1,1,.01);
        ''')

    def test_locked_and_retinted_plate_swatches_are_real_srgb(self):
        text = guide('craft:color-motion')
        pairs = re.findall(r'`oklch\(([\d. ]+)\)` \(`(#[\da-fA-F]{6})`\)', text)
        swatches = {tuple(map(float, values.split())): rgb.lower() for values, rgb in pairs}
        self.assertIn((.16, .02, 264), swatches, 'Keep the supplied plate distinct from the proposal')
        self.assertTrue(any(h == 190 and .005 <= c <= .02 and l == .16 for l, c, h in swatches))
        # Exercise the same reviewed conversion readers use, not an installed library.
        converter = next(src for src in re.findall(r'^```js\n(.*?)^```', text, re.M | re.S)
                         if 'function swatch(' in src)
        checks = [f'console.log(swatch({l},{c},{h}));' for l, c, h in swatches]
        out = subprocess.run(['node', '--input-type=commonjs', '-'], cwd=pack.BASE,
                             input='\n'.join([converter, *checks]), capture_output=True,
                             text=True, check=True, timeout=10)
        self.assertEqual(out.stdout.splitlines(), list(swatches.values()))

    def test_bakery_shot_ranges_match_the_demo_and_beat_grid(self):
        text = guide('craft:javascript-animation')
        demo = (pack.BASE / 'runtime/media/javascript-animation/templates/explainer.html').read_text()
        fps, total = map(int, re.search(r'const fps=(\d+), frames=(\d+)', demo).groups())
        shots = re.search(r'const shots = (.*?);', demo, re.S).group(1)
        starts = [int(n) for n in re.findall(r"\[(\d+),'", shots)]
        grid = re.search(r'Beats at (\d+) BPM', text, re.I)
        self.assertIsNotNone(grid, 'Specify the beat grid used by the shot table')
        bpm = int(grid[1])
        rows = re.findall(r'^\| (\d+)–(\d+) \| (\d+)–(\d+) \| (\d+)–(\d+) \|', text, re.M)
        self.assertTrue(starts, 'No shot starts extracted from the demo')
        self.assertTrue(rows, 'No shot ranges extracted from the guide')
        self.assertEqual(starts[0], 0, 'The first shot must cover frame zero')
        self.assertEqual([int(row[4]) for row in rows], starts)
        for row, end in zip(rows, starts[1:] + [total]):
            s, t, beat, next_beat, first, last = map(int, row)
            self.assertEqual((s * fps, t * fps), (first, last + 1))
            self.assertEqual((s * bpm, t * bpm), (beat * 60, next_beat * 60))
            self.assertEqual(last + 1, end)

    def test_undo_check_does_not_discard_the_delivered_batch(self):
        text = guide('craft:after-effects-project')
        selection = next(line for line in text.splitlines() if '**Selection only:**' in line)
        self.assertRegex(selection, r'(?i)duplicate.*one undo.*original')
        done = text.split('### Done when', 1)[-1]
        self.assertRegex(done, r'(?i)original.*(?:still|remain|present)')

    def test_dissolve_reference_pixel_matches_the_actual_noise_threshold(self):
        text = guide('webmotion:shader-glsl')
        lo, hi = map(float, re.search(r'float edge = mix\(([-.\d]+), ([-.\d]+),', text).groups())
        width = float(re.search(r'smoothstep\(n-([.\d]+), n\+\1, edge\)', text)[1])
        self.assertLessEqual(lo, -width)  # even the darkest noise must select A at 0
        self.assertGreaterEqual(hi, 1 + width)  # likewise the brightest must select B at 1
        u = ((lo + hi) / 2 - (.5 - width)) / (2 * width)
        linear = u * u * (3 - 2 * u)
        self.assertAlmostEqual(linear, .5)
        srgb = round((1.055 * linear ** (1 / 2.4) - .055) * 255)
        pixel = re.search(r'black and white.*?sRGB (\d+)/255', text, re.I)
        self.assertIsNotNone(pixel, 'Give a midpoint check for opaque images in display space')
        self.assertEqual(int(pixel[1]), srgb)

    def test_cutout_output_encodes_straight_rgb_before_premultiplication(self):
        text = guide('webmotion:shader-glsl')
        procedure = next((s for s in text.splitlines() if '**Direct sRGB output:**' in s), '')
        self.assertRegex(procedure.replace('**', ''),
                         r'(?i)divide the mixed linear RGB by alpha only if alpha is positive, '
                         r'else use zero RGB\. Encode that straight RGB once .*?never encode alpha\. '
                         r'For a premultiplied canvas multiply the encoded RGB by alpha '
                         r'after conversion, exactly once\.')
        self.assertNotRegex(procedure, r'(?i)\bencode (?:the )?premultiplied (?:linear )?RGB directly')
        line = next((s for s in text.splitlines() if 'premultiplied sRGB RGBA8' in s), '')
        actual = [tuple(map(int, pixel.split(','))) for pixel in
                  re.findall(r'`\(([\d, ]+)\)`', line)]

        def output(red, alpha):
            # Linear premultiplied red channel, zero green and blue, no background blend.
            straight = red / alpha if alpha else 0
            # Preserve exact white: floating-point 1.055 - .055 can round below 1.
            if straight == 1:
                encoded = 1
            elif straight <= .0031308:
                encoded = 12.92 * straight
            else:
                encoded = 1.055 * straight ** (1 / 2.4) - .055
            return round(255 * encoded * alpha), 0, 0, round(255 * alpha)

        # A, midpoint, B. A dim, translucent endpoint also catches missing encoding:
        # saturated red alone looks identical if the transfer function is omitted.
        expected = [output(1, 1), output(.5, .5), output(0, 0), output(.25, .5)]
        self.assertEqual(actual, expected)
        self.assertTrue(all(red <= alpha for red, _, _, alpha in actual))

    def test_cutout_midpoint_composites_identically_over_black_and_white(self):
        text = guide('webmotion:shader-glsl')
        sample = re.search(r'premultiplied RGBA `\(([\d., ]+)\)` or straight `\(([\d., ]+)\)`', text)
        self.assertIsNotNone(sample, 'Show both alpha conventions for the cutout midpoint')
        premul, straight = [list(map(float, rgba.split(','))) for rgba in sample.groups()]
        self.assertEqual(straight, [1, 0, 0, .5])  # opaque red fading to transparent black
        self.assertEqual(premul[3], straight[3])
        for background in (0, 1):
            for c in range(3):
                self.assertEqual(premul[c] + (1 - premul[3]) * background,
                                 straight[c] * straight[3] + (1 - straight[3]) * background)
