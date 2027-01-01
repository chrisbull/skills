// Exercise the installed helpers with no source checkout, package manager or network.
const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'pack-visual-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const run = (script, args, input = '', success = true) => {
    const child = spawnSync('python3', ['-IB', script, ...args], {
      cwd, input, encoding: 'utf8', env: { PATH: process.env.PATH, HOME: cwd }, timeout: 5000,
    });
    assert.equal(child.error, undefined);
    assert.equal(child.status, success ? 0 : 1, child.stderr || child.stdout);
    return success ? child.stdout : child.stderr;
  };
  const tool = (name, ...args) => run(path.resolve(__dirname, '../toolkit', name), ...args);
  return { cwd, run, tool };
}

const source = `<!DOCTYPE html><html data-register="paper"><head><title>Wait time</title>
<link rel="stylesheet" href="kit.css" data-ve-kit></head><body><main><section class="slide">
<h1>Cache &amp; queue</h1><p>One &lt; two. See <a href="#latency"></a></p>
<figure id="latency"><ve-flow label="Read path"><ve-node id="a" at="0 0">App</ve-node>
<ve-node id="b" at="1 0" key>Cache</ve-node><ve-edge from="a" to="b" label="read"/></ve-flow>
<figcaption><span class="fig-n"></span> Fast reads</figcaption></figure></section>
<section class="slide"><h2>Time saved</h2><ul><li>7 ms</li></ul><table><tr><td>cold</td><td>8</td></tr></table>
<ve-bars max="8" unit="ms"><ve-bar value="1">warm</ve-bar></ve-bars></section></main></body></html>`;

test('offline renderer expands flows, figure references and bars; no clobber', t => {
  const { cwd, tool } = fixture(t);
  const html = path.join(cwd, 'page.html');
  tool('visual/render.py', ['page.html'], source);
  const result = fs.readFileSync(html, 'utf8');
  assert.match(result, /<svg[^>]+aria-label="Read path"/);
  assert.match(result, /class="flow-compact"/);
  assert.match(result, /App → Cache: read/);
  assert.match(result, /@container .*470px/);
  assert.equal((result.match(/ id="a"/g) || []).length, 1);
  assert.match(result, /marker-end="url\(#ve-ah\)"/);
  assert.match(result, /<a href="#latency">Fig\. 1<\/a>/);
  assert.match(result, /<meter[^>]*value="1"/);
  assert.doesNotMatch(result, /<ve-|<script|kit\.css/);
  assert.match(result, /default-src 'none'/);
  assert.match(tool('visual/render.py', ['page.html'], source, false), /exists/i);
  assert.equal(fs.readFileSync(html, 'utf8'), result);
  const link = path.join(cwd, 'link.html');
  fs.symlinkSync(html, link);
  assert.match(tool('visual/render.py', ['link.html'], source, false), /exists/i);
  assert.equal(fs.readFileSync(html, 'utf8'), result);
});

test('bad or active page input fails before creating an output', t => {
  const { cwd, tool } = fixture(t);
  for (const bad of ['<script>bad()</script>', '<img src="https://invalid.test/">', '<p onclick="bad()">x</p>',
    '<a href="javascript:bad()">X</a>', '<ve-code src="outside"></ve-code>', '<figure>Missing caption</figure>',
    '<p></div>', '<ve-unknown/>', '<ve-waffle value="120"/>']) {
    assert.match(tool('visual/render.py', ['bad.html'], source.replace('</main>', bad + '</main>'), false), /line \d+/i);
    assert.equal(fs.existsSync(path.join(cwd, 'bad.html')), false);
  }
  assert.match(tool('visual/render.py', ['bad.html'], source.replace('to="b"', 'to="c"'), false), /edge/i);
  assert.match(tool('visual/render.py', ['../bad.html'], source, false), /filename/i);
});

test('PPTX is an editable two-slide package; internal relationships resolve and figures are excluded', t => {
  const { tool, run } = fixture(t);
  tool('visual/render.py', ['deck.pptx'], source);
  run('-c', [`import zipfile, posixpath, xml.etree.ElementTree as E
with zipfile.ZipFile('deck.pptx') as z:
    assert not z.testzip()
    files = {k:E.fromstring(z.read(k)) for k in z.namelist()}
    for k, root in files.items():
        if k.endswith('.rels'):
            for rel in root:
                assert posixpath.normpath(posixpath.join(posixpath.dirname(posixpath.dirname(k)),rel.attrib['Target'])) in files
    assert len(files['ppt/presentation.xml'].findall('.//{*}sldId')) == 2
    texts = [' '.join(files['ppt/slides/slide%d.xml'%i].itertext()) for i in (1,2)]
    assert 'Cache & queue' in texts[0] and 'One < two' in texts[0] and 'Fast reads' not in texts[0]
    assert '7 ms' in texts[1] and 'cold' in texts[1] and '8' in texts[1]`]);
  assert.match(tool('visual/render.py', ['bad.pptx'], '<h1>No slides</h1>', false), /slide/i);
});

test('reject repeated-unit and label expansion before construction, including across charts', t => {
  const { tool, run, cwd } = fixture(t);
  for (const bad of [source.replace('unit="ms"', `unit="${'m'.repeat(17)}"`),
    source.replace('>warm<', `>${'X'.repeat(81)}<`)]) {
    assert.match(tool('visual/render.py', ['bad.html'], bad, false), /unit|label/i);
    assert.equal(fs.existsSync(path.join(cwd, 'bad.html')), false);
  }
  // Use a one-row budget instead of generating a large test document.
  const tiny = source.replace('</main>', '<ve-waffle value="40" note="cache"/></main>');
  const check = `import sys
sys.path.insert(0, sys.argv[1])
import render
render.MAX_METERS = 1
s = render.Source()
try:
    render.page(s.parse(sys.stdin.read()), s.lines)
except ValueError as exc:
    assert 'budget' in str(exc)
else:
    raise AssertionError('cumulative meter budget not enforced')`;
  run('-c', [check, path.resolve(__dirname, '../toolkit/visual')], tiny);
});

test('renderer owns the head and refuses content before CSP or external CSS', t => {
  const { tool, cwd } = fixture(t);
  for (const bad of ['<html><body><style>@import "https://example.invalid/";</style></body><head><title>A</title></head></html>',
    '<html><body></body><head><title>A</title></head></html>', source.replace('<head>', 'before<head>'),
    source.replace('<head>', '<head><style>@import "https://example.invalid/";</style>'),
    source.replace('<body>', '<body style="background:url(https://example.invalid/)">'),
    source.replace('<head>', '<head><title>1</title></head><head>')]) {
    tool('visual/render.py', ['bad.html'], bad, false);
    assert.equal(fs.existsSync(path.join(cwd, 'bad.html')), false);
  }
  tool('visual/render.py', ['ok.html'], source);
  const html = fs.readFileSync(path.join(cwd, 'ok.html'), 'utf8');
  assert.ok(html.indexOf('Content-Security-Policy') < html.indexOf('<title>'));
});

test('PPTX rejects XML-invalid text and omits nested visual subtrees but keeps tails', t => {
  const { tool, cwd, run } = fixture(t);
  for (const ch of ['\ufffe', '\uffff']) {
    assert.match(tool('visual/render.py', ['bad.pptx'], source.replace('Cache', 'C' + ch + 'ache'), false), /character/i);
    assert.equal(fs.existsSync(path.join(cwd, 'bad.pptx')), false);
  }
  const doc = `<section class="slide"><h1>Results</h1><ul><li>one<figure><figcaption>hidden</figcaption></figure>two</li></ul>
  <table><tr><td>three<svg><text>hidden</text></svg>four</td></tr></table>
  <blockquote>five<nav>hidden</nav>six</blockquote></section>
  <figure><section class="slide"><h1>hidden slide</h1></section></figure>`;
  tool('visual/render.py', ['nested.pptx'], doc);
  run('-c', [`import zipfile, xml.etree.ElementTree as E
with zipfile.ZipFile('nested.pptx') as z:
    assert 'ppt/slides/slide2.xml' not in z.namelist()
    text = ' '.join(E.fromstring(z.read('ppt/slides/slide1.xml')).itertext())
    assert 'hidden' not in text and all(part in text for part in ('onetwo','threefour','fivesix')), text`]);
});

const interactive = source.replace('<ve-flow ', '<ve-flow start="a" ').replace('at="1 0" key', 'at="1 0" key terminal')
  .replace('</main>', `<ve-ask id="ttl" q="Lifetime?"><ve-opt value="60">60 s</ve-opt><ve-opt value="300" default>5 min</ve-opt></ve-ask>
  <ve-ask id="scope" q="Include?" multi><ve-opt value="read">Read</ve-opt><ve-opt value="write">Write</ve-opt></ve-ask></main>`);

test('reject a single CSS escape in SVG paint references', t => {
  const { tool, cwd } = fixture(t);
  const svg = String.raw`<svg><rect fill="u\72l(https://example.invalid/image.svg#x)"/></svg>`;
  assert.match(tool('visual/render.py', ['paint.html'], source.replace('</main>', svg + '</main>'), false), /external CSS/);
  assert.equal(fs.existsSync(path.join(cwd, 'paint.html')), false);
});

test('reject nested PPTX slides even across intermediate containers', t => {
  const { tool, cwd } = fixture(t);
  const nested = '<section class="slide"><h1>First</h1><div><section class="slide"><h1>Second</h1></section></div></section>';
  assert.match(tool('visual/render.py', ['nested.pptx'], nested, false), /nested slide/i);
  assert.equal(fs.existsSync(path.join(cwd, 'nested.pptx')), false);
});

test('reject indistinguishable event names after collapsing whitespace', t => {
  const { tool, cwd } = fixture(t);
  const ambiguous = interactive.replace('label="read"/>', 'label="Save now"/>' +
    '<ve-node id="c" at="2 0" terminal>Cache</ve-node><ve-edge from="a" to="c" label="Save  now"/>');
  assert.match(tool('visual/render.py', ['ambiguous.html'], ambiguous, false), /duplicate state event/);
  assert.equal(fs.existsSync(path.join(cwd, 'ambiguous.html')), false);
});

test('explicit state steps and questions use native local controls, never scripts or automatic answers', t => {
  const { tool, cwd } = fixture(t);
  tool('visual/render.py', ['flow.html'], interactive);
  const page = fs.readFileSync(path.join(cwd, 'flow.html'), 'utf8');
  assert.match(page, /href="#mp-state-b"/);
  assert.match(page, /type="radio"/);
  assert.match(page, /type="checkbox"/);
  assert.match(page, /Suggested/);
  assert.doesNotMatch(page, /<script|<form|\bchecked\b|\sonclick=/);
  assert.deepEqual(JSON.parse(tool('visual/render.py', ['reply'], interactive)), {ttl:null, scope:[]});
  assert.deepEqual(JSON.parse(tool('visual/render.py', ['reply','ttl=60','scope=read','scope=write'], interactive)),
    {ttl:'60', scope:['read','write']});
  for (const args of [['bad=1'], ['ttl=bad'], ['ttl=60','ttl=300'], ['scope=read','scope=read']]) {
    assert.match(tool('visual/render.py', ['reply', ...args], interactive, false), /answer/i);
  }
  for (const bad of [interactive.replace(' terminal', ''), interactive.replace('start="a"', 'start="b"'),
    interactive.replace('value="60"', 'value="300"'), interactive.replace('label="read"', 'label=""')]) {
    tool('visual/render.py', ['invalid.html'], bad, false);
    assert.equal(fs.existsSync(path.join(cwd, 'invalid.html')), false);
  }
});

test('matrix plans need no browser and capture requires a trusted local page', t => {
  const {cwd} = fixture(t);
  const script = path.resolve(__dirname, '../toolkit/visual/shots.mjs');
  const cli = (...args) => spawnSync(process.execPath, [script, ...args], {
    cwd, encoding: 'utf8', env: { HOME: cwd, PATH: process.env.PATH }, timeout: 4000,
  });
  for (const [matrix, length] of [['quick', 2], ['phone', 6], ['standard', 6], ['all', 15], ['all-rotate', 15]]) {
    const plan = cli('--plan', matrix);
    assert.equal(plan.status, 0, plan.stderr);
    const {sizes, rotate} = JSON.parse(plan.stdout);
    assert.equal(new Set(sizes).size, length);
    assert.equal(rotate, matrix === 'all-rotate');
    if (rotate) assert.ok(sizes.includes('390x844') && sizes.includes('844x390'));
  }
  const preview = cli('--plan', 'pilot', '--label', 'pass-1');
  assert.equal(preview.status, 0, preview.stderr);
  assert.deepEqual(JSON.parse(preview.stdout), {sizes:['390x844'], rotate:false, scales:[3], label:'pass-1'});
  for (const args of [['--seed','seed.json'], ['--steps','steps.json'], ['--label','../escape']]) {
    assert.equal(cli('--plan', 'quick', ...args).status, 1);
  }
  assert.deepEqual(fs.readdirSync(cwd), []);
  fs.writeFileSync(path.join(cwd, 'page.html'), source);
  assert.match(cli('page.html', 'quick').stderr, /MEGAPACK_TRUST_PAGE/);
  for (const args of [['--plan', 'mistake'], ['https://example.invalid', 'quick'], ['page.html', 'quick', 'bad']]) {
    assert.equal(cli(...args).status, 1);
  }
  assert.deepEqual(fs.readdirSync(cwd), ['page.html']);
});

test('narrow flow edges distinguish repeated node names by subtitle', t => {
  const {cwd, tool} = fixture(t);
  const repeated = source.replace('>App</ve-node>', ' sub="primary">DB</ve-node>')
    .replace('>Cache</ve-node>', ' sub="replica">DB</ve-node>');
  tool('visual/render.py', ['repeat.html'], repeated);
  assert.match(fs.readFileSync(path.join(cwd, 'repeat.html'), 'utf8'), /DB \(primary\) → DB \(replica\): read/);
});

test('geometry evaluation has its own deadline and closes the browser before failing', t => {
  const {cwd} = fixture(t);
  const script = path.resolve(__dirname, '../toolkit/visual/shots.mjs');
  const fake = path.join(cwd, 'playwright-core');
  fs.mkdirSync(fake);
  fs.writeFileSync(path.join(cwd, 'page.html'), '<!doctype html>test');
  fs.writeFileSync(path.join(fake, 'index.js'), `
    const fs = require('node:fs');
    const noop = () => {};
    const page = {on:noop, setDefaultTimeout:noop, route:noop, goto:noop,
      waitForFunction:noop, screenshot:noop, evaluate:() => new Promise(noop)};
    exports.chromium = {launch: async () => ({newPage:async () => page,
      close:async () => fs.writeFileSync('closed', 'yes')})};
  `);
  const result = spawnSync(process.execPath, [script, 'page.html', 'quick', '--playwright', fake], {
    cwd, encoding:'utf8', timeout: 16000, env: {HOME: cwd, PATH: process.env.PATH, MEGAPACK_TRUST_PAGE:'1'},
  });
  assert.equal(result.status, 1, result.stderr);
  assert.match(result.stderr, /geometry timeout/i);
  assert.equal(fs.readFileSync(path.join(cwd, 'closed'), 'utf8'), 'yes');
  assert.ok(!fs.existsSync(path.join(cwd, 'shots.json')));
});

const localPlaywright = process.env.MEGAPACK_TEST_PLAYWRIGHT;
test('approved offline browser: matrix rotation, input modes, geometry and output handling',
  {skip: !localPlaywright && 'requires explicitly approved local browser tools'}, async t => {
    const {cwd, tool} = fixture(t);
    const script = path.resolve(__dirname, '../toolkit/visual/shots.mjs');
    const env = {HOME: cwd, PATH: process.env.PATH, TMPDIR: cwd, MEGAPACK_TRUST_PAGE: '1'};
    const capture = (dir, page, matrix) => spawnSync(process.execPath,
      [script, page, matrix, '--playwright', localPlaywright], {cwd: dir, encoding: 'utf8', env, timeout: 90000});
    tool('visual/render.py', ['fixture.html'], source);
    const captured = capture(cwd, 'fixture.html', 'all-rotate');
    assert.equal(captured.status, 0, captured.stderr);
    const {receipts} = JSON.parse(captured.stdout);
    assert.equal(receipts.length, 16);
    const rotated = receipts.findIndex(row => row.file === 'shot-rotated.png');
    assert.ok(rotated > 0);
    assert.equal(receipts[rotated - 1].file, 'shot-390x844.png');
    assert.deepEqual([receipts[rotated].width, receipts[rotated].height], [844, 390]);
    for (const row of receipts) {
      const bytes = fs.readFileSync(path.join(cwd, row.file));
      assert.deepEqual([bytes.readUInt32BE(16), bytes.readUInt32BE(20)], [row.width, row.height]);
      assert.equal(row.touch, ![1280,1366,1440,1920,2560,3440].includes(row.width));
    }
    assert.equal(capture(cwd, 'fixture.html', 'quick').status, 1);
    for (const [id, style, code] of [['outer', '', 2], ['inner', 'width:200px;overflow:auto', 0]]) {
      const dir = path.join(cwd, id);
      fs.mkdirSync(dir);
      fs.writeFileSync(path.join(dir, 'width.html'), `<!doctype html><html style="overflow:auto"><body style="${style}"><main style="width:2000px">Control</main></body></html>`);
      const result = capture(dir, 'width.html', 'quick');
      assert.equal(result.status, code, result.stderr);
    }
    // A classic scrollbar reserves 15px. At 390px the 382px content should
    // overflow by 7px, though it's narrower than innerWidth. At 1440px it fits.
    for (const [id, markup, code, expected] of [
      ['quirks', '<html style="overflow:auto"><body style="overflow:auto;width:200px"><main style="width:2000px">Control</main>', 0, [0, 0]],
      ['narrow-root', '<html style="width:200px;overflow:auto"><body style="width:500px;overflow:auto;margin:0">Control</body></html>', 2, [110, 0]],
      ['wide-root', '<html style="width:2000px;overflow:auto"><body style="width:500px;overflow:auto;margin:0">Control</body></html>', 2, [1610, 560]],
      ['gutter', `<!doctype html><style>html{overflow:auto;scrollbar-gutter:stable}
        ::-webkit-scrollbar{width:15px;height:15px}body{margin:0}</style>
        <main style="width:382px;height:999px">Control</main>`, 2, [7, 0]]
    ]) {
      const dir = path.join(cwd, id);
      fs.mkdirSync(dir);
      fs.writeFileSync(path.join(dir, 'page.html'), markup);
      const result = capture(dir, 'page.html', 'quick');
      assert.equal(result.status, code, `${id}: ${result.stderr}`);
      assert.deepEqual(JSON.parse(result.stdout).receipts.map(row => row.overflow), expected);
    }
    const badFont = path.join(cwd, 'font-error');
    fs.mkdirSync(badFont);
    fs.writeFileSync(path.join(badFont, 'font.html'), `<!doctype html><style>
      @font-face{font-family:Broken;src:url(data:font/woff2;base64,QUJDRA==)}body{font-family:Broken}</style>Fallback`);
    const rejected = capture(badFont, 'font.html', 'quick');
    assert.equal(rejected.status, 1, rejected.stderr);
    assert.match(rejected.stderr, /font/i);
    assert.deepEqual(fs.readdirSync(badFont), ['font.html']);
    const browser = await require(localPlaywright).chromium.launch({channel: 'chrome', env});
    try {
      const page = await browser.newPage({offline: true, serviceWorkers: 'block'});
      await page.goto(require('node:url').pathToFileURL(path.join(cwd, 'fixture.html')).href);
      for (const {width, height} of receipts) {
        await page.setViewportSize({width, height});
        const visible = await page.locator('.flow-compact').isVisible();
        assert.equal(visible, width <= 430);
        assert.equal(await page.locator('.frame').evaluate(e => e.scrollWidth <= e.clientWidth), true);
      }
    } finally { await browser.close(); }
  });
