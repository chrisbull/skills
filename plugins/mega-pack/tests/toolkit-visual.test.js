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

test('local run tracks stages, handoff, reported red/green results and review without running commands', t => {
  const { tool, cwd } = fixture(t);
  const log = (...args) => tool('hundredx/run.py', args);
  const refuse = (...args) => tool('hundredx/run.py', args, '', false);
  log('init', 'Check cache');
  assert.match(refuse('init', 'Another'), /exists/i);
  assert.match(refuse('stage', 'ship', 'premature'), /core/);
  for (const stage of ['core','build','depth','polish']) log('stage', stage, 'done locally');
  assert.match(refuse('stage', 'must-not-break', 'no evidence'), /red/i);
  assert.match(refuse('verify', 'cache', 'pass', 'not red'), /fail/i);
  log('verify', 'cache', 'fail', 'touch INERT');
  log('verify', 'cache', 'pass', 'test shows 1 hit');
  log('stage', 'must-not-break', 'tested');
  log('handoff', 'check invalidation');
  assert.match(log('status'), /check invalidation/);
  assert.match(refuse('finish', 'done'), /review/);
  log('stage', 'review', 'reviewed by owner');
  log('stage', 'ship', 'no deployment requested');
  log('verify', 'cache', 'fail', 'new regression');
  assert.match(refuse('finish', 'done'), /cache/);
  log('verify', 'cache', 'pass', 'rerun clean');
  log('finish', 'done');
  assert.match(log('report'), /test shows 1 hit/);
  assert.match(refuse('stage', 'core', 'again'), /finished/);
  assert.equal(fs.existsSync(path.join(cwd, 'INERT')), false);
});

test('refuse a linked journal and a malformed journal', t => {
  const { cwd, tool } = fixture(t);
  const journal = path.join(cwd, '.megapack-100x.jsonl');
  const target = path.join(cwd, 'important');
  fs.writeFileSync(target, 'untouched');
  fs.symlinkSync(target, journal);
  tool('hundredx/run.py', ['handoff', 'attempt'], '', false);
  assert.equal(fs.readFileSync(target, 'utf8'), 'untouched');
  fs.unlinkSync(journal);
  fs.writeFileSync(journal, '[]\n');
  assert.doesNotMatch(tool('hundredx/run.py', ['status'], '', false), /Traceback/);
});

test('offline checks reject stale records and return shortest failing state path', t => {
  const { tool } = fixture(t);
  const data = ['fresh', '--field', 'updated_at', '--array', 'items', '--max-age-hours', '24'];
  const check = (args, obj, success) => tool('hundredx/check.py', args, JSON.stringify(obj), success);
  assert.match(check(data, {items:[{updated_at:new Date().toISOString()}]}), /pass/i);
  assert.match(check(data, {items:[{updated_at:'2020-01-01T00:00:00Z'}]}, false), /updated_at.*hours/);
  assert.match(check(data, {items:[]}, false), /empty/);
  const graph = {start:'a', states:{a:{next:['b','c']}, b:{next:['c']}, c:{next:[], failure:'overdrawn'}}};
  assert.match(check(['model'], graph, false), /a -> c.*overdrawn/);
  graph.states.c = { next:[], terminal:true };
  assert.match(check(['model'], graph), /3 reachable/);
  graph.states.c = { next:[] };
  assert.match(check(['model'], graph, false), /deadlock/);
});
