'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

const entry = path.resolve(__dirname, '../runtime/media/ascii-animation/scripts/img-to-ascii.mjs');
const tools = '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin';
const hasTools = ['ffmpeg', 'ffprobe'].every(tool =>
  spawnSync(tool, ['-version'], {env: {PATH: tools}, timeout: 5000}).status === 0);
const native = {skip: !hasTools && 'needs local ffmpeg and ffprobe'};
// Synthetic 10×10 RGB PNG, left half black and right half white.
const png = Buffer.from('iVBORw0KGgoAAAANSUhEUgAAAAoAAAAKCAIAAAACUFjqAAAACXBIWXMAAAAAAAAAAQCEeRdzAAAAF0lEQVR4nGNkQAX///9H5rIw4AUjVRoAg/YDI4xSLgwAAAAASUVORK5CYII=', 'base64');
// Locally encoded 2×2 lossless WebP, black left column and white right column.
const webp = Buffer.from('UklGRiAAAABXRUJQVlA4TBMAAAAvAUAAAA8w//M///MfeKhARP8DAA==', 'base64');

function fixture(t, script = entry) {
  const cwd = fs.mkdtempSync(path.resolve(__dirname, '../../../.ascii-fixture-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const file = name => path.join(cwd, name);
  function put(name, bytes) {
    fs.writeFileSync(file(name), bytes, {mode: 0o700});
    return name;
  }
  function cli(...args) {
    const result = spawnSync(process.execPath, [script, ...args], {cwd, encoding: 'utf8', timeout: 15000,
      env: {PATH: cwd, FFREPORT: 'file=unwanted.log:level=32'}});
    assert.ifError(result.error);
    return result;
  }
  function output(...args) {
    const result = cli(...args);
    assert.equal(result.status, 0, result.stderr);
    assert.equal(result.stderr, '');
    return result.stdout;
  }
  function reject(reason, ...args) {
    const result = cli(...args);
    assert.equal(result.status, 1, JSON.stringify(args));
    assert.equal(result.stdout, '');
    assert.match(result.stderr, reason, JSON.stringify(args) + ': ' + result.stderr);
  }
  function encode(size, format, pixels, codec = 'png') {
    const result = spawnSync('ffmpeg', ['-v', 'error', '-nostdin', '-f', 'rawvideo', '-pix_fmt', format,
      '-s', size, '-protocol_whitelist', 'pipe', '-i', 'pipe:0', '-frames:v', '1', '-c:v', codec,
      '-f', 'image2pipe', 'pipe:1'], {cwd, env: {PATH: tools}, input: Buffer.from(pixels), timeout: 5000});
    assert.ifError(result.error);
    assert.equal(result.status, 0, result.stderr.toString());
    return result.stdout;
  }
  return {cwd, file, put, output, reject, encode};
}

test('installed ASCII script honours image aspect, ramp and inversion on real RGB pixels', native, t => {
  const {output, put} = fixture(t, 'image.mjs');
  put('image.mjs', fs.readFileSync(entry));
  put('fixture.png', png);
  const args = ['fixture.png', '--cols', '2', '--ramp', 'ab'];
  assert.equal(output(...args), 'ab\n');
  assert.equal(output(...args, '--invert'), 'ba\n');
});

test('ASCII converts RGB, transparent and grayscale PNGs using weighted luminance and whole Unicode glyphs', native, t => {
  const {put, output, encode} = fixture(t);
  const rgb = [255, 0, 0, 0, 255, 0, 0, 0, 255];
  put('colors.PNG', encode('3x2', 'rgb24', [...rgb, ...rgb]));
  assert.equal(output('colors.PNG', '--cols', '3', '--ramp', '0123456789'), '261\n');
  assert.equal(output('--invert', 'colors.PNG', '--cols', '3', '--ramp', '0123456789'), '738\n');
  put('alpha.png', encode('2x1', 'rgba', [255, 255, 255, 0, 0, 0, 0, 255]));
  assert.equal(output('alpha.png', '--cols', '2'), '@ \n');
  put('gray.png', encode('4x1', 'gray', [0, 85, 170, 255]));
  assert.equal(output('gray.png', '--cols', '4', '--ramp', '𝔸o\u0301Ω#'), '𝔸o\u0301Ω#\n');
});

test('ASCII accepts single JPEG and WebP files, not project executables or FFREPORT', native, t => {
  const {file, put, output, encode} = fixture(t);
  for (const tool of ['ffmpeg', 'ffprobe']) put(tool, '#!/bin/sh\n: > ran-local\nexit 1\n');
  const jpeg = encode('2x2', 'gray', [0, 255, 0, 255], 'mjpeg');
  for (const [name, data] of [['a b.jpg', jpeg], ['b.JPEG', jpeg], ['c.webp', webp]]) {
    put(name, data);
    assert.equal(output(name, '--cols', '2', '--ramp', 'ab'), 'ab\n');
  }
  assert.equal(fs.existsSync(file('unwanted.log')), false);
  assert.equal(fs.existsSync(file('ran-local')), false);
});

test('ASCII uses a bounded half-height grid, defaults to 120 columns and accepts both column limits', native, t => {
  const {put, output, encode, reject} = fixture(t);
  put('tall.png', encode('1x100', 'gray', Buffer.alloc(100)));
  reject(/rows|grid|output/i, 'tall.png', '--cols', '512');
  put('black.png', encode('2x3', 'gray', Buffer.alloc(6)));
  for (const [args, cols, rows] of [[[], 120, 90], [['--cols', '1'], 1, 1], [['--cols', '512'], 512, 384]]) {
    assert.equal(output('black.png', ...args), (' '.repeat(cols) + '\n').repeat(rows));
  }
});

test('ASCII refuses missing, repeated, unknown or malformed options before decoding', t => {
  const {put, reject} = fixture(t);
  put('a.webp', webp);
  reject(/usage/i);
  reject(/usage/i, '', 'a.webp');
  for (const flags of [['a.webp'], ['--other'], ['--cols'], ['--invert', '--invert'], ['--cols', '2', '--cols', '3'],
    ...['0', '-1', '513', '2x', '2.5', '1e2', 'Infinity'].map(n => ['--cols', n]),
    ['--ramp'], ['--ramp', '--invert'], ['--ramp', ''], ['--ramp', 'a\nb'], ['--ramp', 'a\x1bb'], ['--ramp', 'x'.repeat(1024)]]) {
    reject(/usage|--cols|--ramp/i, 'a.webp', ...flags);
  }
});

test('ASCII rejects links, aliases, non-files, traversal and ambiguous local names', t => {
  const {cwd, file, put, reject} = fixture(t);
  fs.mkdirSync(file('images'));
  put('images/a.webp', webp);
  put('a.webp', webp);
  for (const name of ['images/a.webp', './a.webp', file('a.webp')]) reject(/filename/i, name);
  fs.symlinkSync('images', file('folder'));
  fs.symlinkSync('images/a.webp', file('link.webp'));
  fs.linkSync(file(put('source.webp', webp)), file('alias.webp'));
  fs.mkdirSync(file('directory.webp'));
  for (const name of ['.hidden.webp', 'file:a.webp', 'pattern%02d.webp', 'a?b.webp', 'a\\b.webp', 'x\ny.webp']) put(name, webp);
  for (const name of ['https://example.invalid/a.webp', 'pipe:0', '//images/a.webp', 'images//a.webp',
    `../${path.basename(cwd)}/images/a.webp`, 'images/../images/a.webp', 'folder/a.webp', 'link.webp', 'alias.webp',
    'directory.webp', '.hidden.webp', 'file:a.webp', 'pattern%02d.webp', 'a?b.webp', 'a\\b.webp', 'x\ny.webp']) {
    reject(/local|regular|path|file/i, name);
  }
});

test('ASCII checks image signatures and refuses disguised playlists before decoding', t => {
  const {put, reject} = fixture(t);
  for (const [name, data] of [['wrong.jpg', png], ['wrong.png', webp], ['wrong.webp', png], ['not.gif', png],
    ['playlist.png', '#EXTM3U\nfile:other.png\n'], ['concat.jpg', 'ffconcat version 1.0\nfile other.png\n'],
    ['truncated.png', png.subarray(0, 30)], ['pair.png', Buffer.concat([png, png])], ['pair.webp', Buffer.concat([webp, webp])],
    ['riff.webp', Buffer.from('RIFF0000WAVE')], ['empty.png', '']]) {
    reject(/PNG|JPEG|WebP|regular image/i, put(name, data));
  }
});

test('ASCII rejects corrupt and multiple images', native, t => {
  const {put, reject, encode} = fixture(t);
  const jpeg = encode('2x2', 'gray', [0, 255, 0, 255], 'mjpeg');
  const corrupt = Buffer.from(png);
  corrupt[32] ^= 1; // Broken IHDR checksum; permissive decoders still return pixels.
  for (const [name, data] of [['corrupt.png', corrupt], ['bad.jpg', Buffer.from('ffd8ffe0ffd9', 'hex')],
    ['pair.jpg', Buffer.concat([jpeg, jpeg])]]) {
    reject(/image|PNG|JPEG|WebP|ffprobe|ffmpeg/i, put(name, data));
  }
});

test('ASCII caps file bytes, source dimensions and pixels before decoding', t => {
  const {file, put, reject} = fixture(t);
  put('big.webp', webp);
  fs.truncateSync(file('big.webp'), 16 * 1024 * 1024 + 1);
  reject(/16 MiB/, 'big.webp');
  const huge = Buffer.from(png);
  huge.writeUInt32BE(8193, 16);
  reject(/dimensions|pixels/i, put('wide.png', huge));
  huge.writeUInt32BE(5000, 16);
  huge.writeUInt32BE(5000, 20);
  reject(/dimensions|pixels/i, put('huge.png', huge));
});
