"""Check the local evidence, answer and file handoffs, not the historical grades."""
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET

import pack


KIT = pack.BASE / 'toolkit/visual'
PLAYWRIGHT = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')


def guide(alias):
    return pack.playbook('visual:' + alias, show=True)['content']


def example(alias, marker, language='html'):
    for source in re.findall(rf'```{language}\n(.*?)\n```', guide(alias), re.S):
        if marker in source:
            return source
    raise AssertionError(f'{alias}: missing {language} example for {marker}')


class VisualBoundaries(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.env = dict(HOME=tmp.name, TMPDIR=tmp.name, PATH=os.environ['PATH'])

    def tool(self, source, *args, script='render.py', error=None):
        result = subprocess.run([sys.executable, '-IB', KIT / script, *args], cwd=self.cwd,
                                env=self.env, input=source, text=True, capture_output=True, timeout=10)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertRegex(result.stderr, error)
            self.assertFalse(result.stdout)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_recap_quotes_match_the_pinned_tree(self):
        source = example('project-recap', 'README.md:21')
        page = self.tool(source, '-')
        findings = ET.fromstring(re.search(r'<main>.*?</main>', page, re.S)[0])
        self.assertIn('579790a', ''.join(findings.itertext()))
        quotes = {p.findtext('cite'): p.findtext('q') for p in findings.findall('.//p') if p.find('q') is not None}
        self.assertEqual(set(quotes), {'README.md:21', 'plugins/mega-pack/CHANGELOG.md:7', 'scripts/check.sh:72'})
        # Installed plugins and shallow checkouts need not include this repository or its history.
        root = pack.BASE.parents[1]
        if not (root / '.git').exists() and os.environ.get('MEGAPACK_TEST_HISTORY'):
            # Optional checkout supplied by the test operator for an installed-plugin check.
            root = Path(os.environ['MEGAPACK_TEST_HISTORY'])
            self.assertEqual(root, root.resolve())
        if not (root / '.git').exists() or not shutil.which('git'):
            self.skipTest('source checkout needed for historical line verification')
        env = dict(self.env, GIT_NO_LAZY_FETCH='1', GIT_ALLOW_PROTOCOL='')
        if subprocess.run(['git', 'cat-file', '-e', '579790a7c62347efc5a1c090ef142dc41ba98a4f^{commit}'], cwd=root, env=env,
                          capture_output=True).returncode:
            self.skipTest('pinned tree unavailable locally')
        for locator, quote in quotes.items():
            path, number = locator.rsplit(':', 1)
            lines = subprocess.check_output(['git', 'show', '579790a7c62347efc5a1c090ef142dc41ba98a4f:' + path], cwd=root,
                                            env=env, text=True).splitlines()
            self.assertTrue(quote)
            self.assertIn(quote, lines[int(number) - 1], locator)
            self.assertNotIn(quote, lines[int(number) - 2], 'off-by-one citation: ' + locator)

    def test_page_renderer_is_optional_but_bad_source_is_not_a_render(self):
        source = example('visual-explainer.deliver', '<!DOCTYPE html>')
        self.assertNotRegex(source, r'<(?:ve-|script|link\b)')
        self.assertIn('<figcaption>', source)
        page = self.tool(source, '-')
        self.assertNotEqual(page, source)
        self.assertIn('Content-Security-Policy', page)
        self.assertIn(re.search(r'<figcaption>.*?</figcaption>', source)[0], page)
        broken = source.replace('</main>', '<script>0</script></main>')
        self.tool(broken, 'page.html', error='script')
        self.assertFalse((self.cwd / 'page.html').exists())

    def test_prior_answer_survives_silence_without_a_new_vote(self):
        alias = 'references.plans.md'
        spec = json.loads(example(alias, '"retention"', 'json'))
        revised = self.tool(json.dumps(spec), 'plan', script='start.py')
        history = re.search(r'<aside v="2">(.*?)</aside>', self.tool(revised, '-'), re.S)[1]
        self.assertIn('Revision 1 reply: retention=short', history)
        self.assertEqual(json.loads(self.tool(revised, 'reply', 'parents=wait')),
                         {'retention': None, 'parents': 'wait'})
        # The next reply contains only an edit marker and an unopened question.
        source = example(alias, 'parents=wait')
        page = self.tool(source, '-')
        self.assertIn('parents=wait', page.split('<fieldset id="parents">')[0])
        self.assertRegex(page, r'value="wait"[^>]*><span>Wait until the parent is restored · Suggested')
        self.assertNotRegex(page, r' checked|<aside\b| rev=')
        self.assertEqual(json.loads(self.tool(source, 'reply')), {'parents': None})
        self.tool(source, 'reply', 'parents=(not opened; default kept)', error='unknown answer')
        self.tool(source, 'reply', 'parents=wait', 'parents=root', error='multiple answers')

    @unittest.skipUnless(shutil.which('cmp'), 'requires local cmp')
    def test_finished_handoffs_detect_loss_even_with_a_closing_tag(self):
        for alias, stem, lost in [('references.slides.md', 'slides', ('svg', 'figcaption', 'a')),
                                  ('references.video.md', 'story', ('p', 'a'))]:
            with self.subTest(alias=alias):
                source = example(alias, '<!DOCTYPE html>')
                original = self.cwd / (stem + '.html')
                outgoing = self.cwd / 'outgoing' / original.name
                outgoing.parent.mkdir(exist_ok=True)
                # Compare file and stdout produced independently from the same passive source.
                self.tool(source, original.name)
                finished = self.tool(source, '-')
                self.assertIn(f'cmp -s {stem}.html outgoing/{stem}.html', guide(alias))
                main = re.search(r'<main>.*?</main>', source, re.S)[0]
                self.assertIn(main, finished)  # Includes every slide, SVG path, caption and link.
                slides = ET.fromstring(main).findall('section')
                self.assertEqual(len(slides), 2)
                for slide, target in zip(slides, reversed(slides)):
                    self.assertEqual(slide.find('a').get('href'), '#' + target.get('id'))

                def compare(payload):
                    self.assertTrue(payload.endswith('</html>'))
                    outgoing.write_bytes(payload.encode())
                    return subprocess.run(['cmp', '-s', original, outgoing], cwd=self.cwd, env=self.env).returncode

                self.assertEqual(compare(finished), 0)
                for tag in lost:
                    # Touch the actual slide, never the renderer's hidden SVG definitions.
                    parts = re.findall(rf'<{tag}\b[^>]*>.*?</{tag}>', main, re.S)
                    self.assertTrue(parts, tag)
                    for part in parts:
                        damaged = finished.replace(main, main.replace(part, '', 1), 1)
                        self.assertEqual(compare(damaged), 1, tag)
                self.assertEqual(compare(finished), 0)
                self.assertFalse(list(self.cwd.glob('**/*.pptx')) + list(self.cwd.glob('**/*.mp4')))

    @unittest.skipUnless(PLAYWRIGHT, 'requires approved local Playwright and Chrome')
    def test_citations_and_prior_answer_reflow_offline(self):
        pages = [self.tool(example(alias, marker), '-') for alias, marker in
                 [('project-recap', 'README.md:21'), ('references.plans.md', 'parents=wait')]]
        js = r'''
const assert = require('node:assert/strict');
const pages = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
(async () => {
  const browser = await require(process.argv[1]).chromium.launch({channel:'chrome', chromiumSandbox:true});
  try {
    const page = await browser.newPage({offline:true, serviceWorkers:'block'});
    const requests = [];
    await page.route('**/*', route => {requests.push('blocked'); return route.abort()});
    const fits = () => page.evaluate(() => document.documentElement.scrollWidth === innerWidth);
    for (const width of [320,1280]) {
      await page.setViewportSize({width,height:760});
      for (const [i,html] of pages.entries()) {
        await page.setContent(html);
        await page.evaluate(() => document.fonts.ready);
        assert.ok(await fits());
        if (!i) {
          assert.equal(await page.locator('cite:visible').count(),3);
          if (width===320) {
            await page.evaluate(() => document.body.append(Object.assign(document.createElement('canvas'),{width:900})));
            assert.equal(await fits(),false);
            await page.locator('canvas').evaluate(el => el.remove());
            assert.ok(await fits());
          }
        } else {
          assert.ok(await page.locator('article p code').isVisible());
          assert.equal(await page.locator(':checked').count(),0);
          await page.keyboard.press('Tab');
          await page.keyboard.press('Space');
          await page.keyboard.press('ArrowDown');
          assert.ok(await page.locator('input[value="wait"]').isChecked());
        }
      }
    }
    assert.deepEqual(requests,[]);
  } finally {await browser.close()}
})().catch(e => {console.error(e);process.exitCode=1});'''
        subprocess.run(['node', '-e', js, PLAYWRIGHT], input=json.dumps(pages), text=True,
                       cwd=self.cwd, env=self.env, check=True, timeout=35)

    def reveal_references(self):
        # Independent static artwork at the capture size. Do not read the scene, call seek,
        # or derive the expected text from the cue sheet: those are all under test.
        js = r'''
const {chromium} = require(process.argv[1]);
(async () => {
  const browser = await chromium.launch({channel:'chrome', chromiumSandbox:true});
  try {
    const page = await browser.newPage({offline:true, serviceWorkers:'block',
                                        viewport:{width:1280,height:720}, deviceScaleFactor:1});
    await page.route('**/*', route => route.abort());
    await page.setContent(`<!DOCTYPE html><style>
      body{margin:0;color:#182f38;background:#f6f4ec;font:30.72px/1.3 system-ui}
      main{height:608px;margin:0 7vw;display:flex;flex-direction:column;justify-content:center;gap:4vh}
      h1{margin:0;font:bold 64px/1.05 Georgia,serif}
      div{display:flex;align-items:center;gap:3vw;color:#16566a;font-weight:600}
      span{border:3px solid;padding:.5em 1em}
      i{position:relative;width:8em;height:4px;background:currentColor}
      i::after{content:'';position:absolute;right:0;top:-8px;border:10px solid transparent;
               border-right:0;border-left:18px solid currentColor}
      footer{height:112px;display:grid;place-items:center;background:#182f38;color:white;font-size:24px}
    </style><main><h1>One step at a time</h1><div><span>Source</span><i></i><span>Page</span></div></main>
    <footer>Start with the source.</footer>`);
    await page.evaluate(() => document.fonts.ready);
    for (const [name, label, caption] of [
      ['before', '', 'Start with the source.'],
      ['after', 'Page', 'Render a page from it.'],
      ['wrong-label', 'Path', 'Render a page from it.'],
      ['wrong-caption', 'Page', 'Render a page for me.']
    ]) {
      await page.evaluate(([label,caption]) => {
        document.querySelector('div').style.visibility = label ? 'visible' : 'hidden';
        document.querySelector('span:last-child').textContent = label || 'Page';
        document.querySelector('footer').textContent = caption;
      }, [label,caption]);
      await page.screenshot({path:name+'.png'});
    }
  } finally {await browser.close()}
})().catch(e => {console.error(e);process.exitCode=1});'''
        subprocess.run(['node', '-e', js, PLAYWRIGHT], cwd=self.cwd, env=self.env, check=True, timeout=35)
        return {name: subprocess.check_output(['ffmpeg', '-v', 'error', '-i', name + '.png',
                                              '-vf', 'scale=320:180,format=gray', '-f', 'rawvideo', '-'],
                                             cwd=self.cwd, env=self.env, timeout=20)
                for name in ('before', 'after', 'wrong-label', 'wrong-caption')}

    @unittest.skipUnless(PLAYWRIGHT and shutil.which('ffmpeg') and shutil.which('ffprobe'),
                         'requires approved local Playwright, Chrome, FFmpeg and ffprobe')
    def test_silent_reveal_in_decoded_movie(self):
        sheet = json.loads(example('references.video.md', '"cues"', 'json'))
        self.assertEqual((sheet['fps'], sheet['frames'], sheet['cues'][1][:2]), (30, 180, [60, '1 2']))
        movie = 'silent.mp4'
        subprocess.run(['node', KIT / 'animate.mjs', KIT / 'examples/scene.html', movie,
                        '--frames', str(sheet['frames']), '--playwright', PLAYWRIGHT],
                       env=dict(self.env, MEGAPACK_TRUST_PAGE='1'), cwd=self.cwd, check=True,
                       stdout=subprocess.PIPE, timeout=120)
        metadata = subprocess.check_output(['ffprobe', '-v', 'error', '-count_frames', '-show_entries',
                                            'stream=codec_type,nb_read_frames,r_frame_rate,width,height',
                                            '-of', 'json', movie], cwd=self.cwd, env=self.env, timeout=20)
        self.assertEqual(json.loads(metadata)['streams'], [{'codec_type': 'video', 'nb_read_frames': '180',
                         'r_frame_rate': '30/1', 'width': 1280, 'height': 720}])
        # The preceding pair must not trip the same change detector as the actual cut.
        pixels = subprocess.check_output(['ffmpeg', '-v', 'error', '-i', movie, '-vf',
                                          r'select=between(n\,58\,60),scale=320:180,format=gray',
                                          '-frames:v', '3', '-f', 'rawvideo', '-'],
                                         cwd=self.cwd, env=self.env, timeout=20)
        size = 320 * 180
        self.assertEqual(len(pixels), size * 3)
        refs = self.reveal_references()
        self.assertTrue(all(len(frame) == size for frame in refs.values()))

        def differences(x, y):
            return sum(abs(u - v) > 40 for u, v in zip(x, y))

        def changed(x, y):
            return differences(x, y) > 100

        def matches(x, y):
            # Allow four outlier pixels beyond the luma tolerance for H.264 noise.
            return differences(x, y) <= 4

        # Check the picture and burned-in caption independently. A wrong label or
        # caption appearing exactly on cue also passes the timing detector.
        for start, stop, negative in [(0, 152, 'wrong-label'), (152, 180, 'wrong-caption')]:
            area = slice(start * 320, stop * 320)
            a, b, c = [pixels[i * size:(i + 1) * size][area] for i in range(3)]
            self.assertFalse(changed(a, b))
            self.assertTrue(changed(b, c))
            self.assertTrue(matches(b, refs['before'][area]), f'frame 59: {negative}')
            self.assertTrue(matches(c, refs['after'][area]), f'frame 60: {negative}')
            wrong = refs[negative][area]
            self.assertTrue(changed(b, wrong), negative)
            self.assertFalse(matches(wrong, refs['after'][area]), negative)


if __name__ == '__main__':
    unittest.main()
