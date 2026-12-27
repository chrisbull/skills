'use strict';
// Public examples only. No framework, upstream fixtures, network or generated snapshots.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const test = require('node:test');
const vm = require('node:vm');
const directory = path.join(__dirname, '../collections/webmotion');
const index = require(path.join(directory, 'map.json'));
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
function example(id, marker, language = 'js') {
  const {file,heading} = index[id];
  const body = fs.readFileSync(path.join(directory, file), 'utf8').split(`## ${heading}\n`)[1].split('\n## ')[0];
  const matches = [...body.matchAll(/^```(\w+)\n([\s\S]*?)^```$/gm)]
    .filter(([,lang,code]) => lang === language && code.includes(marker));
  assert.equal(matches.length, 1, `${id}: expected one ${language} example for ${marker}`);
  return matches[0][2];
}
const scripts = (id, ...names) => names.map(name => example(id, `function ${name}(`)).join('\n');

test('webmotion-15: identical totals can conceal duplicate, substituted or incorrectly faded links', t => {
  const code = scripts('particle-system', 'seeded', 'connect', 'profileLinks', 'verifyLinks');
  const {verifyLinks, field} = vm.runInNewContext(`${code}\n({verifyLinks,field})`);
  const small = [{x:-1,y:10},{x:59,y:10},{x:119,y:10}];
  assert.equal(verifyLinks(small,120).links, 2); // Only 0↔1 and 1↔2; exactly 120 is excluded.
  for (const [i,j,alpha,reason] of [[0,1,.5,/duplicate/],[0,2,.5,/unexpected/],[1,2,.75,/alpha/]]) {
    assert.throws(() => verifyLinks(small,120,(_nodes,_radius,link) => {
      link(0,1,.5); link(i,j,alpha); return 3;
    }), reason);
  }
  assert.throws(() => verifyLinks(small,120,() => 0), /missing/);
  assert.throws(() => verifyLinks(Array(4097).fill({x:0,y:0}),120), /4096/);
  for (const [width,tests,links] of [[320,901628,397551],[1280,287525,113459]]) {
    const row = verifyLinks(field(width,540),120);
    assert.equal(row.tested, tests); assert.equal(row.links,links);
    t.diagnostic(`${width}×540: ${row.tested} candidate pairs, ${row.links} correct links`);
  }
  const dense = verifyLinks(Array(300).fill({x:0,y:0}),120);
  assert.equal(dense.tested,44850); assert.equal(dense.links,44850);
});

let browser;
test.before(async () => {
  if (!engine) return;
  assert.ok(path.isAbsolute(engine) && ['playwright-core','playwright'].includes(path.basename(engine)));
  browser = await require(engine).chromium.launch({channel:'chrome', chromiumSandbox:true});
});
test.after(async () => { await browser?.close(); });
function chrome(title, run) {
  test(title, {skip:!engine && 'requires local Playwright and Chrome',timeout:30000}, async t => {
    for (const width of [320,1280]) {
      const page = await browser.newPage({offline:true,serviceWorkers:'block',deviceScaleFactor:1,
        viewport:{width,height:540}});
      const errors = [];
      try {
        page.setDefaultTimeout(4000);
        page.on('pageerror', error => errors.push(error.message));
        await page.route('**/*', r => r.abort());
        await run(page, message => t.diagnostic(`${width}×540: ${message}`));
        assert.deepEqual(errors, []);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
      } finally { await page.close(); }
    }
  });
}

chrome('webmotion-2: hydration cannot start rotation under a reader or override an existing focus', async page => {
  const id = 'accessible-animation';
  await page.clock.install();
  await page.setContent(example(id,'data-quotes','html'));
  await page.addScriptTag({content:scripts(id,'mountQuotes')});
  const mount = () => page.evaluate(() => {
    window.stopQuotes = mountQuotes(document.querySelector('[data-quotes]'),
      matchMedia('(prefers-reduced-motion: reduce)'),6000);
  });
  const text = () => page.locator('blockquote:visible').innerText();
  const first = await page.locator('blockquote').first().innerText();
  const second = await page.locator('blockquote').last().innerText();
  await page.locator('blockquote').last().hover();
  await mount(); assert.equal(await text(),second,'keep the hovered quote at hydration');
  await page.clock.runFor(6100);
  assert.equal(await text(),second,'a pointer already inside must prevent autoplay');
  await page.evaluate(() => stopQuotes()); await page.mouse.move(0,0);
  await page.evaluate(() => { Object.defineProperty(document,'hidden',{configurable:true,value:true}); });
  await mount(); await page.clock.runFor(6100);
  assert.equal(await text(),first,'a hidden page should not start a timer');
  await page.evaluate(() => { stopQuotes(); delete document.hidden; });
  await mount(); await page.clock.runFor(6100);
  assert.equal(await text(),second,'autoplay still starts without a reader or restriction');
  await page.evaluate(() => stopQuotes());
  await page.locator('blockquote').last().evaluate(el => { el.tabIndex = -1; el.focus(); });
  await mount(); await page.clock.runFor(6100);
  assert.equal(await text(),second); assert.ok(await page.locator('blockquote').last().evaluate(el => el === document.activeElement));
  await page.getByRole('button',{name:'Play'}).press('Enter'); await page.clock.runFor(6100);
  assert.equal(await text(),first,'manual play must still work');
  await page.evaluate(() => {
    Object.defineProperty(document,'hidden',{configurable:true,value:true});
    document.dispatchEvent(new Event('visibilitychange'));
    delete document.hidden; document.dispatchEvent(new Event('visibilitychange'));
  });
  await page.clock.runFor(6100); assert.equal(await text(),first);
  await page.evaluate(() => stopQuotes());
});

chrome('webmotion-6: a duplicate snapshot name skips the animation, not the committed update', async page => {
  const id = 'page-transition-animation';
  await page.setContent(`<style>${example(id,'view-transition-name: selected-cover','css')}</style>
    ${example(id,'data-reading','html')}<div data-selected-cover>Duplicate name</div>`);
  await page.addScriptTag({content:scripts(id,'swapView')});
  const result = await page.evaluate(async () => {
    const owner = document.querySelector('section'), button = owner.querySelector('button');
    const failures = []; let native, calls = 0;
    window.addEventListener('unhandledrejection', event => { failures.push(event.reason.name); event.preventDefault(); });
    const platform = {startViewTransition(update) {
      native = document.startViewTransition(update);
      return native;
    }};
    button.focus();
    await swapView(platform,false,() => {
      calls++; owner.querySelector('p').hidden = true; owner.querySelector('article').hidden = false;
      button.setAttribute('aria-expanded','true');
    });
    await native.finished;
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const reason = await native.ready.then(() => 'animated', e => e.name);
    return [calls,reason,button === document.activeElement,owner === document.querySelector('section'),
      owner.querySelector('article').hidden,failures];
  });
  assert.deepEqual(result,[1,'InvalidStateError',true,true,false,[]]);
});

chrome('webmotion-17: a clear-colour collision and a discarded pixel require different diagnoses', async (page, report) => {
  await page.setContent('<style>body{margin:0}canvas{display:block}</style><canvas></canvas>');
  await page.addScriptTag({content:scripts('shader-glsl','checkProgram','probeQuad')});
  const observed = await page.evaluate(() => {
    const canvas = document.querySelector('canvas'); canvas.width=innerWidth; canvas.height=innerHeight;
    const solid = probeSource('color = vec4(0.,1.,0.,1.);');
    const sample = source => [[0,1,0,1],[1,0,1,1]].map(clear => {
      const result = probeQuad(canvas,source,clear);
      if (!result.vertexOK || !result.fragmentOK || !result.linked) throw Error(result.log || 'unlinked control');
      return result.pixel;
    });
    const pixels = {green:sample(solid),discard:sample(quadControls.discard),black:sample(quadControls.black)};
    canvas.width = 0;
    try { probeQuad(canvas,solid); } catch (error) { pixels.empty = error.message; }
    return pixels;
  });
  const green=[0,255,0,255], magenta=[255,0,255,255], black=[0,0,0,255];
  assert.deepEqual(observed.green,[green,green]); assert.deepEqual(observed.discard,[green,magenta]);
  assert.deepEqual(observed.black,[black,black]); assert.match(observed.empty,/empty/);
  report('green survives both clears; discard follows the clear; black stays opaque');
});

chrome('webmotion-22: reject hidden extra blur work in a supposed single-filter comparison', async (page,report) => {
  const id = 'glassmorphism';
  await page.setContent(`<style>${example(id,'backdrop-filter:blur(16px)','css')}
    ${example(id,'data-frost-test','css')}</style>${example(id,'solid-nav','html')}`);
  await page.addScriptTag({content:scripts(id,'compareFrost')});
  const measure = () => page.evaluate(() => compareFrost(document.querySelector('.photo-nav'),8));
  for (const selector of ['.photo-nav','.glass .copy','.glass::before']) {
    const bad = await page.addStyleTag({content:`${selector}{content:'';backdrop-filter:blur(4px)}`});
    await assert.rejects(measure(),/extra backdrop filter/);
    await bad.evaluate(el => el.remove());
    assert.equal(await page.locator('[data-frost-test]').count(),0);
    assert.equal(await page.locator('#solid-nav').isChecked(),false);
    assert.equal(await page.evaluate(() => document.getAnimations().length),0);
  }
  const result = await measure();
  assert.equal(result.solid.filter,'none'); assert.match(result.frost.filter,/blur\(16px\)/);
  assert.equal(result.solid.pixels,result.frost.pixels);
  report(`${result.frost.pixels} physical pixels, ${result.frost.intervals} intervals per mode`);
});
