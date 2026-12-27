// Inspect a reviewed, local, static page in a fresh browser. Offline mode is not a sandbox.
import {mockupVerdict, replay, reviewedSource, slideFit, stepPlan, storageFixture} from './evidence.mjs';
import {createHash} from 'node:crypto';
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
const matrices = {quick, pilot:['390x844'], mockup: quick, phone, tablet, desktop,
  standard: ['320x568', '390x844', '844x390', '768x1024', '1440x900', '1920x1080'], all, 'all-rotate': all};

// Playwright's default action timeout does not cover evaluate or close.
async function bounded(operation, label, timeout = 10000) {
  let timer;
  try {
    return await Promise.race([operation, new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error(`${label} timeout`)), timeout);
    })]);
  } finally { clearTimeout(timer); }
}

async function main([input, matrix = 'standard', ...extra]) {
  if (input === '--mockup-verdict') {
    if (extra.length !== 2 || extra[1] !== '--inspected') throw new Error('Inspect both final images first.');
    const result = mockupVerdict(matrix,extra[0]);
    const name = 'mockup-verdict.json', batch = stage([name]);
    writeFileSync(batch.file(name), JSON.stringify(result,null,2)+'\n', {flag:'wx',mode:0o600});
    batch.publish();
    return result;
  }
  const usage = 'Usage: shots.mjs --plan|PAGE.html [quick|pilot|mockup|phone|tablet|desktop|standard|all|all-rotate] [--label NAME] [--steps STEPS.json [--seed SEED.json] | --slides COUNT] [--playwright ABSOLUTE_PACKAGE_DIRECTORY]';
  if (!input || !Object.hasOwn(matrices, matrix) || extra.length % 2) throw new Error(usage);
  const flags = new Map();
  for (let i=0; i<extra.length; i+=2) {
    const key = extra[i];
    if (input === '--plan' && key !== '--label') throw new Error(usage);
    if (!['--steps','--seed','--slides','--playwright','--label'].includes(key) || flags.has(key) || !extra[i+1]) throw new Error(usage);
    flags.set(key,extra[i+1]);
  }
  const label = flags.get('--label');
  if (label && !/^[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}$/.test(label)) throw new Error(usage);
  const pkg = flags.get('--playwright');
  if (pkg && (!isAbsolute(pkg) || !['playwright-core','playwright'].includes(basename(pkg)))) throw new Error(usage);
  const count = flags.get('--slides');
  if (count && (flags.has('--steps') || !/^(?:[1-9]|[12][0-9]|3[0-2])$/.test(count))) throw new Error(usage);
  const slides = Number(count || 0);
  const sizes = matrices[matrix], rotate = matrix === 'all-rotate';
  const mockup = matrix === 'mockup' || matrix === 'pilot';
  if (mockup && slides) throw new Error('Use quick for slide decks.');
  const scale = size => mockup && size === '390x844' ? 3 : 1;
  if (input === '--plan') return {sizes, rotate, ...(label && {label}), ...(mockup && {scales:sizes.map(scale)})};
  if (!/\.html?$/i.test(input) || process.env.MEGAPACK_TRUST_PAGE !== '1') {
    throw new Error('Check the local HTML, dependencies and scripts first. Set MEGAPACK_TRUST_PAGE=1 only for this reviewed capture.');
  }
  const plan = flags.has('--steps') ? stepPlan(flags.get('--steps')) : null;
  if (flags.has('--seed') && !plan) throw new Error('Storage fixtures require assertion steps.');
  const seed = flags.has('--seed') ? storageFixture(flags.get('--seed')) : null;
  const source = slides || plan ? reviewedSource(input) : null;
  const url = source ? source.url : pathToFileURL(localFile(input)).href;
  const namesFor = label => slides ? Array.from({length:slides},(_,i) => `shot-${label}-slide-${i+1}.png`) : [`shot-${label}.png`];
  const names = sizes.flatMap(namesFor);
  if (rotate) names.push(...namesFor('rotated'));
  if (slides && (names.length > 256 || slides * sizes.concat(rotate ? ['844x390'] : []).reduce((total, size) => {
    const [w,h] = size.split('x').map(Number);
    return total + w*h;
  }, 0) > 240_000_000)) throw new Error('Split the deck or use a smaller matrix.');
  const multi = !!plan?.checkpoints.length;
  if (multi) {
    for (const size of sizes) for (const mark of plan.checkpoints) names.push(`shot-${size}-${mark}.png`);
    names.push('matrix.json', 'matrix.md');
  }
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
      if (source) await source.attach(page, errors, seed);
      else await page.route('**/*', route => {
        const address = route.request().url();
        if (/^(file:|data:|blob:)/.test(address)) return route.continue();
        errors.push('external request');
        return route.abort();
      });
      await page.goto(url, {waitUntil: 'load'});
      const capture = async (name, w, h, index, steps, prefix = plan?.rows) => {
        const position = {index,count:slides};
        if (source) await bounded(page.evaluate(slideFit, {...position,scroll:true}), 'Position');
        await page.waitForFunction(() => document.fonts.status === 'loaded');
        // Fast-forwarding a transition here can fire handlers before the next action.
        const animations = steps?.checkpoint ? 'allow' : 'disabled';
        const png = await page.screenshot({path: batch.file(name), animations, timeout: 10000});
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
        if (plan) await bounded(replay(page, prefix, true), 'Final state', 12000);
        if (layout.badFont) throw new Error(`Font failed at ${w}x${h}.`);
        if (errors.length || page.url() !== url || layout.missingImage || layout.touch !== touch || layout.width !== w || layout.height !== h ||
            png.readUInt32BE(16) !== w * deviceScaleFactor || png.readUInt32BE(20) !== h * deviceScaleFactor) {
          throw new Error(`Incomplete capture at ${w}x${h}; inspect scripts, images, navigation and viewport.`);
        }
        chmodSync(batch.file(name), 0o600);
        receipts.push({file: name, width: w, height: h, touch: layout.touch, overflow: Math.max(0, layout.scroll - layout.client),
          ...(mockup && {deviceScaleFactor}), ...(matrix === 'mockup' && {sha256:createHash('sha256').update(png).digest('hex')}),
          ...(slides && {slide:index+1,fit}), ...steps});
      };
      const inspect = async (label, w, h) => {
        const recheckedOnly = label === 'rotated';
        const checkpoint = (mark,i) => capture(`shot-${label}-${mark}.png`, w, h, 0,
          {recheckedOnly:false, verifiedSteps:i, checkpoint:mark}, plan.rows.slice(0,i));
        let steps;
        if (plan) {
          const verifiedSteps = await bounded(replay(page, plan.rows, recheckedOnly, checkpoint), 'Step replay', 60000);
          steps = {recheckedOnly, verifiedSteps};
        }
        for (const [index,name] of namesFor(label).entries()) await capture(name,w,h,index,steps);
      };
      const check = async (...args) => {
        try { await inspect(...args); }
        catch (error) {
          if (!plan) throw error;
          const detail = /^Step \d+: (?:expected [a-z -]+|missing target)\.$/.test(error.message) ? error.message : 'Incomplete capture or replay.';
          throw new Error(`stepFailed at ${args[0]}: ${detail}`);
        }
      };
      await check(size, width, height);
      if (rotate && size === '390x844') {
        let reloaded = false;
        page.on('framenavigated', frame => { if (frame === page.mainFrame()) reloaded = true; });
        await bounded(page.setViewportSize({width: height, height: width}), 'Rotation');
        // Chrome can report the new dimensions while still compositing portrait pixels.
        await bounded(page.evaluate(() => new Promise(done => {
          requestAnimationFrame(() => requestAnimationFrame(() => done()));
        })), 'Rotation paint');
        await check('rotated', height, width);
        if (reloaded) throw new Error('Rotation reloaded the page.');
      }
      await bounded(page.close(), 'Page close');
      if (errors.length) throw new Error('Incomplete page capture.');
    }
  } finally { await bounded(browser.close(), 'Browser close'); }
  const result = {matrix, receipts, visualReview: 'required', ...(label && {label}), ...(source && {sourceSha256:source.sha}),
    ...(plan && {stepsSha256:plan.sha}), ...(seed && {seedSha256:seed.sha})};
  if (multi) {
    const lines = ['# Screen replay', '', '```', ...plan.rows.map((row,i) => `${i+1}. ${row.join(' ')}`), '```', '',
      ...receipts.map(row => `- ${row.file}: ${row.recheckedOnly ? 'rotated; trailing checks' : 'through step'} ${row.verifiedSteps}`)];
    writeFileSync(batch.file('matrix.md'), lines.join('\n') + '\n', {flag:'wx', mode:0o600});
    writeFileSync(batch.file('matrix.json'), JSON.stringify({...result, steps:plan.rows},null,2) + '\n', {flag:'wx', mode:0o600});
  }
  writeFileSync(batch.file('shots.json'), JSON.stringify(result, null, 2) + '\n', {flag: 'wx', mode: 0o600});
  batch.publish();
  if (receipts.some(row => row.overflow || row.fit?.x || row.fit?.y)) process.exitCode = 2;
  return result;
}

main(process.argv.slice(2)).then(result => console.log(JSON.stringify(result))).catch(error => {
  console.error(error.message.split('\n')[0]); process.exit(1); // Do not leave a stalled browser transport holding the CLI open.
});
