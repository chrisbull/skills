import {stat} from 'node:fs/promises';
import {pathToFileURL} from 'node:url';
import {loadChromium, pageOptions} from './browser.mjs';

const [html, ...times] = process.argv.slice(2);
if (!html || !(await stat(html)).isFile() || !times.length ||
    times.some(t => !/^\d+(?:\.\d+)?$/.test(t) || !Number.isFinite(Number(t)))) {
  throw new Error('Supply a local file and nonnegative times in seconds.');
}
const chromium = await loadChromium();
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
    await page.screenshot({path: `frame-${t}.png`});
  }
} finally {
  await browser.close();
}
