// Safety checks shared by the optional media CLIs. These do not sandbox project code.
import {lstatSync, linkSync, mkdtempSync, rmSync, statSync} from 'node:fs';
import {basename, dirname, join, resolve} from 'node:path';

function pathOf(name) {
  if (typeof name !== 'string' || !name.trim() || /[:\0\r\n]/.test(name) || name.startsWith('//')) {
    throw new Error('Expected a local path, not a URL or protocol.');
  }
  return resolve(name);
}
export function localFile(name) {
  const file = pathOf(name);
  if (!lstatSync(file).isFile()) throw new Error('Expected a regular local file, not a link or device.');
  return file;
}
export function destinations(names) {
  const paths = names.map(pathOf);
  if (!paths.length || new Set(paths).size !== paths.length) throw new Error('Expected distinct output names.');
  for (const file of paths) {
    if (!statSync(dirname(file)).isDirectory() || lstatSync(file, {throwIfNoEntry: false})) {
      throw new Error(`Refusing to overwrite existing output: ${basename(file)}`);
    }
  }
  return paths;
}

// Encode only into a private directory. A hard link publishes without replacing an
// existing file, even if the destination appeared after the initial preflight.
export function stage(names) {
  const paths = destinations(names), parent = dirname(paths[0]);
  if (paths.some(p => dirname(p) !== parent)) throw new Error('Use one output directory.');
  const dir = mkdtempSync(join(parent, '.media-'));
  const cleanup = () => rmSync(dir, {recursive: true, force: true});
  process.once('exit', cleanup);
  const file = name => {
    const leaf = basename(name);
    if (!leaf || leaf === '.' || leaf === '..') throw new Error('Expected a file name.');
    return join(dir, leaf);
  };
  return {file, publish() {
    for (const p of paths) if (!lstatSync(file(p)).isFile() || !statSync(file(p)).size) throw new Error('Missing or empty render.');
    destinations(paths);
    for (const p of paths) linkSync(file(p), p);
    cleanup(); process.removeListener('exit', cleanup);
  }};
}

export function checkClock(count, rate) {
  if (!Number.isSafeInteger(count) || count <= 0 || count > 1000000 || !Number.isFinite(rate) || rate <= 0 || rate > 1000 || !Number.isFinite(count / rate)) {
    throw new Error('Expected a finite positive frame count and rate within rendering limits.');
  }
}
export function samples(count, rate, interval, limit = 10000) {
  checkClock(count, rate);
  const size = Math.ceil(count / rate / interval);
  if (!Number.isFinite(interval) || interval <= 0 || size < 1 || size > limit) throw new Error('Invalid sampling interval or too many samples.');
  return size;
}
export function checkHold(frames) {
  if (!(frames[Math.floor(frames.length / 2)]?.ink > 0)) throw new Error('No visible content during the hold.');
}
export function checkAlpha(rgba, width, height) {
  const pixels = width * height;
  if (!Number.isSafeInteger(pixels) || pixels <= 0 || rgba.length !== pixels * 4) throw new Error('Incomplete decoded alpha frame.');
  let clear = 0, visible = 0;
  for (let i = 3; i < rgba.length; i += 4) {
    if (rgba[i] === 0) clear++;
    if (rgba[i] > 12) visible++;
  }
  if (!visible) throw new Error('No visible content in the decoded hold frame.');
  return clear / pixels;
}
export function checkWords(words, duration) {
  if (!Array.isArray(words) || !words.length || words.some((w, i) => !w || typeof w.text !== 'string' || !w.text.trim() ||
    !Number.isFinite(w.start) || !Number.isFinite(w.end) || w.start < 0 || w.end <= w.start || w.end > duration + .5 ||
    (i && w.start < words[i - 1].start))) throw new Error('Speech check inconclusive: valid word timings are required.');
}
