'use strict';
// Run the examples themselves. Browser checks are opt-in; no downloads, server or real routes.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const root = path.join(__dirname, '../collections/webmotion');
const map = require(path.join(root, 'map.json'));
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;

function example(id, language, marker) {
  const {file, heading} = map[id];
  const page = fs.readFileSync(path.join(root, file), 'utf8');
  const section = page.split(`## ${heading}\n`)[1]?.split('\n## ')[0];
  assert.ok(section, `missing ${id} section`);
  const blocks = Array.from(section.matchAll(/^```(\w+)\n([\s\S]*?)^```$/gm))
    .filter(([, lang, body]) => lang === language && body.includes(marker));
  assert.equal(blocks.length, 1, `${id}: expected one ${language} example containing ${marker}`);
  return blocks[0][2];
}
const js = (id, name) => example(id, 'js', `function ${name}(`);
const flip = '60fps-animation', access = 'accessible-animation', route = 'page-transition-animation';
const svg = 'svg-animation', glass = 'glassmorphism';

test('a profiled FLIP target releases its hint on supersession, stop, finish and reduced motion', () => {
  const reorder = vm.runInNewContext(`${js(flip, 'reorder')}\nreorder`);
  const plays = [], trace = [];
  let direction = 1;
  const nodes = [1, -1].map(x => ({
    style: {willChange:'opacity'},
    getBoundingClientRect() { trace.push('read'); return {left:x * direction, top:0}; },
    animate() { trace.push('write'); const a = {cancel() { this.stopped = true; }}; plays.push(a); return a; }
  }));
  const run = reduce => reorder(nodes, () => { direction *= -1; trace.push('commit'); }, reduce, nodes[0]);
  const stopFirst = run(false);
  assert.deepEqual(trace, ['read','read','commit','read','read','write','write']);
  assert.deepEqual(nodes.map(n => n.style.willChange), ['transform', 'opacity']);
  const stopSecond = run(false);
  stopFirst(); plays[0].oncancel(); // An old event or disposer must not release the new owner.
  assert.equal(nodes[0].style.willChange, 'transform');
  assert.ok(plays[0].stopped && !plays[2].stopped);
  stopSecond(); assert.equal(nodes[0].style.willChange, 'opacity');
  run(false); plays[4].onfinish(); assert.equal(nodes[0].style.willChange, 'opacity');
  run(false); run(true);
  assert.equal(plays.length, 8); assert.ok(plays[6].stopped);
  assert.equal(nodes[0].style.willChange, 'opacity');
});

test('an interrupted SVG interpolation cannot overwrite the settled reduced-motion path', () => {
  const morph = vm.runInNewContext(`${js(svg, 'iconMorph')}\niconMorph`);
  const shape = {setAttribute(name, value) { this[name] = value; }};
  const driver = {interpolate: () => p => `midpoint ${p}`};
  const stale = morph(shape, 'A', 'B', driver, false);
  stale(.4); assert.equal(shape.d, 'midpoint 0.4');
  morph(shape, 'B', 'A', driver, true);
  stale(.6); assert.equal(shape.d, 'A');
});

test('a committed caption survives an exit, rejects stale completions and settles on a live preference change', async () => {
  const preview = vm.runInNewContext(`${js(route, 'routePreview')}\nroutePreview`);
  const media = new EventTarget(); media.matches = false;
  const jobs = [];
  const slot = {animate() {
    const job = {cancel() { this.cancelled = true; }};
    job.finished = new Promise(resolve => { job.finish = resolve; });
    jobs.push(job); return job;
  }};
  const stage = preview(slot, media);
  stage.commit('/one', 'One'); stage.commit('/two', 'Two');
  assert.equal(slot.textContent, 'One');
  stage.commit('/three', 'Three');
  assert.equal(jobs.length, 1, 'replacing the destination must not restart the exit');
  assert.ok(!jobs[0].cancelled); assert.equal(slot.textContent, 'One');
  jobs[0].finish(); await new Promise(resolve => setImmediate(resolve));
  assert.equal(slot.textContent, 'Three');
  stage.commit('/four', 'Four'); stage.commit('/three', 'Three');
  assert.equal(slot.textContent, 'Three'); assert.ok(jobs[1].cancelled);
  stage.commit('/four', 'Four');
  // The cancelled exit resolves late while a different exit still owns the caption.
  jobs[1].finish(); await new Promise(resolve => setImmediate(resolve));
  assert.equal(slot.textContent, 'Three', 'a stale completion settled the current exit early');
  assert.equal(jobs.length, 3); assert.ok(!jobs[2].cancelled);
  stage.commit('/unknown', '');
  assert.equal(slot.textContent, ''); assert.ok(jobs[2].cancelled);
  stage.commit('/three', 'Three'); stage.commit('/four', 'Four');
  media.matches = true; media.dispatchEvent(new Event('change'));
  assert.equal(slot.textContent, 'Four'); assert.ok(jobs[3].cancelled);
  stage.commit('/five', 'Five'); assert.equal(slot.textContent, 'Five');
  assert.equal(jobs.length, 4);
  media.matches = false; stage.commit('/six', 'Six'); stage.dispose();
  assert.ok(jobs[4].cancelled);
  slot.textContent = 'new owner'; jobs.slice(1).forEach(job => job.finish());
  await new Promise(resolve => setImmediate(resolve));
  assert.equal(slot.textContent, 'new owner');
});

function browserTest(title, check) {
  test(title, {skip:!engine, timeout:30000}, async t => {
    const browser = await require(engine).chromium.launch({channel:'chrome', chromiumSandbox:true});
    t.after(() => browser.close());
    const page = await browser.newPage({offline:true, serviceWorkers:'block', viewport:{width:320,height:640}});
    const errors = [];
    page.on('pageerror', error => errors.push(error.message));
    await page.route('**/*', request => request.abort());
    page.setDefaultTimeout(4000);
    await check(page);
    assert.deepEqual(errors, []);
  });
}

browserTest('real FLIP, accordion focus and an app-owned caption keep the last committed state', async page => {
  await page.setContent(`<style>${example(flip,'css','.panel[hidden]')}</style>
    <ol><li style="will-change:opacity !important">One</li><li>Two</li></ol>
    ${example(flip,'html','details-toggle')}<span aria-hidden="true" id="caption"></span>`);
  for (const content of [js(flip,'reorder'), js(flip,'wirePanel'), js(route,'routePreview')]) {
    await page.addScriptTag({content});
  }
  const motion = await page.evaluate(() => {
    const list = document.querySelector('ol'), row = list.firstElementChild;
    const stop = reorder(list.children, () => list.append(row), false, row);
    const a = row.getAnimations()[0]; a.pause(); a.currentTime = 0;
    const start = row.getBoundingClientRect().top, hint = row.style.willChange;
    stop();
    window.accordion = wirePanel(document.querySelector('button'), document.querySelector('.panel'));
    return [hint, row.style.willChange, row.style.getPropertyPriority('will-change'),
      start < row.getBoundingClientRect().top, list.firstElementChild.textContent];
  });
  assert.deepEqual(motion, ['transform','opacity','important',true,'Two']);
  await page.getByRole('button',{name:'Details'}).press('Enter');
  await page.getByRole('link',{name:'More'}).focus();
  await page.evaluate(() => accordion.setOpen(false));
  assert.deepEqual(await page.evaluate(() => [document.activeElement.id, document.querySelector('.panel').inert]),
    ['details-toggle', true]);
  for (const width of [320, 1280]) {
    await page.setViewportSize({width,height:640});
    await page.emulateMedia({reducedMotion:'no-preference'});
    const leaving = await page.evaluate(() => {
      const slot = document.querySelector('#caption');
      window.stage = routePreview(slot, matchMedia('(prefers-reduced-motion: reduce)'));
      stage.commit('/one','Original'); stage.commit('/two','Skipped');
      const a = slot.getAnimations()[0]; a.pause(); a.currentTime = a.effect.getTiming().duration / 2;
      const before = Number(getComputedStyle(slot).opacity);
      stage.commit('/three','Final');
      return {before, after:Number(getComputedStyle(slot).opacity), label:slot.textContent,
        sameExit:slot.getAnimations().length === 1 && slot.getAnimations()[0] === a};
    });
    assert.ok(leaving.before > 0 && leaving.before < 1);
    assert.equal(leaving.after, leaving.before, 'the departing caption flashed back to full opacity');
    assert.ok(leaving.sameExit); assert.equal(leaving.label, 'Original');
    const settled = await page.evaluate(async () => {
      const slot = document.querySelector('#caption'), a = slot.getAnimations()[0];
      a.finish(); await a.finished;
      return [slot.textContent, getComputedStyle(slot).opacity, slot.getAnimations().length];
    });
    assert.deepEqual(settled, ['Final','1',0]);
    await page.evaluate(() => {
      stage.commit('/four','Reduced'); document.querySelector('#caption').getAnimations()[0].pause();
    });
    await page.emulateMedia({reducedMotion:'reduce'});
    await page.waitForFunction(() => document.querySelector('#caption').textContent === 'Reduced');
    assert.equal(await page.evaluate(() => document.querySelector('#caption').getAnimations().length), 0);
    await page.evaluate(() => stage.dispose());
  }
});

browserTest('autoplay stops on interaction and preference changes; status never waits for CSS events', async page => {
  await page.clock.install();
  await page.setContent(`${example(access,'html','data-quotes')}<div id="region"></div>
    <span role="status"></span><span id="spinner"></span>`);
  await page.addScriptTag({content:js(access, 'mountQuotes')});
  await page.addScriptTag({content:js(access, 'showActivity')});
  await page.evaluate(() => {
    window.dispose = mountQuotes(document.querySelector('[data-quotes]'),
      matchMedia('(prefers-reduced-motion: reduce)'), 6000);
  });
  const visible = () => page.locator('blockquote:visible').allTextContents();
  const first = await visible(); assert.equal(first.length, 1);
  await page.clock.runFor(6100); const second = await visible();
  assert.equal(second.length, 1); assert.notDeepEqual(second, first);
  await page.getByRole('button',{name:'Pause'}).press('Enter');
  await page.clock.runFor(12100); assert.deepEqual(await visible(), second);
  await page.getByRole('button',{name:'Play'}).press('Enter');
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(() => document.querySelector('[data-play]').getAttribute('aria-disabled') === 'true');
  assert.match(await page.locator('[data-play]').innerText(), /motion off/i);
  await page.clock.runFor(6100); assert.deepEqual(await visible(), second);
  await page.getByRole('button',{name:'Next'}).press('Enter'); assert.deepEqual(await visible(), first);
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.clock.runFor(6100); assert.deepEqual(await visible(), first);
  await page.evaluate(() => dispose());
  assert.equal((await visible()).length, 2);
  assert.deepEqual(await page.evaluate(() => {
    const region = document.querySelector('#region'), label = document.querySelector('[role=status]');
    const spinner = document.querySelector('#spinner');
    showActivity(region, label, spinner, true, true);
    const before = [region.getAttribute('aria-busy'), label.textContent, spinner.hidden];
    showActivity(region, label, spinner, false, true);
    return [...before, region.getAttribute('aria-busy'), label.textContent];
  }), ['true','Loading',true,'false','Loaded']);
});

browserTest('the legacy reset allows a transition event; zero duration is not a universal end signal', async page => {
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.setContent(`<style>${example(access,'css','0.01ms')}
    div {transition-property:opacity} #zero {transition-duration:0s; animation-duration:0s}
    @keyframes test { from {color:blue} to {color:green} }
    .done {opacity:.5; animation-name:test}</style><div id="zero">Zero</div><div id="tiny">Tiny</div>`);
  const events = await page.evaluate(async () => {
    const ends = [];
    for (const event of ['animationend','transitionend']) {
      document.addEventListener(event, e => ends.push(`${e.target.id}:${event}`));
    }
    document.body.getBoundingClientRect();
    document.querySelectorAll('div').forEach(el => el.classList.add('done'));
    await Promise.all(document.getAnimations().map(a => a.finished));
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    return ends.sort();
  });
  assert.deepEqual(events, ['tiny:animationend','tiny:transitionend','zero:animationend']);
});

browserTest('disclosure morph and glass nav work at phone and desktop widths, including a live solid fallback', async page => {
  const css = [example(svg,'css','.menu-toggle'),example(glass,'css','backdrop-filter:blur(16px)'),
    example(glass,'css','.sheen { display:block')].join('\n');
  await page.setContent(`<style>${css}</style>${example(svg,'html','menu-toggle')}${example(glass,'html','solid-nav')}`);
  await page.addScriptTag({content:js(svg, 'wireMenu')});
  await page.evaluate(() => {
    const toggle = document.querySelector('.menu-toggle');
    window.dispose = wireMenu(toggle, document.getElementById(toggle.getAttribute('aria-controls')));
  });
  const toggle = page.locator('.menu-toggle');
  const panel = page.locator('.glass');
  const state = () => panel.evaluate(el => {
    const s = getComputedStyle(el), link = el.querySelector('a');
    const plate = getComputedStyle(el.querySelector('.copy'));
    const lum = value => value.match(/\d+/g).slice(0,3).reduce((sum, channel, i) => {
      const n = channel / 255;
      return sum + [.2126,.7152,.0722][i] * (n <= .04045 ? n/12.92 : ((n+.055)/1.055)**2.4);
    }, 0);
    const light = lum(getComputedStyle(link).color), dark = lum(plate.backgroundColor);
    return {filter:s.backdropFilter, fill:s.backgroundColor, fits:document.documentElement.scrollWidth <= innerWidth,
      passes:plate.backgroundColor.startsWith('rgb(') && (light+.05)/(dark+.05) >= 4.5};
  });
  for (const width of [320, 1280]) {
    await page.mouse.move(0,0);
    await page.setViewportSize({width,height:640});
    await page.emulateMedia({reducedMotion:'no-preference'});
    const normal = await state(); assert.ok(normal.fits && normal.passes);
    assert.match(normal.filter, /blur\(16px\)/);
    await panel.hover();
    const sweep = await panel.evaluate(el => {
      const sheen = el.querySelector('.sheen');
      window.sweep = sheen.getAnimations().find(a => a.transitionProperty === 'transform');
      if (!window.sweep) throw new Error('hover did not start a sheen transform transition');
      const a = window.sweep;
      a.pause(); a.currentTime = a.effect.getTiming().duration / 2;
      const x = new DOMMatrixReadOnly(getComputedStyle(sheen).transform).m41;
      return {x, width:sheen.getBoundingClientRect().width, progress:a.effect.getComputedTiming().progress};
    });
    // Between -110% and +110% the symmetric sweep must pass through the centre.
    assert.ok(sweep.width > 0 && Math.abs(sweep.x) < 1);
    assert.ok(sweep.progress > 0 && sweep.progress < 1);
    assert.equal((await state()).filter, normal.filter);
    await toggle.press('Enter');
    assert.equal(await toggle.getAttribute('aria-expanded'), 'true');
    await page.emulateMedia({reducedMotion:'reduce'});
    const opened = await toggle.evaluate(button => {
      const bars = button.querySelectorAll('path');
      const center = path => {
        const box = path.getBBox();
        return new DOMPoint(box.x+box.width/2,box.y+box.height/2).matrixTransform(path.getScreenCTM());
      };
      const a = center(bars[0]), b = center(bars[2]);
      return [getComputedStyle(bars[1]).opacity, Math.hypot(a.x-b.x,a.y-b.y) < .1,
        button.getAnimations({subtree:true}).length];
    });
    assert.deepEqual(opened, ['0',true,0]);
    assert.deepEqual(await panel.evaluate(el => {
      const sheen = el.querySelector('.sheen');
      const x = new DOMMatrixReadOnly(getComputedStyle(sheen).transform).m41;
      return [window.sweep.playState, el.getAnimations({subtree:true}).length,
        x < -sheen.getBoundingClientRect().width];
    }), ['idle',0,true]);
    await page.keyboard.press('Tab');
    assert.equal(await page.evaluate(() => document.activeElement.tagName), 'A');
    await page.keyboard.press('Escape');
    assert.deepEqual(await toggle.evaluate(b => [b === document.activeElement,b.getAttribute('aria-expanded')]), [true,'false']);
    await page.locator('#solid-nav').check(); await panel.hover();
    assert.deepEqual(await state(), {filter:'none',fill:'rgb(23, 35, 49)',fits:true,passes:true});
    await page.locator('#solid-nav').uncheck();
  }
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setEmulatedMedia', {features:[{name:'prefers-reduced-transparency',value:'reduce'}]});
  assert.deepEqual(await state(), {filter:'none',fill:'rgb(23, 35, 49)',fits:true,passes:true});
  // Negative control: a white plate behind the light links must fail this same rendered contrast check.
  const badPlate = await page.addStyleTag({content:'.glass .copy {background:white !important}'});
  assert.equal((await state()).passes, false);
  await badPlate.evaluate(el => el.remove());
  assert.ok((await state()).passes);
  await page.emulateMedia({forcedColors:'active'});
  assert.equal((await state()).filter, 'none');
});
