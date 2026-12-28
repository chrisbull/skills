// Optional checks for self-contained, reviewed HTML. No page-supplied expressions or selectors.
import {closeSync, constants, fstatSync, openSync, readSync} from 'node:fs';
import {createHash} from 'node:crypto';
import {basename} from 'node:path';
import {localFile} from '../../runtime/media/local.mjs';

function snapshot(path, limit) {
  if (/\.env/i.test(basename(path))) throw new Error('Use a public fixture name.');
  const fd = openSync(localFile(path), constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
  try {
    const stat = fstatSync(fd);
    if (!stat.isFile() || stat.nlink !== 1 || !stat.size || stat.size > limit) throw new Error('Invalid fixture.');
    const raw = Buffer.alloc(stat.size);
    if (readSync(fd, raw) !== raw.length) throw new Error('Incomplete fixture.');
    const after = fstatSync(fd);
    if (stat.size !== after.size || stat.ctimeMs !== after.ctimeMs) throw new Error('Changed fixture.');
    return {raw, sha: createHash('sha256').update(raw).digest('hex')};
  } finally { closeSync(fd); }
}

// Compare a private capture with the bytes the operator inspected. Not proof of authorship,
// a human gesture or an independent review. Only read the two fixed final image paths.
export function mockupVerdict(verdict, why) {
  if (!['ship','fine','dud'].includes(verdict) || !why?.trim() || why.length > 1000 || /[\p{Cc}\p{Cs}\p{Zl}\p{Zp}]/u.test(why)) {
    throw new Error('Expected a prototype verdict and a single-line reason.');
  }
  try {
    const {raw,sha} = snapshot('shots.json', 1 << 20);
    const doc = JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(raw));
    if (!raw.equals(Buffer.from(JSON.stringify(doc,null,2)+'\n')) || doc.matrix !== 'mockup' ||
        doc.visualReview !== 'required' || !Array.isArray(doc.receipts)) throw new Error();
    const final = doc.receipts.filter(row => !Object.hasOwn(row,'checkpoint'));
    if (final.length !== 2) throw new Error();
    const images = [[390,844,3],[1440,900,1]].map(([w,h,scale],i) => {
      const file = `shot-${w}x${h}.png`;
      const row = final[i];
      if (row.file !== file || row.width !== w || row.height !== h || row.deviceScaleFactor !== scale ||
          row.overflow !== 0 || row.touch !== (i === 0)) throw new Error();
      const png = snapshot(file, 32 << 20);
      if (png.sha !== row.sha256 || png.raw.toString('hex',0,16) !== '89504e470d0a1a0a0000000d49484452' ||
          png.raw.readUInt32BE(16) !== w*scale || png.raw.readUInt32BE(20) !== h*scale ||
          png.raw.subarray(-12).toString('hex') !== '0000000049454e44ae426082') throw new Error();
      return {file,sha256:png.sha};
    });
    return {scope:'mockup',review:'UNREVIEWED',verdict,why,shotsSha256:sha,images};
  } catch { throw new Error('Check the mockup capture, both final PNGs and their hashes before logging a verdict.'); }
}

const isAssertion = op => ['visible','hidden','expanded','collapsed','fits'].includes(op);
const validId = id => typeof id === 'string' && /^[a-zA-Z][\w-]{0,63}$/.test(id);

export function stepPlan(name) {
  try {
    if (!/^[A-Za-z0-9_][\w.-]{0,119}\.json$/.test(name)) throw new Error();
    const {raw, sha} = snapshot(name, 16384);
    const rows = JSON.parse(new TextDecoder('utf-8', {fatal:true}).decode(raw));
    if (!Array.isArray(rows) || !rows.length || rows.length > 16) throw new Error();
    const checkpoints = new Set();
    let checked = false, wait = 0, swiped = false;
    for (const row of rows) {
      if (!Array.isArray(row)) throw new Error();
      const [op,arg,id] = row;
      if (op !== 'wait') {
        if (swiped && !isAssertion(op)) throw new Error();
        swiped = op === 'swipe-left' || op === 'swipe-right';
      }
      if (op === 'click' && row.length === 3) {
        // An extra literal check, never a selector. Permit simple labels in replay Markdown.
        if (!validId(id) || typeof arg !== 'string' || !/^text=[\p{L}\p{N}][\p{L}\p{M}\p{N} -]{0,63}$/u.test(arg) ||
            arg.endsWith(' ') || arg.includes('  ')) throw new Error();
      } else if (row.length !== 2) throw new Error();
      else if (op === 'wait') {
        if (!Number.isInteger(arg) || arg < 1 || arg > 2500 || (wait += arg) > 5000) throw new Error();
      } else if (op === 'press') {
        if (arg !== 'Escape') throw new Error();
      } else if (op === 'shot') {
        if (!checked || typeof arg !== 'string' || !/^[a-z][a-z0-9-]{0,31}$/.test(arg) ||
            checkpoints.size >= 4 || checkpoints.has(arg)) throw new Error();
        checkpoints.add(arg);
      } else if (!(['click','swipe-left','swipe-right'].includes(op) || isAssertion(op)) || !validId(arg)) throw new Error();
      checked = isAssertion(op);
    }
    if (!checked) throw new Error();
    return {rows, sha, checkpoints:[...checkpoints]};
  } catch { throw new Error('Invalid step plan. Use 1–16 reviewed steps ending in an assertion.'); }
}

// Data only. Never accept an init script, live storage dump, or a browser profile.
export function storageFixture(name) {
  try {
    if (!/^[A-Za-z0-9_][\w.-]{0,119}\.json$/.test(name)) throw new Error();
    const {raw, sha} = snapshot(name, 65536);
    const rows = JSON.parse(new TextDecoder('utf-8', {fatal:true}).decode(raw));
    if (!Array.isArray(rows) || !rows.length || rows.length > 32) throw new Error();
    const seen = new Set();
    for (const row of rows) {
      if (!Array.isArray(row) || row.length !== 2) throw new Error();
      const [key, value] = row;
      if (typeof key !== 'string' || !/^[a-zA-Z][\w.:-]{0,63}$/.test(key) || seen.has(key) ||
          /auth|cookie|session|passw|secret|token|api[._-]?key|credential/i.test(key) ||
          typeof value !== 'string' || /[\p{Cc}\p{Cs}]/u.test(value)) throw new Error();
      seen.add(key);
    }
    return {rows, sha};
  } catch { throw new Error('Invalid storage fixture. Use 1–32 synthetic [key,string] pairs.'); }
}

export function reviewedSource(input) {
  const {raw, sha} = snapshot(input, 8 << 20);
  new TextDecoder('utf-8',{fatal:true}).decode(raw);
  const url = 'https://capture.invalid/';
  const policy = "default-src 'none'; base-uri 'none'; form-action 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:";
  return {url, sha, async attach(page, errors, seed) {
    let loaded = false;
    page.on('dialog', d => { errors.push('dialog'); void d.dismiss().catch(() => {}); });
    page.on('download', () => errors.push('download'));
    page.on('framenavigated', f => { if (f !== page.mainFrame() || f.url() !== url) errors.push('navigation'); });
    await page.addInitScript(rows => {
      if (rows && window === window.top && location.href === 'https://capture.invalid/') {
        for (const [key,value] of rows) localStorage.setItem(key,value);
      }
      window.addEventListener('securitypolicyviolation', () => { window.__packBlocked = true; });
    }, seed?.rows ?? null);
    await page.context().route('**/*', route => {
      const req = route.request();
      if (!loaded && req.url() === url && req.isNavigationRequest() && req.frame() === page.mainFrame()) {
        loaded = true;
        return route.fulfill({status:200, body:raw, contentType:'text/html; charset=utf-8',
          headers:{'Content-Security-Policy':policy}});
      }
      errors.push('external request');
      return route.abort();
    });
  }};
}

// Horizontal drag on a deliberately marked, non-interactive surface. Input is sent
// through Chromium, not synthetic DOM events. Do not accept coordinates from a plan.
async function swipe(page, el, id, op, step) {
  const target = await el.elementHandle({timeout:2000});
  let session, evidence;
  try {
    evidence = await target.evaluateHandle((node, {id,sign}) => {
      const control = 'a,button,input,textarea,select,label,summary,iframe,object,embed,[contenteditable],[inert],[role=button],[role=link]';
      if (node.id !== id || !node.matches(':is(div,article,section)[data-swipe]') ||
          node.closest(control) || node.querySelector(control) ||
          !node.checkVisibility({opacityProperty:true,visibilityProperty:true})) return null;
      const r = node.getBoundingClientRect();
      if (r.left < 0 || r.top < 0 || r.right > innerWidth || r.bottom > innerHeight || r.width < 100 || r.height < 44) return null;
      const dx = sign * Math.min(120, r.width * .3);
      const y = Math.floor(r.top + r.height / 2);
      const path = Array.from({length:9}, (_,i) => ({x:Math.floor(r.left + r.width/2 + dx*(i-4)/4), y}));
      if (!path.every(p => node.contains(document.elementFromPoint(p.x,p.y)))) return null;
      const touch = navigator.maxTouchPoints > 0;
      const state = {path,touch};
      const events = new AbortController();
      state.close = () => events.abort();
      function observe(e) {
        if (!e.isTrusted || e.pointerType !== (touch ? 'touch' : 'mouse')) return;
        if (e.type === 'pointerdown' && node.isConnected && node.id === id && node.contains(e.target)) {
          state.pointer = e.pointerId;
          state.start = e.clientX;
        } else if (e.pointerId === state.pointer) {
          if (e.type === 'pointermove' && sign * (e.clientX - state.start) >= 50) state.moved = true;
          if (e.type === 'pointerup' && state.moved && sign * (e.clientX - state.start) >= 50) state.finished = true;
        }
      }
      for (const type of ['pointerdown','pointermove','pointerup']) {
        window.addEventListener(type, observe, {capture:true,signal:events.signal});
      }
      return state;
    }, {id,sign:op === 'swipe-left' ? -1 : 1});
    const route = await evidence.evaluate(s => s && {path:s.path,touch:s.touch});
    if (!route) throw new Error(`Step ${step}: expected an unobstructed swipe surface.`);
    const {path,touch} = route;
    if (touch) {
      session = await page.context().newCDPSession(page);
      for (const [i,p] of path.entries()) {
        await session.send('Input.dispatchTouchEvent',{type:i ? 'touchMove':'touchStart',touchPoints:[p]});
      }
      await session.send('Input.dispatchTouchEvent',{type:'touchEnd',touchPoints:[]});
    } else {
      await page.mouse.move(path[0].x,path[0].y);
      await page.mouse.down();
      try {
        for (const p of path.slice(1)) await page.mouse.move(p.x,p.y);
      } finally { await page.mouse.up(); }
    }
    if (!await evidence.evaluate(s => s.finished)) throw new Error(`Step ${step}: incomplete swipe.`);
  } finally {
    if (session) await session.detach();
    if (evidence) {
      await evidence.evaluate(s => s?.close());
      await evidence.dispose();
    }
    await target.dispose();
  }
}

// Steps run once on each fresh viewport, not again on rotation. Recheck all trailing assertions.
export async function replay(page, rows, rotated = false, checkpoint) {
  const start = rotated ? rows.findLastIndex(([op]) => !isAssertion(op)) + 1 : 0;
  for (let i = start; i < rows.length; ++i) {
    const [op,arg,id = arg] = rows[i];
    if (op === 'shot') { await checkpoint(id, i); continue; }
    if (op === 'wait') { await new Promise(done => setTimeout(done, id)); continue; }
    if (op === 'press') { await page.keyboard.press('Escape'); continue; }
    const el = page.locator(`#${id}`);
    await el.first().waitFor({state:'attached', timeout:10000}).catch(() => { throw new Error(`Step ${i+1}: missing target.`); });
    if (await el.count() !== 1) throw new Error(`Step ${i+1}: expected one target.`);
    // In quirks mode CSS #id matching can ignore case. Never treat a near match as evidence.
    if (await el.getAttribute('id') !== id) throw new Error(`Step ${i+1}: expected exact id.`);
    let passed;
    if (op === 'swipe-left' || op === 'swipe-right') {
      await swipe(page, el, id, op, i+1);
      continue;
    }
    if (op === 'click') {
      const button = page.locator(`button[type="button"]#${id}:enabled`);
      if (await button.count() !== 1) throw new Error(`Step ${i+1}: expected an enabled, non-submit button.`);
      // Pin the checked element; a DOM replacement must not redirect the click.
      const target = await button.elementHandle({timeout:2000});
      try {
        if (await target.getAttribute('id') !== id) throw new Error(`Step ${i+1}: expected exact id.`);
        if (rows[i].length === 3 && (!await target.isVisible() ||
            (await target.innerText()).trim().replace(/\s+/gu, ' ') !== arg.slice(5))) {
          throw new Error(`Step ${i+1}: expected button label.`);
        }
        await target.click({timeout:2000});
      } finally { await target.dispose(); }
      continue;
    }
    if (op === 'fits') {
      const fit = await page.evaluate(slideFit, {target:id});
      if (fit.x || fit.y) throw new Error(`Step ${i+1}: expected fit.`);
      continue;
    }
    if (op === 'hidden' || op === 'visible') passed = await el.isVisible() === (op === 'visible');
    else passed = await el.isVisible() && await el.getAttribute('aria-expanded') === String(op === 'expanded');
    if (!passed) throw new Error(`Step ${i+1}: expected ${op}.`);
  }
  return rows.length - start;
}

// Called in the page. Named target assertions check the current view without scrolling.
export async function slideFit({index, count, scroll, target}) {
  if (window.__packBlocked || document.querySelector('frame,iframe,object,embed')) throw new Error('Not self-contained.');
  if (!count && !target) return null;
  if (document.compatMode !== 'CSS1Compat') throw new Error('Use standards mode for slide fit.');
  const slides = document.querySelectorAll(target ? `#${target}` : 'section.slide');
  const el = slides[target ? 0 : index];
  if (slides.length !== (target ? 1 : count) || !(el instanceof HTMLElement) || (!target && el.parentElement.closest('section.slide')) ||
      !el.checkVisibility({opacityProperty:true, visibilityProperty:true})) {
    throw new Error('Check the number, nesting and visibility of slides.');
  }
  // Client and scroll extents are layout pixels; transformed viewport rectangles are not.
  function untransformed(box) {
    const style = getComputedStyle(box);
    if (['transform','rotate','scale','translate','perspective','offsetPath'].some(k => style[k] && style[k] !== 'none') ||
        (style.zoom && Number(style.zoom) !== 1)) throw new Error('Remove transforms and CSS zoom before checking slide fit.');
  }
  for (let box = el; box; box = box.parentElement) untransformed(box);
  if (scroll) {
    el.scrollIntoView({block:'start',inline:'nearest',behavior:'instant'});
    return null;
  }
  // Ask the engine which ancestor boxes really clip. This includes paint containment
  // and excludes overflow propagated from the body to the viewport.
  const {boundingClientRect: rect, intersectionRect: visible} = await new Promise(resolve => {
    const observer = new IntersectionObserver(([entry]) => { observer.disconnect(); resolve(entry); });
    observer.observe(el);
  });
  if (!rect.width || !rect.height) throw new Error('Empty slide box.');
  let x = Math.max(0, rect.width - visible.width);
  let y = Math.max(0, rect.height - visible.height);
  const nodes = el.querySelectorAll('*');
  if (nodes.length > 4096) throw new Error('Too many elements per slide.');
  for (const box of [el,...nodes]) {
    if (!(box instanceof HTMLElement) || !box.getClientRects().length) continue;
    untransformed(box);
    x = Math.max(x, box.scrollWidth - box.clientWidth);
    y = Math.max(y, box.scrollHeight - box.clientHeight);
  }
  // Native scrolling can round the aligned position to the nearest device pixel.
  return {x:Math.round(x),y:Math.round(y)};
}
