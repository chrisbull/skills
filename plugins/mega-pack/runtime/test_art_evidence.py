"""Offline portrait examples. All artwork is synthetic; the browser is opt-in."""
import base64
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET


TOOL = Path(__file__).resolve().parent / 'media/illustration/sprite.py'
# Deliberately full-width and almost white: shape 1 is part of the bird, NOT the backing.
BIRD = '''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 100">
<rect width="120" height="100" fill="white"/>
<path id="canopy" fill="#f8f8f2" d="M0 48 Q60 -38 120 48 L86 44 L60 58 L30 40Z"/>
<path fill="#152f37" d="M5 39 L70 55 Q92 16 104 44 L118 48 L104 52 Q98 74 74 78 L74 90 L66 90 L66 78 Q35 77 5 39"/>
<circle fill="#fff" cx="96" cy="43" r="3"/></svg>'''


class Portraits(unittest.TestCase):
    def setUp(self):
        work = tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        self.root = Path(work.name)
        self.env = {'PATH': os.environ['PATH'], 'HOME': work.name, 'TMPDIR': work.name}
        (self.root / 'bird.svg').write_text(BIRD)

    def invoke(self, *args, ok=True):
        result = subprocess.run([sys.executable, '-IB', TOOL, *args], cwd=self.root, env=self.env,
                                capture_output=True, text=True, timeout=12)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
        else:
            self.assertNotEqual(result.returncode, 0, args)
        return result.stdout

    def poem(self, target='poem.html', source='cutout.svg'):
        self.invoke('blank-page', target, source, '--authorized', '--pivot', '.58', '.90')

    def test_independent_silent_portraits_preserve_reviewed_canopy_and_highlight(self):
        self.assertEqual([r['index'] for r in json.loads(self.invoke('inspect', 'bird.svg'))], [0, 1, 3])
        self.invoke('strip', 'bird.svg', 'cutout.svg', '--remove', '0')
        self.invoke('compounding', 'dots.html')
        self.poem()
        for name in ['dots.html', 'poem.html']:
            path = self.root / name
            self.assertEqual(path.stat().st_mode & 0o777, 0o600)
            page = path.read_text()
            for token in ('width="1080"', 'height="1350"', 'window.FRAMES = 375', 'window.FPS = 30',
                          'window.__T', 'window.ready', 'window.seek', 'window.__seek', 'window.draw'):
                self.assertIn(token, page)
            self.assertNotRegex(page, r'requestAnimationFrame|transition:|window\.SCORE|https?://|fetch\(|bird\.svg|cutout\.svg')
            self.invoke('compounding', name, ok=False)
            self.assertEqual(path.read_text(), page)
        self.assertNotIn('data:image', (self.root / 'dots.html').read_text())
        embedded = re.findall('data:image/svg\\+xml;base64,([A-Za-z0-9+/=]+)', (self.root / 'poem.html').read_text())
        self.assertEqual(len(embedded), 1)
        art = ET.fromstring(base64.b64decode(embedded[0], validate=True))
        self.assertEqual([item.get('fill') for item in art], ['#f8f8f2', '#152f37', '#fff'])
        self.assertEqual(art[0].get('id'), 'canopy')
        self.assertEqual((self.root / 'bird.svg').read_text(), BIRD)

    def test_unsafe_assets_invalid_pivots_and_missing_authorization_do_not_publish(self):
        (self.root / 'linked.svg').symlink_to('bird.svg')
        (self.root / 'active.svg').write_text(BIRD.replace('<path ', '<path onload="void(0)" ', 1))
        (self.root / 'fake.png').write_text(BIRD)
        for source, options in [('bird.svg', ['--pivot', '.5', '.9']), ('bird.svg', ['--authorized']),
                                ('bird.svg', ['--a', '--pivot', '.5', '.9']),
                                ('bird.svg', ['--authorized', '--pivot', 'nan', '.5']),
                                ('bird.svg', ['--authorized', '--pivot', '0', '1.1']),
                                *((s, ['--authorized', '--pivot', '.5', '.9']) for s in
                                  ('active.svg', 'linked.svg', 'fake.png', '../bird.svg'))]:
            with self.subTest(source=source, options=options):
                self.invoke('blank-page', 'bad.html', source, *options, ok=False)
                self.assertFalse((self.root / 'bad.html').exists())
        self.invoke('compounding', 'bad.svg', ok=False)
        self.assertFalse((self.root / 'bad.svg').exists())

    @unittest.skipUnless(os.environ.get('MEGAPACK_TEST_PLAYWRIGHT'), 'Requires reviewed offline Chrome and Playwright')
    def test_offline_pixels_actual_draws_timing_and_reverse_seeks(self):
        self.invoke('strip', 'bird.svg', 'cutout.svg', '--remove', '0')
        self.invoke('compounding', 'dots.html')
        self.poem()
        self.poem('opaque.html', 'bird.svg')
        (self.root / 'invisible.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 8 8">'
                                                '<rect width="8" height="8" fill="none"/></svg>')
        self.poem('blank.html', 'invisible.svg')
        result = subprocess.run(['node', '-e', BROWSER, os.environ['MEGAPACK_TEST_PLAYWRIGHT']],
                                cwd=self.root, env=self.env, text=True, capture_output=True, timeout=90)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(json.loads(result.stdout), [375, 375])


BROWSER = r'''
const assert = require('node:assert/strict');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.argv[1]);
(async () => {
  const browser = await chromium.launch({channel:'chrome', chromiumSandbox:true});
  try {
    const page = await browser.newPage({offline:true, serviceWorkers:'block', viewport:{width:540,height:675}});
    // Advance the real transport callbacks deterministically, even on a busy test host.
    await page.clock.install({time:new Date('2026-01-01T00:00:00Z')});
    await page.clock.pauseAt(new Date('2026-01-01T00:01:00Z'));
    const errors = [], network = [];
    page.on('pageerror', e => errors.push(e.message));
    page.on('request', r => { if (!/^(file|data):/.test(r.url())) network.push(r.url()); });
    const totals = [];
    for (const name of ['dots','poem']) {
      await page.goto(pathToFileURL(name+'.html').href+'?t=6');
      totals.push(await page.evaluate(async name => {
        await window.ready;
        function check(ok, reason) { if (!ok) throw Error(`${name}: ${reason}`); }
        const c = document.querySelector('canvas'), ctx = c.getContext('2d');
        check(window.__ready && window.__T===12.5 && window.SCORE===undefined, 'not ready or not silent');
        const still = c.toDataURL();
        window.seek(11.5); window.draw(180);
        check(still===c.toDataURL(), '?t, backward seek and frame clock differ');
        const preview = document.createElement('canvas'); preview.width=216; preview.height=270;
        const p = preview.getContext('2d', {willReadFrequently:true});
        const calls = {arc:[], fillText:[], drawImage:[]};
        for (const key of Object.keys(calls)) {
          const draw = ctx[key].bind(ctx);
          ctx[key] = (...args) => { calls[key].push([args, ctx.getTransform()]); draw(...args); };
        }
        let first, paused, final, before, mid, target, foot;
        const splits = [30,72,109,141,169,193,214,232,247,260];
        function visibleInk() {
          p.drawImage(c,0,0,216,270);
          const pixels=p.getImageData(0,0,216,270).data;
          let ink=0;
          for(let i=0;i<pixels.length;i+=4) {
            if (Math.abs(pixels[i]-pixels[0])<20 && Math.abs(pixels[i+1]-pixels[1])<20) continue;
            const x=(i/4)%216,y=Math.floor(i/864);
            if (x<=2 || x>=213 || y<=2 || y>=267) return -1;
            ink++;
          }
          return ink;
        }
        // Perturb the real backing surface, then repaint it through the same clock.
        ctx.fillStyle='#f6efdb'; ctx.fillRect(0,0,c.width,c.height);
        check(visibleInk()===0,'empty negative control');
        ctx.fillStyle='#152f37'; ctx.fillRect(0,140,65,50);
        check(visibleInk()===-1,'clipping negative control');
        for (let f=0;f<375;f++) {
          for (const key of Object.keys(calls)) calls[key].length=0;
          window.draw(f);
          const ink=visibleInk();
          check(ink>10, 'blank or clipped at frame '+f);
          const text = calls.fillText.map(([args]) => args[0]);
          if (name==='dots') {
            const n=2**splits.filter(start=>f>=start).length;
            check(calls.arc.length===n && text.includes(n.toLocaleString('en-US')), 'wrong live total '+f);
            if(f===192) before=calls.arc.map(([args])=>args);
            if(f===193) calls.arc.forEach(([a],i)=>check(a[0]===before[i>>1][0] && a[1]===before[i>>1][1], 'split origin'));
            if(f===201) mid=calls.arc[0][0];
            if(f===213) {
              target=calls.arc[0][0];
              const d=a=>Math.hypot(a[0]-before[0][0],a[1]-before[0][1]);
              check(d(mid)>0 && d(mid)<.4*d(target), 'not ease-in');
            }
            if(f===270) {
              const centers=new Set();
              for(const [[x,y]] of calls.arc) {
                centers.add(`${x},${y}`);
                check(y>270 && y<1170 && ctx.getImageData(x,y,1,1).data[1]<180,'missing or misplaced dot');
              }
              check(centers.size===1024, 'flood collapsed');
            }
          } else {
            if(f<60) check(!text.length && !calls.drawImage.length, 'intro should be cursor alone');
            if(f===88) check(text.length===1 && text[0]==='Begin', 'first word');
            if(f===110 || f===130 || f===240) {
              const [[image,x,y], matrix]=calls.drawImage[0];
              check(Math.abs(x+.58*image.naturalWidth)<.01 && Math.abs(y+.9*image.naturalHeight)<.01, 'pivot');
              if(f===110) {
                foot=matrix;
                const patch=ctx.getImageData(matrix.e-150,matrix.f-150,300,150).data;
                let canopy=0;
                for(let i=0;i<patch.length;i+=4) if(patch[i]===248 && patch[i+1]===248 && patch[i+2]===242) canopy++;
                check(canopy>500, 'near-white canopy lost in rendered pixels');
              }
              if(f===130) check(matrix.b!==foot.b && matrix.e===foot.e && matrix.f===foot.f, 'foot slid during rotation');
              if(f===240) check(matrix.e>foot.e+100 && matrix.f<foot.f, 'no lift');
            }
            if(f===270) check(text.length===11 && ink>1500, 'word flood missing');
          }
          if(f===0) first=c.toDataURL();
          if(f===270) paused=c.toDataURL();
          if(f===299) check(c.toDataURL()===paused,'hold moved');
          if(f===335) final=c.toDataURL();
          if(f===374) check(final===c.toDataURL() && final!==paused && first!==final,'ending');
        }
        window.__seek(0); check(first===c.toDataURL(),'reverse seek');
        return window.FRAMES;
      }, name));
      const canvas = page.locator('canvas');
      await page.setViewportSize({width:320,height:640});
      assert.equal(await page.evaluate(()=>document.documentElement.scrollWidth), 320);
      await canvas.focus(); await page.keyboard.press('End');
      assert.equal(await canvas.getAttribute('aria-valuenow'), '374');
      await page.keyboard.press('Home'); await page.keyboard.press('Shift+ArrowRight');
      assert.equal(await canvas.getAttribute('aria-valuenow'), '30');
      const frame = async () => Number(await canvas.getAttribute('aria-valuenow'));
      async function checkPaused(held) {
        for (let i=0; i<4; i++) {
          await page.clock.runFor(100);
          assert.equal(await frame(), held, `${name}: paused transport advanced`);
        }
      }
      await canvas.click();
      await page.clock.runFor(200);
      const playing = await frame();
      assert.ok(playing>31 && playing<374);
      // Negative control: the same check must fail while the timer is still running.
      await assert.rejects(checkPaused(playing), /paused transport advanced/);
      const held = await frame();
      assert.ok(held > playing && held < 374);
      await page.keyboard.press('Space');
      assert.equal(await frame(), held, `${name}: pause changed the current frame`);
      await checkPaused(held);
      await page.keyboard.press('Space');
      assert.equal(await frame(), held, `${name}: resume jumped away from paused position`);
      await page.clock.runFor(200);
      assert.ok(await frame() > held, `${name}: resume did not advance`);
      await page.keyboard.press('Space');
      await page.setViewportSize({width:540,height:675});
    }
    assert.deepEqual(errors,[]);
    for(const bad of ['opaque','blank']) {
      await page.goto(pathToFileURL(bad+'.html').href);
      assert.equal(await page.evaluate(async()=>{try{await window.ready;return false}catch{return !window.__ready}}),true);
    }
    assert.deepEqual(network,[]);
    console.log(JSON.stringify(totals));
  } finally { await browser.close(); }
})().catch(error=>{console.error(error);process.exitCode=1});
'''
