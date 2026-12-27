import {stage, localFile} from './local.mjs';
import {pathToFileURL} from 'node:url';
import {loadChromium, pageOptions} from './browser.mjs';

const [html, ...times] = process.argv.slice(2);
if (!html || !localFile(html) || !times.length ||
    times.some(t => !/^\d+(?:\.\d+)?$/.test(t) || !Number.isFinite(Number(t)))) {
  throw new Error('Supply a local file and nonnegative times in seconds.');
}
const chromium = await loadChromium();
const batch = stage(times.map(t => `frame-${t}.png`));
const browser = await chromium.launch({channel: 'chrome'}).catch(() => chromium.launch());
try {
  const page = await browser.newPage(pageOptions);
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('requestfailed', r => errors.push(`Failed resource: ${r.resourceType()}`));
  for (const t of times) {
    const url = pathToFileURL(html);
    url.searchParams.set('t', t);
    await page.goto(url.href);
    if (errors.length) throw new Error(errors.join('; '));
    await page.waitForFunction(() => window.__ready === true, null, {timeout: 10000});
    await page.evaluate(() => document.fonts.ready.then(() => true));
    if (errors.length) throw new Error(errors.join('; '));
    await page.screenshot({path: batch.file(`frame-${t}.png`)});
  }
  batch.publish();
} finally {
  await browser.close();
}
