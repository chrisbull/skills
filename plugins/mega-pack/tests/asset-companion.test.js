'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {spawnSync} = require('node:child_process');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');

const cli = path.resolve(__dirname, '../toolkit/hundredx/companions/asset-check.mjs');

function fixture(t) {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), 'asset test-'));
  t.after(() => fs.rmSync(dir, {recursive: true, force: true}));
  const cwd = path.join(dir, 'project');
  const file = name => path.join(cwd, name);
  fs.mkdirSync(file('art'), {recursive: true});
  function put(name, bytes) {
    fs.mkdirSync(path.dirname(file(name)), {recursive: true});
    fs.writeFileSync(file(name), bytes);
    return file(name);
  }
  function run(status, ...args) {
    const result = spawnSync(process.execPath, [cli, ...args], {
      cwd, env: {HOME: dir, TMPDIR: dir}, encoding: 'utf8', timeout: 5000,
    });
    assert.ifError(result.error);
    assert.equal(result.status, status, `${args.join(' ')}\n${result.stderr}${result.stdout}`);
    if (status === 2) {
      assert.equal(result.stdout, '', 'no partial report on a refused scan');
      assert.doesNotMatch(result.stderr, /\n\s+at |[Ss]entinel/);
      return result.stderr;
    }
    assert.equal(result.stderr, '');
    return result.stdout;
  }
  return {file, put, run};
}

// Synthetic header fixtures: this CLI inspects metadata, not decoded pixels or sound.
function png(width, height) {
  const bytes = Buffer.alloc(33);
  bytes.write('89504e470d0a1a0a0000000d49484452', 'hex');
  bytes.writeUInt32BE(width, 16);
  bytes.writeUInt32BE(height, 20);
  bytes[24] = 8;
  bytes[25] = 6;
  return bytes;
}

function riff(type, chunk, data) {
  const bytes = Buffer.alloc(20 + data.length);
  bytes.write('RIFF');
  bytes.writeUInt32LE(bytes.length - 8, 4);
  bytes.write(type + chunk, 8);
  bytes.writeUInt32LE(data.length, 16);
  data.copy(bytes, 20);
  return bytes;
}

test('the bundled offline CLI checks nested raster, vector, audio and model headers', t => {
  const {put, run} = fixture(t);
  put('art/icon.PNG', png(16, 32));
  put('art/sub folder/hero.jpg', Buffer.from('ffd8ffc0000b080010002001011100ffd9', 'hex'));
  put('art/anim.gif', Buffer.from('47494638396120001000000000', 'hex'));
  put('art/main.webp', riff('WEBP', 'VP8X', Buffer.from('000000001f00000f0000', 'hex')));
  put('art/title.svg', '<svg xmlns="http://www.w3.org/2000/svg"><rect width="16" height="16"/></svg>');
  put('art/theme.wav', riff('WAVE', 'fmt ', Buffer.from('01000100401f0000803e000002001000', 'hex')));
  put('art/intro.mp3', Buffer.from('fffb9064', 'hex'));
  put('art/tick.ogg', Buffer.concat([Buffer.from('OggS'), Buffer.alloc(22), Buffer.from([1, 1, 1])]));
  put('art/hull.glb', Buffer.from('676c54460200000018000000040000004a534f4e7b7d2020', 'hex'));
  put('art/ignored.txt', 'not media');
  put('art/.cache/broken.gif', '');
  put('art/node_modules/broken.jpg', '');
  const report = run(0, './art');
  assert.match(report, /pass  found\. 9 asset files/);
  assert.equal(report.match(/^pass  /gm).length, 7);
  assert.doesNotMatch(report, /FAIL|ignored|broken/);
});

test('reads both simple WebP layouts, JPEG segments and ID3 tags, and groups matching frames', t => {
  const {put, run} = fixture(t);
  put('art/jump 1.webp', riff('WEBP', 'VP8 ', Buffer.from('0000009d012a20001000', 'hex')));
  put('art/jump-2.webp', riff('WEBP', 'VP8L', Buffer.from('2f1fc0030000', 'hex')));
  put('art/key.jpeg', Buffer.from('ffd8ffe000040000ffc2000b080010002001011100ffd9', 'hex'));
  put('art/mix.mp3', Buffer.from('49443304000000000000fffb9064', 'hex'));
  assert.match(run(0, 'art'), /pass  sets\. 1 numbered sets/);
});

test('honors exact budgets, reports both overruns, and applies the short-side minimum', t => {
  const {put, run} = fixture(t);
  put('art/badge.png', Buffer.concat([png(32, 15), Buffer.alloc(1024 - 33)]));
  assert.match(run(0, '--min-px', '15', 'art', '--max-kb', '1', '--max-total-mb', '0.0009765625'), /pass  total-budget/);
  const report = run(1, 'art', '--max-kb', '0.99', '--max-total-mb', '0.0009');
  for (const check of ['too-small', 'file-budget', 'total-budget']) assert.ok(report.includes(`FAIL  ${check}.`));
  assert.match(report, /badge\.png is 32x15/);
  put('art/nested/extra.svg', '<svg/>');
  const combined = run(1, 'art', '--min-px', '15', '--max-kb', '1', '--max-total-mb', '0.0009765625');
  assert.match(combined, /pass  file-budget/);
  assert.match(combined, /FAIL  total-budget/);
});

test('detects byte twins beyond the SVG sniff window and mixed frames only in the same folder', t => {
  const {put, run} = fixture(t);
  const prefix = '<svg>' + ' '.repeat(65536);
  put('art/one.svg', prefix + '</svg>');
  put('art/two.svg', prefix + '<g/></svg>');
  put('art/run_01.PNG', png(32, 32));
  put('art/other/run_02.png', png(48, 32));
  assert.match(run(0, 'art'), /0 numbered sets/);
  put('art/three.svg', prefix + '</svg>');
  put('art/run_02.png', png(64, 32));
  const report = run(1, 'art');
  assert.match(report, /FAIL  duplicates\. 1 of 6\..*same file as/);
  assert.match(report, /FAIL  sets\. 1 of 6\. run_\*\.png has sizes 32x32, 64x32/);
});

test('reports missing assets, empty files, forged and truncated headers without throwing', t => {
  const {put, run} = fixture(t);
  assert.match(run(1, 'art'), /FAIL  found\..*no asset files/);
  put('art/empty.jpeg', '');
  put('art/short.gif', 'GIF89a');
  put('art/short.webp', 'RIFF0000WEBPVP8X');
  const forged = png(32, 32);
  forged[0] = 0;
  put('art/fake.png', forged);
  put('art/zero.png', png(0, 32));
  const report = run(1, 'art');
  assert.match(report, /FAIL  opens\. 5 of 5\./);
  assert.match(report, /empty\.jpeg is empty/);
  for (const name of ['short.gif', 'short.webp', 'fake.png', 'zero.png']) assert.ok(report.includes(`${name} has no valid header`));
});

test('rejects magic strings alone for audio and model files', t => {
  const {put, run} = fixture(t);
  for (const [ext, magic] of Object.entries({wav: 'RIFF0000WAVE', mp3: 'ID3', ogg: 'OggS', glb: 'glTF'})) put(`art/test.${ext}`, magic);
  assert.match(run(1, 'art'), /FAIL  opens\. 4 of 4/);
});

test('rejects invalid chunk descriptors and tags even with plausible container lengths', t => {
  const {put, run} = fixture(t);
  put('art/broken.glb', Buffer.from('676c54460200000018000000040000004e4f50457b7d2020', 'hex'));
  put('art/broken.wav', riff('WAVE', 'fmt ', Buffer.alloc(2)));
  put('art/broken.mp3', Buffer.from('4944330400000000000078787878', 'hex'));
  assert.match(run(1, 'art'), /FAIL  opens\. 3 of 3/);
});

test('keeps the bounded SVG prolog, namespace and UTF-16 checks without rendering anything', t => {
  const {put, run} = fixture(t);
  const xml = '\ufeff<?xml version="1.0"?><!-- <html> --><!DOCTYPE svg [<!ENTITY a "]>">]><s:svg xmlns:s="urn:fixture"/>';
  put('art/little.svg', Buffer.from(xml, 'utf16le'));
  put('art/big.svg', Buffer.from(xml, 'utf16le').swap16());
  run(0, 'art');
  put('art/page.svg', '<html><svg/></html>');
  put('art/late.svg', ' '.repeat(16384) + '<svg/>');
  const report = run(1, 'art');
  assert.match(report, /FAIL  opens\. 2 of 4/);
  assert.match(report, /page\.svg is not an SVG/);
  assert.match(report, /late\.svg shows no element in its first 16 KB/);
});

test('invalid and duplicate options cannot weaken checks or silently select a folder', t => {
  const {run} = fixture(t);
  for (const args of [[], ['art', 'art'], ['art', '--oops', '8'], ['art', '--max-kb'], ['art', '--min-px', '0'],
    ['art', '--min-px', '0.5'], ['art', '--max-total-mb', 'Infinity'], ['art', '--max-kb', 'NaN'],
    ['art', '--max-kb', '-1'], ['art', '--max-kb', '1', '--max-kb', '2']]) assert.match(run(2, ...args), /Usage/);
});

test('requires one local subfolder; rejects traversal and blocked path components before normalization', t => {
  const {put, file, run} = fixture(t);
  put('art/icon.svg', '<svg/>');
  put('../outside/sentinel.svg', '<svg/>');
  fs.mkdirSync(file('.EnV-fixture/art'), {recursive: true});
  run(0, file('art'));
  for (const input of ['.', '..', '../outside', file('../outside'), 'art/../art', 'file:art', '//host/share',
    'art/icon.svg', '.EnV-fixture/art', '.env-synthetic/../art', 'missing']) run(2, input);
  fs.mkdirSync(file('art/.EnV-placeholder.png'));
  assert.match(run(2, 'art'), /blocked|unsafe/i);
});

test('rejects filenames that could inject extra lines into the report', t => {
  const {put, run} = fixture(t);
  put('art/title\u2028sentinel.svg', '');
  assert.match(run(2, 'art'), /blocked|unsafe/i);
});

test('rejects symlink roots, ancestors and entries even when targeting local or ignored files', t => {
  const {file, put, run} = fixture(t);
  put('art/sub/icon.svg', '<svg/>');
  put('../outside/sentinel.svg', '<svg/>');
  try { fs.symlinkSync(file('art'), file('alias'), 'dir'); }
  catch (error) {
    if (process.platform === 'win32' && error.code === 'EPERM') return t.skip('File symlinks require Developer Mode on Windows');
    throw error;
  }
  for (const folder of ['alias', 'alias/sub', file('alias/sub')]) assert.match(run(2, folder), /link/i);
  for (const [name, target, kind] of [['folder', '../outside', 'dir'], ['file.svg', '../outside/sentinel.svg', 'file'],
    ['.hidden', 'art/sub/icon.svg', 'file'], ['skip.txt', 'missing', 'file']]) {
    const link = file(`art/${name}`);
    fs.symlinkSync(file(target), link, kind);
    assert.match(run(2, 'art'), /link/i);
    fs.unlinkSync(link);
  }
});

test('rejects hard links even with unrelated extensions before producing any report', t => {
  const {file, put, run} = fixture(t);
  const outside = put('../outside/sentinel.svg', '<svg/>');
  for (const name of ['icon.svg', 'ignored.txt']) {
    fs.linkSync(outside, file(`art/${name}`));
    assert.match(run(2, 'art'), /link/i);
    fs.unlinkSync(file(`art/${name}`));
  }
});

test('depth and hard read caps apply even with relaxed user budgets', t => {
  const {file, put, run} = fixture(t);
  fs.mkdirSync(file('art/' + 'x/'.repeat(17)), {recursive: true});
  assert.match(run(2, 'art'), /depth/i);
  const large = put('more/large.wav', '');
  fs.truncateSync(large, 64 * 1024 * 1024 + 1);
  assert.match(run(2, 'more', '--max-kb', '100000', '--max-total-mb', '1000'), /limit/i);
  // Sparse fixtures keep the combined limit check independent of the per-file cap.
  for (let i = 0; i < 4; i++) fs.truncateSync(put(`total/${i}.wav`, ''), 64 * 1024 * 1024);
  put('total/over.wav', 'x');
  assert.match(run(2, 'total', '--max-total-mb', '1000'), /limit/i);
});
