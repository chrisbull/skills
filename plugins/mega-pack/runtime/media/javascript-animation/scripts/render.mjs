#!/usr/bin/env node
// Changed from iart-ai/javascript-animation-skills@096fc18 (MIT)
// render.mjs: seek-render a canvas animation page to MP4, stills, or a contact sheet.
//
// The page must expose:  window.draw(frame)  window.FRAMES  window.FPS
// and optionally:        window.CUES = [seconds, ...]   (scene cuts / hit points for the soundtrack)
//                        window.SCORE = ac => {...}     (Web Audio soundtrack; rendered offline and muxed in)
// It is loaded with ?render so it can skip its own preview loop.
//
// Usage:
//   node render.mjs page.html out.mp4                  full render (H.264, yuv420p)
//   node render.mjs page.html fresh-dir --pngs          numbered lossless canvas frames, no existing directory
//   node render.mjs page.html shot --stills 0,150,300  -> shot-0000.jpg shot-0150.jpg ...  (frames; or seconds: 2.5s,7s)
//   node render.mjs page.html sheet.jpg --sheet [1]    one frame every N seconds, tiled into one image
// Both are optional. On a full render, CUES are written to <out>.cues.json, and SCORE is rendered
// offline to <out>.wav and muxed into the MP4 (without SCORE the MP4 is silent).
// A full render needs an even canvas size (H.264); an output with no extension gets .mp4.
//
// Requires local Playwright and Chrome or Chromium. Sheets and films also need ffmpeg.
import { checkClock, destinations, localFile, samples, stage } from '../../local.mjs';
import { pathToFileURL } from 'node:url';
import { loadChromium, pageOptions } from '../../browser.mjs';
import { spawn, execFileSync } from 'node:child_process';
import { writeFileSync, mkdirSync, mkdtempSync, rmSync, renameSync } from 'node:fs';
import { join, parse, format } from 'node:path';

const chromium = await loadChromium();

const args = process.argv.slice(2);
const [pagePath, outArg] = args;
const opt = name => { const i = args.indexOf(name); return i < 0 ? undefined : (args[i + 1] && !args[i + 1].startsWith('--') ? args[i + 1] : true); };
const pngs = args.includes('--pngs');
if (!pagePath || !outArg || [pngs, opt('--stills'), opt('--sheet')].filter(Boolean).length > 1 || (pngs && args.length !== 3)) {
  throw new Error('Usage: node render.mjs page.html <out> [--stills f1,f2 | --sheet [seconds] | --pngs]');
}

let browser;
try { browser = await chromium.launch({ channel: 'chrome' }); } catch { browser = await chromium.launch(); }
const page = await browser.newPage(pageOptions);
const errors = [];
page.on('pageerror', e => errors.push(e.message));
page.on('requestfailed', () => errors.push('Failed page resource.'));
await page.goto(pathToFileURL(localFile(pagePath)).href + '?render');
const info = await page.evaluate(async () => {
  await window.ready; await document.fonts.ready;
  const c = document.querySelector('canvas');
  return { FRAMES: window.FRAMES, FPS: window.FPS, CUES: window.CUES, w: c?.width, h: c?.height, hasDraw: typeof window.draw === 'function', hasScore: typeof window.SCORE === 'function' };
});
if (!info.hasDraw || !info.FRAMES || !info.FPS) { console.error('page must define window.draw(frame), window.FRAMES and window.FPS', errors); process.exit(1); }
checkClock(info.FRAMES, info.FPS);
if (![info.w, info.h].every(n => Number.isSafeInteger(n) && n > 0 && n <= 8192) || info.w * info.h > 16777216) {
  throw new Error('Invalid canvas dimensions: use 1–8192 pixels per side and at most 16,777,216 pixels.');
}
if (info.CUES !== undefined && (!Array.isArray(info.CUES) || info.CUES.some(t => !Number.isFinite(t) || t < 0 || t >= info.FRAMES / info.FPS))) {
  throw new Error('Expected finite cue times inside the film.');
}
const stillsOrSheet = pngs || opt('--stills') || opt('--sheet');
if (!stillsOrSheet && (info.w % 2 || info.h % 2)) { console.error(`canvas is ${info.w}x${info.h}: H.264 needs even width and height; change the <canvas> size`); await browser.close(); process.exit(1); }
// a full render with no extension becomes .mp4; sidecars (.cues.json, .wav) sit next to the output
const requested = !stillsOrSheet && !parse(outArg).ext ? outArg + '.mp4' : outArg;
const sidecar = ext => { const p = parse(requested); return format({ dir: p.dir, name: p.ext ? p.name : p.base, ext }); };

// Use the same checks for frames, stills, time-stamped sheets and the repeat-seek probe.
const grab = (f, stamp = false) => page.evaluate(async ([frame, width, height, lossless, stamp, fps]) => {
  await window.draw(frame);
  const src = document.querySelector('canvas');
  if (src?.width !== width || src.height !== height) throw new Error('Unexpected canvas resize.');
  const canvas = stamp ? document.createElement('canvas') : src;
  if (stamp) {
    canvas.width = width; canvas.height = height;
    const x = canvas.getContext('2d'); x.drawImage(src, 0, 0);
    const s = Math.round(width / 16); x.fillStyle = 'rgba(0,0,0,.65)'; x.fillRect(0, 0, s * 3.1, s * 1.3);
    x.fillStyle = '#fff'; x.font = `700 ${Math.round(s * .8)}px monospace`; x.textBaseline = 'middle';
    x.fillText((frame / fps).toFixed(2) + 's', s * .25, s * .66);
  }
  const mime = lossless ? 'image/png' : 'image/jpeg', prefix = `data:${mime};base64,`;
  const url = canvas.toDataURL(mime, stamp ? .9 : .93);
  if (typeof url !== 'string' || !url.startsWith(prefix) || url.length > 8 * width * height + 65536) {
    throw new Error(`Invalid canvas encoding at frame ${frame}.`);
  }
  const payload = url.slice(prefix.length);
  try {
    const data = atob(payload);
    if (!data.length || btoa(data) !== payload) throw Error();
    const validType = lossless
      ? data.startsWith('\x89PNG\r\n\x1a\n') && data.endsWith('IEND\xaeB\x60\x82')
      : data.startsWith('\xff\xd8\xff') && data.endsWith('\xff\xd9');
    if (!validType) throw Error();
    const bytes = new Uint8Array(data.length);
    for (let i = 0; i < bytes.length; i++) bytes[i] = data.charCodeAt(i);
    const image = await createImageBitmap(new Blob([bytes], {type:mime}));
    const matches = image.width === width && image.height === height;
    image.close();
    if (!matches) throw Error();
  } catch {
    throw new Error(`Invalid canvas payload: expected ${width}x${height} ${mime} at frame ${frame}.`);
  }
  return payload;
}, [f, info.w, info.h, pngs, stamp, info.FPS]);
const jpg = async (f, stamp = false) => Buffer.from(await grab(f, stamp), 'base64');


const stills = opt('--stills') ? String(opt('--stills')).split(',').map(v => v.trim().endsWith('s') ? Math.round(parseFloat(v) * info.FPS) : Number(v)) : [];
if (stills.some(f => !Number.isSafeInteger(f) || f < 0 || f >= info.FRAMES)) throw new Error('Invalid still frame.');
const still = f => `${requested}-${String(f).padStart(4, '0')}.jpg`;
const targets = stills.length ? stills.map(still) : [requested];
if (pngs) {
  if (info.FRAMES > 3600) throw new Error('Use at most 3600 frames for a PNG sequence.');
  const [directory] = destinations([requested]);
  mkdirSync(directory, {mode: 0o700});
  targets.length = 0;
  for (let i = 0; i < info.FRAMES; i++) targets.push(join(directory, `${String(i).padStart(6, '0')}.png`));
} else if (!stillsOrSheet) {
  if (!/\.mp4$/i.test(requested)) throw new Error('Use an MP4 output.');
  if (Array.isArray(info.CUES)) targets.push(sidecar('.cues.json'));
  if (info.hasScore && info.FRAMES / info.FPS > 300) throw new Error('Use at most five minutes for offline audio rendering.');
  if (info.hasScore) { targets.push(sidecar('.wav')); destinations([sidecar('.silent.mp4')]); }
} else if (!stills.length && !/\.(?:jpe?g|png)$/i.test(requested)) throw new Error('Use a JPEG or PNG sheet.');
const batch = stage(targets);
const out = batch.file(requested);
if (pngs) {
  let first;
  for (const [index, target] of targets.entries()) {
    const data = await grab(index);
    if (!index) first = data;
    writeFileSync(batch.file(target), Buffer.from(data, 'base64'), {flag: 'wx'});
  }
  if (first !== await grab(0)) throw new Error('Repeating frame zero changed the canvas.');
} else if (opt('--stills')) {
  for (const f of stills) {
    writeFileSync(batch.file(still(f)), await jpg(f), {flag: 'wx'});
  }
} else if (opt('--sheet')) {
  const every = opt('--sheet') === true ? 1 : Number(opt('--sheet'));
  // sample every N seconds, but step off scene cuts: a frame inside the dip-to-paper looks blank
  const near = t => (info.CUES || []).find(c => Math.abs(t - c) < .35);
  // start half a step in: frame 0 is often an empty fade-in, and cuts tend to sit on whole seconds
  const count = samples(info.FRAMES, info.FPS, every, 512);
  const frames = Array.from({length: count}, (_, i) => {
    const t = (i + .5) * every, cue = near(t);
    return Math.min(info.FRAMES - 1, Math.round((cue === undefined ? t : cue + .45) * info.FPS));
  });
  const dir = mkdtempSync(batch.file('sheet-'));
  for (let i = 0; i < frames.length; i++) writeFileSync(join(dir, `f${String(i).padStart(4, '0')}.jpg`), await jpg(frames[i], true));
  const cols = Math.ceil(Math.sqrt(frames.length)), rows = Math.ceil(frames.length / cols), tw = 360;
  execFileSync('ffmpeg', ['-n', '-loglevel', 'error', '-protocol_whitelist', 'file', '-i', join(dir, 'f%04d.jpg'),
    '-vf', `scale=${tw}:-2,tile=${cols}x${rows}`,
    '-frames:v', '1', out]);
  rmSync(dir, { recursive: true });
  console.log(`contact sheet: ${frames.length} frames (every ${every}s) -> ${requested}`);
} else {
  const ff = spawn('ffmpeg', ['-n', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(info.FPS), '-c:v', 'mjpeg', '-protocol_whitelist', 'pipe', '-i', 'pipe:0',
    '-vf', 'scale=in_range=full:out_range=tv', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-color_range', 'tv', '-crf', '18', '-movflags', '+faststart', out], { stdio: ['pipe', 'inherit', 'inherit'] });
  let ffDone = false, ffCode = null; const closed = new Promise(r => ff.on('close', c => { ffDone = true; ffCode = c; r(); }));
  ff.on('error', e => { console.error('ffmpeg failed to start:', e.message); process.exit(1); });
  ff.stdin.on('error', () => {}); // reported below via the exit code
  for (let f = 0; f < info.FRAMES; f++) {
    if (ffDone) break;
    if (!ff.stdin.write(await jpg(f))) await Promise.race([new Promise(r => ff.stdin.once('drain', r)), closed]);
    if (f % (info.FPS * 5) === 0) console.log(`frame ${f}/${info.FRAMES}`);
  }
  ff.stdin.end();
  await closed;
  if (ffCode !== 0) { console.error(`ffmpeg exited with code ${ffCode}; ${out} is incomplete`); await browser.close(); process.exit(1); }
  console.log(`rendered ${info.FRAMES} frames @ ${info.FPS}fps -> ${requested}`);
  if (Array.isArray(info.CUES)) { writeFileSync(batch.file(sidecar('.cues.json')), JSON.stringify(info.CUES), {flag: 'wx'}); console.log(`cues -> ${sidecar('.cues.json')}`); }
  if (info.hasScore) {
    // render the page's Web Audio score offline (deterministic, faster than real time) -> 16-bit WAV
    const wav64 = await page.evaluate(async secs => {
      const SR = 48000, ac = new OfflineAudioContext(2, Math.ceil(SR * secs), SR);
      window.SCORE(ac);
      const buf = await ac.startRendering(), n = buf.length, L = buf.getChannelData(0), R = buf.getChannelData(1);
      let peak = 1e-9; for (let i = 0; i < n; i++) peak = Math.max(peak, Math.abs(L[i]), Math.abs(R[i]));
      const g = .89 / peak, dv = new DataView(new ArrayBuffer(44 + n * 4)), w = (o, s) => [...s].forEach((c, i) => dv.setUint8(o + i, c.charCodeAt(0)));
      w(0, 'RIFF'); dv.setUint32(4, 36 + n * 4, true); w(8, 'WAVEfmt '); dv.setUint32(16, 16, true); dv.setUint16(20, 1, true); dv.setUint16(22, 2, true);
      dv.setUint32(24, SR, true); dv.setUint32(28, SR * 4, true); dv.setUint16(32, 4, true); dv.setUint16(34, 16, true); w(36, 'data'); dv.setUint32(40, n * 4, true);
      for (let i = 0; i < n; i++) { dv.setInt16(44 + i * 4, Math.max(-1, Math.min(1, L[i] * g)) * 32767, true); dv.setInt16(46 + i * 4, Math.max(-1, Math.min(1, R[i] * g)) * 32767, true); }
      const bytes = new Uint8Array(dv.buffer); let bin = ''; for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
      return btoa(bin);
    }, info.FRAMES / info.FPS);
    const wav = batch.file(sidecar('.wav')), silent = batch.file(sidecar('.silent.mp4'));
    writeFileSync(wav, Buffer.from(wav64, 'base64'), {flag: 'wx'});
    renameSync(out, silent);
    execFileSync('ffmpeg', ['-n', '-loglevel', 'error', '-protocol_whitelist', 'file', '-i', silent, '-protocol_whitelist', 'file', '-i', wav, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', out]);
    rmSync(silent);
    console.log(`soundtrack (window.SCORE) muxed into ${requested}`);
  }
}
await browser.close();
if (errors.length) throw new Error('Page errors; no render published.');
batch.publish();
console.log('Saved:', pngs ? `${targets.length} PNGs in ${requested}` : targets.join(', '));
