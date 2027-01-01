"""Exercise inventory-backed planning, delivery and loss detection in a private directory."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import tempfile
import unittest
from xml.etree import ElementTree as ET
from zipfile import ZipFile

import pack


KIT = pack.BASE / 'toolkit/visual'
PLAYWRIGHT = os.environ.get('MEGAPACK_TEST_PLAYWRIGHT')


def architecture():
    # A synthetic source with separate rationales, including an exception in the last section.
    inventory = []
    slides = [{'layout': 'statement', 'title': 'Bound the work at every stage', 'items': ['A1']}]
    for index, stage in enumerate(('Ingress', 'Parsing', 'Routing', 'Storage', 'Delivery', 'Recovery', 'Audit')):
        section = chr(65 + index)
        decisions = [(f'Cap {stage} batches at {12 + index}.', 'Bound memory.'),
                     (f'Retry {stage} once.', 'Prevent retry storms.'),
                     (f'Time {stage} requests.', 'Locate slow steps.'),
                     (f'Omit {stage} payloads.', 'Except for <redacted> samples.' if index == 6 else 'Keep data private.')]
        for j, (decision, reason) in enumerate(decisions, 1):
            inventory.append({'id': section + str(j), 'source': f'design.md:{len(inventory) + 1}',
                              'decision': decision, 'reason': reason})
        slides.extend([
            {'title': f'{stage} uses bounded batches', 'layout': 'split', 'items': [section + '1'],
             'figure': {'max': 20, 'bars': [{'label': 'Limit', 'value': 12 + index}],
                        'caption': f'Maximum records per {stage} batch.'}},
            {'title': f'{stage} stops after two attempts', 'items': [section + '2']},
            {'title': f'{stage} logs timing without raw content', 'items': [section + '3', section + '4']},
        ])
    slides.append({'layout': 'statement', 'title': 'Review the exception before sharing samples', 'items': ['G4']})
    return {'title': 'Service limits', 'inventory': inventory, 'slides': slides}


class VisualAcceptance(unittest.TestCase):
    def setUp(self):
        private = tempfile.TemporaryDirectory()
        self.addCleanup(private.cleanup)
        self.cwd = Path(private.name)
        self.env = dict(HOME=private.name, TMPDIR=private.name, PATH=os.environ['PATH'])

    def tool(self, command, *args, data, error=None):
        result = subprocess.run([sys.executable, '-IB', KIT / command, *args], input=data, text=True,
                                capture_output=True, env=self.env, cwd=self.cwd, timeout=10)
        if error:
            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(result.stdout, '')
            self.assertNotIn('Traceback', result.stderr)
            self.assertRegex(result.stderr, error)
        else:
            self.assertEqual(result.returncode, 0, result.stderr)
        return result.stdout

    def test_storyboard_then_render_preserves_every_decision_and_reason(self):
        spec = architecture()
        data = json.dumps(spec)
        board = json.loads(self.tool('start.py', 'deck', '--storyboard', data=data))
        self.assertEqual(list(self.cwd.iterdir()), [])
        self.assertEqual(len(board['slides']), 23)
        self.assertEqual(len(board['inventory']), 28)
        # Derive destinations independently of the slide lists, including repeated evidence.
        for i, item in enumerate(spec['inventory']):
            destinations = [1, 2] if i == 0 else [22, 23] if i == 27 else [2 + i // 4 * 3 + min(i % 4, 2)]
            self.assertEqual(board['inventory'][i], {**item, 'slides': destinations})

        source = self.tool('start.py', 'deck', data=data)
        rendered = self.tool('render.py', '-', data=source)
        slides = ET.fromstring(re.search(r'<main>.*?</main>', rendered, re.S)[0]).findall('section')
        self.assertEqual(len(slides), 23)
        self.tool('deck.py', '--figures', 'limits.pptx', data=source)
        with ZipFile(self.cwd / 'limits.pptx') as archive:
            for number, slide in enumerate(slides, 1):
                heading = spec['slides'][number - 1]['title']
                layout = spec['slides'][number - 1].get('layout', 'standard')
                planned = board['slides'][number - 1]
                self.assertEqual((planned['number'], planned['title'], planned['layout']), (number, heading, layout))
                self.assertEqual(slide[0].text, heading)
                self.assertEqual(slide.get('class'), 'slide' if layout == 'standard' else f'slide {layout}')
                mapped = [row for row in board['inventory'] if number in row['slides']]
                self.assertEqual(planned['items'], [row['id'] for row in mapped])
                visible = [' '.join(''.join(p.itertext()).split()) for p in slide.findall('.//p')]
                expected = [f"{row['decision']} {row['reason']} {row['source']}" for row in mapped]
                self.assertEqual(visible, expected)
                native = ET.fromstring(archive.read(f'ppt/slides/slide{number}.xml'))
                words = [el.text for el in native.findall('.//{*}t')]
                self.assertEqual(words[:1 + len(expected)], [heading, *expected])
                if layout == 'split':
                    self.assertEqual(slide.find('.//meter').get('value'), str(12 + (number - 2) // 3))
                    self.assertEqual(planned['caption'], slide.findtext('.//figcaption'))

    def test_unmapped_items_fail_before_output_and_a_split_reindexes_the_story(self):
        spec = architecture()
        # Still 23 slides, still 28 rows. Lose just B4 and D4, not the headings or figures.
        spec['slides'][6]['items'].remove('B4')
        spec['slides'][12]['items'].remove('D4')
        for args in [('--storyboard',), ('--source', 'missing.src.html')]:
            self.tool('start.py', 'deck', *args, data=json.dumps(spec), error='unmapped.*B4.*D4')
        self.assertFalse(list(self.cwd.iterdir()))
        spec['slides'][12]['items'].append('D4')
        spec['slides'].insert(7, {'title': 'Parsing strips raw payloads', 'items': ['B4']})
        data = json.dumps(spec)
        board = json.loads(self.tool('start.py', 'deck', '--storyboard', data=data))
        self.assertEqual(len(board['slides']), 24)
        dest = {row['id']: row['slides'] for row in board['inventory']}
        self.assertEqual((dest['B4'], dest['C1'], dest['D4'], dest['G4']), ([8], [9], [14], [23, 24]))
        page = self.tool('render.py', '-', data=self.tool('start.py', 'deck', data=data))
        slides = ET.fromstring(re.search(r'<main>.*?</main>', page, re.S)[0]).findall('section')
        self.assertEqual(len(slides), 24)
        self.assertEqual([i for i, slide in enumerate(slides, 1) if 'Omit Parsing payloads.' in ''.join(slide.itertext())], [8])

    def test_unknown_or_duplicate_links_and_ambiguous_headings_fail_closed(self):
        spec = architecture()
        for group, patch, reason in [
            ('inventory', {'id': 'G1'}, 'duplicate'), ('inventory', {'source': ' '}, 'source'),
            ('inventory', {'reason': ''}, 'reason'), ('slides', {'items': ['unknown']}, 'unknown'),
            ('slides', {'items': ['A1', 'A1']}, 'duplicate'), ('slides', {'items': [{}]}, 'item'),
            ('slides', {'items': []}, 'items'), ('slides', {'title': 'Use limits?'}, 'heading'),
            ('slides', {'title': '  INGRESS  uses bounded batches '}, 'heading'),
        ]:
            with self.subTest(patch=patch):
                bad = deepcopy(spec)
                bad[group][0].update(patch)
                self.tool('start.py', 'deck', '--source', 'bad.src.html', data=json.dumps(bad), error=reason)
        self.tool('start.py', 'deck', '--storyboard', data=json.dumps({'title': 'No source', 'slides': [{'title': 'A'}]}),
                  error='inventory')
        self.tool('start.py', 'deck', '--storyboard', '--source', 'bad.src.html', data=json.dumps(spec), error='argument')
        self.assertFalse(list(self.cwd.iterdir()))

    @unittest.skipUnless(PLAYWRIGHT, 'requires approved local Playwright and Chrome')
    def test_inventory_text_is_visible_in_each_layout_at_phone_and_desktop_widths(self):
        spec = architecture()
        source = self.tool('start.py', 'deck', data=json.dumps(spec))
        page = self.tool('render.py', '-', data=source)
        script = r'''
const assert = require('node:assert/strict');
const {page, spec} = JSON.parse(require('node:fs').readFileSync(0, 'utf8'));
(async () => {
  const browser = await require(process.argv[1]).chromium.launch({channel:'chrome', chromiumSandbox:true});
  try {
    const tab = await browser.newPage({offline:true, serviceWorkers:'block', javaScriptEnabled:false});
    const requests = [];
    await tab.route('**/*', r => {requests.push('blocked'); return r.abort()});
    for (const width of [320, 1280]) {
      await tab.setViewportSize({width, height:760});
      await tab.setContent(page);
      await tab.evaluate(() => document.fonts.ready);
      const slides = tab.locator('section.slide');
      assert.equal(await slides.count(), spec.slides.length);
      const checkSlide = async i => {
        const slide = spec.slides[i];
        const el = slides.nth(i);
        await el.evaluate(node => node.scrollIntoView({block:'start'}));
        const visible = await el.innerText();
        for (const key of slide.items) {
          const row = spec.inventory.find(r => r.id === key);
          for (const field of ['decision','reason','source']) assert.ok(visible.includes(row[field]));
        }
        const clipped = await el.locator('h1,h2,p,figcaption').evaluateAll(nodes => {
          for (const node of nodes) {
            const walker = document.createTreeWalker(node, NodeFilter.SHOW_TEXT);
            for (let text = walker.nextNode(); text; text = walker.nextNode()) {
              if (!text.data.trim()) continue;
              const range = document.createRange();
              range.selectNodeContents(text);
              const lines = [...range.getClientRects()];
              let left = 0, top = 0, right = innerWidth, bottom = innerHeight;
              for (let a = text.parentElement; a; a = a.parentElement) {
                const css = getComputedStyle(a);
                const box = a.getBoundingClientRect();
                if (css.overflowX !== 'visible') {
                  left = Math.max(left, box.left + a.clientLeft);
                  right = Math.min(right, box.left + a.clientLeft + a.clientWidth);
                }
                if (css.overflowY !== 'visible') {
                  top = Math.max(top, box.top + a.clientTop);
                  bottom = Math.min(bottom, box.top + a.clientTop + a.clientHeight);
                }
              }
              // Client dimensions are rounded, while individual line boxes can be fractional.
              if (!lines.length || lines.some(r => !r.width || !r.height || r.left < left - 1 ||
                  r.right > right + 1 || r.top < top - 1 || r.bottom > bottom + 1)) return text.data;
            }
          }
          return null;
        });
        assert.equal(clipped, null, `slide ${i+1} at ${width}: clipped evidence: ${clipped}`);
        const boxes = await el.locator('h1,h2,p,figure').evaluateAll(nodes => nodes.map(n => n.getBoundingClientRect().toJSON()));
        for (const [index, box] of boxes.entries()) {
          assert.ok(box.width && box.height && box.top >= -1 && box.bottom <= 761 && box.left >= 0 && box.right <= width, `slide ${i+1} at ${width}`);
          for (const b of boxes.slice(0,index)) {
            assert.ok(b.right <= box.left || b.left >= box.right || b.bottom <= box.top || b.top >= box.bottom);
          }
        }
      };
      for (const i of spec.slides.keys()) await checkSlide(i);
      // Clip just the citation. The rest still fits, and innerText still includes the source.
      const paragraph = slides.first().locator('p');
      const original = await paragraph.evaluate((p, source) => {
        const text = p.textContent;
        const citation = document.createElement('span');
        citation.style.display = 'block';
        citation.textContent = source;
        p.replaceChildren(text.slice(0, -source.length), citation);
        p.style.overflow = 'hidden';
        p.style.height = `${citation.getBoundingClientRect().top - p.getBoundingClientRect().top}px`;
        return text;
      }, spec.inventory[0].source);
      await assert.rejects(checkSlide(0), /clipped evidence: design\.md:1\b/);
      await paragraph.evaluate((p, text) => { p.removeAttribute('style'); p.textContent = text; }, original);
      await checkSlide(0);
      assert.equal(await tab.evaluate(() => document.documentElement.scrollWidth), width);
    }
    assert.deepEqual(requests, []);
  } finally {await browser.close()}
})().catch(e => {console.error(e); process.exitCode=1});'''
        subprocess.run(['node', '-e', script, PLAYWRIGHT], input=json.dumps({'page': page, 'spec': spec}), text=True,
                       env=self.env, cwd=self.cwd, check=True, timeout=40)
