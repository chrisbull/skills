"""Cross-check pointer behavior and shader output in the delivered web guides."""
import re
import subprocess
import unittest
from unittest.mock import patch

import pack


def guide(alias):
    with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
        return pack.playbook(alias, show=True)['content']


class MediaDeliveryGates(unittest.TestCase):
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
