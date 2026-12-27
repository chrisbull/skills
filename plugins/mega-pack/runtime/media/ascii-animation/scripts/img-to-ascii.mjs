#!/usr/bin/env node
// Changed from iart-ai/web-animation-skills@4aeef54 (MIT)
// Convert one reviewed local still to text using trusted system ffprobe and ffmpeg.
import { spawnSync } from 'node:child_process';
import { closeSync, constants, fstatSync, lstatSync, openSync, readSync } from 'node:fs';
import { join } from 'node:path';

const usage = 'Usage: node img-to-ascii.mjs <image> [--cols N] [--invert] [--ramp "..."]';
const MiB = 1024 * 1024, maxPixels = 4096 * 4096;
const system = { PATH: '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin' };

function parseArgs(argv) {
  let file, cols = 120, invert = false, text = ' .:-=+*#%@';
  const seen = new Set();
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (seen.has(arg)) throw new Error(usage);
    seen.add(arg);
    if (arg === '--cols') {
      const value = argv[++i];
      if (!/^[1-9]\d{0,2}$/.test(value) || Number(value) > 512) throw new Error('--cols must be an integer from 1 to 512.');
      cols = Number(value);
    } else if (arg === '--invert') invert = true;
    else if (arg === '--ramp') text = argv[++i];
    else if (arg && !arg.startsWith('-') && !file) file = arg;
    else throw new Error(usage);
  }
  if (!file) throw new Error(usage);
  if (!text || text.startsWith('--') || text.length > 512 || /[\p{Cc}\p{Cs}\p{Zl}\p{Zp}\p{Bidi_Control}]/u.test(text)) {
    throw new Error('--ramp must be a short, non-empty line of printable characters.');
  }
  // A combining sequence or supplementary character occupies one ramp position.
  const ramp = Array.from(new Intl.Segmenter('en').segment(text), ({segment}) => segment);
  if (ramp.length > 256 || ramp.some(glyph => glyph.length > 16)) throw new Error('--ramp is too long.');
  return {file, cols, invert, ramp};
}

function readImage(file) {
  // Check each component before joining: normalization must not hide a link or '..'.
  const root = process.cwd();
  const parts = (file.startsWith(`${root}/`) ? file.slice(root.length + 1) : file.replace(/^\.\//, '')).split('/');
  if (parts.some(p => !p || p.startsWith('.') || /[:\\%?*\[\]|#\p{Cc}]/u.test(p) ||
      /(^|[ ._-])(env|secrets?|credentials?|passwords?|tokens?|private[-_]?keys?)([ ._-]|$)/i.test(p))) {
    throw new Error('Supply one ordinary local image path under the working directory.');
  }
  const extension = /\.(png|jpe?g|webp)$/i.exec(file)?.[1].toLowerCase();
  if (!extension) throw new Error('Use a local PNG, JPEG or WebP image.');
  let path = root;
  for (const part of parts.slice(0, -1)) {
    path = join(path, part);
    if (!lstatSync(path, {throwIfNoEntry: false})?.isDirectory()) throw new Error('Use local directories without links.');
  }
  path = join(path, parts.at(-1));
  const stat = lstatSync(path, {throwIfNoEntry: false});
  if (!stat?.isFile() || stat.nlink !== 1 || !stat.size || stat.size > 16 * MiB) {
    throw new Error('Use a non-empty regular image file without links, up to 16 MiB.');
  }
  const fd = openSync(path, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
  try {
    const current = fstatSync(fd);
    if (!current.isFile() || current.nlink !== 1 || current.dev !== stat.dev || current.ino !== stat.ino ||
        current.size !== stat.size || current.ctimeMs !== stat.ctimeMs) throw new Error('The image file changed.');
    // Snapshot once, with a fixed allocation. Both tools receive exactly these bytes.
    const bytes = Buffer.alloc(stat.size);
    if (readSync(fd, bytes) !== bytes.length) throw new Error('Incomplete image file.');
    return {bytes, format: extension === 'jpg' ? 'jpeg' : extension};
  } finally { closeSync(fd); }
}

function checkDimensions(width, height) {
  if (![width, height].every(n => Number.isInteger(n) && n > 0 && n <= 8192) || width * height > maxPixels) {
    throw new Error('Invalid image dimensions: maximum 8192 per side and 16,777,216 pixels.');
  }
}

function decoder(format, bytes) {
  if (format === 'png' && bytes.length >= 45 && bytes.subarray(0, 16).equals(Buffer.from('89504e470d0a1a0a0000000d49484452', 'hex'))) {
    checkDimensions(bytes.readUInt32BE(16), bytes.readUInt32BE(20));
    // Reject APNG controls and trailing images without searching compressed pixels for text.
    for (let offset = 33; offset + 12 <= bytes.length;) {
      const type = bytes.toString('latin1', offset + 4, offset + 8);
      const size = bytes.readUInt32BE(offset);
      offset += 12 + size;
      if (type === 'acTL') break;
      if (type === 'IEND') {
        if (!size && offset === bytes.length) return 'png';
        break;
      }
    }
  } else if (format === 'jpeg' && bytes.length >= 4 && bytes.readUIntBE(0, 3) === 0xffd8ff && bytes.readUInt16BE(bytes.length - 2) === 0xffd9) {
    return 'mjpeg';
  } else if (format === 'webp' && bytes.length >= 21 && bytes.toString('latin1', 0, 4) === 'RIFF' &&
      bytes.readUInt32LE(4) + 8 === bytes.length && bytes.toString('latin1', 8, 12) === 'WEBP') {
    const kind = bytes.toString('latin1', 12, 16);
    if (kind === 'VP8 ' || kind === 'VP8L' || (kind === 'VP8X' && !(bytes[20] & 2))) return 'webp';
  }
  throw new Error('Expected a single PNG, JPEG or WebP still matching the file extension.');
}

function render({file, cols, invert, ramp}) {
  const {bytes, format} = readImage(file);
  const codec = decoder(format, bytes);
  // Never pass a filename, URL, auto-detected format or inherited FFREPORT to either tool.
  function media(tool, args, maxBuffer) {
    const result = spawnSync(tool, ['-v', 'error', '-max_alloc', String(128 * MiB), '-threads', '1',
      '-max_pixels', String(maxPixels), '-max_streams', '1', '-protocol_whitelist', 'pipe',
      '-f', `${format}_pipe`, '-codec_whitelist', codec, '-c:v', codec, '-err_detect', 'crccheck+explode', ...args],
      {env: system, input: bytes, timeout: 5000, killSignal: 'SIGKILL', maxBuffer});
    if (result.error || result.status !== 0 || result.stderr.length || !result.stdout.length) {
      throw new Error(`Cannot process image. Check the file and trusted local ${tool} installation.`);
    }
    return result.stdout;
  }
  const {streams} = JSON.parse(media('ffprobe', ['-read_intervals', '%+#2', '-count_packets',
    '-show_entries', 'stream=codec_name,width,height,nb_read_packets', '-of', 'json', '-i', 'pipe:0'], 4096));
  if (streams?.length !== 1 || streams[0].codec_name !== codec || streams[0].nb_read_packets !== '1') {
    throw new Error('Expected exactly one still image.');
  }
  const {width, height} = streams[0];
  checkDimensions(width, height);
  const rows = Math.max(1, Math.round(cols * (height / width) * 0.5)); // monospace cells are twice as tall as wide
  if (rows > 4096 || rows * cols > 1024 * 1024) throw new Error('Output grid too tall or large. Reduce --cols.');
  const length = rows * cols * 3;
  const data = media('ffmpeg', ['-nostdin', '-xerror', '-filter_threads', '1', '-noautorotate', '-i', 'pipe:0',
    '-map', '0:v:0', '-frames:v', '1', '-vf', `scale=${cols}:${rows}:flags=lanczos`,
    '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1'], Math.max(4096, length));
  if (data.length !== length) throw new Error('Incomplete RGB image.');

  const last = ramp.length - 1;
  const lines = [];
  for (let y = 0; y < rows; y++) {
    let line = '';
    for (let x = 0; x < cols; x++) {
      const i = (y * cols + x) * 3;
      let lum = (0.2126 * data[i] + 0.7152 * data[i + 1] + 0.0722 * data[i + 2]) / 255;
      if (invert) lum = 1 - lum;
      line += ramp[Math.round(lum * last)];
    }
    lines.push(line);
  }
  process.stdout.write(lines.join('\n') + '\n');
}

try {
  render(parseArgs(process.argv.slice(2)));
} catch (err) {
  console.error('Error:', err.message);
  process.exitCode = 1;
}
