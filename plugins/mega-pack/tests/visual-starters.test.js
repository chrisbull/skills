const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync } = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'visual-start-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const run = (script, args, input, error) => {
    const file = script === '-c' ? script : path.resolve(__dirname, '../toolkit/visual', script);
    const result = spawnSync('python3', ['-IB', file, ...args], {
      cwd, input, encoding: 'utf8', env: { PATH: process.env.PATH, HOME: cwd }, timeout: 5000,
    });
    assert.ifError(result.error);
    if (error) {
      assert.ok([1, 2].includes(result.status), result.stdout.slice(0, 120));
      assert.equal(result.stdout, '');
      assert.doesNotMatch(result.stderr, /Traceback/);
      assert.match(result.stderr, error);
    } else assert.equal(result.status, 0, result.stderr);
    return result.stdout;
  };
  const start = (mode, spec, error) => run('start.py', [mode], JSON.stringify(spec), error);
  const render = source => {
    run('render.py', ['view.html'], source);
    return fs.readFileSync(path.join(cwd, 'view.html'), 'utf8');
  };
  return { cwd, run, start, render };
}

const flow = { label: 'Source to output', caption: 'The renderer reads standard input.',
  nodes: [{ id: 'source', label: 'Source' }, { id: 'html', label: 'HTML' }], edges: ['render'] };
const page = { title: 'How does rendering work?', figure: flow, text: 'Edit the source, not the output.' };
const options = [{ id: 'html', label: 'Web page' }, { id: 'pptx', label: 'Slides' }];
const observation = { fact: 'A new file is required.', source: 'render.py:371', date: '2026-12-27' };
const cells = { html: { ...observation, impact: 'Choose a new page name.' },
  pptx: { ...observation, source: 'deck.py:275', impact: 'Choose a new deck name.' } };
const compare = { title: 'Local export', options, rows: [{ criterion: 'Overwrite policy', cells },
  { criterion: 'Reader support', cells: { html: { unknown: 'Check Safari.' }, pptx: { unknown: 'Check Keynote.' } } }] };
const decision = { id: 'format', question: 'Which <format> & "reader"?' };
const claim = { id: 'new-name', proposal: 'Reject an existing filename.', check: 'The old bytes remain unchanged.', evidence: observation };

test('page is passive source, not rendered HTML; text and attribute payloads stay literal', t => {
  const { cwd, start, render } = fixture(t);
  const spec = { ...page, title: '</title><script>x</script>', text: '<a href="file:///etc">A & B</a>',
    figure: { ...flow, label: 'A" onclick="x < B & C' } };
  const source = start('page', spec);
  assert.deepEqual(fs.readdirSync(cwd), []);
  assert.match(source, /<ve-flow /);
  assert.doesNotMatch(source, /<script|<a |<style|" onclick=/);
  const html = render(source);
  assert.match(html, /&lt;\/title&gt;&lt;script&gt;x/);
  assert.match(html, /A &amp; B/);
  assert.match(html, /Source → HTML: render/);
  assert.doesNotMatch(html, /<script|<a |" onclick=/);
});

test('comparison aligns evidence by ID, keeps gaps visible and never assumes consent', t => {
  const { start, render, run } = fixture(t);
  assert.doesNotMatch(start('compare', compare), /ve-ask/);
  const source = start('compare', { ...compare, options: [...options].reverse(), decision });
  const html = render(source);
  assert.match(html, /<th scope="col">Slides<\/th>.*<th scope="col">Web page<\/th>/s);
  assert.ok(html.indexOf('deck.py:275') < html.indexOf('render.py:371'));
  for (const text of ['2026-12-27', 'Choose a new page name.', 'Unknown', 'Check Safari.', 'Check Keynote.',
    'Which &lt;format&gt; &amp; "reader"?']) assert.ok(html.includes(text), text);
  assert.doesNotMatch(html, /<form| checked|Suggested/);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { format: null });
  assert.deepEqual(JSON.parse(run('render.py', ['reply', 'format=html'], source)), { format: 'html' });
  run('render.py', ['reply', 'format=other'], source, /unknown answer/);
});

for (const mode of ['compare', 'plan']) {
  test(`${mode}: a suggestion labels only its option and never supplies an answer`, t => {
    const { start, render, run } = fixture(t);
    const spec = extra => mode === 'compare' ? { ...compare, decision: { ...decision, ...extra } } :
      { title: 'Review', claims: [{ ...claim, decision: { ...decision, options, ...extra } }] };
    const plain = start(mode, spec({}));
    const source = start(mode, spec({ suggested: 'pptx' }));
    assert.equal(source, plain.replace('<ve-opt value="pptx">', '<ve-opt value="pptx" default="">'));
    const html = render(source);
    assert.equal(html.match(/· Suggested/g)?.length, 1);
    assert.match(html, /<span>Slides · Suggested<\/span>/);
    assert.doesNotMatch(html, /<input[^>]*\schecked\b/);
    assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { format: null });
    assert.deepEqual(JSON.parse(run('render.py', ['reply', 'format=html'], source)), { format: 'html' });
    for (const suggested of ['missing', '', null, false, 1, ['pptx'], {}]) {
      start(mode, spec({ suggested }), /suggested/);
    }
    if (mode === 'plan') start(mode, spec({ multi: true, suggested: 'pptx' }), /suggested/);
  });
}

const localPlaywright = process.env.MEGAPACK_TEST_PLAYWRIGHT;
test('at 320px the suggested radio sits beside the first line, not above its label',
  { skip: !localPlaywright && 'requires approved local Playwright and Chrome' }, async t => {
    assert.ok(path.isAbsolute(localPlaywright) && ['playwright', 'playwright-core'].includes(path.basename(localPlaywright)));
    const { cwd, start, render } = fixture(t);
    const html = render(start('compare', {
      title: 'Which slide export fits?',
      options: [{ id: 'plain', label: 'Text only' }, { id: 'native', label: 'Native shapes' }],
      rows: [{ criterion: 'Overwrite policy', cells: { plain: cells.html, native: cells.pptx } }],
      decision: { id: 'export', question: 'Which export should we review?', suggested: 'native' },
    }));
    const browser = await require(localPlaywright).chromium.launch({
      channel: 'chrome', env: { PATH: process.env.PATH, HOME: cwd, TMPDIR: cwd },
    });
    try {
      const page = await browser.newPage({ viewport: { width: 320, height: 760 }, offline: true, serviceWorkers: 'block' });
      await page.setContent(html);
      await page.evaluate(() => document.fonts.ready);
      const label = page.locator('fieldset label').filter({ hasText: 'Native shapes · Suggested' });
      const bounds = await label.evaluate(el => {
        const radio = el.querySelector('input[type=radio]').getBoundingClientRect();
        const text = el.querySelector('span');
        const range = document.createRange();
        range.selectNodeContents(text);
        const first = range.getClientRects()[0];
        const code = el.querySelector('code').getBoundingClientRect();
        return { radioRight: radio.right, center: radio.y + radio.height / 2, left: first.left, top: first.top,
          bottom: first.bottom, textBottom: text.getBoundingClientRect().bottom, codeTop: code.top, codeLeft: code.left };
      });
      assert.ok(bounds.center >= bounds.top && bounds.center <= bounds.bottom && bounds.radioRight < bounds.left,
        `radio must align with the first text line: ${JSON.stringify(bounds)}`);
      assert.ok(bounds.codeTop >= bounds.textBottom && Math.abs(bounds.codeLeft - bounds.left) < 1);
      assert.equal(await label.locator('input').isChecked(), false);
      await label.locator('span').click();
      assert.equal(await label.locator('input').isChecked(), true);
    } finally { await browser.close(); }
  });

test('a plan pairs proposed behavior with a check and its own evidence or uncertainty', t => {
  const { start, render, run } = fixture(t);
  const source = start('plan', { title: 'Protect prior outputs', claims: [claim,
    { id: 'check', proposal: 'Inspect exports.', check: 'Open each chosen format.',
      evidence: { unknown: 'Which readers are installed?' }, decision: { ...decision, options, multi: true } }] });
  const html = render(source);
  for (const text of [claim.proposal, claim.check, observation.fact, observation.source, observation.date,
    'Unknown', 'Which readers are installed?', 'type="checkbox"']) assert.ok(html.includes(text), text);
  assert.doesNotMatch(html, / checked|<form/);
  assert.deepEqual(JSON.parse(run('render.py', ['reply'], source)), { format: [] });
  assert.deepEqual(JSON.parse(run('render.py', ['reply', 'format=pptx', 'format=html'], source)), { format: ['pptx', 'html'] });
});

test('one editable source feeds both HTML and the native flow and bar exporter', t => {
  const { start, render, run } = fixture(t);
  const source = start('deck', { title: 'Renderer limits', slides: [page,
    { title: 'Figure budgets', figure: { caption: 'deck.py:108 and 136', max: 5,
      bars: [{ label: 'Flow nodes', value: 4 }, { label: 'Bars', value: 5 }] } },
    { title: 'Review the result', text: 'Check the labels & scale.' }] });
  const html = render(source);
  assert.equal(html.match(/class="slide"/g).length, 3);
  assert.match(html, /<meter max="5" value="4"/);
  run('deck.py', ['--figures', 'view.pptx'], source);
  run('-c', [`import zipfile, xml.etree.ElementTree as ET
with zipfile.ZipFile('view.pptx') as z:
    slides = [ET.fromstring(z.read(f'ppt/slides/slide{i}.xml')) for i in (1,2,3)]
    names = [{n.get('name') for n in s.findall('.//{*}cNvPr')} for s in slides]
    assert {'Node 1', 'Node 2', 'Edge 1', 'Caption'} <= names[0]
    assert {'Bar 1', 'Bar 2', 'Scale', 'Caption'} <= names[1]
    assert 'Check the labels & scale.' in ''.join(slides[2].itertext())`]);
});

test('reject malformed, ungrounded, ambiguous or out-of-budget input before emitting anything', t => {
  const { cwd, start, run } = fixture(t);
  const row = compare.rows[0];
  const badCells = html => ({ ...compare, rows: [{ ...row, cells: { ...cells, html } }] });
  for (const [mode, spec, error] of [
    ['page', { ...page, output: '../escape' }, /field/], ['page', { ...page, title: ' ' }, /title/],
    ['page', { ...page, figure: { ...flow, edges: [] } }, /edge/],
    ['compare', badCells({ ...cells.html, source: undefined }), /source/],
    ['compare', badCells({ ...cells.html, date: '2026-02-30' }), /date|day/],
    ['compare', badCells({ unknown: 'No observation.' }), /evidence|verified/i],
    ['compare', badCells({ ...cells.html, unknown: 'Mixed claim.' }), /field/],
    ['compare', { ...compare, rows: [{ ...row, cells: { html: cells.html } }] }, /cell/],
    ['compare', { ...compare, options: [options[0], options[0]] }, /duplicate/],
    ['plan', { title: 'Change', claims: [{ ...claim, check: '' }] }, /check/],
    ['plan', { title: 'Change', claims: [claim, claim] }, /duplicate/],
    ['plan', { title: 'Change', claims: [{ ...claim, decision: { ...decision, options, multi: 'false' } }] }, /multi/],
    ['deck', { title: 'Deck', slides: [{ ...page, title: 'x'.repeat(51) }] }, /slide/],
    ['deck', { title: 'Deck', slides: [{ ...page, figure: { caption: 'Limits', max: 3, bars: [{ label: 'A', value: 4 }] } }] }, /maximum/],
  ]) start(mode, spec, error);
  run('start.py', ['page'], '{"title":"one","title":"two"}', /duplicate/);
  run('start.py', ['page'], '{bad', /Error/);
  run('start.py', ['page'], ' '.repeat(1024 ** 2 + 1), /1 MiB/);
  run('start.py', ['page', '../escape'], JSON.stringify(page), /usage/i);
  assert.deepEqual(fs.readdirSync(cwd), []);
});
