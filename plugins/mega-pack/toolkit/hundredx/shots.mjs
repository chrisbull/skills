// Inspect a reviewed, local, static page in a fresh browser. Offline mode is not a sandbox.
import {replay, reviewedSource, slideFit, stepPlan} from './evidence.mjs';
import {createRequire} from 'node:module';
import {basename, isAbsolute} from 'node:path';
import {pathToFileURL} from 'node:url';
import {chmodSync, writeFileSync} from 'node:fs';
import {loadChromium, pageOptions} from '../../runtime/media/browser.mjs';
import {localFile, stage} from '../../runtime/media/local.mjs';

const phone = ['320x568', '360x640', '390x844', '430x932', '844x390', '640x360'];
const tablet = ['768x1024', '1024x768'];
const desktop = ['1280x720', '1366x768', '1440x900', '1920x1080', '2560x1440', '3440x1440'];
const all = ['280x653', ...phone, ...tablet, ...desktop];
const quick = ['390x844', '1440x900'];
const matrices = {quick, mockup: quick, phone, tablet, desktop,
  standard: ['320x568', '390x844', '844x390', '768x1024', '1440x900', '1920x1080'], all, 'all-rotate': all};

// Playwright's default action timeout does not cover evaluate or close.
async function bounded(operation, label) {
  let timer;
  try {
    return await Promise.race([operation, new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error(`${label} timeout`)), 10000);
    })]);
  } finally { clearTimeout(timer); }
}

async function main([input, matrix = 'standard', ...extra]) {
  const usage = 'Usage: shots.mjs --plan|PAGE.html [quick|mockup|phone|tablet|desktop|standard|all|all-rotate] [--steps STEPS.json | --slides COUNT] [--playwright ABSOLUTE_PACKAGE_DIRECTORY]';
  if (!input || !Object.hasOwn(matrices, matrix) || extra.length % 2 || (input === '--plan' && extra.length)) throw new Error(usage);
  const flags = new Map();
  for (let i=0; i<extra.length; i+=2) {
    const key = extra[i];
    if (!['--steps','--slides','--playwright'].includes(key) || flags.has(key) || !extra[i+1]) throw new Error(usage);
    flags.set(key,extra[i+1]);
  }
  const pkg = flags.get('--playwright');
  if (pkg && (!isAbsolute(pkg) || !['playwright-core','playwright'].includes(basename(pkg)))) throw new Error(usage);
  const count = flags.get('--slides');
  if (count && (flags.has('--steps') || !/^(?:[1-9]|[12][0-9]|3[0-2])$/.test(count))) throw new Error(usage);
  const slides = Number(count || 0);
  const sizes = matrices[matrix], rotate = matrix === 'all-rotate';
  const mockup = matrix === 'mockup';
  if (mockup && slides) throw new Error('Use quick, not mockup, for slide decks.');
  const scale = size => mockup && size === '390x844' ? 3 : 1;
  if (input === '--plan') return {sizes, rotate, ...(mockup && {scales:sizes.map(scale)})};
  if (!/\.html?$/i.test(input) || process.env.MEGAPACK_TRUST_PAGE !== '1') {
    throw new Error('Check the local HTML, dependencies and scripts first. Set MEGAPACK_TRUST_PAGE=1 only for this reviewed capture.');
  }
  const plan = flags.has('--steps') ? stepPlan(flags.get('--steps')) : null;
  const source = slides || plan ? reviewedSource(input) : null;
  const url = source ? source.url : pathToFileURL(localFile(input)).href;
  const namesFor = label => slides ? Array.from({length:slides},(_,i) => `shot-${label}-slide-${i+1}.png`) : [`shot-${label}.png`];
  const names = sizes.flatMap(namesFor);
  if (rotate) names.push(...namesFor('rotated'));
  if (slides && (names.length > 256 || slides * sizes.concat(rotate ? ['844x390'] : []).reduce((total, size) => {
    const [w,h] = size.split('x').map(Number);
    return total + w*h;
  }, 0) > 240_000_000)) throw new Error('Split the deck or use a smaller matrix.');
  const batch = stage([...names, 'shots.json']);
  const chromium = pkg ? createRequire(import.meta.url)(pkg).chromium : await loadChromium();
  // Headless defaults hide scrollbars and change the available layout width.
  const options = {ignoreDefaultArgs: ['--hide-scrollbars']};
  const browser = await chromium.launch({...options, channel: 'chrome'}).catch(() => chromium.launch(options));
  const receipts = [];
  try {
    for (const size of sizes) {
      const [width, height] = size.split('x').map(Number);
      const touch = !desktop.includes(size);
      const deviceScaleFactor = scale(size);
      const page = await bounded(browser.newPage({...pageOptions, viewport: {width, height}, deviceScaleFactor,
        hasTouch: touch, reducedMotion: 'reduce', acceptDownloads: false}), 'Page creation');
      const errors = [];
      page.on('pageerror', () => errors.push('script error'));
      page.on('requestfailed', () => errors.push('resource error'));
      page.on('response', r => { if (r.status() >= 400) errors.push('resource error'); });
      page.on('popup', popup => { errors.push('popup'); void popup.close().catch(() => {}); });
      page.setDefaultTimeout(10000);
      if (source) await source.attach(page, errors);
      else await page.route('**/*', route => {
        const address = route.request().url();
        if (/^(file:|data:|blob:)/.test(address)) return route.continue();
        errors.push('external request');
        return route.abort();
      });
      await page.goto(url, {waitUntil: 'load'});
      const capture = async (name, w, h, index, steps) => {
        const position = {index,count:slides};
        if (source) await bounded(page.evaluate(slideFit, {...position,scroll:true}), 'Position');
        await page.waitForFunction(() => document.fonts.status === 'loaded');
        const png = await page.screenshot({path: batch.file(name), animations: 'disabled', timeout: 10000});
        const layout = await bounded(page.evaluate(() => ({width: innerWidth, height: innerHeight,
          scroll: (document.scrollingElement || document.documentElement).scrollWidth,
          // In quirks mode the body's clientWidth reports the viewport even
          // when its own scrollbox makes scrollingElement null. The root
          // still gives the page extent, but its CSS width can be arbitrary.
          client: (document.compatMode === 'BackCompat' && document.body || document.documentElement).clientWidth,
          touch: navigator.maxTouchPoints > 0,
          badFont: Array.from(document.fonts).some(font => font.status === 'error'),
          missingImage: Array.from(document.images).some(img => !img.complete || !img.naturalWidth)})), 'Geometry');
        const fit = source && await bounded(page.evaluate(slideFit, position), 'Fit');
        if (plan) await bounded(replay(page, plan.rows, true), 'Final state');
        if (layout.badFont) throw new Error(`Font failed at ${w}x${h}.`);
        if (errors.length || page.url() !== url || layout.missingImage || layout.touch !== touch || layout.width !== w || layout.height !== h ||
            png.readUInt32BE(16) !== w * deviceScaleFactor || png.readUInt32BE(20) !== h * deviceScaleFactor) {
          throw new Error(`Incomplete capture at ${w}x${h}; inspect scripts, images, navigation and viewport.`);
        }
        chmodSync(batch.file(name), 0o600);
        receipts.push({file: name, width: w, height: h, touch: layout.touch, overflow: Math.max(0, layout.scroll - layout.client),
          ...(mockup && {deviceScaleFactor}), ...(slides && {slide:index+1,fit}), ...steps});
      };
      const inspect = async (label, w, h) => {
        const recheckedOnly = label === 'rotated';
        const steps = plan && {recheckedOnly, verifiedSteps:await bounded(replay(page, plan.rows, recheckedOnly), 'Step replay')};
        for (const [index,name] of namesFor(label).entries()) await capture(name,w,h,index,steps);
      };
      await inspect(size, width, height);
      if (rotate && size === '390x844') {
        let reloaded = false;
        page.on('framenavigated', frame => { if (frame === page.mainFrame()) reloaded = true; });
        await bounded(page.setViewportSize({width: height, height: width}), 'Rotation');
        // Chrome can report the new dimensions while still compositing portrait pixels.
        await bounded(page.evaluate(() => new Promise(done => {
          requestAnimationFrame(() => requestAnimationFrame(() => done()));
        })), 'Rotation paint');
        await inspect('rotated', height, width);
        if (reloaded) throw new Error('Rotation reloaded the page.');
      }
      await bounded(page.close(), 'Page close');
      if (errors.length) throw new Error('Incomplete page capture.');
    }
  } finally { await bounded(browser.close(), 'Browser close'); }
  const result = {matrix, receipts, visualReview: 'required', ...(source && {sourceSha256:source.sha}),
    ...(plan && {stepsSha256:plan.sha})};
  writeFileSync(batch.file('shots.json'), JSON.stringify(result, null, 2) + '\n', {flag: 'wx', mode: 0o600});
  batch.publish();
  if (receipts.some(row => row.overflow || row.fit?.x || row.fit?.y)) process.exitCode = 2;
  return result;
}

main(process.argv.slice(2)).then(result => console.log(JSON.stringify(result))).catch(error => {
  console.error(error.message.split('\n')[0]); process.exit(1); // Do not leave a stalled browser transport holding the CLI open.
});
