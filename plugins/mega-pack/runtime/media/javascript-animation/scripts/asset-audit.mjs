#!/usr/bin/env node
// Changed from iart-ai/javascript-animation-skills@096fc18 (MIT)
// asset-audit.mjs: prove a page is zero-asset (every pixel computed, nothing loaded).
// Static scan of the HTML for anything that pulls in images, video, audio, fonts, scripts or data,
// then a live check: load the page and record every network request it makes.
//
// usage: node asset-audit.mjs page.html     exit 0 = clean, 1 = something is loaded or embedded
import { checkClock, localFile } from '../../local.mjs';
import { readFileSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import { loadChromium, pageOptions } from '../../browser.mjs';
// resolve playwright from the skill folder, else from the project you run it in (where you `npm i playwright-core`)


const file = process.argv[2];
if (!file) { console.error('usage: node asset-audit.mjs page.html'); process.exit(1); }
const src = readFileSync(localFile(file), 'utf8');

const RULES = [
  [/<img\b/gi, '<img> tag'],
  [/<(video|audio|source|picture|object|embed|iframe)\b/gi, 'media / embed tag'],
  [/<link\b[^>]*rel=["']?(stylesheet|preload|icon)/gi, '<link> to an external resource'],
  [/<script\b[^>]*\bsrc=/gi, 'external <script src>'],
  [/data:(image|audio|video|font|application)\//gi, 'embedded data: URI'],
  [/url\(\s*['"]?(?!#)[^)'"\s]+/gi, 'CSS url(...)'],
  [/@import\b/gi, 'CSS @import'],
  [/@font-face\b/gi, '@font-face (loaded font)'],
  [/\b(fetch|XMLHttpRequest|importScripts)\s*\(/g, 'network call'],
  [/\bnew\s+(Image|Audio|FontFace)\s*\(/g, 'new Image/Audio/FontFace'],
  [/\bimport\s*\(\s*['"]/g, 'dynamic import'],
  [/['"][^'"\s]+\.(png|jpe?g|gif|webp|avif|svg|mp4|webm|mov|mp3|wav|ogg|m4a|woff2?|ttf|otf|json)['"]/gi, 'file reference'],
  [/[A-Za-z0-9+/]{400,}={0,2}/g, 'long base64-like blob'],
];
const lineOf = i => src.slice(0, i).split('\n').length;
const hits = [];
for (const [re, what] of RULES) for (const m of src.matchAll(re)) hits.push({ line: lineOf(m.index), what, text: m[0].slice(0, 60) });

// live check: any request other than the page itself means something is loaded
let requests = [];
try {
  const chromium = await loadChromium();
  let browser; try { browser = await chromium.launch({ channel: 'chrome' }); } catch { browser = await chromium.launch(); }
  const page = await browser.newPage(pageOptions), self = pathToFileURL(localFile(file)).href;
  const target = self + '?render', failures = [];
  page.on('request', r => { if (r.url() !== target) requests.push(r.resourceType?.() || 'resource'); });
  page.on('pageerror', () => failures.push('script error'));
  page.on('requestfailed', () => failures.push('failed request'));
  try {
    await page.goto(target);
    const clock = await page.evaluate(async () => {
      await window.ready; await document.fonts.ready;
      if (typeof window.draw !== 'function') throw new Error('No frame renderer.');
      return [window.FRAMES, window.FPS];
    });
    checkClock(...clock);
    for (const frame of new Set([0, Math.floor(clock[0] / 2), clock[0] - 1])) {
      await page.evaluate(f => window.draw(f), frame);
      await page.waitForTimeout(500);
    }
    if (failures.length) throw new Error(failures.join(', '));
  } finally { await browser.close(); }
} catch (e) { console.error('Live check failed:', e.message); process.exit(1); }

const kb = (Buffer.byteLength(src) / 1024).toFixed(0);
if (!hits.length && !requests.length) {
  console.log(`SAMPLE CLEAN: ${file} (${kb} KB) no flagged references in the static scan or extra requests during sampled start, middle and end frames.`);
} else {
  for (const h of hits) console.log(`line ${h.line}: ${h.what}: ${h.text}`);
  for (const r of requests) console.log(`network request: ${r}`);
  console.log(`\nNOT zero-asset: ${hits.length} static hit(s), ${requests.length} request(s).`);
  process.exitCode = 1;
}
