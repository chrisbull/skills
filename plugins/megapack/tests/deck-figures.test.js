const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const deck = path.resolve(__dirname, '../toolkit/visual/deck.py');
const source = `<!doctype html><html><head><title>Cache review</title></head><body><main>
<section class="slide"><h1>Reads skip the queue</h1><p>See <a href="#read"></a></p>
<figure id="read"><ve-flow label="Request path"><ve-node id="b" at="1 0" key sub="local">Cache</ve-node>
<ve-node id="a" at="0 0">App &amp; UI</ve-node><ve-edge from="a" to="b" label="read" hot/>
</ve-flow><figcaption><span class="fig-n"></span> Queue &lt; 1 ms</figcaption></figure></section>
<section class="slide"><h2>Read time</h2><ve-bars max="8" unit="ms"><ve-bar value="8">Cold</ve-bar>
<ve-bar value="2">Warm</ve-bar><ve-bar value="0">Idle</ve-bar></ve-bars></section>
<section class="slide"><h2>Next step</h2><p>Repeat the test.</p></section></main></body></html>`;

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'deck-figures-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  function run(args, input, expected = 0) {
    const child = spawnSync('python3', ['-IB', ...args], {
      cwd, input, encoding: 'utf8', env: { PATH: process.env.PATH, HOME: cwd }, timeout: 5000,
    });
    assert.ifError(child.error);
    assert.equal(child.status, expected, child.stderr || child.stdout);
    return child.stderr;
  }
  const write = (html, status, name = 'out.pptx') => run([deck, '--figures', name], html, status);
  return { cwd, run, write };
}

test('native PPTX keeps claims, direction, captions and proportional editable bars', t => {
  const { write, run, cwd } = fixture(t);
  write(source);
  assert.ok(fs.existsSync(path.join(cwd, 'out.pptx')));
  run(['-c', `import zipfile, xml.etree.ElementTree as E
with zipfile.ZipFile('out.pptx') as z:
    assert not z.testzip()
    parts = {k: E.fromstring(z.read(k)) for k in z.namelist()}
    assert not any(el.get('TargetMode') == 'External' for part in parts.values() for el in part)
    master = parts['ppt/slideMasters/slideMaster1.xml']
    assert master.find('.//{*}bg//{*}srgbClr').get('val') == 'FFFFFF'
    slides = [parts[f'ppt/slides/slide{i}.xml'] for i in (1, 2, 3)]
    for slide in slides:
        ids = [n.get('id') for n in slide.findall('.//{*}cNvPr')]
        assert len(ids) == len(set(ids))
        boxes = []
        for shape in slide.findall('.//{*}sp'):
            off, ext = shape.find('.//{*}xfrm')
            x, y = int(off.get('x')), int(off.get('y'))
            r, b = x + int(ext.get('cx')), y + int(ext.get('cy'))
            assert 0 <= x < r <= 12192000 and 0 <= y < b <= 6858000
            for left, top, right, bottom in boxes:
                assert x >= right or r <= left or y >= bottom or b <= top, 'overlapping slide shapes'
            boxes.append((x, y, r, b))
    flow, bars, plain = slides
    words = list(flow.itertext())
    for line in ['Reads skip the queue', 'See Fig. 1', 'Request path', 'App & UI', 'read', 'Cache', 'local', 'Fig. 1 Queue < 1 ms']:
        assert line in words, words
    positions = {s.find('.//{*}prstGeom').get('prst') if not list(s.itertext()) else next(s.itertext()):
                 int(s.find('.//{*}off').get('x')) for s in flow.findall('.//{*}sp')}
    assert positions['App & UI'] < positions['rightArrow'] < positions['Cache']
    for line in ['Cold', 'Warm', 'Idle', '8ms', '2ms', '0ms']:
        assert line in list(bars.itertext()), list(bars.itertext())
    widths = [int(s.find('.//{*}ext').get('cx')) for s in bars.findall('.//{*}sp')
              if s.find('.//{*}cNvPr').get('name').startswith('Bar ')]
    assert len(widths) == 2 and widths[0] == widths[1] * 4, widths
    assert list(plain.itertext()) == ['Next step', 'Repeat the test.']`]);
  const original = fs.readFileSync(path.join(cwd, 'out.pptx'));
  assert.match(write(source, 1), /exists/i);
  fs.symlinkSync('out.pptx', path.join(cwd, 'link.pptx'));
  assert.match(write(source, 1, 'link.pptx'), /exists/i);
  assert.deepEqual(fs.readFileSync(path.join(cwd, 'out.pptx')), original);
});

test('the documented example exports both figures and supports reverse edges', t => {
  const { write, run } = fixture(t);
  const guide = fs.readFileSync(path.join(path.dirname(deck), 'DECK.md'), 'utf8');
  const example = guide.match(/```html\n([\s\S]+?)\n```/)[1];
  write(example);
  write(example.replace('from="app" to="cache"', 'from="cache" to="app"'), 0, 'reverse.pptx');
  run(['-c', `import zipfile
with zipfile.ZipFile('out.pptx') as z:
    assert b'rightArrow' in z.read('ppt/slides/slide1.xml')
    assert b'Illustrative timings' in z.read('ppt/slides/slide2.xml')
with zipfile.ZipFile('reverse.pptx') as z:
    assert b'leftArrow' in z.read('ppt/slides/slide1.xml')`]);
});

test('native export refuses unsupported or unsafe inputs before creating a file', t => {
  const { write, cwd } = fixture(t);
  for (const [bad, reason] of [
    [source.replace('to="b"', 'to="c"'), /edge/i],
    [source.replace('at="1 0"', 'at="1 1"'), /row/i],
    [source.replace('value="2"', 'value="9"'), /maximum/i],
    [source.replace('Warm', 'W\uffffe'), /character/i],
    [source.replace('Warm', 'W'.repeat(64)), /label/i],
    [source.replace('</figure>', '<ve-bars max="2"><ve-bar value="2">extra</ve-bar></ve-bars></figure>'), /one/i],
    [source.replace(/<ve-flow.*?<\/ve-flow>/s, '<svg></svg>'), /unsupported|flow/i],
    [source.replace('<h1>', '<h1><img src="https://invalid.test/">'), /unsupported/i],
    [source + ' '.repeat(1024 ** 2), /1 MiB/i],
  ]) {
    assert.match(write(bad, 1), reason);
    assert.equal(fs.existsSync(path.join(cwd, 'out.pptx')), false);
  }
  for (const name of ['../escape.pptx', 'https://invalid.test/deck.pptx', 'wrong.html']) {
    assert.match(write(source, 1, name), /filename/i);
  }
  assert.deepEqual(fs.readdirSync(cwd), []);
});
