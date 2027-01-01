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
  return extract(id, body, marker, language);
}
function kit(id, book, marker) {
  const file = path.join(__dirname, '../runtime/media', id, 'references', book + '.md');
  return extract(id, fs.readFileSync(file, 'utf8'), marker, 'js');
}
function extract(id, body, marker, language) {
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

chrome('webmotion-2: live reduction detaches parallax without removing the in-place heading fade', async (page,report) => {
  const id = 'accessible-animation';
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.setContent(`<style>${example(id,'0.01ms','css')}${example(id,'.activity-mark','css')}
    body{min-height:200vh} .activity-title{animation-play-state:paused}
    [data-depth]{height:48px;background:linear-gradient(135deg,#174151,#8fc1be)}
    [data-activity]{margin-top:64px}</style><div data-depth aria-hidden="true"></div>
    ${example(id,'data-activity','html')}`);
  await page.addScriptTag({content:scripts(id,'watchMotion')});
  const samples = await page.evaluate(() => {
    const layer = document.querySelector('[data-depth]');
    // A simple host scroll effect; watchMotion must invoke its cleanup before switching modes.
    window.unwatch = watchMotion(matchMedia('(prefers-reduced-motion: reduce)'), reduce => {
      if (reduce) return;
      const move = () => { layer.style.transform = `translateY(${scrollY/4}px)`; };
      addEventListener('scroll',move); move();
      return () => { removeEventListener('scroll',move); layer.style.removeProperty('transform'); };
    });
    const title = document.querySelector('h2'), animation = title.getAnimations()[0];
    return [0,75,150].map(ms => {
      animation.currentTime = ms;
      const {x,y} = title.getBoundingClientRect();
      return [x,y,Number(getComputedStyle(title).opacity),getComputedStyle(title).transform,
        animation.effect.getComputedTiming().duration];
    });
  });
  function verifyFade(frames) {
    assert.ok(frames.every(frame => Math.abs(frame[4] - 150) < .01), 'duration must be 150 ms');
    assert.ok(Math.abs(frames[0][2] - .8) < .001 && Math.abs(frames[2][2] - 1) < .001,
      'expected opacity endpoints 0.8 and 1');
    assert.ok(frames.every(([x,y,opacity,transform]) => x === frames[0][0] && y === frames[0][1] &&
      opacity >= .8 && transform === 'none'));
    assert.ok(frames[0][2] < frames[1][2] && frames[1][2] < frames[2][2]);
  }
  verifyFade(samples);
  const wrong = samples.map(([x,y,,transform], i) => [x,y,[.85,.905,.951][i],transform,300]);
  assert.throws(() => verifyFade(wrong), /duration/);
  assert.throws(() => verifyFade(wrong.map(frame => [...frame.slice(0,4),150])), /endpoints/);
  const scroll = y => page.evaluate(async y => {
    scrollTo(0,y); await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    const layer = document.querySelector('[data-depth]');
    return [scrollY,new DOMMatrixReadOnly(getComputedStyle(layer).transform).m42];
  },y);
  assert.deepEqual(await scroll(40),[40,0]);
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.waitForFunction(() => document.querySelector('[data-depth]').style.transform);
  assert.deepEqual(await scroll(80),[80,20]);
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.waitForFunction(() => !document.querySelector('[data-depth]').style.transform);
  assert.deepEqual(await scroll(120),[120,0]);
  await page.evaluate(() => unwatch()); await page.emulateMedia({reducedMotion:'no-preference'});
  assert.deepEqual(await scroll(160),[160,0]);
  report(`heading opacity ${samples.map(s => s[2]).join(' → ')}; scroll offset removed on reduction`);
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

chrome('webmotion-6: the same route change loses its exit when the owner is replaced', async page => {
  await page.setContent('<header><span aria-hidden="true"></span></header><main><h1>Trails</h1></main>');
  await page.addScriptTag({content:scripts('page-transition-animation','routePreview')});
  const compare = remount => page.evaluate(async remount => {
    const media = matchMedia('(prefers-reduced-motion: reduce)');
    let slot = document.querySelector('header span'), stage = routePreview(slot,media);
    stage.commit('/trails','Trails');
    // Same key, different data: this is not an exit.
    stage.commit('/trails','Coastal trails');
    document.querySelector('main h1').textContent = 'Coastal trails';
    const sameKey = [slot.textContent,slot.getAnimations().length];
    const heading = document.createElement('h1'); heading.textContent = 'Crossings';
    document.querySelector('main').replaceChildren(heading);
    if (remount) {
      stage.dispose();
      const replacement = slot.cloneNode(false); slot.replaceWith(replacement);
      slot = replacement; stage = routePreview(slot,media);
    }
    stage.commit('/crossings',heading.textContent);
    const departure = [slot.textContent,slot.getAnimations().length,heading.innerText];
    const exit = slot.getAnimations()[0];
    if (exit) { exit.finish(); await exit.finished; }
    stage.dispose();
    return {sameKey,departure,settled:slot.textContent};
  },remount);
  const shared = {sameKey:['Coastal trails',0],settled:'Crossings'};
  assert.deepEqual(await compare(false),{...shared,departure:['Coastal trails',1,'Crossings']});
  assert.deepEqual(await compare(true),{...shared,departure:['Crossings',0,'Crossings']});
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.deepEqual(await compare(false),{...shared,departure:['Crossings',0,'Crossings']});
});

chrome('webmotion-15: the full canvas recipe paints one faded link per neighbour at high DPR', async (page, report) => {
  const id = 'particle-system';
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setDeviceMetricsOverride', {...page.viewportSize(),deviceScaleFactor:2,mobile:false});
  await page.setContent('<style>body{margin:0}canvas{display:block}</style><canvas></canvas>');
  await page.addScriptTag({content:[kit(id,'particle-recipes','function start('),
    kit(id,'particle-recipes','function renderNodes('),scripts(id,'seeded','profileLinks')].join('\n')});
  const result = await page.evaluate(() => {
    const paint = () => {
      ctx.clearRect(0,0,W,H);
      const counts = renderNodes();
      const alpha = x => ctx.getImageData(x*DPR,20*DPR,1,1).data[3];
      return {counts, near:alpha(145), boundary:alpha(210), dot:alpha(115)};
    };
    nodes.splice(0,nodes.length,...[115,175,295].map(x => ({x:x*DPR,y:20*DPR,vx:0,vy:0})));
    const initial = paint();  // 115→175 straddles two cells. 175→295 is exactly the cutoff.
    nodes[2].vx = -30*DPR; updateNodes(1);
    const moved = paint();
    const shorter = renderNodes(80);
    nodes.splice(0,nodes.length,...field(innerWidth,innerHeight).map(({x,y}) => ({x:x*DPR,y:y*DPR})));
    const full = paint();
    return {initial,moved,shorter,full,dpr:DPR,alpha:ctx.globalAlpha};
  });
  assert.equal(result.dpr,2);
  assert.ok(Math.abs(result.initial.near - 128) <= 1, `half-opacity link: ${result.initial.near}/255`);
  assert.equal(result.initial.boundary,0);
  assert.equal(result.initial.dot,255);
  assert.ok(Math.abs(result.moved.boundary - 64) <= 1, 'the next frame must reflect the new distance');
  assert.equal(result.initial.counts.drawn,1); assert.equal(result.moved.counts.drawn,2);
  assert.equal(result.shorter.drawn,1);
  await assert.rejects(page.evaluate(() => renderNodes(0)),/radius/);
  assert.equal(result.alpha,1);
  const expected = page.viewportSize().width === 320 ? [901628,397551] : [287525,113459];
  assert.deepEqual(result.full.counts,{tested:expected[0],drawn:expected[1]});
  report(`DPR 2: ${expected[1]} strokes for 2,000 points; half and quarter opacity verified on isolated edges`);
});

chrome('webmotion-15: the constellation redraws a still on resize and stops on a live preference change', async page => {
  const code = marker => kit('particle-system','particle-recipes',marker);
  await page.emulateMedia({reducedMotion:'reduce'});
  await page.setContent('<style>body{margin:0}canvas{display:block}</style><canvas></canvas>');
  await page.addScriptTag({content:code('function start(') + '\n' + code('function renderNodes(')});
  await page.evaluate(() => {
    nodes.splice(0,nodes.length,...[40,100].map(x => ({x,y:80,vx:60,vy:0})));
    window.dispose = mountConstellation();
  });
  const frames = () => page.evaluate(async () => {
    for (let i=0; i<3; i++) await new Promise(resolve => requestAnimationFrame(resolve));
    const {x,y} = nodes[0];
    return [x,y,ctx.getImageData(Math.floor(x),Math.floor(y),1,1).data[3]];
  });
  assert.deepEqual(await frames(),[40,80,255]);
  await page.setViewportSize({width:page.viewportSize().width,height:270});
  await page.waitForFunction(() => canvas.height === innerHeight);
  assert.deepEqual(await frames(),[40,40,255],'resetting the backing store must not erase a static poster');
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.waitForFunction(() => nodes[0].x > 40);
  await page.emulateMedia({reducedMotion:'reduce'});
  const still = await frames();
  assert.ok(still[0] > 40 && still[2] > 0); assert.deepEqual(await frames(),still);
  await page.evaluate(() => dispose());
  await page.emulateMedia({reducedMotion:'no-preference'});
  assert.deepEqual(await frames(),still);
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

chrome('webmotion-17: render the actual aurora at two times and distinguish an unbound clock from a bad program', async (page,report) => {
  const id = 'shader-glsl';
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('Emulation.setDeviceMetricsOverride',{...page.viewportSize(),deviceScaleFactor:3,mobile:false});
  await page.setContent('<style>body{margin:0}canvas{display:block;width:100vw;height:100vh}</style><canvas></canvas>');
  await page.addScriptTag({content:scripts(id,'checkProgram') + '\n' + kit(id,'glsl-cookbook','function inspectField(')});
  // Use the actual field arithmetic, before renderer-specific display encoding. Do not mock Three.js.
  const field = example(id,'float ridge =').split('fragmentShader:`')[1].split('`')[0];
  const source = '#version 300 es\nprecision highp float;\nout vec4 color;\n' +
    field.replace('gl_FragColor','color').replace('#include <colorspace_fragment>', '');
  const probe = (seconds, fragment = source) => page.evaluate(({fragment,seconds}) => {
    const canvas = document.querySelector('canvas');
    const result = inspectField(canvas, fragment, seconds);
    const gl = canvas.getContext('webgl2');
    const read = (x,y) => {
      const buffer = new Uint8Array(4);
      gl.readPixels(x,y,1,1,gl.RGBA,gl.UNSIGNED_BYTE,buffer);
      return [...buffer];
    };
    const w = canvas.width, h = canvas.height;
    return {result,center:read(w/2,h/2),corners:[read(0,0),read(w-1,0),read(0,h-1),read(w-1,h-1)],
      released:gl.getParameter(gl.CURRENT_PROGRAM) === null};
  }, {fragment,seconds});
  const first = await probe(0), later = await probe(1);
  const {width,height} = page.viewportSize();
  assert.deepEqual(first.result,{width:width*2,height:height*2,time:0,pixel:first.center});
  assert.ok(first.released && later.released);
  assert.ok(first.center[0] > 140 && first.center[3] === 255);
  assert.ok(later.center[0] < first.center[0] / 2, 'the ridge must move away from the centre');
  assert.ok(first.corners.every(([r,g,b,a]) => a === 255 && r+g+b > 0 && r+g+b < 40));
  await assert.rejects(probe(-1), /time/);
  await assert.rejects(probe(1,source.replaceAll('u_time','u_clock')), /u_time/);
  await assert.rejects(probe(1,source.replaceAll('u_resolution','u_viewport')), /u_resolution/);
  await assert.rejects(probe(1,source.replace('u_resolution.y','broken.y')), /fragment:.*broken/i);
  assert.deepEqual(await probe(0),first,'a failed compile must not poison the next good draw');
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.deepEqual(await probe(1),first,'reduced motion uses the still at zero');
  report(`DPR 3 capped at 2: centre red ${first.center[0]} → ${later.center[0]} → ${first.center[0]}`);
});

chrome('webmotion-22: measure contrast on the actual composited crop instead of the source colours', async (page,report) => {
  const id = 'glassmorphism';
  await page.setContent(`<style>${example(id,'backdrop-filter:blur(16px)','css')}</style>${example(id,'solid-nav','html')}`);
  await page.addScriptTag({content:scripts(id,'chooseScrim')});
  const link = page.getByRole('link',{name:'Tide times'});
  const box = await link.boundingBox();
  assert.ok(box.width > 20 && box.height > 20);
  assert.equal(await link.evaluate(el => getComputedStyle(el).color),'rgb(255, 255, 255)');
  // Hide lettering only. Leave the blur, tint and grain in the browser compositor.
  const mask = await page.addStyleTag({content:'.photo-nav a {visibility:hidden}'});
  const sample = async (backdrop,plate) => {
    await page.evaluate(({backdrop,plate}) => {
      document.querySelector('.photo-nav').style.background = backdrop;
      document.querySelector('.copy').style.background = plate;
    },{backdrop,plate});
    const png = await page.screenshot({clip:box});
    return page.evaluate(async encoded => {
      const bytes = Uint8Array.from(atob(encoded), c => c.charCodeAt(0));
      const image = await createImageBitmap(new Blob([bytes],{type:'image/png'}));
      const ctx = new OffscreenCanvas(image.width,image.height).getContext('2d');
      ctx.drawImage(image,0,0); image.close();
      const {data} = ctx.getImageData(0,0,ctx.canvas.width,ctx.canvas.height);
      let ratio = Infinity, brightest;
      for (let i=0; i<data.length; i+=4) {
        const rgb = Array.from(data.subarray(i,i+3));
        const [r,g,b] = rgb.map(v => v <= 10 ? v/3294.6 : ((v/255+.055)/1.055)**2.4);
        const contrast = 1.05 / (.05 + .2126*r + .7152*g + .0722*b);
        if (contrast < ratio) { ratio = contrast; brightest = rgb; }
      }
      return {ratio,brightest};
    },png.toString('base64'));
  };
  const dark = await sample('black','transparent'), bright = await sample('white','transparent');
  assert.ok(dark.ratio >= 4.5 && bright.ratio < 4.5);
  const alpha = await page.evaluate(samples => chooseScrim([255,255,255],[0,0,0],samples).alpha,
    [dark.brightest,bright.brightest]);
  const under = await sample('white',`rgb(0 0 0 / ${alpha-.04})`);
  const safe = await sample('white',`rgb(0 0 0 / ${alpha+.06})`);
  const opaque = await sample('white','');
  assert.ok(under.ratio < 4.5 && safe.ratio >= 4.5 && opaque.ratio >= 4.5);
  await mask.evaluate(el => el.remove());
  await page.locator('.photo-nav').evaluate(el => el.style.removeProperty('background'));
  await link.focus(); assert.ok(await link.isVisible());
  report(`white on bright crop: ${[bright,under,safe,opaque].map(x => x.ratio.toFixed(2)).join(' / ')}:1 (none / too thin / margin / opaque)`);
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
