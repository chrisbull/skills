// Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT)
// Run from the approved project root on a stable, local asset subfolder.
// This checks headers, not decoding or visual quality. Exit 1 for findings, 2 for a refused scan.
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';

const USAGE = 'Usage: node asset-check.mjs <folder> [--max-kb 1024] [--max-total-mb 25] [--min-px 16]';
class Refusal extends Error {}

function options(args) {
  const flags = new Map();
  let folder;
  for (let i = 0; i < args.length; i++) {
    const key = args[i];
    if (!key.startsWith('-') && folder === undefined) {
      folder = key;
      continue;
    }
    const raw = args[++i];
    const value = Number(raw);
    if (!['--max-kb', '--max-total-mb', '--min-px'].includes(key) || flags.has(key) ||
        !/^(?:\d+(?:\.\d+)?|\.\d+)$/.test(raw) || !(value > 0) ||
        (key === '--min-px' ? !Number.isSafeInteger(value) : value * (key === '--max-kb' ? 1024 : 1048576) > Number.MAX_SAFE_INTEGER)) {
      throw new Refusal(USAGE);
    }
    flags.set(key, value);
  }
  if (!folder?.trim()) throw new Refusal(USAGE);
  return {folder, maxKb: flags.get('--max-kb') ?? 1024, maxTotalMb: flags.get('--max-total-mb') ?? 25,
    minPx: flags.get('--min-px') ?? 16};
}

const KINDS = new Set(['.png', '.jpg', '.jpeg', '.gif', '.webp', '.svg', '.glb', '.wav', '.mp3', '.ogg']);

function riff(bytes, type) {
  return bytes.length >= 20 && bytes.toString('latin1', 0, 4) === 'RIFF' &&
    bytes.toString('latin1', 8, 12) === type && bytes.readUInt32LE(4) + 8 === bytes.length &&
    bytes.readUInt32LE(16) + 20 <= bytes.length;
}

function imageSize(bytes, ext) {
  if (ext === '.png' && bytes.length >= 33 && bytes.toString('hex', 0, 16) === '89504e470d0a1a0a0000000d49484452') {
    return [bytes.readUInt32BE(16), bytes.readUInt32BE(20)];
  }
  if (ext === '.gif' && bytes.length >= 13 && ['GIF87a', 'GIF89a'].includes(bytes.toString('latin1', 0, 6))) {
    return [bytes.readUInt16LE(6), bytes.readUInt16LE(8)];
  }
  if ((ext === '.jpg' || ext === '.jpeg') && bytes[0] === 0xff && bytes[1] === 0xd8) {
    for (let at = 2; at + 3 < bytes.length;) {
      if (bytes[at] !== 0xff) return null;
      const marker = bytes[at + 1];
      if (marker === 0xff) { at++; continue; } // fill byte
      const length = bytes.readUInt16BE(at + 2);
      if (marker === 0xda || marker === 0xd9 || length < 2 || at + 2 + length > bytes.length) return null;
      if (marker >= 0xc0 && marker <= 0xcf && ![0xc4, 0xc8, 0xcc].includes(marker)) {
        if (length < 11 || length !== 8 + 3 * bytes[at + 9]) return null;
        return [bytes.readUInt16BE(at + 7), bytes.readUInt16BE(at + 5)];
      }
      at += 2 + length;
    }
  }
  if (ext === '.webp' && riff(bytes, 'WEBP')) {
    const form = bytes.toString('latin1', 12, 16);
    const length = bytes.readUInt32LE(16);
    if (form === 'VP8X' && length === 10) return [1 + bytes.readUIntLE(24, 3), 1 + bytes.readUIntLE(27, 3)];
    if (form === 'VP8 ' && length >= 10 && bytes.toString('hex', 23, 26) === '9d012a') {
      return [bytes.readUInt16LE(26) & 0x3fff, bytes.readUInt16LE(28) & 0x3fff];
    }
    if (form === 'VP8L' && length >= 5 && bytes[20] === 0x2f) {
      return [1 + (bytes.readUInt16LE(21) & 0x3fff), 1 + ((bytes.readUInt32LE(21) >> 14) & 0x3fff)];
    }
  }
  return null;
}

// An SVG file is an XML file whose root element is named svg. The root is the first element after the prolog: a byte order mark, white space,
// an XML declaration, comments, processing instructions and a doctype, which may carry an entity subset in square brackets. An HTML page
// with an inline SVG, or a text file that only mentions the tag, has another first element or none, so it does not open. The scan moves
// forward through the text once and never backtracks, so a hostile file costs time in proportion to its first 16 KB and no more.
const SNIFF_BYTES = 16384;

// The index just past the doctype that starts at `from`, or -1 when it never ends. Quotes, comments and processing instructions inside the entity subset can hold a ">", a "]" or a quote mark.
function afterDoctype(text, from) {
  let depth = 0;
  let quote = '';
  for (let at = from; at < text.length; at += 1) {
    const char = text[at];
    if (quote) {
      if (char === quote) quote = '';
    } else if (char === '"' || char === "'") quote = char;
    else if (text.startsWith('<!--', at)) {
      const end = text.indexOf('-->', at + 4);
      if (end < 0) return -1;
      at = end + 2;
    } else if (text.startsWith('<?', at)) {
      const end = text.indexOf('?>', at + 2);
      if (end < 0) return -1;
      at = end + 1;
    } else if (char === '[') depth += 1;
    else if (char === ']') depth -= 1;
    else if (char === '>' && depth <= 0) return at + 1;
  }
  return -1;
}

// The local name of the first element, so `svg` and `svg:svg` both give svg, or null when there is no element before the text ends.
function rootName(text) {
  let at = text.charCodeAt(0) === 0xfeff ? 1 : 0;
  for (;;) {
    while (at < text.length && /\s/.test(text[at])) at += 1;
    const skip = text.startsWith('<?', at) ? ['?>', 2] : text.startsWith('<!--', at) ? ['-->', 4] : null;
    if (skip) {
      const end = text.indexOf(skip[0], at + skip[1]);
      if (end < 0) return null;
      at = end + skip[0].length;
    } else if (text.startsWith('<!DOCTYPE', at)) {
      at = afterDoctype(text, at + 9);
      if (at < 0) return null;
    } else break;
  }
  const open = /^<(?:[A-Za-z_][\w.-]*:)?([A-Za-z_][\w.-]*)/.exec(text.slice(at, at + 256));
  if (!open) return null;
  // The name is whole only when the character after it ends a name. Where the text ends inside the name, a longer name may follow, so the file is not judged.
  const after = text[at + open[0].length];
  if (after === undefined || text.indexOf('>', at + open[0].length) === -1) return null;
  return /[\s/>]/.test(after) ? open[1] : '';
}

// The first 16 KB as text. A UTF-16 file says so with a byte order mark, and is read as the text it holds. Everything else is read as UTF-8.
function svgText(bytes) {
  const head = bytes.subarray(0, SNIFF_BYTES);
  if (head[0] === 0xff && head[1] === 0xfe) return head.toString('utf16le', 2);
  if (head[0] === 0xfe && head[1] === 0xff) return Buffer.from(head.subarray(2, head.length - (head.length % 2))).swap16().toString('utf16le');
  return head.toString('utf8');
}

function mp3Header(bytes) {
  // A tag alone says nothing about the audio. Check the Layer III frame after it.
  if (bytes.toString('latin1', 0, 3) === 'ID3') {
    if (bytes.length < 10 || ![2, 3, 4].includes(bytes[3])) return false;
    const size = bytes.subarray(6, 10);
    if (size.some(n => n >= 128)) return false;
    const footer = bytes[3] === 4 && (bytes[5] & 0x10) ? 10 : 0;
    bytes = bytes.subarray(10 + size.reduce((n, digit) => n * 128 + digit, 0) + footer);
  }
  return bytes.length >= 4 && bytes[0] === 0xff && (bytes[1] & 0xe6) === 0xe2 &&
    (bytes[1] & 0x18) !== 0x08 && (bytes[2] & 0xf0) !== 0xf0 && (bytes[2] & 0x0c) !== 0x0c;
}

function wavHeader(bytes) {
  if (!riff(bytes, 'WAVE')) return false;
  // Metadata chunks can precede the format; lengths exclude the even-byte padding.
  for (let at = 12; at + 8 <= bytes.length;) {
    const length = bytes.readUInt32LE(at + 4);
    if (at + 8 + length > bytes.length) return false;
    if (bytes.readUInt32LE(at) === 0x20746d66) { // 'fmt '
      return length >= 16 && bytes.readUInt16LE(at + 10) > 0 && bytes.readUInt32LE(at + 12) > 0;
    }
    at += 8 + length + (length % 2);
  }
  return false;
}

function glbHeader(bytes) {
  if (bytes.length < 20 || bytes.toString('latin1', 0, 4) !== 'glTF' || bytes.readUInt32LE(8) !== bytes.length) return false;
  const version = bytes.readUInt32LE(4), length = bytes.readUInt32LE(12);
  if (!length || length + 20 > bytes.length) return false;
  if (version === 1) return bytes.readUInt32LE(16) === 0;
  return version === 2 && length % 4 === 0 && bytes.toString('latin1', 16, 20) === 'JSON';
}

const OPENS = {
  '.glb': glbHeader,
  '.wav': wavHeader,
  '.mp3': mp3Header,
  '.ogg': bytes => bytes.length >= 27 && bytes.toString('latin1', 0, 4) === 'OggS' && bytes[4] === 0 &&
    27 + bytes[26] + bytes.subarray(27, 27 + bytes[26]).reduce((n, length) => n + length, 0) <= bytes.length,
};

// Check raw components before path.resolve can erase a forbidden one. Never use a
// directory supplied by the caller as a new trust anchor outside the project.
function checkName(part) {
  if (part === '..' || /^\.env/i.test(part) || /[:/\\\p{Cc}\p{Cf}\p{Zl}\p{Zp}\ufffd]/u.test(part)) {
    throw new Refusal('Blocked or unsafe path component.');
  }
}

function approvedFolder(input) {
  const cwd = process.cwd();
  if (/^[/\\]{2}|^~/.test(input) || (path.sep === '/' && input.includes('\\'))) {
    throw new Refusal('Expected a local project subfolder.');
  }
  for (const name of [cwd, input]) name.slice(path.parse(name).root.length).split(/[/\\]/).forEach(checkName);
  const folder = path.relative(cwd, path.resolve(input));
  if (!folder || path.isAbsolute(folder) || folder.split(path.sep).some(skip)) {
    throw new Refusal('Expected a visible project subfolder, not a parent or dependency directory.');
  }
  return folder;
}

const skip = name => name.startsWith('.') || name.toLowerCase() === 'node_modules';
const LINK_ERROR = 'Use local directories and single-link regular files, not links, mounts or devices.';

function localStat(file, device) {
  const stat = fs.lstatSync(file, {bigint: true});
  if (stat.dev !== device || (!stat.isDirectory() && !(stat.isFile() && stat.nlink === 1n))) {
    throw new Refusal(LINK_ERROR);
  }
  return stat;
}

function checkDirectory(dir, device) {
  let current = '.';
  for (const part of dir.split(path.sep)) {
    current = path.join(current, part);
    if (!localStat(current, device).isDirectory()) throw new Refusal(LINK_ERROR);
  }
}

// Inventory the entire selection before opening any asset. Stream the directory
// entries so a huge directory cannot allocate an unbounded listing first.
function inventory(folder) {
  const device = fs.lstatSync('.', {bigint: true}).dev;
  const files = [];
  let entries = 0, total = 0n;
  function walk(dir, depth) {
    if (depth > 16) throw new Refusal('Folder depth limit exceeded (16).');
    checkDirectory(dir, device);
    const listing = fs.opendirSync(dir);
    try {
      for (let entry; (entry = listing.readSync());) {
        if (++entries > 4096) throw new Refusal('Directory entry limit exceeded (4096).');
        checkName(entry.name);
        const file = path.join(dir, entry.name);
        const stat = localStat(file, device);
        if (skip(entry.name)) continue;
        if (stat.isDirectory()) { walk(file, depth + 1); continue; }
        const ext = path.extname(file).toLowerCase();
        if (!KINDS.has(ext)) continue;
        total += stat.size;
        if (stat.size > 64n * 1048576n || total > 256n * 1048576n) {
          throw new Refusal('Read limit exceeded (64 MiB per asset, 256 MiB total).');
        }
        files.push({file, ext, stat});
      }
    } finally { listing.closeSync(); }
  }
  walk(folder, 0);
  return files.sort((a, b) => a.file < b.file ? -1 : a.file > b.file ? 1 : 0);
}

function readAsset({file, stat}, buffer) {
  checkDirectory(path.dirname(file), stat.dev);
  const fd = fs.openSync(file, fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW | fs.constants.O_NONBLOCK);
  function unchanged() {
    const now = fs.fstatSync(fd, {bigint: true});
    if (!now.isFile() || now.nlink !== 1n || now.dev !== stat.dev || now.ino !== stat.ino ||
        now.size !== stat.size || now.ctimeNs !== stat.ctimeNs) throw new Refusal('An asset changed during the scan.');
  }
  try {
    unchanged();
    const bytes = buffer.subarray(0, Number(stat.size));
    for (let offset = 0; offset < bytes.length;) {
      const count = fs.readSync(fd, bytes, offset, bytes.length - offset);
      if (!count) throw new Refusal('An asset ended during the scan.');
      offset += count;
    }
    unchanged();
    return bytes;
  } finally { fs.closeSync(fd); }
}

function inspect(folder, files) {
  // One reusable allocation, capped independently of the user's reporting budgets.
  const buffer = Buffer.allocUnsafe(Math.max(0, ...files.map(f => Number(f.stat.size))));
  return files.map(asset => {
    const {file, ext} = asset;
    const bytes = readAsset(asset, buffer);
    const dimensions = imageSize(bytes, ext);
    const size = dimensions?.every(n => n > 0) ? dimensions : null;
    const root = ext === '.svg' ? rootName(svgText(bytes)) : undefined;
    const opens = Boolean(size || root === 'svg' || OPENS[ext]?.(bytes));
    const unread = root === null && bytes.length > SNIFF_BYTES;
    return {name: path.relative(folder, file), ext, bytes: bytes.length, size, opens, unread,
      hash: crypto.createHash('sha256').update(bytes).digest('hex')};
  });
}

function report(folder, info, {maxKb, maxTotalMb, minPx}) {
  const checks = [];
  const record = (name, bad, detail) => checks.push({name, ok: bad.length === 0,
    detail: bad.length ? `${bad.length} of ${info.length}. ${bad.slice(0, 5).join('; ')}` : detail});

  checks.push({name: 'found', ok: info.length > 0,
    detail: info.length ? `${info.length} asset files in ${folder}` : `no asset files in ${folder}`});
  record('opens', info.filter(i => !i.opens).map(i => {
    if (!i.bytes) return `${i.name} is empty`;
    if (i.unread) return `${i.name} shows no element in its first ${SNIFF_BYTES / 1024} KB; not judged`;
    if (i.ext === '.svg') return `${i.name} is not an SVG: missing or invalid svg root element`;
    return `${i.name} has no valid header`;
  }), `all ${info.length} files have recognized headers`);
  record('too-small', info.filter(i => i.size && Math.min(...i.size) < minPx).map(i => `${i.name} is ${i.size.join('x')}`),
    `every measured image is at least ${minPx} px on its short side`);
  record('file-budget', info.filter(i => i.bytes > maxKb * 1024).map(i => `${i.name} is ${i.bytes / 1024} KB, limit ${maxKb} KB`),
    `every file is at most ${maxKb} KB`);
  const total = info.reduce((sum, i) => sum + i.bytes, 0);
  checks.push({name: 'total-budget', ok: total <= maxTotalMb * 1048576, detail: `${total / 1048576} MB, limit ${maxTotalMb} MB`});

  const seen = new Map();
  const twins = [];
  for (const i of info.filter(x => x.bytes > 0)) {
    if (seen.has(i.hash)) twins.push(`${i.name} is the same file as ${seen.get(i.hash)}`);
    else seen.set(i.hash, i.name);
  }
  record('duplicates', twins, 'no two files are the same bytes');

  const sets = new Map();
  for (const i of info.filter(x => x.size)) {
    const {dir, name} = path.parse(i.name);
    const match = /^(.*?)[-_ ]?\d+$/.exec(name);
    if (!match) continue;
    const group = path.join(dir, `${match[1]}_*${i.ext}`);
    if (!sets.has(group)) sets.set(group, []);
    sets.get(group).push(i.size.join('x'));
  }
  const mixed = [];
  let count = 0;
  for (const [group, frames] of sets) {
    if (frames.length < 2) continue;
    count++;
    const sizes = new Set(frames);
    if (sizes.size > 1) mixed.push(`${group} has sizes ${[...sizes].join(', ')}`);
  }
  record('sets', mixed, `${count} numbered sets, each frame the same size`);

  for (const check of checks) console.log(`${check.ok ? 'pass' : 'FAIL'}  ${check.name}. ${check.detail}`);
  return checks.every(check => check.ok) ? 0 : 1;
}

try {
  const args = options(process.argv.slice(2));
  const folder = approvedFolder(args.folder);
  const files = inventory(folder);
  process.exitCode = report(folder, inspect(folder, files), args);
} catch (error) {
  // Never echo arbitrary paths, OS error messages or file content on refusal.
  console.error(error instanceof Refusal ? error.message : 'Cannot safely read the local asset folder.');
  process.exitCode = 2;
}
