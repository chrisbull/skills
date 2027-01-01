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
    if (seconds !== frame++ / 30 && seconds !== 0) throw Error('incorrect clock');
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
    pkg = playwright || file('playwright-core'), extra = [], error, bin = process.env.PATH } = {}) {
    const result = spawnSync(process.execPath, [cli, input, output, '--frames', frames, '--size', size,
      '--playwright', pkg, ...extra], { cwd, encoding: 'utf8', timeout: 35000,
      env: { PATH: bin, TMPDIR: cwd, MEGAPACK_TRUST_PAGE: trust } });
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
  run({ frames: '5', extra: ['--audio', 'silence.wav'] }); // 8,000 samples, neither a whole ms nor a whole AAC packet count
  const { streams } = JSON.parse(execFileSync('ffprobe', ['-v', 'error', '-show_streams', '-of', 'json', file('film.mp4')]));
  assert.deepEqual(streams.map(s => s.codec_name), ['h264', 'aac']);
  assert.equal(streams[1].sample_rate, '48000');
  assert.equal(streams[1].start_pts, 0);
  assert.equal(streams[1].duration_ts, 8000);
});

test('replacing the reviewed sources during browser startup cannot change the render', real, t => {
  const { file, run } = fixture(t);
  const pkg = file('playwright-core');
  fs.mkdirSync(pkg);
  fs.writeFileSync(file('silence.wav'), silentWav(800));
  fs.writeFileSync(file('other.wav'), silentWav(8000));
  fs.writeFileSync(file('other.html'), '<div>no seek</div>');
  fs.writeFileSync(file('playwright-core/index.js'), `
    const fs = require('node:fs');
    fs.renameSync('other.wav', 'silence.wav');
    fs.renameSync('other.html', 'scene.html');
    module.exports = require(${JSON.stringify(playwright)});`);
  run({ pkg, extra: ['--audio', 'silence.wav'] });
  assert.equal(fs.existsSync(file('other.wav')), false);
  assert.equal(fs.existsSync(file('other.html')), false);
});

for (const [rate, samples] of [[48000, 8160], [44100, 8820]]) {
  test(`rejects wrong AAC presentation: ${samples} samples at ${rate} Hz for 200 ms`, real, t => {
    const { file, run } = fixture(t);
    fs.writeFileSync(file('silence.wav'), silentWav(800));
    // Substitute the audio filter only, so verification sees an actual (incorrect) MP4.
    fs.writeFileSync(file('ffmpeg'), `#!/usr/bin/env node
      const args = process.argv.slice(2), i = args.indexOf('-af');
      if (i >= 0) args[i + 1] = 'aresample=${rate},apad=whole_len=${samples}';
      process.env.PATH = process.env.PATH.split(':').slice(1).join(':');
      process.exit(require('node:child_process').spawnSync('ffmpeg', args, { stdio: 'inherit' }).status ?? 1);`, { mode: 0o700 });
    run({ bin: file('') + ':' + process.env.PATH, extra: ['--audio', 'silence.wav'], error: /streams do not match/i });
    assert.equal(fs.existsSync(file('film.mp4')), false);
  });
}

test('no-op seek with a free-running canvas fails the repeatability check', real, t => {
  const { file, run } = fixture(t);
  fs.writeFileSync(file('scene.html'), `<canvas></canvas><script>
    const ctx = document.querySelector('canvas').getContext('2d');
    let x = 0;
    function tick() { ctx.fillRect(x++ * 2, 0, 2, 24); requestAnimationFrame(tick); }
    tick(); window.seek = () => {};
  </script>`);
  run({ error: /repeat|deterministic|drift/i });
  assert.equal(fs.existsSync(file('film.mp4')), false);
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
