"""Exercise evidence handoffs from individual visual reads, never executing guide text."""
import html
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
import zipfile

import pack


KIT = pack.BASE / 'toolkit/visual'
PLAYWRIGHT = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')


def excerpt(alias):
    return pack.playbook('visual:' + alias, show=True)['content']


def block(alias, kind, marker):
    bodies = re.findall(rf'```{kind}\n(.*?)\n```', excerpt(alias), re.S)
    for body in bodies:
        if marker in body:
            return body
    raise AssertionError(f'No {kind} example for {marker} in {alias}')


class VisualEvidence(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.cwd = Path(tmp.name)
        self.env = {'HOME': tmp.name, 'TMPDIR': tmp.name, 'PATH': os.environ['PATH']}

    def call(self, tool, data, *args, error=None):
        p = subprocess.run([sys.executable, '-IB', KIT / tool, *args], cwd=self.cwd,
                           input=data, env=self.env, text=True, capture_output=True, timeout=10)
        if error:
            self.assertNotEqual(p.returncode, 0)
            self.assertRegex(p.stderr, error)
            self.assertFalse(p.stdout)
        else:
            self.assertEqual(p.returncode, 0, p.stderr)
        return p.stdout

    def render(self, data):
        return self.call('render.py', data, '-')

    def test_brief_only_recap_has_no_measured_activity(self):
        src = block('project-recap', 'html', '{{project}}')
        fields = {'project': 'Parser <demo>', 'window': 'four days', 'files': 'five',
                  'branches': 'one', 'hotspot': 'Import & export'}
        for name, value in fields.items():
            src = src.replace('{{' + name + '}}', html.escape(value))
        out = self.render(src)
        self.assertNotIn('{{', out)
        for value in fields.values():
            self.assertIn(html.escape(value), out)
        self.assertNotIn('<meter', out)
        self.assertGreaterEqual(out.count('href="#brief"'), 2)
        self.assertIn('id="brief"', out)

    def test_compare_proposals_with_visible_assumptions_and_unanswered_pick(self):
        src = block('compare', 'html', 'id="sqs-path"')
        out = self.render(src)
        self.assertLess(out.index('id="sqs-path"'), out.index('<figure'))
        self.assertLess(out.index('id="row-path"'), out.index('<figure'))
        # A proposed design alone is not evidence of what the underlying tools do.
        sources = out.split('<figure', 1)[0]
        for source in ('Amazon SQS Developer Guide', 'PostgreSQL', 'SKIP LOCKED', 'at-least-once'):
            self.assertIn(source, sources)
        for citation in ('sqs-guarantee', 'pg-guarantee'):
            self.assertIn(f'id="{citation}"', sources)
            self.assertIn(f'href="#{citation}"', out.split('<table', 1)[1])
        pair = out.split('<div class="visual-pair">')[1].split('<table')[0]
        self.assertEqual(pair.count('<figcaption>'), 2)
        self.assertEqual(pair.count('class="flow-compact"'), 2)
        self.assertEqual(set(re.findall('class="chip (\\w+)"', out)), {'ok', 'warn', 'risk'})
        for key in ['sqs-path', 'row-path']:
            self.assertGreaterEqual(out.count(f'href="#{key}"'), 2)
        self.assertIn('Unknown', out)
        self.assertRegex(out, r'value="row"[^>]*><span>[^<]*Suggested')
        self.assertEqual(out.count('· Suggested'), 1)
        self.assertEqual(json.loads(self.call('render.py', src, 'reply')), {'pick': None})
        for choice in ('sqs', 'row'):
            result = self.call('render.py', src, 'reply', 'pick=' + choice)
            self.assertEqual(json.loads(result), {'pick': choice})
        self.call('render.py', src, 'reply', 'pick=row', 'pick=sqs', error='multiple answers')
        self.call('render.py', src, 'reply', 'pick=redis', error='unknown answer')
        # A hand-edited comparison can contradict its own recommendation. Neither the
        # delivered page nor a receipt for it should silently accept two suggestions.
        conflict = src.replace('<ve-opt value="sqs">', '<ve-opt value="sqs" default>')
        self.assertNotEqual(conflict, src)
        self.call('render.py', conflict, 'queue.html', error='multiple suggestions')
        self.call('render.py', conflict, 'reply', 'pick=row', error='multiple suggestions')
        self.assertFalse((self.cwd / 'queue.html').exists())

    def test_retention_revision_needs_a_replacement_and_keeps_parent_unanswered(self):
        sample = json.loads(block('references.plans.md', 'json', '"retention"'))
        src = self.call('start.py', json.dumps(sample), 'plan')
        out = self.render(src)
        self.assertEqual(out.count('rev="2"'), 1)
        self.assertEqual(out.count('<aside v="2">'), 1)
        self.assertIn('Allow recovery for 30 days → Allow recovery for 14 days', out)
        self.assertRegex(out, r'value="short"[^>]*><span>14 days · Suggested')
        self.assertNotIn('Suggested', out.split('<fieldset id="parents">')[1])
        self.assertNotIn(' checked', out)
        self.assertEqual(json.loads(self.call('render.py', src, 'reply')), {'retention': None, 'parents': None})
        answer = self.call('render.py', src, 'reply', 'retention=short')
        self.assertEqual(json.loads(answer), {'retention': 'short', 'parents': None})
        sample['claims'][0]['proposal'] = '✎ (was: 30 days)'
        self.call('start.py', json.dumps(sample), 'plan', error='new proposal')

    def test_storyboard_slots_and_sourced_native_deck(self):
        guide = excerpt('generate-slides')
        slots = re.findall(r'\b([A-G][1-4]) → (\d+)\b', guide)
        self.assertEqual(slots, [(f'{letter}{j}', str(i*3+min(j, 3)+1))
                                 for i, letter in enumerate('ABCDEFG') for j in range(1, 5)])
        spec = json.loads(block('generate-slides', 'json', '"slides"'))
        src = self.call('start.py', json.dumps(spec), 'deck')
        page = self.render(src)
        self.assertEqual([s['layout'] for s in spec['slides']], ['statement', 'split', 'standard'])
        for slide in spec['slides']:
            self.assertIn(slide['title'], page)
            self.assertIn(slide['title'], guide.split('```json')[0])
        self.call('deck.py', src, '--figures', 'limits.pptx')
        with zipfile.ZipFile(self.cwd / 'limits.pptx') as z:
            exported = z.read('ppt/slides/slide2.xml').decode()
        self.assertIn('Bar 1', exported)
        self.assertIn('Bar 2', exported)
        self.assertIn('DECK.md:34', exported)

    def test_two_slide_budget_keeps_every_reference_and_exact_supporting_words(self):
        src = block('references.slides.md', 'html', 'NINETY-FOUR PERCENT')
        page = self.render(src)
        slides = re.findall(r'<section class="slide[^>]*>(.*?)</section>', page, re.S)
        self.assertEqual(len(slides), 2)
        diagram, dashboard = slides
        self.assertEqual(diagram.count('<rect '), 6)
        labels = re.findall(r'<text [^>]*>([^<]+)</text>', diagram)
        self.assertEqual([re.findall(r'\d+', s) for s in labels],
                         [[f'{n:02}', f'{n+1:02}'] for n in range(1, 13, 2)])
        self.assertEqual(re.findall(r'<h2>([^<]*)</h2>', dashboard), ['94%'])
        self.assertIn('<q>NINETY-FOUR PERCENT</q>', dashboard)
        self.assertEqual(page.count('NINETY-FOUR PERCENT'), 1)

    @unittest.skipUnless(PLAYWRIGHT, 'requires approved local Playwright and Chrome')
    def test_grouped_labels_are_legible_after_scaling(self):
        page = self.render(block('references.slides.md', 'html', 'NINETY-FOUR PERCENT'))
        js = r'''
const assert = require('node:assert/strict');
const html = require('node:fs').readFileSync(0,'utf8');
(async () => {
  const browser = await require(process.argv[1]).chromium.launch({channel:'chrome',chromiumSandbox:true});
  try {
    const p = await browser.newPage({offline:true,serviceWorkers:'block',javaScriptEnabled:false});
    await p.setContent(html);
    const sizes = () => p.locator('figure svg text').evaluateAll(labels=>labels.map(el=>{
      const m=el.getScreenCTM();
      return parseFloat(getComputedStyle(el).fontSize)*Math.hypot(m.c,m.d);
    }));
    for (const [width,height] of [[320,760],[1280,600]]) {
      await p.setViewportSize({width,height});
      await p.evaluate(()=>document.fonts.ready);
      const labels=await sizes();
      assert.equal(labels.length,6);
      assert.ok(labels.every(px=>px>=18));
      assert.ok(await p.evaluate(()=>document.documentElement.scrollWidth<=innerWidth &&
        [...document.querySelectorAll('.slide')].every(el=>el.scrollHeight<=innerHeight)));
    }
    // A height-only squeeze shrinks the viewBox, even when the declared font size is unchanged.
    await p.locator('figure svg').evaluate(el=>el.setAttribute('height','80'));
    assert.ok((await sizes()).every(px=>px<18));
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});'''
        subprocess.run(['node', '-e', js, PLAYWRIGHT], cwd=self.cwd, env=self.env,
                       input=page, text=True, check=True, timeout=35)

    def test_text_only_channel_returns_the_actual_document_without_fake_exports(self):
        for alias, name in [('visual-explainer.deliver', 'page'), ('references.slides.md', 'slides'),
                            ('references.video.md', 'story')]:
            with self.subTest(alias=alias):
                src = block(alias, 'html', '<!DOCTYPE html>')
                cmd = block(alias, 'sh', f'- < {name}.src.html')
                self.assertIn('python3 -IB "$VISUAL/render.py" -', cmd)
                rendered = self.render(src)
                self.assertTrue(rendered.startswith('<!DOCTYPE html>') and rendered.endswith('</html>'))
                for detail in re.findall(r'<(?:figcaption|p|a)\b[^>]*>([^<]+)<', src):
                    self.assertIn(detail, rendered)
                if name == 'slides':
                    self.call('deck.py', src, '--figures', 'bad.pptx', error='unsupported visual')
                if name == 'story':
                    self.assertEqual(rendered.count('Narration:'), 2)
                    self.assertEqual(rendered.count('Caption:'), 2)
                self.assertFalse(list(self.cwd.iterdir()))

    @unittest.skipUnless(PLAYWRIGHT, 'requires approved local Playwright and Chrome')
    def test_cue_sheet_matches_real_reverse_seeks_and_queue_is_keyboard_accessible(self):
        sheet = json.loads(block('references.video.md', 'json', '"cues"'))
        self.assertEqual((sheet['fps'], sheet['frames']), (30, 180))
        self.assertEqual([row[0] for row in sheet['cues']], [0, 60, 120, 132])
        queue = self.render(block('compare', 'html', 'id="sqs-path"'))
        fixture = {'cues': sheet['cues'], 'queue': queue, 'scene': (KIT / 'examples/scene.html').read_text()}
        js = r'''
const assert = require('node:assert/strict');
const {cues,queue,scene} = JSON.parse(require('node:fs').readFileSync(0,'utf8'));
(async () => {
  const browser = await require(process.argv[1]).chromium.launch({channel:'chrome',chromiumSandbox:true});
  try {
    const page = await browser.newPage({offline:true, serviceWorkers:'block'});
    const requests=[];
    await page.route('**/*', r => { requests.push('blocked'); return r.abort() });
    for (const width of [320,1280]) {
      await page.setViewportSize({width, height:760});
      await page.setContent(queue);
      await page.evaluate(() => document.fonts.ready);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
      const [a,b] = await page.locator('figure').evaluateAll(xs=>xs.map(x=>x.getBoundingClientRect().toJSON()));
      assert.ok(width===320 ? b.top>=a.bottom : b.left>=a.right && a.top===b.top);
      const choices=page.getByRole('radio');
      assert.equal(await choices.count(),2);
      assert.equal(await page.locator(':checked').count(),0);
      await choices.first().focus(); await page.keyboard.press('Space'); await page.keyboard.press('ArrowDown');
      assert.ok(await choices.last().isChecked());
    }
    // A passive page's script-blocking CSP must not carry into the separately reviewed scene.
    const movie = await browser.newPage({offline:true, serviceWorkers:'block', viewport:{width:1280,height:720}});
    await movie.route('**/*', r => { requests.push('blocked'); return r.abort() });
    await movie.setContent(scene);
    const observed = f => movie.evaluate(async f => {
      await window.seek(f/30);
      const [a,b]=document.querySelectorAll('section');
      const cap=document.querySelector('footer');
      return [a.dataset.beat||'',a.dataset.was||'',b.dataset.beat||'',cap.textContent,
              document.querySelector('.diagram').checkVisibility({visibilityProperty:true}),cap.getBoundingClientRect().top];
    }, f);
    for (const f of [59,60,119,120,131,132,179,59]) {
      const cue=cues.filter(([start])=>start<=f).at(-1);
      assert.deepEqual(await observed(f), [...cue.slice(1),f>=60&&f<132,608]);
    }
    assert.deepEqual(requests,[]);
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});'''
        subprocess.run(['node', '-e', js, PLAYWRIGHT], cwd=self.cwd, env=self.env,
                       input=json.dumps(fixture), text=True, check=True, timeout=35)


if __name__ == '__main__':
    unittest.main()
