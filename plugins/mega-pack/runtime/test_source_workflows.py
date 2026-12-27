"""Offline media handoffs. No upstream checkout, profile, package install or provider.

Set MEGAPACK_TEST_PLAYWRIGHT to a reviewed absolute package directory for the
browser cases. The only pages opened are synthetic fixtures created here.
"""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch
import wave

import pack


BROWSER = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')
BROWSER_TEST = unittest.skipUnless(BROWSER, 'Set MEGAPACK_TEST_PLAYWRIGHT to a trusted absolute package directory')
NATIVE = unittest.skipUnless(all(shutil.which(cmd) for cmd in ('ffmpeg', 'ffprobe', 'node')), 'Requires FFmpeg, ffprobe and Node')


def lookup(alias):
    # Fixed all-enabled policy for repository fixtures, not evidence about a host install.
    with patch.object(pack, 'policy', return_value=(set(), set(), set(), set())):
        return pack.playbook(alias, show=True)


def tool(alias, name, *, asset=False):
    result = lookup(alias)
    paths = result['media_kit']['assets'] if asset else result['local_tools']['scripts']
    expected = 'runtime/media/' + name if not name.startswith('toolkit/') else name
    if expected not in paths:
        raise AssertionError(f'{alias} did not deliver {expected}')
    return pack.BASE / expected


class SourceIndex(unittest.TestCase):
    def test_freelance_package_proposal_has_no_unresolved_sibling(self):
        # This checks the source-level proposal only. Neither an install nor a removal.
        def read(path):
            return json.loads((pack.BASE / path).read_text(encoding='utf-8'))

        source = 'iart-ai/freelance-motion-skills'
        pairs = {owner: item['results'] for owner, item in read('benchmarks/media-comparison.json').items()
                 if item['repository'] == source}
        self.assertEqual(set(pairs), {'brand-motion-guidelines', 'client-revisions', 'creative-brief',
                                      'motion-pricing', 'video-delivery-specs'})
        mapping = read('collections/webmotion/map.json')
        cases = read('collections/webmotion/cases.json')
        trials = read('benchmarks/workflows.json')['webmotion']
        ledger = (pack.BASE / 'benchmarks/media-source-audit.md').read_text(encoding='utf-8')
        decision, = [line.split('|')[-2].strip() for line in ledger.splitlines()
                     if line.startswith(f'| `{source}` |')]
        if decision.startswith('Hold:'):
            self.assertTrue(any(mapping[owner]['retain'] for owner in pairs))
            return
        self.assertTrue(decision.startswith('Proposed:'))
        for owner, results in pairs.items():
            with self.subTest(owner=owner):
                row = mapping[owner]
                self.assertIs(row['retain'], False, 'reopen the package decision if a sibling is held')
                indices = [i for i, c in enumerate(cases) if c['source'] == owner]
                self.assertGreaterEqual(len(indices), 2)
                self.assertEqual(set(results), {f'webmotion-{i}' for i in indices})
                body = pack.sections('collections/webmotion/' + row['file'])[row['heading']]
                for i in indices:
                    self.assertTrue(pack.current_trial(trials[i], body, cases[i]))
                    self.assertNotIn('F', trials[i][1])
                    self.assertEqual(results[f'webmotion-{i}'][1], 'full')

    def test_ledger_names_every_pinned_owner_and_exposed_reference(self):
        ledger = (pack.BASE / 'benchmarks/media-source-audit.md').read_text(encoding='utf-8')
        pins = json.loads((pack.BASE / 'benchmarks/media-comparison.json').read_text())
        sources = re.findall(r'^\| `(iart-ai/[a-z-]+)` \| `([0-9a-f]{40})` \| ((?:\d+ \| ){7})', ledger, re.M)
        self.assertCountEqual([(repo, rev) for repo, rev, _ in sources],
                              {(row['repository'], row['revision']) for row in pins.values()})
        rows = re.findall(r'^\| `((?:craft|webmotion):[a-z0-9-]+)` \| ([^|]+) \|', ledger, re.M)
        self.assertCountEqual([alias.split(':')[1] for alias, _ in rows], pins)
        totals = []
        for repo, _, counts in sources:
            paths, guides, refs, assets, shared, empty, other = map(int, re.findall(r'\d+', counts))
            owned = [keys.split() for alias, keys in rows if pins[alias.split(':')[1]]['repository'] == repo]
            self.assertEqual((guides, refs), (len(owned), sum(map(len, owned))), repo)
            self.assertEqual(paths, guides + refs + assets + shared + empty + other, repo)
            totals.append((paths, paths - empty - other))
        self.assertEqual(tuple(map(sum, zip(*totals))), (185, 114))
        for alias, references in rows:
            with self.subTest(alias=alias):
                result = lookup(alias)
                self.assertEqual(result['status'], 'matched')
                self.assertCountEqual(result['media_kit']['handbook']['topics'], ['overview', *references.split()])
                for name in ('seek-shot.sh', 'contact-sheet.sh', 'probe-mp4.sh'):
                    path = 'runtime/media/scripts/' + name
                    self.assertIn(path, result['local_tools']['scripts'])
                    self.assertTrue(os.access(pack.BASE / path, os.X_OK))
        for support in ('local.mjs', 'browser.mjs', 'seek.mjs'):
            self.assertTrue((pack.BASE / 'runtime/media' / support).is_file(), support)


class SourceWorkflows(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.cwd = Path(directory.name)

    def command(self, *args, expect=0, stdin=b'', browser=False):
        env = {'PATH': os.environ['PATH'], 'HOME': str(self.cwd), 'TMPDIR': str(self.cwd)}
        if browser:
            env.update(MEGAPACK_TEST_PLAYWRIGHT=BROWSER, MEGAPACK_PLAYWRIGHT=BROWSER, MEGAPACK_TRUST_PAGE='1')
        run = subprocess.run(args, input=stdin, cwd=self.cwd, env=env, capture_output=True, timeout=60)
        self.assertEqual(run.returncode, expect, (run.stderr + run.stdout)[:1500])
        return run.stdout if expect == 0 else run.stderr + run.stdout

    def pixels(self, path):
        return self.command('ffmpeg', '-v', 'error', '-i', path, '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-')

    @NATIVE
    def test_delivery_sheet_to_ascii_preserves_order_aspect_and_existing_output(self):
        sheet = tool('webmotion:video-delivery-specs', 'scripts/contact-sheet.sh')
        convert = tool('webmotion:ascii-animation', 'ascii-animation/scripts/img-to-ascii.mjs')
        for tone in ('black', 'white'):
            self.command('ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', f'color={tone}:s=16x16', '-frames:v', '1', tone + '.png')
        self.command(sheet, 'sheet.png', 'black.png', 'white.png')
        args = ('node', convert, 'sheet.png', '--cols', '16', '--ramp', '.#')
        self.assertEqual(self.command(*args), b'........########\n' * 4)
        self.assertEqual(self.command(*args, '--invert'), b'########........\n' * 4)
        original = (self.cwd / 'sheet.png').read_bytes()
        self.command(sheet, 'sheet.png', 'white.png', expect=1)
        self.assertEqual((self.cwd / 'sheet.png').read_bytes(), original)

    @NATIVE
    @BROWSER_TEST
    def test_reviewed_sprite_to_seek_stills_numbered_frames_and_silent_master(self):
        alias = 'craft:generative-illustration'
        sprite = (sys.executable, '-IB', tool(alias, 'illustration/sprite.py'))
        (self.cwd / 'part.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 20 20">'
                                            '<rect fill="#ffffff" width="20" height="20"/>'
                                            '<rect fill="#ff0000" x="4" y="4" width="12" height="12"/></svg>')
        self.assertEqual(json.loads(self.command(*sprite, 'inspect', 'part.svg')), [{'index': 0, 'fill': '#ffffff'}])
        self.command(*sprite, 'strip', 'part.svg', 'bad.svg', '--remove', '1', expect=2)
        self.assertFalse((self.cwd / 'bad.svg').exists())
        self.command(*sprite, 'strip', 'part.svg', 'sprite.svg', '--remove', '0')
        self.command(*sprite, 'scene', 'scene.html', 'sprite.svg', '--size', '96x96', '--frames', '12')
        self.command(tool(alias, 'scripts/seek-shot.sh'), 'scene.html', '0', '0.3', browser=True)
        self.assertNotEqual(self.pixels('frame-0.png'), self.pixels('frame-0.3.png'))
        renderer = tool(alias, 'javascript-animation/scripts/render.mjs')
        self.command('node', renderer, 'scene.html', 'frames', '--pngs', browser=True)
        self.assertEqual(sorted(f.name for f in (self.cwd / 'frames').iterdir()), [f'{i:06}.png' for i in range(12)])
        exporter = tool(alias, 'toolkit/visual/animate.mjs')
        self.command('node', exporter, 'scene.html', 'master.mp4', '--size', '96x96', '--frames', '12', '--playwright', BROWSER, browser=True)
        video = self.pixels('master.mp4')
        frame_size = 96 * 96 * 3
        self.assertEqual(len(video), 12 * frame_size)
        streams = self.command('ffprobe', '-v', 'error', '-show_entries', 'stream=codec_name', '-of', 'csv=p=0', 'master.mp4')
        self.assertEqual(streams.strip(), b'h264')

        def centre_y(rgb):
            rows = [i // (96 * 3) for i in range(0, len(rgb), 3) if rgb[i] > 200 and max(rgb[i + 1:i + 3]) < 65]
            self.assertGreater(len(rows), 600)
            return sum(rows) / len(rows)

        for i in (0, 6, 11):
            still = self.pixels(f'frames/{i:06}.png')
            actual = centre_y(video[i * frame_size:(i + 1) * frame_size])
            self.assertAlmostEqual(actual, centre_y(still), delta=1)
            self.assertAlmostEqual(actual, 33 if i == 0 else 48, delta=2)

    @BROWSER_TEST
    def test_cookbook_compiles_links_and_draws_all_three_transitions(self):
        book = tool('webmotion:shader-glsl', 'shader-glsl/references/glsl-cookbook.md', asset=True)
        blocks = re.findall(r'^```glsl\n(.*?)\n```$', book.read_text(), re.M | re.S)
        helpers = [src for src in blocks if 'void main(' not in src]
        effects = [src for src in blocks if 'void main(' in src]
        self.assertEqual((len(helpers), len(effects)), (7, 3))
        # Quantize each effect to the endpoints. Also remove just the glitch
        # jump, leaving its time input, RGB split and progress blend intact.
        mutants = [re.sub(r'\bu_progress\b', 'step(0.5,u_progress)', src) for src in effects]
        no_jump, edits = re.subn(r'\bfloat\s+jump\s*=[^;]+;', 'float jump = 0.0;', effects[2])
        self.assertEqual(edits, 1)
        # The first eight probes share four x positions on opposite sides of
        # the displacement map. More positions sample the spatial noise field.
        probes = [(x, y) for y in (0, 16) for x in range(100, 104)]
        probes.extend((x, y) for y in range(2, 32, 5) for x in range(10, 256, 31))
        harness = r'''
        import {readFileSync} from 'node:fs';
        import {pathToFileURL} from 'node:url';
        const {loadChromium,pageOptions} = await import(pathToFileURL(process.argv[1]));
        const chromium = await loadChromium();
        const browser = await chromium.launch({channel:'chrome'}).catch(() => chromium.launch());
        try {
          const page = await browser.newPage(pageOptions);
          const result = await page.evaluate(({helpers,effects,probes}) => {
            const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
            const gl = canvas.getContext('webgl', {antialias:false});
            if (!gl?.getExtension('OES_standard_derivatives')) return null;
            const compile = (type, code) => {
              const shader = gl.createShader(type); gl.shaderSource(shader,code); gl.compileShader(shader);
              if (!gl.getShaderParameter(shader,gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(shader));
              return shader;
            };
            const vertex = compile(gl.VERTEX_SHADER, `uniform vec2 probe; varying vec2 vUv; void main(){
              vUv=probe; gl_PointSize=1.; gl_Position=vec4(0.,0.,0.,1.);}`);
            const prefix = `#extension GL_OES_standard_derivatives : enable
              precision highp float; uniform sampler2D u_from,u_to; uniform float u_progress; varying vec2 vUv;`;
            return effects.map(effect => {
              const program = gl.createProgram(); gl.attachShader(program,vertex);
              gl.attachShader(program,compile(gl.FRAGMENT_SHADER, [prefix,...helpers,effect].join('\n')));
              gl.linkProgram(program);
              if (!gl.getProgramParameter(program,gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(program));
              gl.useProgram(program);
              const uv = gl.getUniformLocation(program,'probe');
              const progress = gl.getUniformLocation(program,'u_progress');
              const clock = gl.getUniformLocation(program,'u_time');
              gl.uniform1f(clock,0);
              function bind(i, width, height, rgba) {
                gl.activeTexture(gl.TEXTURE0+i); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
                gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.NEAREST);
                gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MAG_FILTER,gl.NEAREST);
                gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,width,height,0,gl.RGBA,gl.UNSIGNED_BYTE,rgba);
                gl.uniform1i(gl.getUniformLocation(program,['u_from','u_to','u_disp'][i]),i);
              }
              function draw(p, u, v) {
                gl.uniform2f(uv,u,v); gl.uniform1f(progress,p); gl.drawArrays(gl.POINTS,0,1);
                const pixel = new Uint8Array(4); gl.readPixels(0,0,1,1,gl.RGBA,gl.UNSIGNED_BYTE,pixel);
                if (gl.getError()!==gl.NO_ERROR) throw Error('WebGL draw failed');
                return [...pixel];
              }
              for (let i=0; i<3; i++) bind(i,1,1,new Uint8Array(i===1 ? [0,0,255,255] : [255,0,0,255]));
              const flat = [0,.5,1,0].map(p => draw(p,.5,.5));
              // Green reads the blend weight. Offset four-column red/blue
              // stripes expose the sign of each texture's horizontal shift.
              const a = new Uint8Array(256*4), b = new Uint8Array(256*4);
              for (let x=0; x<256; x++) {
                a.set([[0,255,255,0][x%4],0,0,255],4*x);
                b.set([0,255,[0,0,255,255][x%4],255],4*x);
              }
              bind(0,256,1,a); bind(1,256,1,b); bind(2,1,2,new Uint8Array([0,0,0,255,255,0,0,255]));
              const spatial = [.25,.5,.75].map(p => probes.map(([x,y]) => draw(p,(x+.5)/256,(y+.5)/32)));
              if (!effect.includes('u_time')) return {flat,spatial};
              // Identical 256-column ramps isolate travel from blending.
              // Only red and blue are split: green encodes the sampled x.
              const ramp = new Uint8Array(256*4);
              for (let x=0; x<256; x++) ramp.set([x,x,x,255],4*x);
              bind(0,256,1,ramp); bind(1,256,1,ramp);
              const stripes = [0,1/32,.53,1.21,0].map(t => {
                gl.uniform1f(clock,t);
                return Array.from({length:30}, (_,row) => [
                  draw(.5,80.5/256,(row+.25)/30)[1]-80,
                  draw(.5,160.5/256,(row+.75)/30)[1]-160,
                ]);
              });
              return {flat,spatial,stripes};
            });
          }, JSON.parse(readFileSync(0,'utf8')));
          console.log(JSON.stringify(result));
        } finally { await browser.close(); }
        '''
        payload = json.dumps({'helpers': helpers, 'effects': effects + mutants + [no_jump], 'probes': probes}).encode()
        result = json.loads(self.command('node', '--input-type=module', '-e', harness,
                                         pack.BASE / 'runtime/media/browser.mjs', stdin=payload, browser=True))
        if result is None:
            self.skipTest('Browser lacks WebGL 1 or standard derivatives')
        self.assertEqual(len(result), 7)
        for sample in result:
            first, mid, last, replay = sample['flat']
            self.assertEqual(first, [255, 0, 0, 255])
            self.assertEqual(last, [0, 0, 255, 255])
            self.assertEqual(replay, first)
            self.assertAlmostEqual(mid[0] + mid[2], 255, delta=1)
            self.assertEqual((mid[1], mid[3]), (0, 255))
        for i, effect in enumerate(('dissolve', 'displacement', 'glitch')):
            with self.subTest(effect=effect):
                self.check_spatial(effect, result[i]['spatial'])
                # These successfully compiled and passed every flat test above.
                control = result[i + 3]['spatial']
                self.assertEqual([{rgba[1] for rgba in frame} for frame in control], [{0}, {255}, {255}])
                with self.assertRaises(AssertionError):
                    self.check_spatial(effect, control)

        self.check_glitch_jumps(result[2]['stripes'])
        # A chromatic split alone still passes the previous spatial checks.
        self.check_spatial('glitch', result[-1]['spatial'])
        with self.assertRaisesRegex(AssertionError, 'stripe-dependent'):
            self.check_glitch_jumps(result[-1]['stripes'])

    def check_glitch_jumps(self, stripes):
        first, same_tick, later, last, replay = stripes
        self.assertEqual(first, same_tick)  # floor(12*t) has not advanced
        self.assertEqual(first, replay)
        # GPU hash precision can change *which* rows jump. Compare row masks,
        # not fixed hash outputs. At p=.5 the active range is .032–.08 UV.
        masks = []
        for frame in (first, later, last):
            moved = set()
            for row, (left, right) in enumerate(frame):
                self.assertAlmostEqual(left, right, delta=1, msg='inconsistent shift within one stripe')
                if abs(left) > 1:
                    self.assertTrue(7 <= left <= 21, (row, left))
                    moved.add(row)
            self.assertTrue(0 < len(moved) < len(frame), 'expected stripe-dependent movement')
            masks.append(moved)
        self.assertGreater(len(set.union(*masks)), 2, 'need multiple displaced rows')
        self.assertNotEqual(masks[0], masks[1], 'stripe mask is frozen')
        self.assertNotEqual(masks[1], masks[2], 'stripe mask is frozen')

    def check_spatial(self, effect, frames):
        if effect == 'dissolve':
            # Hash precision varies by GPU. Require a moving, soft-edged frontier,
            # not a fixed noise value at any individual coordinate.
            greens = [[pixel[1] for pixel in frame] for frame in frames]
            mid = greens[1]
            self.assertLess(min(mid), 5)
            self.assertGreater(max(mid), 250)
            self.assertTrue(any(5 < g < 250 for g in mid))
            self.assertTrue(all(a <= b <= c for a, b, c in zip(*greens)))
            start, middle, end = map(sum, greens)
            self.assertLess(start, middle)
            self.assertLess(middle, end)
            return
        for p, pixels in zip((.25, .5, .75), frames):
            if effect == 'displacement':
                # Map rows d=0 and d=1. Nearest sampling shifts by 0.4 * 256
                # texels times progress for A and remaining progress for B.
                shifts = [(0, 0), (round(102.4 * p), -round(102.4 * (1 - p)))]
            else:
                # First stripe at time 0 hashes to zero, so there is no jump.
                # The RGB split is 0.96–1.28 texels at these three progress values.
                shifts = [(1, -1)]
            for row, (dx_a, dx_b) in enumerate(shifts):
                for x in range(4):
                    red = 255 * (1 - p) if (x + dx_a) % 4 in (1, 2) else 0
                    blue = 255 * p if (x + dx_b) % 4 in (2, 3) else 0
                    actual = pixels[4 * row + x]
                    for value, target in zip(actual, (red, 255 * p, blue, 255)):
                        self.assertAlmostEqual(value, target, delta=1, msg=(effect, p, row, x, actual))

    @NATIVE
    @BROWSER_TEST
    def test_grid_to_canvas_to_mux_and_real_sync_verdicts(self):
        grid = tool('craft:beat-sync-editing', 'beat-sync-editing/grid.py')
        plan = json.loads(self.command(sys.executable, '-IB', grid, stdin=b'{"fps":10,"bpm":120,"intervals":[0,3,6]}'))
        _, cut, end = [m['frame'] for m in plan['markers']]
        self.assertEqual((cut, end), (15, 30))
        # A 20 ms level step on a 1 kHz calibration tone; random noise creates false onsets.
        page = '''<!doctype html><canvas width="64" height="48"></canvas><script>
        const cut = CUT, c = document.querySelector('canvas').getContext('2d');
        window.FRAMES = END; window.FPS = 10; window.CUES = [cut/FPS];
        window.draw = async f => {
          await Promise.resolve(); c.fillStyle = f < cut ? 'black' : 'white'; c.fillRect(0,0,64,48);
          window.LAYOUT = [{id:'panel',kind:'keep',x:0,y:0,w:32,h:24},
            {id:'label',kind:'text',x:4,y:4,w:16,h:8}];
        };
        window.SCORE = ac => {
          const node = ac.createBufferSource(), b = ac.createBuffer(1,ac.sampleRate*3,ac.sampleRate);
          const data = b.getChannelData(0);
          for(let i=0;i<data.length;i++) {
            const t = i/ac.sampleRate, dt = t - CUES[0];
            data[i] = Math.sin(2*Math.PI*1000*t) * (dt>=0 && dt<.02 ? .6 : .2);
          }
          node.buffer=b; node.connect(ac.destination); node.start();
        };</script>'''.replace('CUT', str(cut)).replace('END', str(end))
        (self.cwd / 'film.html').write_text(page)
        (self.cwd / 'overlap.html').write_text(page.replace('x:4,y:4', 'x:f===FRAMES-1?24:4,y:4'))
        alias = 'craft:javascript-animation'
        audit = tool(alias, 'javascript-animation/scripts/asset-audit.mjs')
        layout = tool(alias, 'javascript-animation/scripts/layout-check.mjs')
        self.assertIn(b'SAMPLE CLEAN', self.command('node', audit, 'film.html', browser=True))
        (self.cwd / 'embedded.html').write_text(page + '<img src="data:image/svg+xml,%3Csvg xmlns=%22http://www.w3.org/2000/svg%22/%3E">')
        self.assertIn(b'NOT zero-asset', self.command('node', audit, 'embedded.html', browser=True, expect=1))
        self.command('node', layout, 'film.html', '--every', '1', browser=True)
        overlap = self.command('node', layout, 'overlap.html', '--every', '1', browser=True, expect=1)
        self.assertIn(b'2.9s', overlap)
        self.assertIn(b'1 collision', overlap)
        render = tool(alias, 'javascript-animation/scripts/render.mjs')
        self.command('node', render, 'film.html', 'shot', '--stills', '14,1.5s', browser=True)
        self.assertLess(max(self.pixels('shot-0014.jpg')), 10)
        self.assertGreater(min(self.pixels('shot-0015.jpg')), 245)
        self.command('node', render, 'film.html', 'review.png', '--sheet', '1', browser=True)
        self.assertEqual(len(self.pixels('review.png')), 720 * 540 * 3)
        self.command('node', render, 'film.html', 'proof.mp4', browser=True)
        self.assertEqual(json.loads((self.cwd / 'proof.cues.json').read_text()), [1.5])
        with wave.open(str(self.cwd / 'proof.wav')) as capture:
            self.assertEqual((capture.getnchannels(), capture.getframerate(), capture.getnframes()), (2, 48000, 144000))
        probe = tool('webmotion:video-delivery-specs', 'scripts/probe-mp4.sh')
        self.assertIn(b'h264', self.command(probe, 'proof.mp4', '64x48', '10'))
        self.command(probe, 'proof.mp4', '64x48', '10.5', expect=1)
        self.command(probe, 'proof.mp4', '48x64', '10', expect=1)
        sync = ('node', tool('craft:soundtrack', 'soundtrack/scripts/sync-check.mjs'), 'proof.mp4')
        self.assertRegex(self.command(*sync), rb'hard-cut\s+1\.50s.*\bok\b')
        self.assertRegex(self.command(*sync, '--cues-file', 'proof.cues.json'), rb'cue\s+1\.50s.*\bok\b')
        for cues, status, reason in [('[1.2]', 1, b'OFF-BEAT'), ('[0,2.9]', 2, b'Inconclusive')]:
            (self.cwd / 'control.json').write_text(cues)
            self.assertIn(reason, self.command(*sync, '--cues-file', 'control.json', expect=status))
