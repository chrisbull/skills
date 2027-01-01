'use strict';
// Exercise the published snippets, not a second implementation. Chrome is opt-in and offline.
const assert = require('node:assert/strict');
const test = require('node:test');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname, '../collections/webmotion');
const guide = require(path.join(root, 'map.json'));
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const size = '60fps-animation', access = 'accessible-animation', routes = 'page-transition-animation';
const vector = 'svg-animation', glass = 'glassmorphism';
function block(topic, lang, token) {
  const {file, heading} = guide[topic];
  const section = fs.readFileSync(path.join(root, file), 'utf8').split(`## ${heading}\n`)[1].split('\n## ')[0];
  const matches = [...section.matchAll(/^```(\w+)\n([\s\S]+?)^```$/gm)]
    .filter(([, tag, body]) => tag === lang && body.includes(token));
  assert.equal(matches.length, 1, `${topic}: expected one ${lang} block for ${token}`);
  return matches[0][2];
}
const js = (topic, name) => block(topic,'js',`function ${name}(`);
const load = (topic, name) => vm.runInNewContext(`${js(topic, name)}\n${name}`);
const triangle = 'M 4 4 L 20 12 L 4 20 Z', square = 'M 4 4 L 20 4 L 20 20 L 4 20 Z';

test('a real stand-alone interpolator handles unequal corners and rejects unsupported SVG', () => {
  const at = load(vector,'interpolatePolygon');
  const draw = at(triangle, square);
  assert.equal(draw(0), triangle); assert.equal(draw(1), square);
  assert.notEqual(draw(.5), triangle); assert.notEqual(draw(.5), square);
  assert.notEqual(draw(.25), draw(.75));
  assert.doesNotMatch(draw(.5), /NaN|Infinity/);
  for (const invalid of [triangle.slice(0,-2), `${triangle} ${square}`, 'M 4 4 Q 20 4 L 4 20 Z',
    'M 4 4 L 4 20 L 20 12 Z', 'M 4 4 L 12 12 L 20 20 Z', 'M 4 4 L NaN 5 L 4 20 Z']) {
    assert.throws(() => at(invalid, square), /polygon/i);
  }
});

test('scrim selection uses the weakest crop, unrounded contrast and both ink directions', () => {
  const choose = load(glass,'chooseScrim');
  const white = [255,255,255], black = [0,0,0];
  assert.equal(choose(white, black, [black]).alpha, 0);
  const dark = choose(white, black, [black,white]);
  assert.equal(dark.alpha, .54); assert.ok(dark.ratio >= 4.5);
  const light = choose(black, white, [white,black]);
  assert.equal(light.alpha, .46); assert.ok(light.ratio >= 4.5);
  assert.equal(choose(white, white, [white]), null);
  assert.throws(() => choose(white, black, []), /sample/i);
  assert.throws(() => choose(white, black, [[300,0,0]]), /sample/i);
});

test('frame summaries distinguish p95 intervals from actual measured GPU time', () => {
  const stats = load(glass,'frameSummary');
  const samples = Array.from({length:21}, (_, i) => i*10 + (i >= 10 ? 15 : 0) + (i === 20 ? 50 : 0));
  const result = stats(samples, 16.7);
  assert.equal(result.intervals, 20); assert.equal(result.p95ms, 25);
  assert.equal(result.overBudget, 2);
  assert.throws(() => stats([0, 12, 8], 16.7)); assert.throws(() => stats([],16.7));
});

let browser;
test.before(async () => {
  if (engine) browser = await require(engine).chromium.launch({channel:'chrome', chromiumSandbox:true});
});
test.after(async () => { await browser?.close(); });
function rendered(name, run) {
  test(name, {skip:!engine, timeout:30000}, async () => {
    for (const width of [320,1280]) {
      const page = await browser.newPage({viewport:{width,height:680},offline:true,serviceWorkers:'block'});
      try {
        const errors = [];
        page.on('pageerror', e => errors.push(e.message)); page.setDefaultTimeout(4000);
        await page.route('**/*', route => route.abort());
        await run(page, width);
        assert.ok(await page.evaluate(() => document.documentElement.scrollWidth <= innerWidth));
        assert.deepEqual(errors, []);
      } finally { await page.close(); }
    }
  });
}

rendered('a real layout change scales only the card surface, including during reversal', async (page, width) => {
  await page.setContent(`<style>${block(size,'css','.fit-card')}</style>${block(size,'html','fit-card')}`);
  await page.addScriptTag({content:js(size,'wireCardSize')});
  const results = await page.evaluate(async () => {
    await document.fonts.ready;
    const card = document.querySelector('.fit-card'), skin = card.querySelector('.skin');
    const text = card.querySelector('.caption'), range = new Range(); range.selectNodeContents(text);
    const ink = () => range.getBoundingClientRect().width, box = () => skin.getBoundingClientRect().width;
    window.teardown = wireCardSize(card, matchMedia('(prefers-reduced-motion: reduce)'));
    const first = box(), before = ink(); card.click();
    const final = card.getBoundingClientRect().width;
    const hold = fraction => {
      for (const a of card.getAnimations({subtree:true})) {
        a.pause(); a.currentTime = a.effect.getTiming().duration * fraction;
      }
    };
    hold(.5);
    const half = box(), during = ink();
    card.click(); hold(0); const reverse = box();
    const bad = document.createElement('style');
    bad.textContent = '.fit-card {transform:scale(1.2)}'; document.head.append(bad);
    const distorted = ink(); bad.remove();
    return {first,final,before,half,during,reverse,distorted,restored:ink()};
  });
  assert.ok(results.first < results.half && results.half < results.final);
  if (width === 1280) assert.deepEqual([results.first,results.final], [300,320]);
  assert.ok(Math.abs(results.reverse-results.half) < .1);
  const sharp = width => Math.abs(width-results.before) < .1;
  assert.ok(sharp(results.during) && !sharp(results.distorted) && sharp(results.restored));
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(() => !document.querySelector('.skin').getAnimations().length);
  await page.getByRole('button').press('Enter');
  assert.equal(await page.getByRole('button').getAttribute('aria-pressed'), 'true');
  assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
  await page.evaluate(() => teardown());
});

rendered('loading remains useful without motion; real CSS end events distinguish zero, tiny and cancellation', async page => {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.setContent(`<style>${block(access,'css','0.01ms')}${block(access,'css','.end-probe')}
    ${block(access,'css','.activity-mark')}</style>${block(access,'html','data-activity')}`);
  for (const fn of ['activityFeedback','traceCssEnds']) await page.addScriptTag({content:js(access,fn)});
  const sortedEvents = async () => [...await page.evaluate(() => traceCssEnds())].sort();
  const expected = ['tiny:animationend','tiny:transitionend','zero:animationend'];
  assert.deepEqual(await sortedEvents(), expected);
  const zeroed = await page.addStyleTag({content:'.end-probe[data-test=tiny]{transition-duration:0s}'});
  assert.deepEqual(await sortedEvents(), ['tiny:animationend','zero:animationend']);
  await zeroed.evaluate(el => el.remove());
  assert.deepEqual(await sortedEvents(), expected);
  assert.equal(await page.locator('.end-probe').count(),0);
  await page.evaluate(() => {
    window.feedback = activityFeedback(document.querySelector('[data-activity]'),
      matchMedia('(prefers-reduced-motion: reduce)'));
    feedback.set('loading');
  });
  const status = page.getByRole('status'), mark = page.locator('.activity-mark');
  assert.equal(await status.innerText(), 'Loading'); assert.ok(await mark.isHidden());
  const labelStart = (await status.boundingBox()).x;
  await page.emulateMedia({reducedMotion:'no-preference'});
  await mark.waitFor({state:'visible'}); assert.equal(await mark.evaluate(el => el.getAnimations().length), 1);
  assert.equal((await status.boundingBox()).x, labelStart, 'a preference change must not shift the label');
  await page.emulateMedia({reducedMotion:'reduce'}); await mark.waitFor({state:'hidden'});
  assert.equal(await status.innerText(), 'Loading');
  await page.evaluate(() => feedback.set('error'));
  assert.match(await status.innerText(), /failed/i);
  assert.equal(await page.locator('[aria-busy]').getAttribute('aria-busy'), 'false');
  await page.evaluate(() => {feedback.set('loaded'); feedback.dispose();});
  assert.equal(await status.innerText(), 'Loaded');
});

rendered('a stable control survives real View Transitions, skipped snapshots and the direct fallback', async page => {
  await page.setContent(`<style>${block(routes,'css','view-transition-name: selected-cover')}</style>
    ${block(routes,'html','data-reading')}`);
  for (const fn of ['swapView','wireReading']) await page.addScriptTag({content:js(routes,fn)});
  await page.evaluate(() => {
    const native = document.startViewTransition.bind(document);
    window.starts = 0;
    document.startViewTransition = update => { starts++; return window.vt = native(update); };
    const root = document.querySelector('[data-reading]');
    window.control = root.querySelector('button');
    window.unwire = wireReading(root, matchMedia('(prefers-reduced-motion: reduce)'));
  });
  const button = page.getByRole('button');
  await button.press('Enter');
  const snapshot = await page.evaluate(async () => {
    await window.vt.ready;
    const result = [control === document.activeElement,control.getAttribute('aria-expanded'),
      document.querySelectorAll('[data-selected-cover]:not([hidden])').length, starts];
    window.vt.skipTransition(); await window.vt.finished;
    return result;
  });
  assert.deepEqual(snapshot, [true,'true',1,1]);
  await page.emulateMedia({reducedMotion:'reduce'}); await button.press('Space');
  assert.equal(await button.getAttribute('aria-expanded'),'false');
  assert.equal(await page.evaluate(() => starts),1);
  await page.evaluate(() => { document.startViewTransition = undefined; });
  await page.emulateMedia({reducedMotion:'no-preference'}); await button.press('Enter');
  assert.equal(await button.getAttribute('aria-expanded'),'true');
  await page.evaluate(() => unwire()); await button.press('Enter');
  assert.equal(await button.getAttribute('aria-expanded'),'true');
});

rendered('unequal closed shapes interpolate in real SVG and settle to the exact authored path', async page => {
  await page.setContent(block(vector, 'html', 'id="badge"'));
  for (const fn of ['iconMorph','interpolatePolygon','wireBadge']) await page.addScriptTag({content:js(vector,fn)});
  const frames = await page.evaluate(({triangle,square}) => {
    const path = document.querySelector('path'), adapter = {interpolate:interpolatePolygon};
    const seek = iconMorph(path,triangle,square,adapter,false);
    const samples = [0,.5,1].map(t => { seek(t); return [path.getAttribute('d'),path.getTotalLength()]; });
    iconMorph(path,square,triangle,adapter,true); seek(.5);
    return [samples,path.getAttribute('d')];
  }, {triangle,square});
  const [[start,mid,end], restored] = frames;
  assert.equal(start[0],triangle); assert.equal(end[0],square); assert.equal(restored,triangle);
  assert.ok(mid[1] > 0 && mid[1] !== start[1] && mid[1] !== end[1]);
  await page.evaluate(() => {
    window.disposeBadge = wireBadge(document.querySelector('#badge'), document.querySelector('#shape'),
      matchMedia('(prefers-reduced-motion: reduce)'));
    const range = document.querySelector('#shape'); range.value = '50'; range.dispatchEvent(new Event('input'));
  });
  const shape = page.locator('#badge');
  assert.equal(await shape.getAttribute('d'), mid[0]);
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(d => document.querySelector('#badge').getAttribute('d') === d, square);
  await page.getByRole('slider').press('ArrowLeft');
  assert.equal(await shape.getAttribute('d'), triangle);
  await page.evaluate(() => disposeBadge()); await page.getByRole('slider').press('End');
  assert.equal(await shape.getAttribute('d'),triangle);
});

rendered('compare fixed blur to solid over the same motion, reject missing blur and restore the fixture', async (page, width) => {
  await page.setContent(`<style>${block(glass,'css','backdrop-filter:blur(16px)')}
    ${block(glass,'css','data-frost-test')}</style>${block(glass,'html','solid-nav')}`);
  await page.addScriptTag({content:js(glass,'compareFrost')});
  const compare = () => page.evaluate(() => compareFrost(document.querySelector('.photo-nav'), 8, 1000/60));
  const results = await compare();
  assert.equal(results.solid.filter, 'none'); assert.match(results.frost.filter, /blur\(16px\)/);
  for (const stats of [results.solid,results.frost]) {
    assert.equal(stats.intervals,8); assert.ok(stats.p95ms>0 && stats.pixels>0);
  }
  const cleaned = async () => {
    assert.equal(await page.locator('[data-frost-test]').count(), 0);
    assert.equal(await page.locator('#solid-nav').isChecked(), false);
    assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
  };
  for (const [content,reason] of [
    ['.glass {transform:translateY(110vh)}', /not fully visible/],
    ['.glass {transform:translateX(-50%)}', /not fully visible/],
    ['.photo-nav {height:3rem; overflow:hidden}', /not fully visible/],
    ['#solid-nav:checked ~ .glass {top:4px}', /geometry/], // The two passes must agree.
    ['.glass {backdrop-filter:none !important}', /filter unavailable/]
  ]) {
    const bad = await page.addStyleTag({content});
    await assert.rejects(compare(), reason); await bad.evaluate(el => el.remove()); await cleaned();
  }
  const start = () => page.evaluate(() => {
    window.trial = compareFrost(document.querySelector('.photo-nav'), 30).then(() => 'finished', e => e.message);
  });
  const interrupted = async () => {
    assert.match(await page.evaluate(() => window.trial), /geometry|viewport|DPR/);
    await cleaned();
  };
  for (const change of [{top:'3px'},{paddingBottom:'4px'}]) {
    await start();
    await page.locator('.glass').evaluate((el, css) => { Object.assign(el.style,css); },change);
    await interrupted(); await page.locator('.glass').evaluate(el => el.removeAttribute('style'));
  }
  await start(); await page.setViewportSize({width,height:700}); await interrupted();
  await page.setViewportSize({width,height:680});
  const cdp = await page.context().newCDPSession(page);
  await start();
  await cdp.send('Emulation.setDeviceMetricsOverride',{width,height:680,deviceScaleFactor:2,mobile:false});
  assert.equal(await page.evaluate(() => devicePixelRatio),2); await interrupted();
  await cdp.send('Emulation.setDeviceMetricsOverride',{width,height:680,deviceScaleFactor:1,mobile:false});
  assert.equal((await compare()).frost.pixels, results.frost.pixels);
  await page.locator('#solid-nav').check();
  await page.evaluate(() => {
    window.aborted = compareFrost(document.querySelector('.photo-nav'), 600).then(() => 'finished', e => e.message);
  });
  assert.equal(await page.locator('[data-frost-test]').count(),1);
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.match(await page.evaluate(() => window.aborted), /motion setting changed/);
  await assert.rejects(compare(), /motion disabled/);
  assert.equal(await page.locator('[data-frost-test]').count(), 0);
  assert.equal(await page.locator('#solid-nav').isChecked(), true);
  assert.equal(await page.evaluate(() => document.getAnimations().length), 0);
});
