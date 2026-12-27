// Test the installed CLI in a private directory. No network, login or host UI.
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {spawnSync} = require('node:child_process');
const {createHash} = require('node:crypto');
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const chrome = {skip: !engine && 'requires an approved local Playwright installation'};
const script = path.resolve(__dirname, '../toolkit/hundredx/shots.mjs');
const ui = `<!doctype html><button type="button" id="more" aria-expanded="false">Details</button>
<p id="answer" hidden>Ready for review</p><script>
document.querySelector('#more').onclick = function() {
  document.querySelector('#answer').hidden = false; this.setAttribute('aria-expanded', 'true');
};</script>`;
const steps = '[ ["hidden", "answer"], ["click", "more"], ["expanded", "more"], ["visible", "answer"] ]';
const digest = s => createHash('sha256').update(s).digest('hex');
function fixture(t, html = ui, plan = steps) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'shot-state-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const file = n => path.join(cwd, n);
  fs.writeFileSync(file('page.html'), html);
  fs.writeFileSync(file('steps.json'), plan);
  const matrix = (name,...options) => spawnSync(process.execPath, [script, 'page.html', name, ...options], {
    cwd, encoding:'utf8', timeout:30000, env:{HOME:cwd, TMPDIR:cwd, PATH:process.env.PATH, MEGAPACK_TRUST_PAGE:'1'}
  });
  const run = (...options) => matrix('quick', ...options);
  const capture = (...options) => run(...options, '--playwright', engine);
  return {cwd, file, run, capture, matrix};
}
function noOutput(cwd) {
  assert.deepEqual(fs.readdirSync(cwd).sort(), ['page.html','steps.json']);
}

test('step validation rejects unknown, unbounded, unsafe or unverified plans before launching', t => {
  for (const plan of ['bad JSON', '[]', '[{"click":"more"}]', '[["click","more"]]',
    '[["exec","code"],["visible","a"]]', '[["visible","a button"]]', '[["visible","#a"]]',
    '[["hidden","a",true]]', JSON.stringify(Array(17).fill(['visible','a'])), ' '.repeat(16385) + steps]) {
    const {cwd, run} = fixture(t, ui, plan);
    const r = run('--steps','steps.json');
    assert.equal(r.status, 1); assert.match(r.stderr, /step plan/i); noOutput(cwd);
  }
  const {cwd,file,run} = fixture(t);
  fs.symlinkSync('steps.json', file('link.json'));
  for (const args of [['--steps','link.json'],['--steps','../steps.json'],['--steps','https://example.invalid'],
    ['--steps','steps.json','--steps','steps.json'],['--slides','01'],['--slides','0'],['--slides','33'],
    ['--slides','2','--steps','steps.json'], ['--slides','2','--slides','2']]) {
    assert.equal(run(...args).status, 1);
  }
  fs.unlinkSync(file('link.json')); noOutput(cwd);
});

test('mockup plans specify pixel density and exclude slide decks', t => {
  const {matrix, cwd} = fixture(t);
  const plan = spawnSync(process.execPath, [script, '--plan', 'mockup'], {encoding:'utf8'});
  assert.equal(plan.status, 0, plan.stderr);
  assert.deepEqual(JSON.parse(plan.stdout), {sizes:['390x844','1440x900'], rotate:false, scales:[3,1]});
  assert.equal(matrix('mockup','--slides','2').status, 1);
  noOutput(cwd);
});

test('mockup verifies the interaction at phone 3x and desktop 1x without changing CSS geometry', chrome, t => {
  const {matrix,file} = fixture(t);
  const r = matrix('mockup','--steps','steps.json','--playwright',engine);
  assert.equal(r.status, 0, r.stderr);
  const doc = JSON.parse(fs.readFileSync(file('shots.json')));
  assert.deepEqual(doc.receipts.map(row => {
    const png = fs.readFileSync(file(row.file));
    return [row.width, row.height, row.deviceScaleFactor, png.readUInt32BE(16), png.readUInt32BE(20), row.verifiedSteps];
  }), [[390,844,3,1170,2532,4], [1440,900,1,1440,900,4]]);
});

test('real offline clicks must reach the same verified state on each viewport', chrome, t => {
  const {capture,file} = fixture(t);
  const r = capture('--steps','steps.json');
  assert.equal(r.status, 0, r.stderr);
  const doc = JSON.parse(fs.readFileSync(file('shots.json')));
  assert.deepEqual(JSON.parse(r.stdout),doc);
  assert.equal(doc.sourceSha256, digest(ui)); assert.equal(doc.stepsSha256, digest(steps));
  assert.equal(doc.receipts.length,2);
  for (const row of doc.receipts) {
    assert.equal(row.verifiedSteps,4); assert.equal(row.overflow,0);
    assert.equal(fs.statSync(file(row.file)).mode & 0o777, 0o600);
  }
  assert.equal(capture('--steps','steps.json').status,1);
});

test('missing, duplicate and ineligible targets or unmet state leave no receipts', chrome, t => {
  for (const [html,plan] of [[ui,'[["hidden","typo"]]'],[ui,'[["expanded","more"]]'],
    [ui + '<i id="answer"></i>', steps], [ui.replace('type="button"','type="submit"'), steps],
    [ui.replace('type="button"','type="button" disabled'),steps], [ui.replace('= false;', '= true;'),steps],
    [ui.replace('= false;', '= innerWidth > 500;'),steps], [ui+'<iframe src="other.html"></iframe>',steps]]) {
    const {cwd,capture} = fixture(t, html, plan);
    const r = capture('--steps','steps.json');
    assert.equal(r.status,1,r.stdout); noOutput(cwd);
  }
});

const deck = `<!doctype html><style>body{margin:0}.slide{height:80vh;background:#ddd}.slide+section{background:#444;color:white}</style>
<section class="slide">First slide</section><section class="slide"><div>Second slide</div></section>`;
test('capture every slide at both sizes and keep deliberate clipping evidence', chrome, t => {
  const {capture,file} = fixture(t,deck);
  const r = capture('--slides','2');
  assert.equal(r.status,0,r.stderr);
  const doc = JSON.parse(r.stdout);
  assert.equal(doc.sourceSha256,digest(deck));
  assert.deepEqual(doc.receipts.map(row => row.slide), [1,2,1,2]);
  assert.equal(new Set(doc.receipts.map(row => row.file)).size,4);
  for (const row of doc.receipts) {
    assert.deepEqual(row.fit,{x:0,y:0});
    const png=fs.readFileSync(file(row.file));
    assert.deepEqual([png.readUInt32BE(16),png.readUInt32BE(20)],[row.width,row.height]);
  }
  for (const [style, axis, shortfall] of [['width:400px;overflow:hidden','x',10],['height:calc(100vh + 5px)','y',5],
      ['height:28px;overflow:hidden','y',5]]) {
    const html = deck.replace('<div>', `<div style="${style}"><div style="height:33px"></div>`);
    const sample = fixture(t,html);
    const result=sample.capture('--slides','2');
    assert.equal(result.status,2,result.stderr);
    const {receipts}=JSON.parse(fs.readFileSync(sample.file('shots.json')));
    assert.equal(receipts[0].fit[axis],0); assert.ok(receipts[1].fit[axis]>=shortfall);
    assert.ok(fs.statSync(sample.file(receipts[1].file)).size);
  }
});

test('missing, hidden, extra and nested slides never count as verified',chrome,t => {
  for (const [html,n] of [[deck,'1'],[deck,'3'],[deck.replace('<section','<section hidden'),'2'],
      [deck.replace('</section><section','<section')+'</section>','2']]) {
    const {cwd,capture} = fixture(t,html); assert.equal(capture('--slides',n).status,1);noOutput(cwd);
  }
});


test('no-reload rotation reports only rechecked assertions, not a second click', chrome, t => {
  const {matrix,file}=fixture(t);
  const r=matrix('all-rotate','--steps','steps.json','--playwright',engine);
  assert.equal(r.status,0,r.stderr);
  const {receipts}=JSON.parse(fs.readFileSync(file('shots.json')));
  const rotated=receipts.findIndex(row => row.file==='shot-rotated.png');
  assert.equal(receipts[rotated-1].verifiedSteps,4);
  assert.equal(receipts[rotated].verifiedSteps,2);
  assert.equal(receipts[rotated].recheckedOnly,true);
  // The fixture has no layout or state dependent on the previous orientation.
  // Catch stale portrait pixels in a landscape screenshot, not just bad dimensions.
  const pngHash = name => digest(fs.readFileSync(file(name)));
  assert.equal(pngHash('shot-rotated.png'),pngHash('shot-844x390.png'));
});

test('zero-height clipping containers do not conceal evidence', chrome, t => {
  const {capture} = fixture(t,`<!doctype html><section class="slide" style="height:200px">Title
    <div style="height:0;overflow:hidden"><div style="height:100px">Missing</div></div></section>`);
  const r = capture('--slides','1');
  assert.equal(r.status,2,r.stdout);assert.equal(JSON.parse(r.stdout).receipts[0].fit.y,100);
});

for (const [name, html] of [
  ['quirks mode', '<style>body{margin:0}</style><section class="slide" style="height:1200px">Too tall</section>'],
  ['scaled ancestor', `<!doctype html><div style="width:200px;overflow:hidden;transform:scale(.5);transform-origin:top left">
    <section class="slide" style="width:300px;height:100px">Clipped</section></div>`],
]) test(`refuse unmeasurable slide fit: ${name}`, chrome, t => {
  const {capture,cwd}=fixture(t,html);const r=capture('--slides','1');
  assert.equal(r.status,1,r.stdout);assert.match(r.stderr,/standards mode|transform/i);noOutput(cwd);
});

test('paint containment clips slides even when overflow is visible', chrome, t => {
  const {capture} = fixture(t, `<!doctype html><div style="width:200px;contain:paint">
    <section class="slide" style="width:300px;height:100px">Clipped</section></div>`);
  const r=capture('--slides','1');
  assert.equal(r.status,2,r.stdout);
  assert.deepEqual(JSON.parse(r.stdout).receipts.map(row=>row.fit.x), [100,100]);
});

test('body overflow propagated to the viewport does not clip later slides', chrome, t => {
  const {capture}=fixture(t, `<!doctype html><style>body{margin:0;height:100vh;overflow:auto}.slide{height:100vh}</style>
    <section class="slide">First</section><section class="slide">Second</section>`);
  const r=capture('--slides','2');
  assert.equal(r.status,0,r.stdout);
  assert.deepEqual(JSON.parse(r.stdout).receipts.map(row=>row.fit.y),[0,0,0,0]);
});
