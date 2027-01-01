"""Focused local smoke: run with the pixel-audit prerequisites, no outside site or account."""
import contextlib
import json
import os
import pathlib
import subprocess
import runpy
import io
import sys
import tempfile
import threading
import unittest
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer

from PIL import Image


TOOLS = pathlib.Path(__file__).resolve().parents[1] / 'skills/pixel-audit/scripts'


class Matching(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(prefix='pixel audit ')
        self.addCleanup(tmp.cleanup)
        self.root = pathlib.Path(tmp.name)
        self.html = self.root / 'index.html'
        self.ref = self.root / 'ref.png'
        self.size = ('--width', 720, '--height', 480, '--dsf', 1)
        self.html.write_text('''<!doctype html><html><head><style>
            body {margin:0} h1 {font:36px Arial;background:#aaccee;padding:36px;margin:0}
            button {font:24px Arial} button:hover {color:blue}
            </style></head><body><h1>Local example</h1><button>Continue</button></body></html>''')

    def run_tool(self, name, *args, rc=0, no_ocr=False):
        env = dict(os.environ)
        if no_ocr:
            env['PATH'] = str(self.root)
        r = subprocess.run([sys.executable, '-IB', str(TOOLS / f'{name}.py'), *map(str, args)],
                           cwd=self.root, env=env, capture_output=True, text=True, timeout=90)
        self.assertEqual(r.returncode, rc, r.stdout + r.stderr)
        return r.stdout + r.stderr

    def test_still_and_gate(self):
        self.run_tool('render', self.html, self.ref, *self.size, '--strict')
        self.run_tool('shots', self.ref, '--dsf', 1, '--no-crop', '--work', 'shots')
        self.run_tool('measure', 'shots/ref.png', '--json', 'shots/geometry.json')
        self.run_tool('render', self.html, 'shots/out.png', *self.size, '--strict')
        self.assertIn('PASS', self.run_tool('diff', 'shots/ref.png', 'shots/out.png', '--scale', 1,
                                           '--tol', 12, '--target', 1, '--png', 'shots/diff.png', '--fail-exit'))
        self.run_tool('measure', 'shots/ref.png', '--compare', 'shots/out.png', '--strict')
        self.run_tool('spec', 'shots', '--out', 'design.md')
        self.assertIn(':root', (self.root / 'design.md').read_text())
        (self.root / 'design.md').write_text('Approved')
        self.run_tool('spec', 'shots', '--out', 'design.md', rc=2)
        self.assertEqual((self.root / 'design.md').read_text(), 'Approved')
        (self.root / 'design.md').rename(self.root / 'DESIGN.md')
        self.run_tool('spec', 'shots', '--out', 'design.md', rc=2)
        gate = ('--batch', 'shots/targets.json', '--work', 'comparison')
        self.assertIn('OVERALL GATE: PASS', self.run_tool('gate', *gate))
        self.html.write_text(self.html.read_text().replace('36px', '60px'))
        self.assertIn('OVERALL GATE: FAIL', self.run_tool('gate', *gate, rc=1))
        if sys.platform != 'win32':
            self.assertIn('INCOMPLETE', self.run_tool('measure', self.ref, '--compare', self.ref,
                                                     '--strict', rc=2, no_ocr=True))
        Image.new('RGB', (721, 480)).save(self.ref)
        self.assertIn('SIZE MISMATCH', self.run_tool('render', self.html, 'out.png', *self.size,
                                                    '--ref', self.ref, rc=1))

    def test_text_evidence(self):
        Image.new('RGB', (720, 480), 'white').save(self.ref)
        self.assertIn('INCOMPLETE', self.run_tool('measure', self.ref, '--compare', self.ref,
                                                  '--strict', rc=2))
        self.run_tool('render', self.html, self.ref, *self.size)
        self.run_tool('measure', self.ref, '--json', 'text.json')
        lines = json.loads((self.root / 'text.json').read_text())['text']
        self.assertIn('Local example', ' '.join(line['text'] for line in lines))

    def test_copy_and_unicode_parity(self):
        measure = runpy.run_path(str(TOOLS / 'measure.py'))
        box = {'x': 10, 'y': 10, 'w': 90, 'h': 15}
        for original, changed in [('Total $100', 'Total $900'), ('確認', '取消'), ('Buy', ''), ('OK', 'NO')]:
            with self.subTest(original=original), contextlib.redirect_stdout(io.StringIO()):
                for offline in (False, True):
                    _, errors = measure['compare']([], [], [dict(box, text=original)],
                                                   [dict(box, text=changed)] if changed else [],
                                                   'fixture', [], 3, offline=offline)
                    self.assertGreater(errors, 0)
        self.assertTrue(measure['_group_words_to_lines']([['確認', 5, 5, 20, 10]]))

    def test_preflight_covers_endpoints(self):
        assess = runpy.run_path(str(TOOLS / 'record.py'))['assess_preflight']
        cut = assess({'duration': 2}, (0, 0, 720, 480), 720, 480, [0], [0], ['base'],
                     {'max_diff_pct': 90, 'max_scroll_css': 0, 'lost_segments': ['t=1.0s']})
        self.assertEqual(cut['status'], 'FAIL')
        for offsets in ([0], [2000], [0, 480, 960, 1440, 1800]):
            report = assess({'duration': 3}, (0, 0, 720, 480), 720, 480, list(range(len(offsets))),
                            offsets, ['scroll'] * len(offsets), {'max_diff_pct': 15, 'max_scroll_css': 2000})
            self.assertEqual(report['status'], 'FAIL')

    def test_crops_and_offsets(self):
        Image.new('RGB', (640, 400), 'white').save(self.ref)
        self.run_tool('shots', self.ref, '--work', 'large', '--crop', '0,0,720,480', rc=2)
        Image.effect_noise((640, 400), 100).save(self.root / 'other.png')
        self.run_tool('shots', self.ref, 'other.png', '--work', 'split', '--no-crop', '--dsf', 1)
        target = json.loads((self.root / 'split/targets.json').read_text())[1]
        self.assertTrue(target['needs_scroll_y'])
        self.run_tool('render', self.html, 'out.png', *self.size, '--scroll-y', 1000, rc=1)

    def test_invalid_inputs(self):
        Image.new('RGB', (120, 80)).save(self.ref)
        (self.root / 'masks.json').write_text('[{"x":0,"y":0,"w":120,"h":80}]')
        self.assertIn('no unmasked pixels', self.run_tool('diff', self.ref, self.ref,
                                                         '--masks', 'masks.json', rc=2))
        for batch in [[], [{'name': '../escape'}], [{'name': 'base', 'needs_scroll_y': True}]]:
            (self.root / 'targets.json').write_text(json.dumps(batch))
            self.run_tool('gate', '--batch', 'targets.json', '--work', 'out', rc=2)
        self.run_tool('spec', 'out', '--out', 'design.md', rc=2)
        self.assertFalse((self.root / 'design.md').exists())
        self.run_tool('render', 'https://example.invalid', 'out.png', *self.size, rc=2)
        for url in ('https://127.0.0.1/?token=example', 'https://10.0.0.1/', 'https://[::1]/?token=example'):
            self.run_tool('capture', url, 'capture', '--approved-site', rc=2)
        self.run_tool('capture', 'file:///invalid', 'capture', rc=2)
        self.run_tool('capture', 'https://example.invalid', 'capture', rc=2)
        (self.root / 'dump.json').write_text('{"url":"https://example.invalid"}')
        self.run_tool('freeze', '.', '--owned-local', rc=2)

    def test_local_capture_and_freeze(self):
        requests = []
        class Handler(SimpleHTTPRequestHandler):
            def log_message(self, *_):
                pass

            def do_GET(handler):
                requests.append(handler.path)
                super().do_GET()

        with contextlib.ExitStack() as stack:
            http = ThreadingHTTPServer(('127.0.0.1', 0), lambda *args: Handler(*args, directory=str(self.root)))
            stack.callback(http.server_close)
            thread = threading.Thread(target=http.serve_forever)
            thread.start()
            stack.callback(thread.join)
            stack.callback(http.shutdown)
            url = f'http://127.0.0.1:{http.server_port}/'
            states = self.root / 'states.json'
            states.write_text('[{"name":"state2","action":"hover","selector":"button"}]')
            self.run_tool('capture', url, 'live', *self.size, '--states', states)
            self.run_tool('spec', 'live', '--out', 'design.md')
            self.assertIn(':root', (self.root / 'design.md').read_text())
            self.run_tool('freeze', 'live', '--out', 'preview', '--states', 'state2.json', rc=2)
            self.run_tool('freeze', 'live', '--owned-local', '--out', 'preview', '--states', 'state2.json')
            self.assertIn('OVERALL GATE: PASS', self.run_tool('gate', 'preview/index.html', 'live/before.png',
                          *self.size, '--full', '--link', '--work', 'verify', '--masks', 'live/masks.json'))
            self.assertIn('OVERALL GATE: PASS', self.run_tool('gate', 'preview/index.html?state=2', 'live/state2.png',
                          *self.size, '--full', '--link', '--work', 'state', '--hover', 'button', '--masks', 'live/state2-masks.json'))
            self.html.write_text('''<html><body style="margin:0"><div style="height:1000px"></div>
             <button>Open</button><img alt="logo" width="48" height="24" style="display:block">
             <div style="height:700px"></div></body></html>''')
            self.run_tool('capture', url, 'scrolled', *self.size, '--states', states)
            self.run_tool('freeze', 'scrolled', '--owned-local', '--out', 'long-preview', '--states', 'state2.json')
            base_masks = json.loads((self.root / 'scrolled/masks.json').read_text())
            state_masks = json.loads((self.root / 'scrolled/state2-masks.json').read_text())
            self.assertGreater(base_masks[0]['y'], 1000)
            self.assertEqual(base_masks, state_masks)
            self.html.write_text('''<html><body><button>One</button><button>Two</button>
            <div id="host"></div><script>
            document.querySelector('#host').attachShadow({mode:'open'}).innerHTML=
              '<style>button{color:red}</style><button>Shadow</button>';
            </script></body></html>''')
            self.run_tool('capture', url, 'ambiguous', *self.size, '--states', states, rc=2)
            elements = json.loads((self.root / 'ambiguous/dump.json').read_text())['elements']
            buttons = [e for e in elements if e['tag'] == 'button']
            self.assertEqual(len(buttons), 3)
            self.assertNotEqual(buttons[0]['style']['color'], buttons[2]['style']['color'])
            self.html.write_text('''<button onclick="document.body.innerText='CAPTCHA'">Open</button>''')
            states.write_text('[{"name":"state2","action":"click","selector":"button"}]')
            self.run_tool('capture', url, 'blocked', *self.size, '--states', states, rc=2)
            self.assertFalse((self.root / 'blocked/state2.png').exists())
            requests.clear()
            self.html.write_text(f'<img src="{url}should-not-load">')
            self.run_tool('render', self.html, 'out.png', *self.size)
            self.assertEqual(requests, [])

    def test_state_masks(self):
        compute = runpy.run_path(str(TOOLS / 'freeze.py'))['media_masks']
        item = dict(id=1, isImage=True, isLogo=True, box=dict(x=50, y=10, w=48, h=24), style={})
        self.assertEqual(compute([item], 2)[0]['x'], 100)
        item['box']['x'] = 100
        self.assertEqual(compute([item], 2)[0]['x'], 200)
        self.assertEqual(compute([dict(item, style={'visibility': 'hidden'})], 2), [])

    def test_recording_retains_small_steady_state_or_fails_preflight(self):
        from PIL import ImageDraw

        # A single changed panel covers less than 4% of the screen, at the same scroll offset.
        for i, (label, color) in enumerate([('Orders', 'navy'), ('Checkout', 'maroon')]):
            frame = Image.new('RGB', (800, 500), 'white')
            draw = ImageDraw.Draw(frame)
            draw.rectangle((60, 60, 259, 121), fill=color)
            draw.text((70, 75), label, fill='white', font_size=22)
            frame.save(self.root / f'panel{i}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-framerate', '1', '-i', 'panel%d.png',
                        '-vf', 'fps=12', '-pix_fmt', 'yuv420p', 'panel.mp4'], cwd=self.root, check=True)
        for name, flags, rc in [('auto', [], 0), ('capped', ['--max-kf', 1], 3), ('two', ['--max-kf', 2], 0),
                                ('manual', ['--times', '0.05'], 3), ('both', ['--times', '0.05,1.5'], 0)]:
            with self.subTest(name=name):
                output = self.run_tool('record', 'panel.mp4', name, '--dsf', 1, '--crop', '0,0,800,500', *flags, rc=rc)
                self.assertIn('sampled at 6 fps', output)
                report = json.loads((self.root / name / 'recording.json').read_text())
                self.assertEqual(len(report['steady_ranges_s']), 2)
                targets = json.loads((self.root / name / 'targets.json').read_text())
                if rc:
                    self.assertIn('steady', ' '.join(report['preflight']['reasons']))
                    self.assertTrue(all(t['preflight_failed'] for t in targets))
                else:
                    self.assertEqual([k['kind'] for k in report['keyframes']], ['base', 'state'])
                    self.assertTrue(targets[1]['html'].endswith('?state=2'))
                    with Image.open(self.root / name / 'ref2.png') as image:
                        red, _, blue = image.getpixel((240, 100))
                        self.assertGreater(red, blue)

    def test_recording_keeps_steady_panel_despite_small_spinner(self):
        from PIL import ImageDraw

        for i in range(12):
            frame = Image.new('RGB', (800, 500), 'white')
            draw = ImageDraw.Draw(frame)
            draw.rectangle((60, 60, 309, 139), fill='navy' if i < 6 else 'maroon')
            draw.rectangle((500, 250, 531, 281), fill='black' if i % 2 else 'white')
            frame.save(self.root / f'spin{i}.png')
        subprocess.run(['ffmpeg', '-v', 'error', '-framerate', '6', '-i', 'spin%d.png',
                        '-pix_fmt', 'yuv420p', 'spin.mp4'], cwd=self.root, check=True)
        self.run_tool('record', 'spin.mp4', 'spin', '--dsf', 1, '--crop', '0,0,800,500')
        report = json.loads((self.root / 'spin/recording.json').read_text())
        self.assertEqual([k['kind'] for k in report['keyframes']], ['base', 'state'])

    def test_recording(self):
        for src, rc in [('testsrc', 0), ('color=white', 3)]:
            name = f'clip{rc}'
            subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i',
                            src + ('=' if not rc else ':') + 'size=720x480:rate=10:duration=2',
                            '-pix_fmt', 'yuv420p', name + '.mp4'], cwd=self.root, check=True)
            output = self.run_tool('record', name + '.mp4', name, '--dsf', 1, '--crop', '0,0,720,480', rc=rc)
            self.assertIn('PREFLIGHT: ' + ('PASS' if not rc else 'FAIL'), output)
            self.assertTrue(json.loads((self.root / name / 'targets.json').read_text()))
        subprocess.run(['ffmpeg', '-v', 'error', '-i', 'clip0.mp4', '-c', 'copy', 'clip.mkv'],
                       cwd=self.root, check=True)
        self.assertIn('PREFLIGHT: PASS', self.run_tool('record', 'clip.mkv', 'mkv', '--dsf', 1))


if __name__ == '__main__':
    unittest.main()
