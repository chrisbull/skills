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
  assert.ok(block, `${alias} must include a complete saveable HTML deck`);
  return block[1];
}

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
