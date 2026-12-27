"""Exercise only the examples available in an exact visual read, with private offline outputs."""
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET

import pack


KIT = pack.BASE / 'toolkit/visual'
PLAYWRIGHT = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')


def guide(alias):
    return pack.playbook('visual:' + alias, show=True)['content']


def example(alias, start='<!DOCTYPE html>'):
    for html in re.findall(r'```html\n(.*?)\n```', guide(alias), re.S):
        if html.startswith(start):
            if start == '<!DOCTYPE html>':
                return html
            return f'<!DOCTYPE html><html><head><title>Fixture</title></head><body><main>{html}</main></body></html>'
    raise AssertionError(f'{alias}: no local example starting with {start}')


class VisualDelivery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory(dir=pack.BASE.parents[1])
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.env = dict(HOME=tmp.name, TMPDIR=tmp.name, PATH=os.environ['PATH'])

    def tool(self, source, *args, script='render.py', error=None):
        proc = subprocess.run([sys.executable, '-IB', KIT / script, *args], cwd=self.folder,
                              env=self.env, input=source, capture_output=True, text=True, timeout=10)
        if error:
            self.assertNotEqual(proc.returncode, 0)
            self.assertRegex(proc.stderr, error)
            self.assertFalse(proc.stdout)
        else:
            self.assertEqual(proc.returncode, 0, proc.stderr)
        return proc.stdout

    def test_recap_evidence_survives_render_and_churn_does_not_decide_risk(self):
        src = example('project-recap', '<section')
        page = self.tool(src, '-')
        refs = set(re.findall(r'href="#([^"]+)"', page))
        self.assertGreaterEqual(len(refs), 3)
        for ref in refs:
            self.assertEqual(page.count(f'id="{ref}"'), 1)
        self.assertIn('git status', page)
        self.assertIn('git log', page)
        self.assertIn('brief', page.lower())
        self.assertRegex(page, r'Queue<meter max="2" value="2"')
        self.assertRegex(page, r'Lexer[^<]*hot[^<]*<meter max="2" value="1"')
        self.tool(re.sub('<figcaption>.*?</figcaption>', '', src, flags=re.S), 'bad.html', error='missing figure caption')
        self.assertFalse((self.folder / 'bad.html').exists())

    def test_compare_keeps_each_criterion_with_both_citations_and_consequences(self):
        src = example('compare')
        html = self.tool(src, '-')
        pairs = []
        for table in re.findall('<table>.*?</table>', html, re.S):
            tree = ET.fromstring(table)
            labels = [node.text for node in tree.findall('./thead/tr/th[@scope="col"]')]
            self.assertEqual(labels, ['Review', 'Direct'])
            rows = {}
            for group in tree.findall('tbody'):
                label = group.find('./tr/th[@scope="rowgroup"]')
                self.assertIsNotNone(label)
                cells = group.findall('./tr/td')
                self.assertEqual(len(cells), 2)
                rows[label.text] = [c.findtext('cite') for c in cells]
                if pairs:
                    for cell in cells:
                        self.assertIn(cell.findtext('span'), ('OK', 'Warn', 'Risk'))
            pairs.append(rows)
        self.assertEqual(pairs, [{'Approval': ['A1', 'B1'], 'Staffing': ['A2', 'B2']}] * 2)
        self.assertEqual(json.loads(self.tool(src, 'reply')), {'pick': None})
        self.tool(src, 'reply', 'pick=direct', 'pick=review', error='multiple answers')

    def test_revision_preserves_the_old_decision_but_does_not_cast_a_new_vote(self):
        src = example('references.plans.md', '<ve-claim')
        html = self.tool(src, '-')
        self.assertRegex(html, r'<article [^>]*rev="2"')
        self.assertEqual(html.count('<aside v="2">'), 1)
        self.assertIn('notice=digest', html.split('</aside>')[0])
        self.assertRegex(html, r'value="digest"[^>]*><span>[^<]*Suggested')
        self.assertNotIn(' checked', html)
        self.assertEqual(json.loads(self.tool(src, 'reply')), {'notice': None})
        self.assertEqual(json.loads(self.tool(src, 'reply', 'notice=each')), {'notice': 'each'})
        self.tool(src, 'reply', 'notice=retired', error='unknown answer')

    def test_slide_inventory_round_trips_including_caption_only_evidence(self):
        plan = guide('generate-slides').split('```html')[0]
        facts = {key: set(re.findall(r'\d+', dest)) for key, dest in
                 re.findall(r'^\| (D\d+) \| [^|]+ \| ([\d, ]+) \|$', plan, re.M)}
        self.assertEqual(set(facts), {'D1', 'D2', 'D3', 'D4'})
        deck = example('references.slides.md')
        storyboard = re.findall(r'^\| (\d+) / (\w+) \| ([^|]+) \| ([^|]+) \|', plan, re.M)

        def observed(source):
            html = self.tool(source, '-')
            slides = re.findall(r'<section class="slide"[^>]*>.*?</section>', html, re.S)
            self.assertEqual(len(slides), len(storyboard))
            found = {}
            for number, section in enumerate(slides, 1):
                slide = ET.fromstring(section)
                n, anchor, _, heading = storyboard[number - 1]
                self.assertEqual((str(number), slide.get('id'), slide[0].text), (n, anchor, heading))
                # Read the displayed evidence, not the IDs in either planning table or SVG metadata.
                text = ' '.join(''.join(el.itertext()) for el in slide.iter()
                                if el.tag in ('h1', 'h2', 'p', 'figcaption')).lower()
                evidence = {
                    'D1': slide.find('.//svg/circle') is not None,
                    'D2': any(r.get('width') and r.get('width') == r.get('height')
                              for r in slide.findall('.//svg/rect')),
                    'D3': re.search(r'\bconnect(?:ed|s|ion)\b', text),
                    'D4': 'does not specify a direction' in text or 'neither end has an arrowhead' in text,
                }
                for key, present in evidence.items():
                    if present:
                        found.setdefault(key, set()).add(str(number))
            return found

        self.assertEqual(observed(deck), facts)
        for n, _, ids, _ in storyboard:
            self.assertEqual(set(ids.split(', ')), {key for key, slides in facts.items() if n in slides})
        # Keep a valid caption and both tables intact; only the first slide loses the caveat.
        missing = deck.replace('; it does not specify a direction.</figcaption>', '.</figcaption>')
        self.assertNotEqual(missing, deck)
        self.assertEqual(observed(missing), {**facts, 'D4': {'2'}})

    def test_html_fallback_survives_unsupported_native_export(self):
        deck = example('references.slides.md')
        self.tool(deck, 'deck.html')
        self.tool(deck, '--figures', 'deck.pptx', script='deck.py', error='unsupported visual')
        self.assertFalse((self.folder / 'deck.pptx').exists())
        html = (self.folder / 'deck.html').read_text()
        self.assertIn('<svg role="img"', html)
        self.assertIn(re.search('<figcaption>.*?</figcaption>', deck)[0], html)
        self.assertIn('href="#review"', html)

    @unittest.skipUnless(PLAYWRIGHT, 'requires approved local Playwright and Chrome')
    def test_offline_source_and_rendered_decisions_work_at_both_widths(self):
        source = example('visual-explainer.deliver')
        self.tool(source, '-')  # Validate the passive markup, but open the unrendered source below.
        pages = [source, self.tool(example('project-recap', '<section'), '-'),
                 self.tool(example('compare'), '-'), self.tool(example('references.plans.md', '<ve-claim'), '-')]
        script = r'''
const assert = require('node:assert/strict');
const pages = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
(async () => {
  const browser = await require(process.argv[1]).chromium.launch({channel:'chrome'});
  try {
    const page = await browser.newPage({offline:true, serviceWorkers:'block', javaScriptEnabled:false});
    const overflow = () => page.evaluate(() => document.documentElement.scrollWidth > innerWidth);
    for (const width of [320, 1280]) {
      await page.setViewportSize({width, height:760});
      for (const [index, html] of pages.entries()) {
        await page.setContent(html);
        await page.evaluate(() => document.fonts.ready);
        assert.equal(await overflow(), false, `page ${index} at ${width}`);
        if (index === 0) assert.ok(await page.getByRole('img').isVisible());
        if (index < 2) continue;
        const group = page.getByRole('group', {name: /.+/});
        const radios = group.getByRole('radio', {name: /.+/});
        assert.equal(await radios.count(), 2);
        assert.equal(await group.locator(':checked').count(), 0);
        await page.keyboard.press('Tab');
        await page.keyboard.press('Space');
        await page.keyboard.press('ArrowDown');
        assert.ok(await radios.nth(1).isChecked());
      }
    }
    await page.setContent('<div style="width:1600px">Too wide</div>');
    assert.ok(await overflow());
  } finally { await browser.close(); }
})().catch(error => { console.error(error); process.exitCode = 1; });'''
        subprocess.run(['node', '-e', script, PLAYWRIGHT], cwd=self.folder, env=self.env,
                       input=json.dumps(pages), text=True, check=True, timeout=35)

    @unittest.skipUnless(PLAYWRIGHT, 'requires approved local Playwright and Chrome')
    def test_scene_seeks_are_repeatable_and_a_static_deck_is_not_a_movie(self):
        self.env['MEGAPACK_TRUST_PAGE'] = '1'
        def still(page, output, frame):
            return subprocess.run(['node', KIT / 'animate.mjs', page, output, '--frames', '180',
                                   '--still', str(frame), '--playwright', PLAYWRIGHT], cwd=self.folder,
                                  env=self.env, capture_output=True, text=True, timeout=35)
        deck = self.folder / 'story.html'
        self.tool(example('references.video.md'), deck.name)
        result = still(deck, 'bad.png', 60)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn('window.seek', result.stderr)
        self.assertFalse((self.folder / 'bad.png').exists())
        frames = []
        for index, frame in enumerate((59, 60, 59)):
            output = f'seek-{index}-{frame}.png'
            result = still(KIT / 'examples/scene.html', output, frame)
            self.assertEqual(result.returncode, 0, result.stderr)
            frames.append((self.folder / output).read_bytes())
        self.assertNotEqual(frames[0], frames[1], 'the reveal must change the image')
        self.assertEqual(frames[0], frames[2], 'returning to frame 59 must restore the original pixels')
        self.assertFalse(list(self.folder.glob('*.mp4')))


if __name__ == '__main__':
    unittest.main()
