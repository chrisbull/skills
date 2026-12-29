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
const script = path.resolve(__dirname, '../toolkit/visual/shots.mjs');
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
    '[["swipe-left","#a"],["visible","b"]]', '[["swipe-right","a",150],["visible","b"]]',
    '[["swipe-left","a"],["wait",30],["swipe-right","a"],["visible","b"]]',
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

test('storage fixtures reject malformed rows, script inputs and credentials before launch', t => {
  const {file, run} = fixture(t);
  for (const data of ['[]', '{}', 'alert(1)', '[["cart",10]]', '[["cart","1"],["cart","2"]]',
    '[["token","sample"]]', '[["x","\\n"]]', '[["\\u0000","0"]]', JSON.stringify([['x','a'.repeat(65536)]])]) {
    fs.writeFileSync(file('seed.json'), data);
    const r = run('--seed','seed.json','--steps','steps.json');
    assert.equal(r.status, 1); assert.match(r.stderr, /invalid storage fixture/i);
    assert.ok(!r.stderr.includes('sample'));
  }
  for (const name of ['seed.json','seed.js']) fs.writeFileSync(file(name), '[["level","12"]]');
  fs.symlinkSync('seed.json',file('linked.json'));
  for (const name of ['linked.json','../outside.json','seed.js']) {
    assert.match(run('--seed', name, '--steps','steps.json').stderr, /invalid storage fixture/i);
  }
  const noSteps = run('--seed','seed.json');
  assert.equal(noSteps.status,1);
  assert.match(noSteps.stderr, /require assertion steps/);
  assert.ok(!fs.existsSync(file('shots.json')));
});

test('set synthetic local storage before the first script, without copying values to receipts', chrome, t => {
  const page = `<!doctype html><p id="passed" hidden>Loaded sample</p><script>
    const sample = JSON.parse(localStorage.getItem('fixture'));
    document.querySelector('#passed').hidden = sample?.count !== 123456789;
    localStorage.clear();
  </script>`;
  const {file, capture} = fixture(t, page, '[["visible","passed"]]');
  const data = JSON.stringify([['fixture', JSON.stringify({count:12345678})]]);
  fs.writeFileSync(file('seed.json'), data);
  const args = ['--steps','steps.json','--seed','seed.json'];
  const wrong = capture(...args);
  assert.equal(wrong.status, 1); assert.match(wrong.stderr, /expected visible/);
  assert.ok(!fs.existsSync(file('shots.json')));
  fs.writeFileSync(file('seed.json'), data.replace('12345678','123456789'));
  const r = capture(...args);
  assert.equal(r.status, 0, r.stderr);
  const receipt = JSON.parse(r.stdout);
  assert.equal(receipt.seedSha256, digest(fs.readFileSync(file('seed.json'))));
  assert.equal(receipt.receipts.length, 2);
  assert.ok(!fs.readFileSync(file('shots.json'),'utf8').includes('123456789'));
});

const sheet = ui.replace('</script>', `
  document.onkeydown = e => {
    if (e.key !== 'Escape') return;
    document.querySelector('#answer').hidden = true;
    document.querySelector('#more').setAttribute('aria-expanded','false');
  };
</script>`);
const pathSteps = [['hidden','answer'],['click','more'],['wait',25],['visible','answer'],
  ['shot','open'],['press','Escape'],['hidden','answer'],['collapsed','more']];

test('rotation only rechecks the final state, including a panel removed on close', async () => {
  const {replay} = await import('../toolkit/visual/evidence.mjs');
  const opened = [['collapsed','more'],['click','more'],['expanded','more'],['visible','answer']];
  const closed = [...opened,['shot','open'],['press','Escape'],['collapsed','more']];
  let open = false;
  const page = {keyboard: {press(key) { if (key === 'Escape') open = false; }},
    locator(selector) {
      const attached = () => selector === '#more' || selector === 'button[type="button"]#more:enabled' ||
        (selector === '#answer' && open);
      return {first() {return this;}, async waitFor() {if (!attached()) throw Error();},
        count: () => +attached(), click() {open = true;}, isVisible: attached,
        elementHandle() {if (!attached()) throw Error(); return this;}, dispose() {},
        getAttribute(name) {
          if (name === 'id') return selector === '#answer' ? 'answer' : 'more';
          if (name === 'aria-expanded') return String(open);
          throw Error('unexpected attribute');
        }};
    }};
  for (const [rows, final, checks] of [[opened,true,2],[closed,false,1]]) {
    open = false;
    const seen = [];
    await replay(page, rows, false, name => seen.push([name, open]));
    assert.equal(await replay(page, rows, true), checks);
    assert.deepEqual(seen, final ? [] : [['open',true]]);
    assert.equal(open, final);
    open = !open;
    await assert.rejects(replay(page, rows, true), /expected (expanded|collapsed)/);
  }
  open = false;
  await assert.rejects(replay(page, pathSteps), /Step 1: missing target/);
});

test('reviewed pilot captures the open sheet before Escape, then records the verified final state', chrome, t => {
  const {matrix,file} = fixture(t, sheet, JSON.stringify(pathSteps));
  const r = matrix('pilot','--steps','steps.json','--playwright',engine);
  assert.equal(r.status, 0, r.stderr);
  const doc = JSON.parse(r.stdout);
  assert.deepEqual(doc.receipts.map(x => [x.file,x.verifiedSteps,x.deviceScaleFactor]),
    [['shot-390x844-open.png',4,3],['shot-390x844.png',8,3]]);
  const [opened,closed] = doc.receipts.map(x => fs.readFileSync(file(x.file)));
  assert.notEqual(digest(opened), digest(closed));
  assert.deepEqual([opened.readUInt32BE(16),closed.readUInt32BE(20)], [1170,2532]);
  const replay = JSON.parse(fs.readFileSync(file('matrix.json')));
  assert.deepEqual(replay.steps,pathSteps); assert.deepEqual(replay.receipts,doc.receipts);
  const md = fs.readFileSync(file('matrix.md'),'utf8');
  for (const text of ['press Escape','shot-390x844-open.png','shot-390x844.png']) assert.ok(md.includes(text));
  for (const name of ['matrix.json','matrix.md']) assert.equal(fs.statSync(file(name)).mode & 0o777,0o600);
});

test('a literal shop label and reviewed ID must agree; save both in the replay', chrome, t => {
  const plan = pathSteps.map(row => row[0] === 'click' ? ['click','text=Upgrade','more'] : row);
  const page = sheet.replace('Details','<span>Upgrade</span>');
  const {matrix, file} = fixture(t, page, JSON.stringify(plan));
  const r = matrix('pilot','--steps','steps.json','--playwright',engine);
  assert.equal(r.status, 0, r.stderr);
  const replay = JSON.parse(fs.readFileSync(file('matrix.json')));
  assert.deepEqual(replay.steps, plan);
  assert.match(fs.readFileSync(file('matrix.md'),'utf8'), /2\. click text=Upgrade more\n/);
  assert.deepEqual(replay.receipts.map(x => x.verifiedSteps), [4,8]);
  for (const wrong of ['Upgrade now', 'upgrade', '<span hidden>Upgrade</span>Delete']) {
    const bad = fixture(t, sheet.replace('Details',wrong) + '<button type="button">Upgrade</button>', JSON.stringify(plan));
    const failed = bad.matrix('pilot','--steps','steps.json','--playwright',engine);
    assert.equal(failed.status, 1);
    assert.match(failed.stderr, /stepFailed at 390x844: Step 2: expected button label/);
    noOutput(bad.cwd);
  }
});

test('IDs must match exactly even on quirks-mode pages with case-insensitive CSS IDs', chrome, t => {
  const wrong = ui.replace('<!doctype html>', '').replace('id="more"', 'id="MORE"')
    .replace("querySelector('#more')", "querySelector('button')");
  for (const click of [['click','text=Details','more'],['click','more']]) {
    const f = fixture(t, wrong, JSON.stringify([click,['visible','answer']]));
    const r = f.matrix('pilot','--steps','steps.json','--playwright',engine);
    assert.equal(r.status, 1);
    assert.match(r.stderr, /stepFailed at 390x844: Step 1: expected exact id/);
    noOutput(f.cwd);
  }
});

test('fits checks the clipping ancestor even with the entire canvas inside the viewport', chrome, t => {
  for (const height of [200,300]) {
    const f = fixture(t, `<!doctype html><div style="height:${height}px;overflow:hidden">
      <canvas id="board" width="250" height="300" style="display:block"></canvas></div>`, '[["fits","board"]]');
    const r = f.matrix('pilot','--steps','steps.json','--playwright',engine);
    if (height === 300) assert.equal(r.status, 0, r.stderr);
    else {
      assert.equal(r.status, 1);
      assert.match(r.stderr, /stepFailed at 390x844: Step 1: expected fit/);
      noOutput(f.cwd);
    }
  }
});

test('a label never becomes an arbitrary selector or a substitute for an ID', t => {
  for (const row of [['click','text=Upgrade'],['click','text=Upgrade','#more'],['click','text=Up\ngrade','more'],
    ['click','text=/Upgrade/','more'],['click','text=Upgrade','more',1],['click','more','more'],
    ['visible','text=Upgrade','more'],['fits','*'],['fits','answer','more']]) {
    const {run, cwd} = fixture(t, ui, JSON.stringify([row,['visible','answer']]));
    assert.match(run('--steps','steps.json').stderr, /Invalid step plan/);
    noOutput(cwd);
  }
});

test('fits catches a stale portrait canvas on live rotation even when the page hides overflow', chrome, t => {
  const canvas = `<!doctype html><style>*{margin:0}main{height:100vh;overflow:hidden}canvas{display:block}</style>
    <main><canvas id="board"></canvas></main><script>
      function layout(){board.width=innerWidth;board.height=innerHeight}layout();
    </script>`;
  const steps = JSON.stringify([['fits','board']]);
  const broken = fixture(t, canvas, steps);
  const args = ['all-rotate','--steps','steps.json','--playwright',engine];
  const bad = broken.matrix(...args);
  assert.equal(bad.status, 1);
  assert.match(bad.stderr, /stepFailed at rotated: Step 1: expected fit/);
  noOutput(broken.cwd);
  const repaired = fixture(t, canvas.replace('</script>', 'addEventListener("resize",layout)</script>'), steps);
  const good = repaired.matrix(...args);
  assert.equal(good.status, 0, good.stderr);
  const rows = JSON.parse(good.stdout).receipts;
  assert.equal(rows.length, 16);
  assert.deepEqual(rows.filter(r => r.width === 844 && r.height === 390).map(r => r.recheckedOnly), [true,false]);
});

test('inserting a checkpoint does not finish a pending transition to unlock Escape', chrome, t => {
  const guarded = sheet.replace('document.onkeydown = e => {', `
    const btn = document.querySelector('#more');
    btn.style.transition = 'opacity 120s linear';
    let unlocked = false;
    btn.addEventListener('transitionend', () => { unlocked = true; });
    btn.addEventListener('click', () => { btn.style.opacity = '.75'; });
    document.onkeydown = e => { if (!unlocked) return;`);
  for (const rows of [pathSteps.filter(([op]) => op !== 'shot'), pathSteps]) {
    const {capture,cwd} = fixture(t, guarded, JSON.stringify(rows));
    const result = capture('--steps','steps.json');
    assert.equal(result.status,1,result.stderr);
    assert.match(result.stderr,/expected hidden/);
    noOutput(cwd);
  }
});

test('a failed final assertion reports stepFailed without publishing earlier checkpoints', chrome, t => {
  const {cwd,capture} = fixture(t, ui, JSON.stringify(pathSteps));
  const result = capture('--steps','steps.json');
  assert.equal(result.status,1); assert.match(result.stderr,/stepFailed.*Step 7: expected hidden/); noOutput(cwd);
});

test('capture markers require bounded data, unique safe names, and actual checks before and after', t => {
  for (const extra of [[['press','Enter']], [['wait',0]], [['wait',2501]], [['wait','500']],
    [['shot','../file']], [['shot','Open']], [['click','more'],['shot','detail']],
    [['shot','open'],['visible','more'],['shot','open']]]) {
    const {cwd,run} = fixture(t,ui,JSON.stringify([['visible','more'],...extra,['visible','more']]));
    assert.match(run('--steps','steps.json').stderr,/Invalid step plan/); noOutput(cwd);
  }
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

const swipeDemo = `<!doctype html><meta charset="utf-8"><style>
body{font:18px system-ui;margin:32px 16px;background:#f8f7f2;color:#18392e}
main{max-width:410px;margin:auto} h1{font-size:25px} h2{margin:0 0 10px;font:600 32px Georgia,serif}
#card{padding:28px 24px;border:1px solid #ccdaca;border-radius:20px;touch-action:pan-y;
background:#e5eedf;user-select:none;cursor:grab}p{margin:0;line-height:1.5}footer{margin-top:20px;font-size:15px}
</style><main><h1>Weekend recipes</h1><section id="card" data-swipe>
<div id="first"><h2>Lemon orzo</h2><p>20 minutes · Serves 2</p></div>
<div id="next" hidden><h2>Garden soup</h2><p>35 minutes · Serves 4</p></div>
</section><footer>Swipe or drag to change recipes.</footer></main><script>
const card = document.querySelector('#card'); let start, moved;
// The expected input comes from the mockup matrix, independent of the driver's touch detection.
const expected = e => e.isTrusted && e.pointerType === (innerWidth < 600 ? 'touch' : 'mouse');
card.onpointerdown = e => {
  start = undefined; moved = false;
  if (!expected(e)) return;
  start = e.clientX; card.setPointerCapture(e.pointerId);
};
card.onpointermove = e => { if (expected(e) && e.buttons && Math.abs(e.clientX-start)>50) moved=true; };
card.onpointerup = e => {
  if (!expected(e) || !moved || Math.abs(e.clientX-start)<55) return;
  document.querySelector('#first').hidden = e.clientX < start;
  document.querySelector('#next').hidden = e.clientX > start;
};</script>`;

test('mockup swipes use a touch pointer on phone and a mouse drag on desktop in both directions', chrome, t => {
  const plan = [['visible','first'],['hidden','next'],['swipe-left','card'],['hidden','first'],
    ['visible','next'],['shot','soup'],['swipe-right','card'],['hidden','next'],['visible','first']];
  const {matrix,file} = fixture(t,swipeDemo,JSON.stringify(plan));
  const run = matrix('mockup','--steps','steps.json','--playwright',engine);
  assert.equal(run.status,0,run.stderr);
  const doc = JSON.parse(fs.readFileSync(file('shots.json')));
  for (const size of ['390x844','1440x900']) {
    const first = fs.readFileSync(file(`shot-${size}.png`));
    const next = fs.readFileSync(file(`shot-${size}-soup.png`));
    assert.notEqual(digest(first),digest(next));
  }
  assert.deepEqual(doc.receipts.filter(r => r.verifiedSteps===9).map(r => r.touch), [true,false]);
});

test('recipe card flags mouse input on phone and touch on desktop', chrome, async t => {
  const {replay} = await import('../toolkit/visual/evidence.mjs');
  const {cwd} = fixture(t,swipeDemo);
  const browser = await require(engine).chromium.launch({channel:'chrome',chromiumSandbox:true,
    env:{HOME:cwd,TMPDIR:cwd,PATH:process.env.PATH}});
  try {
    for (const [width,hasTouch] of [[390,false],[1440,true]]) {
      const page = await browser.newPage({viewport:{width,height:844},hasTouch,offline:true});
      await page.setContent(swipeDemo);
      await assert.rejects(replay(page,[['swipe-left','card'],['visible','next']]),/expected visible/);
      await page.close();
    }
  } finally { await browser.close(); }
});

test('swipe refuses unmarked, covered and inactive targets without publishing partial evidence', chrome, t => {
  for (const [html,reason] of [[swipeDemo.replace(' data-swipe',''),/swipe surface/],
      [swipeDemo+'<button style="position:fixed;inset:0">Cover</button>',/swipe surface/],
      [swipeDemo.replace('>50','>5000'),/expected visible/]]) {
    const {matrix,cwd} = fixture(t,html,'[["swipe-left","card"],["visible","next"]]');
    const run = matrix('mockup','--steps','steps.json','--playwright',engine);
    assert.notEqual(run.status,0); assert.match(run.stderr,reason); noOutput(cwd);
  }
});

test('mockup verdict binds both inspected screenshots without signing off on production', chrome, t => {
  const {cwd,matrix,file} = fixture(t);
  const capture = matrix('mockup','--steps','steps.json','--playwright',engine);
  assert.equal(capture.status,0,capture.stderr);
  const run = (...args) => spawnSync(process.execPath, [script,'--mockup-verdict',...args], {
    cwd, encoding:'utf8', timeout:10000, env:{PATH:process.env.PATH,HOME:cwd,TMPDIR:cwd}
  });
  const before = fs.readdirSync(cwd).sort();
  const why = 'Swipe needed a second try';
  const write = verdict => run(verdict,why,'--inspected');
  assert.notEqual(run('fine',why).status,0);
  assert.notEqual(write('done').status,0);
  const png = file('shot-390x844.png');
  const original = fs.readFileSync(png);
  fs.appendFileSync(png, 'altered');
  assert.notEqual(write('fine').status,0);
  fs.writeFileSync(png,original);
  const shots = file('shots.json');
  const raw = fs.readFileSync(shots);
  for (const i of [0,1]) {
    const changed = JSON.parse(raw);
    const row = changed.receipts[i];
    row.sha256 = (row.sha256[0] === 'a' ? 'b' : 'a') + row.sha256.slice(1);
    fs.writeFileSync(shots, JSON.stringify(changed,null,2)+'\n');
    assert.notEqual(write('fine').status,0);
  }
  const record = JSON.parse(raw);
  record.receipts.pop();
  fs.writeFileSync(shots, JSON.stringify(record,null,2)+'\n');
  assert.notEqual(write('fine').status,0);
  fs.writeFileSync(shots,raw);
  for (const sep of ['\u2028','\u2029']) {
    assert.notEqual(run('fine',`Works${sep}Needs polish`,'--inspected').status,0);
  }
  assert.deepEqual(fs.readdirSync(cwd).sort(),before);
  const r = write('fine');
  assert.equal(r.status,0,r.stderr);
  const log = file('mockup-verdict.json');
  assert.equal(fs.statSync(log).mode & 0o777,0o600);
  const result = JSON.parse(fs.readFileSync(log));
  assert.deepEqual(result, JSON.parse(r.stdout));
  assert.deepEqual([result.verdict,result.why,result.review,result.scope],['fine',why,'UNREVIEWED','mockup']);
  assert.equal(result.shotsSha256,digest(raw));
  assert.deepEqual(result.images,['shot-390x844.png','shot-1440x900.png'].map(name => ({file:name,sha256:digest(fs.readFileSync(file(name)))})));
  assert.notEqual(write('ship').status,0);
  assert.deepEqual(JSON.parse(fs.readFileSync(log)),result);
  assert.deepEqual(fs.readdirSync(cwd).sort(),[...before,'mockup-verdict.json'].sort());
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
