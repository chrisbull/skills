// Inspect a reviewed, local, static page in a fresh browser. Offline mode is not a sandbox.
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
const matrices = {quick: ['390x844', '1440x900'], phone, tablet, desktop,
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
  if (!input || !Object.hasOwn(matrices, matrix) || (extra.length && (input === '--plan' ||
      extra.length !== 2 || extra[0] !== '--playwright' || !isAbsolute(extra[1]) ||
      !['playwright-core', 'playwright'].includes(basename(extra[1]))))) {
    throw new Error('Usage: shots.mjs --plan|PAGE.html [quick|phone|tablet|desktop|standard|all|all-rotate] [--playwright ABSOLUTE_PACKAGE_DIRECTORY]');
  }
  const sizes = matrices[matrix], rotate = matrix === 'all-rotate';
  if (input === '--plan') return {sizes, rotate};
  const url = pathToFileURL(localFile(input));
  if (!/\.html?$/i.test(input) || process.env.MEGAPACK_TRUST_PAGE !== '1') {
    throw new Error('Check the local HTML, dependencies and scripts first. Set MEGAPACK_TRUST_PAGE=1 only for this reviewed capture.');
  }
  const names = sizes.map(size => `shot-${size}.png`);
  if (rotate) names.push('shot-rotated.png');
  const batch = stage([...names, 'shots.json']);
  const chromium = extra.length ? createRequire(import.meta.url)(extra[1]).chromium : await loadChromium();
  // Headless defaults hide scrollbars and change the available layout width.
  const options = {ignoreDefaultArgs: ['--hide-scrollbars']};
  const browser = await chromium.launch({...options, channel: 'chrome'}).catch(() => chromium.launch(options));
  const receipts = [];
  try {
    for (const size of sizes) {
      const [width, height] = size.split('x').map(Number);
      const touch = !desktop.includes(size);
      const page = await bounded(browser.newPage({...pageOptions, viewport: {width, height}, deviceScaleFactor: 1,
        hasTouch: touch, reducedMotion: 'reduce', acceptDownloads: false}), 'Page creation');
      const errors = [];
      page.on('pageerror', () => errors.push('script error'));
      page.on('requestfailed', () => errors.push('resource error'));
      page.on('response', r => { if (r.status() >= 400) errors.push('resource error'); });
      page.on('popup', popup => { errors.push('popup'); void popup.close().catch(() => {}); });
      page.setDefaultTimeout(10000);
      await page.route('**/*', route => {
        const address = route.request().url();
        if (/^(file:|data:|blob:)/.test(address)) return route.continue();
        errors.push('external request');
        return route.abort();
      });
      await page.goto(url.href, {waitUntil: 'load'});
      const capture = async (name, w, h) => {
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
        if (layout.badFont) throw new Error(`Font failed at ${w}x${h}.`);
        if (errors.length || page.url() !== url.href || layout.missingImage || layout.touch !== touch || layout.width !== w || layout.height !== h ||
            png.readUInt32BE(16) !== w || png.readUInt32BE(20) !== h) {
          throw new Error(`Incomplete capture at ${w}x${h}; inspect scripts, images, navigation and viewport.`);
        }
        chmodSync(batch.file(name), 0o600);
        receipts.push({file: name, width: w, height: h, touch: layout.touch, overflow: Math.max(0, layout.scroll - layout.client)});
      };
      await capture(`shot-${size}.png`, width, height);
      if (rotate && size === '390x844') {
        let reloaded = false;
        page.on('framenavigated', frame => { if (frame === page.mainFrame()) reloaded = true; });
        await bounded(page.setViewportSize({width: height, height: width}), 'Rotation');
        await capture('shot-rotated.png', height, width);
        if (reloaded) throw new Error('Rotation reloaded the page.');
      }
      await bounded(page.close(), 'Page close');
    }
  } finally { await bounded(browser.close(), 'Browser close'); }
  const result = {matrix, receipts, visualReview: 'required'};
  writeFileSync(batch.file('shots.json'), JSON.stringify(result, null, 2) + '\n', {flag: 'wx', mode: 0o600});
  batch.publish();
  if (receipts.some(row => row.overflow)) process.exitCode = 2;
  return result;
}

main(process.argv.slice(2)).then(result => console.log(JSON.stringify(result))).catch(error => {
  console.error(error.message.split('\n')[0]); process.exit(1); // Do not leave a stalled browser transport holding the CLI open.
});
