const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const { spawnSync } = require('node:child_process');

const visual = path.resolve(__dirname, '../toolkit/visual');
const example = name => fs.readFileSync(path.join(visual, 'examples', name), 'utf8');
const playwright = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const chrome = { skip: !playwright && 'requires explicitly approved local Playwright and Chrome' };

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'visual-contract-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const env = { HOME: cwd, TMPDIR: cwd, PATH: process.env.PATH };
  const run = (file, args, input = '', error) => {
    const cmd = file === '-c' ? file : path.join(visual, file);
    const p = spawnSync('python3', ['-IB', cmd, ...args], { cwd, input, env, encoding: 'utf8', timeout: 5000 });
    assert.ifError(p.error);
    assert.equal(p.status, error ? 1 : 0, p.stderr || p.stdout.slice(0, 100));
    if (error) {
      assert.match(p.stderr, error);
      assert.doesNotMatch(p.stderr, /Traceback/);
      assert.equal(p.stdout, '');
    }
    return p.stdout;
  };
  const read = name => fs.readFileSync(path.join(cwd, name), 'utf8');
  const start = (mode, data, error) => run('start.py', [mode], JSON.stringify(data), error);
  const render = (source, file = 'out.html') => { run('render.py', [file], source); return read(file); };
  return { cwd, env, read, run, start, render };
}

const page = { title: 'Budget', figure: { max: 5, bars: [{ label: 'Bars', value: 5 }], caption: 'deck.py:136' } };

// Exercise the excerpt returned for a single guide, without adjacent sections or external exporters.
function guide(run, alias) {
  return run('-c', [`import sys
sys.path.insert(0, sys.argv[1])
import pack
print(pack.playbook('visual:' + sys.argv[2], show=True)['content'])`, path.resolve(visual, '../../runtime'), alias]);
}

function fallback(run, alias) {
  const block = guide(run, alias).match(/```html\n(<!DOCTYPE html>[\s\S]*?<\/html>)\n```/i);
  assert.ok(block, `${alias} must include a complete saveable HTML document`);
  return block[1];
}

test('exact guide supplies editable native bars and complete silent cut notation', t => {
  const {run,cwd} = fixture(t);
  const body = guide(run, 'pptx');
  const match = body.match(/```html\n(<section class="slide">[^`]+January[^`]+)<\/section>\n```/);
  assert.ok(match,'missing editor example');
  run('deck.py',['--figures','months.pptx'],`<!doctype html><html><head><title>Months</title></head><body>${match[1]}</section></body></html>`);
  assert.ok(fs.statSync(path.join(cwd,'months.pptx')).size > 0);
  run('-c', [`import zipfile, xml.etree.ElementTree as ET
with zipfile.ZipFile('months.pptx') as z:
    slide = ET.fromstring(z.read('ppt/slides/slide1.xml'))
    shapes = {shape.find('.//{*}cNvPr').get('name'): shape for shape in slide.findall('.//{*}sp')}
    bars = [shapes['Bar 1'], shapes['Bar 2']]
    assert all(bar.find('.//{*}prstGeom').get('prst') == 'rect' for bar in bars)
    widths = [int(bar.find('.//{*}ext').get('cx')) for bar in bars]
    assert widths[0] == widths[1] * 2 > 0
    def middle(shape):
        transform = shape.find('.//{*}xfrm')
        return 2*int(transform.find('{*}off').get('y')) + int(transform.find('{*}ext').get('cy'))
    for n, (month, value) in enumerate([('January', '6'), ('February', '3')], 1):
        label, number = shapes[f'Category {n}'], shapes[f'Value {n}']
        assert ''.join(label.itertext()) == month and ''.join(number.itertext()) == value
        assert middle(label) == middle(number) == middle(bars[n-1])
    assert middle(bars[0]) < middle(bars[1])
    assert {'January', 'February'} <= {t.text for t in slide.findall('.//{*}t')}`]);
  assert.match(guide(run,'video'), /\[\["a.png",90\],\["b.png",90\]\]/);
});

test('phone decision keeps each choice on its own row and preserves local keyboard edits', chrome, async t => {
  const {run} = fixture(t);
  const html = guide(run,'generate-visual-plan').match(/```html\n(<fieldset><legend>R1\.[^`]+)\n```/)[1];
  assert.doesNotMatch(html, /<script|<form|url\(/i);
  const browser = await require(playwright).chromium.launch({channel:'chrome'});
  t.after(() => browser.close());
  const view = await browser.newPage({viewport:{width:320,height:520},javaScriptEnabled:false,offline:true});
  await view.setContent(html);
  const options = view.locator('input');
  const boxes = await options.evaluateAll(nodes => nodes.map(n => n.parentElement.getBoundingClientRect().toJSON()));
  assert.equal(boxes.length,2);
  assert.ok(boxes.every(b=>b.height>=44 && b.left>=0 && b.right<=320) && boxes[1].top>=boxes[0].bottom);
  await view.keyboard.press('Tab'); await view.keyboard.press('Space'); await view.keyboard.press('ArrowDown');
  assert.ok(await options.nth(1).isChecked());
  await view.keyboard.press('Tab'); await view.keyboard.type('Check retention start');
  assert.equal(await view.locator('textarea').inputValue(),'Check retention start');
});

test('color and type controls work without page scripts at phone and desktop sizes', chrome, async t => {
  const {run} = fixture(t);
  const html = fallback(run, 'references.themes.md');
  assert.doesNotMatch(html, /<script|@import|url\(/i);
  const browser = await require(playwright).chromium.launch({channel:'chrome'});
  t.after(() => browser.close());
  const view = await browser.newPage({javaScriptEnabled:false, offline:true});
  await view.setContent(html);
  for (const width of [320,1280]) {
    await view.setViewportSize({width,height:720});
    const theme=view.locator('#palette'), font=view.locator('#face');
    assert.equal(await theme.locator('option').count(),11);
    assert.equal(await font.locator('option').count(),5);
    for (const value of ['dracula','github-light']) {
      await theme.selectOption(value);
      assert.equal(await view.evaluate(() => getComputedStyle(document.body).backgroundColor === 'rgb(40, 42, 54)'),value==='dracula');
      assert.equal(await view.evaluate(() => document.documentElement.scrollWidth),width);
    }
    await font.selectOption('plex');
    assert.match(await view.evaluate(() => getComputedStyle(document.body).fontFamily),/IBM Plex Sans/);
    await view.emulateMedia({media:'print'}); assert.ok(await theme.isHidden());
    await view.emulateMedia({media:'screen'});
  }
});

for (const alias of ['references.slides.md', 'references.video.md']) {
  test(`${alias} delivers usable passive HTML even without an exporter`, t => {
    const { run, render } = fixture(t);
    const source = fallback(run, alias);
    assert.doesNotMatch(source, /<(?:script|style|link|iframe|audio|video)\b|\s(?:src|on\w+)=|href="(?!#)/i);
    const html = render(source);
    assert.equal(html.match(/<section class="slide"/g).length, 2);
    if (alias === 'references.slides.md') {
      assert.match(html, /<svg[^>]+aria-label=/);
      assert.match(html, /<figcaption>[^<]+<\/figcaption>/);
    } else {
      assert.equal(html.match(/<p>Caption: [^<]+<\/p>/g).length, 2);
    }
  });
}

test('worked revision in the plan guide renders the replacement without assuming an answer', t => {
  const { run, start, render } = fixture(t);
  const examples = [...guide(run, 'references.plans.md').matchAll(/```json\n([^`]+)\n```/g)].map(m => JSON.parse(m[1]));
  const edited = examples.find(e => e.claims?.[0]?.revision);
  assert.ok(edited, 'include a complete worked edit');
  const original = examples[0].claims[0], claim = edited.claims[0];
  assert.equal(claim.id, original.id);
  assert.equal(claim.revision.previous, original.proposal);
  assert.notEqual(claim.proposal, original.proposal);
  const source = start('plan', edited);
  assert.match(render(source), /Revision 2:/);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { [original.decision.id]: null });
});

test('the MCP handoff names a retrievable page procedure containing the complete example', t => {
  const { run } = fixture(t);
  const lookup = guide(run, 'mcp').match(/playbook_read\(\s*\{\s*"id"\s*:\s*"visual:([^"\n]+)"\s*\}\s*\)/);
  assert.ok(lookup, 'supply an exact playbook_read call');
  assert.equal(fallback(run, lookup[1]), fallback(run, 'visual-explainer.deliver'));
});

test('comparison handoff pairs citations before drawing and keeps a visible, unanswered choice', t => {
  const { run, render } = fixture(t);
  const source = fallback(run, 'compare');
  const html = render(source);
  assert.equal(source.match(/<figure>/g).length, 2);
  const facts = source.slice(0, source.indexOf('<figure>'));
  const tradeoffs = source.slice(source.lastIndexOf('</figure>'));
  const citations = block => [...block.matchAll(/<tr>(.*?)<\/tr>/gs)].filter(row => row[1].includes('<td>')).map(row => {
    const cells = [...row[1].matchAll(/<td>(.*?)<\/td>/gs)];
    assert.equal(cells.length, 2);
    return cells.map(cell => {
      const cite = cell[1].match(/<cite>([^<]+)<\/cite>/);
      assert.ok(cite, cell[1]);
      if (block === tradeoffs) assert.match(cell[1], />(OK|Warn|Risk)<\/span>/);
      return cite[1];
    });
  });
  assert.ok(citations(facts).length >= 2);
  assert.deepEqual(citations(tradeoffs), citations(facts));
  assert.equal(html.match(/type="radio"/g).length, 2);
  assert.equal(html.match(/· Suggested/g).length, 1);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { pick: null });
  const prior = JSON.parse(run('render.py', ['reply', 'pick=direct'], source));
  const fragment = guide(run, 'references.plans.md').match(/```html\n(<p>[^<]+<\/p>\n<ve-ask[^`]+)<\/ve-ask>\n```/);
  assert.ok(fragment, 'show the revised question and previous answer');
  const revised = source.replace(/<ve-ask[^>]*>.*?<\/ve-ask>/s, `${fragment[1]}</ve-ask>`);
  assert.equal(prior.pick, 'direct');
  assert.match(render(revised, 'next.html'), /Direct · Suggested/);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], revised)), { pick: null });
});

test('example inventory resolves to actual slide headings; the video handoff carries narration and captions', t => {
  const { run } = fixture(t);
  const guideText = guide(run, 'generate-slides');
  const deck = fallback(run, 'references.slides.md');
  const headings = [...deck.matchAll(/<section class="slide" id="([^"]+)"[^>]*><h[12]>([^<]+)<\/h[12]>/g)];
  assert.equal(headings.length, 2);
  for (const [, id, heading] of headings) {
    assert.ok(guideText.split('```html')[0].split('\n').some(line => line.startsWith('|') && line.includes(id) && line.includes(heading)), heading);
  }
  const film = fallback(run, 'references.video.md');
  const scenes = [...film.matchAll(/<section class="slide"[\s\S]*?<\/section>/g)];
  assert.equal(scenes.length, headings.length);
  for (const scene of scenes) {
    assert.match(scene[0], /<p>Narration: [^<]+<\/p>/);
    assert.match(scene[0], /<p>Caption: [^<]+<\/p>/);
  }
});

test('page delivery includes a complete offline source when neither renderer is available', t => {
  const { run, render } = fixture(t);
  const source = fallback(run, 'visual-explainer.deliver');
  assert.doesNotMatch(source, /<(?:script|style|link|ve-)|\s(?:src|on\w+)=/i);
  assert.match(render(source), /<figure>[\s\S]*<svg[^>]*aria-label=[\s\S]*<figcaption>[^<]+<\/figcaption>/);
});

test('HTML handoff on stdout is complete and subject to the same passive renderer checks', t => {
  const { cwd, run, start, render } = fixture(t);
  const sources = [fallback(run, 'references.slides.md'), fallback(run, 'references.video.md'),
    start('compare', JSON.parse(example('compare.json')))];
  for (const [i, source] of sources.entries()) {
    const html = run('render.py', ['-'], source);
    assert.equal(html, render(source, `check-${i}.html`));
    assert.match(html, /^<!DOCTYPE html>[\s\S]*Content-Security-Policy[\s\S]*<\/html>$/);
  }
  run('render.py', ['-'], sources[0].replace('<main>', '<main><script>run()</script>'), /unsupported/);
  run('render.py', ['-', 'pick=a'], sources[0], /expected|selection/i);
  assert.deepEqual(fs.readdirSync(cwd).sort(), ['check-0.html', 'check-1.html', 'check-2.html']);
});

function still(t) {
  const { cwd, env } = fixture(t);
  const capture = (frame, file, { trust = '1', extra = [], error, source = path.join(visual, 'examples/scene.html') } = {}) => {
    const p = spawnSync(process.execPath, [path.join(visual, 'animate.mjs'), source, file,
      '--playwright', playwright || path.join(cwd, 'playwright-core'), '--frames', '180', '--still', frame, ...extra],
      { cwd, env: { ...env, MEGAPACK_TRUST_PAGE: trust }, encoding: 'utf8', timeout: 30000 });
    assert.ifError(p.error);
    assert.equal(p.status, error ? 1 : 0, p.stderr);
    assert.ok(!fs.readdirSync(cwd).some(name => name.startsWith('.animate-')));
    if (error) return assert.match(p.stderr, error);
    assert.deepEqual(JSON.parse(p.stdout), { still: Number(frame), fps: 30, width: 1280, height: 720 });
    return fs.readFileSync(path.join(cwd, file));
  };
  return { cwd, capture };
}

test('still preview checks trust, frame range and destination before loading browser code', t => {
  const { cwd, capture } = still(t);
  capture('0', 'frame.png', { trust: '', error: /TRUST_PAGE/ });
  for (const frame of ['180', '0.1', 'NaN']) capture(frame, 'frame.png', { error: /frame index/ });
  capture('0', 'frame.mp4', { error: /local path/ });
  capture('0', 'frame.png', { extra: ['--audio', 'missing.wav'], error: /audio/i });
  assert.deepEqual(fs.readdirSync(cwd), []);
});

test('preview seeks to the requested frame, never encodes or replaces a still', chrome, t => {
  const { cwd, capture } = still(t);
  const before = capture('59', 'before.png'), reveal = capture('60', 'reveal.png');
  assert.equal(before.subarray(1, 4).toString(), 'PNG');
  assert.ok(!reveal.equals(before));
  capture('60', 'before.png', { error: /overwrite/ });
  assert.ok(fs.readFileSync(path.join(cwd, 'before.png')).equals(before));
  fs.writeFileSync(path.join(cwd, 'unstable.html'), '<!DOCTYPE html><body><script>let i=0;window.seek=s=>document.body.textContent=s ? ++i : 0</script>');
  capture('60', 'unstable.png', { source: 'unstable.html', error: /deterministic/i });
  assert.deepEqual(fs.readdirSync(cwd).sort(), ['before.png', 'reveal.png', 'unstable.html']);
});

test('optional source output is complete, exclusive, local and validated before creation', t => {
  const { run, start, cwd, read } = fixture(t);
  const save = (dest, spec, error) => run('start.py', ['page', '--source', dest], JSON.stringify(spec), error);
  save('page.src.html', page);
  const original = start('page', page);
  assert.equal(read('page.src.html'), original);
  save('page.src.html', { ...page, title: 'Different' }, /exist/i);
  fs.symlinkSync('page.src.html', path.join(cwd, 'link.src.html'));
  save('link.src.html', page, /exist/i);
  for (const bad of ['../escape.src.html', 'not-source.html', 'sub/out.src.html']) save(bad, page, /filename/);
  save('bad.src.html', {}, /field/);
  assert.equal(read('page.src.html'), original);
  assert.equal(fs.existsSync(path.join(cwd, 'bad.src.html')), false);
});

test('compare ties paired figures and status text to IDs, not object order, with no implicit pick', t => {
  const { run, start, render } = fixture(t);
  const spec = JSON.parse(example('compare.json'));
  const source = start('compare', spec);
  const html = render(source);
  assert.equal(html.match(/<figure>/g).length, 2);
  assert.ok(html.indexOf('Text only') < html.indexOf('Native shapes'));
  for (const s of ['OK', 'Warn', 'Risk', 'Unknown:', 'deck.py:27', 'Recommend: Native shapes', 'Reconsider if']) {
    assert.ok(html.includes(s), s);
  }
  assert.ok(html.indexOf('Recommend:') < html.indexOf('<fieldset'));
  assert.equal(html.match(/· Suggested/g).length, 1);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { export: null });
  start('compare', { ...spec, figures: { plain: spec.figures.plain } }, /figure/);
  start('compare', { ...spec, decision: undefined }, /suggested/);
  spec.rows[0].cells.plain.status = 'unsupported';
  start('compare', spec, /status/);
});

test('revisions keep the old value, change note and explicit answer distinct from approval', t => {
  const { run, start, render } = fixture(t);
  const spec = JSON.parse(example('revision.json'));
  const claim = spec.claims[0];
  const source = start('plan', spec);
  assert.match(source, /<ve-claim id="delivery" rev="2">/);
  assert.match(source, /<ve-revision v="2">/);
  const html = render(source);
  for (const s of [claim.proposal, claim.revision.previous, claim.revision.reason, 'Revision 2', 'Native shapes · Suggested']) {
    assert.ok(html.includes(s), s);
  }
  assert.doesNotMatch(html, /<input[^>]*checked|Text only · Suggested/);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { export: null });
  for (const answer of [null, 'missing', '✎ (was: plain)', '(not opened; default kept)']) {
    start('plan', { ...spec, claims: [{ ...claim, revision: { ...claim.revision, answer } }] }, /answer|suggested/);
  }
  for (const proposal of ['', '✎ (was: 30 days)', '(not opened; default kept)', claim.revision.previous]) {
    start('plan', { ...spec, claims: [{ ...claim, proposal }] }, /proposal|revision/);
  }
  claim.decision.suggested = 'plain';
  assert.match(start('plan', spec), /value="native" default=""/);
  claim.decision.suggested = null;
  start('plan', spec, /suggested/);
  delete claim.decision.suggested;
  claim.decision.multi = true;
  start('plan', spec, /answer|suggested/);
});

test('deck compositions export editable evidence; raw SVG stays in HTML, not a fake PPTX', t => {
  const { run, start, render, cwd } = fixture(t);
  const spec = JSON.parse(example('slides.json'));
  const source = start('deck', spec);
  const html = render(source);
  for (const kind of ['statement', 'split']) assert.ok(html.includes(`class="slide ${kind}"`));
  run('deck.py', ['--figures', 'native.pptx'], source);
  run('-c', [`import zipfile, xml.etree.ElementTree as ET
with zipfile.ZipFile('native.pptx') as z:
    s = ET.fromstring(z.read('ppt/slides/slide2.xml'))
    assert {'Bar 1', 'Bar 2', 'Caption'} <= {n.get('name') for n in s.findall('.//{*}cNvPr')}
    assert 'deck.py:108' in ''.join(s.itertext())`]);
  const passive = example('replay.src.html');
  const view = render(passive, 'replay.html');
  assert.match(view, /<svg[^>]+role="img"/);
  assert.match(view, /<figcaption>Illustrative/);
  run('deck.py', ['--figures', 'unsupported.pptx'], passive, /unsupported visual/);
  assert.equal(fs.existsSync(path.join(cwd, 'unsupported.pptx')), false);
  spec.slides[0].layout = 'split';
  start('deck', spec, /figure/);
});

async function withChrome(t, check) {
  assert.ok(path.isAbsolute(playwright) && ['playwright', 'playwright-core'].includes(path.basename(playwright)));
  const f = fixture(t);
  const browser = await require(playwright).chromium.launch({ channel: 'chrome', env: f.env });
  try {
    const page = await browser.newPage({ offline: true, serviceWorkers: 'block', reducedMotion: 'reduce' });
    const errors = [];
    page.on('pageerror', e => errors.push(e.message));
    await page.route('**/*', r => { errors.push('unexpected request'); return r.abort(); });
    await check(page, f);
    assert.deepEqual(errors, []);
  } finally { await browser.close(); }
}

test('the guide comparison keeps short column labels intact and shows outcomes without a renderer', chrome, t =>
  withChrome(t, async (page, { run, render }) => {
    const src = fallback(run, 'compare');
    for (const doc of [src, render(src)]) {
      await page.setContent(doc);
      for (const width of [320, 1280]) {
        await page.setViewportSize({ width, height: 760 });
        await page.evaluate(() => document.fonts.ready);
        const broken = await page.locator('th').evaluateAll(headings => headings.filter(h => {
          const range = document.createRange();
          range.selectNodeContents(h);
          return !/\s/.test(h.innerText) && range.getClientRects().length > 1;
        }).map(h => h.innerText));
        assert.deepEqual(broken, []);
        assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
        assert.deepEqual(new Set(await page.locator('td .chip:visible').allInnerTexts()), new Set(['OK', 'Warn', 'Risk']));
      }
    }
  }));

test('real paired diagrams stack on phones and align at desktop, without clipping', chrome, t =>
  withChrome(t, async (page, { start, render }) => {
    await page.setContent(render(start('compare', JSON.parse(example('compare.json')))));
    for (const width of [320, 1280]) {
      await page.setViewportSize({ width, height: 800 });
      await page.evaluate(() => document.fonts.ready);
      const [a, b] = await page.locator('figure').evaluateAll(figures => figures.map(f => f.getBoundingClientRect().toJSON()));
      assert.ok(width === 320 ? b.top >= a.bottom : b.left >= a.right && b.top === a.top);
      assert.equal(await page.locator('.ve-svg:visible').count(), width === 320 ? 0 : 2);
      assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    }
    // A stretched selectable code must not swallow clicks in the empty part of a label.
    await page.locator('fieldset label').last().click();
    assert.equal(await page.locator('input[value=native]').isChecked(), true);
  }));

test('slide navigation keeps every composition fully visible at fractional page padding', chrome, t =>
  withChrome(t, async (page, { start, render }) => {
    await page.setContent(render(start('deck', JSON.parse(example('slides.json')))));
    for (const [width, height] of [[320, 760], [390, 844], [1280, 600], [1440, 900]]) {
      await page.setViewportSize({ width, height });
      for (const slide of await page.locator('section.slide').all()) {
        await slide.evaluate(el => el.scrollIntoView({ block: 'start' }));
        const rect = await slide.boundingBox();
        assert.ok(rect.y >= 0 && rect.y + rect.height <= height, JSON.stringify(rect));
        assert.ok(await slide.evaluate(el => !el.nextElementSibling ||
          el.nextElementSibling.firstElementChild.getBoundingClientRect().top >= innerHeight), 'next heading peeks into slide');
      }
    }
  }));

test('replay labels and line remain readable on a 320px phone', chrome, t =>
  withChrome(t, async (page, { render }) => {
    await page.setViewportSize({ width: 320, height: 760 });
    await page.setContent(render(example('replay.src.html')));
    const sizes = await page.locator('svg text,svg line').evaluateAll(nodes => nodes.map(node => {
      const style = getComputedStyle(node);
      return parseFloat(node.localName === 'line' ? style.strokeWidth : style.fontSize) * node.getScreenCTM().d;
    }));
    assert.ok(sizes.length === 3 && sizes[0] >= 2 && sizes.slice(1).every(size => size >= 18), JSON.stringify(sizes));
  }));

test('offline scene reveals on beat two, tracks outgoing state and can seek backwards', chrome, t =>
  withChrome(t, async page => {
    await page.setViewportSize({ width: 1280, height: 720 });
    await page.setContent(example('scene.html'));
    const seek = at => page.evaluate(async seconds => {
      await window.seek(seconds);
      const first = document.querySelector('section');
      const diagram = document.querySelector('.diagram');
      return [first.dataset.beat || '', first.dataset.was || '', diagram.checkVisibility({ visibilityProperty: true })];
    }, at);
    assert.deepEqual(await seek(0), ['1', '', false]);
    const before = await page.screenshot();
    assert.deepEqual(await seek(2), ['1 2', '', true]);
    assert.deepEqual(await seek(4.1), ['', '1 2', true]);
    await seek(4.2);
    const diagram = await page.locator('.diagram').boundingBox();
    const incoming = await page.locator('h2').boundingBox();
    assert.ok(diagram.y + diagram.height < incoming.y, 'outgoing diagram must clear the incoming title');
    assert.deepEqual(await seek(5), ['', '', false]);
    assert.deepEqual(await seek(0), ['1', '', false]);
    assert.ok(before.equals(await page.screenshot()));
  }));
