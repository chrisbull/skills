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

export function stepPlan(name) {
  try {
    if (!/^[A-Za-z0-9_][\w.-]{0,119}\.json$/.test(name)) throw new Error();
    const {raw, sha} = snapshot(name, 16384);
    const rows = JSON.parse(new TextDecoder('utf-8', {fatal:true}).decode(raw));
    if (!Array.isArray(rows) || rows.length < 1 || rows.length > 16 || rows.some(row =>
      !Array.isArray(row) || row.length !== 2 || !['click','visible','hidden','expanded','collapsed'].includes(row[0]) ||
      typeof row[1] !== 'string' || !/^[a-zA-Z][\w-]{0,63}$/.test(row[1])) || rows.at(-1)[0] === 'click') throw new Error();
    return {rows, sha};
  } catch { throw new Error('Invalid step plan. Use 1–16 reviewed [action,id] pairs ending in an assertion.'); }
}

export function reviewedSource(input) {
  const {raw, sha} = snapshot(input, 8 << 20);
  new TextDecoder('utf-8',{fatal:true}).decode(raw);
  const url = 'https://capture.invalid/';
  const policy = "default-src 'none'; base-uri 'none'; form-action 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; media-src data:";
  return {url, sha, async attach(page, errors) {
    let loaded = false;
    page.on('dialog', d => { errors.push('dialog'); void d.dismiss().catch(() => {}); });
    page.on('download', () => errors.push('download'));
    page.on('framenavigated', f => { if (f !== page.mainFrame() || f.url() !== url) errors.push('navigation'); });
    await page.addInitScript(() => {
      window.addEventListener('securitypolicyviolation', () => { window.__packBlocked = true; });
    });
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

// Steps run once on each fresh viewport, not again on rotation. Recheck all trailing assertions.
export async function replay(page, rows, rotated = false) {
  const start = rotated ? rows.findLastIndex(([op]) => op === 'click') + 1 : 0;
  for (let i = start; i < rows.length; ++i) {
    const [op,id] = rows[i];
    const el = page.locator(`#${id}`);
    if (await el.count() !== 1) throw new Error(`Step ${i+1}: expected one target.`);
    let passed;
    if (op === 'click') {
      const button = page.locator(`button[type="button"]#${id}:enabled`);
      if (await button.count() !== 1) throw new Error(`Step ${i+1}: expected an enabled, non-submit button.`);
      await button.click({timeout:2000});
      continue;
    }
    if (op === 'hidden' || op === 'visible') passed = await el.isVisible() === (op === 'visible');
    else passed = await el.isVisible() && await el.getAttribute('aria-expanded') === String(op === 'expanded');
    if (!passed) throw new Error(`Step ${i+1}: expected ${op}.`);
  }
  return rows.length - start;
}

// Called in the page. A fit is the entire slide box in one viewport, including its scrollable content.
export async function slideFit({index, count, scroll}) {
  if (window.__packBlocked || document.querySelector('frame,iframe,object,embed')) throw new Error('Not self-contained.');
  if (!count) return null;
  if (document.compatMode !== 'CSS1Compat') throw new Error('Use standards mode for slide fit.');
  const slides = document.querySelectorAll('section.slide');
  const el = slides[index];
  if (slides.length !== count || !el || el.parentElement.closest('section.slide') || !el.checkVisibility({opacityProperty:true, visibilityProperty:true})) {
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
