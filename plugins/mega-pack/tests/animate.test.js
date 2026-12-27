const { test } = require('node:test');
const assert = require('node:assert/strict');
const { spawnSync, execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const cli = path.resolve(__dirname, '../toolkit/visual/animate.mjs');
const playwright = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const real = { skip: !playwright && 'Set MEGAPACK_TEST_PLAYWRIGHT to a trusted absolute package directory' };
const movie = `<!doctype html><style>body{margin:0;background:black}div{width:16px;height:16px;background:white}</style>
<div></div><script>
window.ready = new Promise(resolve => requestAnimationFrame(() => {
  let frame = 0;
  window.seek = async seconds => {
    if (seconds !== frame++ / 30) throw Error('incorrect clock');
    await new Promise(requestAnimationFrame);
    document.querySelector('div').style.transform = 'translateX(' + Math.round(seconds * 600) + 'px)';
  };
  resolve();
}));
</script>`;

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(__dirname, '.animate-test-'));
  t.after(() => fs.rmSync(cwd, { recursive: true, force: true }));
  const file = name => path.join(cwd, name);
  fs.writeFileSync(file('scene.html'), movie);
  function run({ input = 'scene.html', output = 'film.mp4', frames = '6', size = '128x64', trust = '1',
    pkg = playwright || file('playwright-core'), extra = [], error } = {}) {
    const result = spawnSync(process.execPath, [cli, input, output, '--frames', frames, '--size', size,
      '--playwright', pkg, ...extra], { cwd, encoding: 'utf8', timeout: 35000,
      env: { PATH: process.env.PATH, TMPDIR: cwd, MEGAPACK_TRUST_PAGE: trust } });
    assert.ifError(result.error);
    assert.equal(result.status, error ? 1 : 0, result.stderr);
    assert.deepEqual(fs.readdirSync(cwd).filter(name => name.startsWith('.animate-')), []);
    if (error) return assert.match(result.stderr, error);
    return JSON.parse(result.stdout);
  }
  return { file, run };
}

test('requires explicit trust, local inputs, a bounded clock and an unused destination before loading code', t => {
  const { file, run } = fixture(t);
  run({ trust: 'true', error: /MEGAPACK_TRUST_PAGE=1/ });
  run({ pkg: './playwright-core', error: /absolute/i });
  run({ input: 'https://invalid.test/scene.html', error: /local/i });
  run({ output: 'pipe:out.mp4', error: /local/i });
  for (const frames of ['1', '2.5', '3601', 'NaN']) run({ frames, error: /frames/i });
  for (const size of ['127x64', '0x64', '10000x10000']) run({ size, error: /size/i });
  run({ extra: ['--audio', 'https://invalid.test/audio.wav'], error: /local/i });
  fs.symlinkSync('scene.html', file('link.html'));
  run({ input: 'link.html', error: /regular/i });
  fs.truncateSync(file('scene.html'), 16 * 1024 * 1024);
  run({ error: /size/i });
  fs.writeFileSync(file('scene.html'), movie);
  fs.symlinkSync('missing', file('film.mp4'));
  run({ frames: '3600', error: /overwrite|exists/i });
  assert.equal(fs.readlinkSync(file('film.mp4')), 'missing');
});

test('seeks and awaits each frame, then decodes the moving square at the exact expected pixels', real, t => {
  const { file, run } = fixture(t);
  const receipt = run();
  assert.equal(receipt.frames, 6);
  assert.equal(receipt.fps, 30);
  const output = file('film.mp4');
  const probe = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-of', 'json', output]));
  assert.equal(probe.streams.length, 1);
  assert.equal(probe.streams[0].avg_frame_rate, '30/1');
  assert.equal(probe.streams[0].codec_name, 'h264');
  const pixels = execFileSync('ffmpeg', ['-v', 'error', '-i', output, '-f', 'rawvideo', '-pix_fmt', 'gray', '-']);
  assert.equal(pixels.length, 128 * 64 * 6);
  for (let i = 0; i < pixels.length; i++) {
    const x = i % 128, y = Math.floor(i / 128) % 64, left = Math.floor(i / (128 * 64)) * 20;
    const white = y < 16 && x >= left && x < left + 16;
    assert.ok(white ? pixels[i] > 235 : pixels[i] < 20, `unexpected pixel ${i}: ${pixels[i]}`);
  }
  const before = fs.readFileSync(output);
  run({ error: /overwrite|exists/i });
  assert.deepEqual(fs.readFileSync(output), before);
});

function silentWav(samples) {
  const wav = Buffer.alloc(44 + samples * 2); // mono 8 kHz PCM silence
  wav.write('RIFF'); wav.writeUInt32LE(wav.length - 8, 4); wav.write('WAVEfmt ', 8);
  wav.writeUInt32LE(16, 16); wav.writeUInt16LE(1, 20); wav.writeUInt16LE(1, 22);
  wav.writeUInt32LE(8000, 24); wav.writeUInt32LE(16000, 28); wav.writeUInt16LE(2, 32);
  wav.writeUInt16LE(16, 34); wav.write('data', 36); wav.writeUInt32LE(wav.length - 44, 40);
  return wav;
}

test('rejects narration one sample too long before loading the browser, including at 120 seconds', real, t => {
  const { file, run } = fixture(t);
  const pkg = file('playwright-core');
  fs.mkdirSync(pkg); // No browser or module here: the WAV check must happen first.
  for (const frames of [3, 3600]) {
    fs.writeFileSync(file('long.wav'), silentWav(frames * 8000 / 30 + 1));
    run({ pkg, frames: String(frames), extra: ['--audio', 'long.wav'], error: /longer than|too long/i });
    assert.equal(fs.existsSync(file('film.mp4')), false);
  }
});

test('accepts an exact-length WAV and pads shorter audio to the video clock', real, t => {
  const { file, run } = fixture(t);
  fs.writeFileSync(file('silence.wav'), silentWav(800));
  run({ frames: '3', output: 'exact.mp4', extra: ['--audio', 'silence.wav'] });
  run({ extra: ['--audio', 'silence.wav'] });
  const { streams } = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-of', 'json', file('film.mp4')]));
  assert.deepEqual(streams.map(s => s.codec_name), ['h264', 'aac']);
  assert.ok(Math.abs(Number(streams[1].duration) - 0.2) < 0.025);
});

test('missing or static seek, script and image errors, external assets and hangs never publish', real, t => {
  const { file, run } = fixture(t);
  for (const [source, error] of [
    ['<div></div>', /seek/],
    ['<script>window.seek = () => {}</script>', /static|unchanged/i],
    ['<script>window.seek = () => {throw Error("bad seek")}</script>', /seek|frame/i],
    [movie + '<script>throw Error("bad setup")</script>', /script/i],
    [movie + '<img src="data:image/png;base64,YQ==">', /image|resource|decode/i],
    [movie + '<img src="https://invalid.test/blocked.png">', /resource|blocked|external|image/i],
    ['<script>window.seek = () => new Promise(() => {})</script>', /timeout|timed out/i],
  ]) {
    fs.writeFileSync(file('scene.html'), source);
    run({ frames: '2', error });
    assert.equal(fs.existsSync(file('film.mp4')), false);
  }
});
