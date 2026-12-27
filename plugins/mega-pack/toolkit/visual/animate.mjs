// A trusted, self-contained page draws the whole scene at each requested time.
// Offline Chromium is a guard against accidental loads, not a sandbox.
import {execFile} from 'node:child_process';
import {closeSync, constants, fstatSync, linkSync, lstatSync, mkdtempSync, openSync, readSync,
  rmSync, statSync, writeFileSync} from 'node:fs';
import {createRequire} from 'node:module';
import {basename, dirname, isAbsolute, join, resolve, sep} from 'node:path';
import {pipeline} from 'node:stream/promises';
import {parseArgs, promisify} from 'node:util';

const exec = promisify(execFile), fps = 30, timeout = 10000, sampleRate = 48000;
const samplesPerFrame = sampleRate / fps;
const usage = 'Usage: animate.mjs PAGE.html (OUT.mp4 [--audio FILE.wav] | OUT.png --still INDEX) --frames 90 --playwright ABSOLUTE_PACKAGE_DIRECTORY [--size 1280x720]';

function local(name, extension) {
  if (!name || /[:\\\0\r\n]/.test(name) || name.startsWith('//') || !extension.test(name)) {
    throw new Error(`Expected a local path. ${usage}`);
  }
  return resolve(name);
}

function input(name, extension, maxMiB) {
  const file = local(name, extension), stat = lstatSync(file);
  if (!stat.isFile()) throw new Error('Expected a regular file, not a symlink or device.');
  if (!stat.size || stat.size > maxMiB * 1024 ** 2) throw new Error(`Input size must be 1 byte to ${maxMiB} MiB.`);
  // Read at most the checked size; never reopen the source path for rendering.
  const fd = openSync(file, constants.O_RDONLY | constants.O_NOFOLLOW | constants.O_NONBLOCK);
  try {
    const bytes = Buffer.alloc(stat.size), count = readSync(fd, bytes), after = fstatSync(fd);
    if (count !== stat.size || ['dev', 'ino', 'size', 'mtimeMs', 'ctimeMs'].some(key => after[key] !== stat[key])) {
      throw new Error('Input changed while reading. Review it and retry.');
    }
    return bytes;
  } finally { closeSync(fd); }
}

function options() {
  const {values, positionals} = parseArgs({allowPositionals: true, options: {
    frames: {type: 'string'}, size: {type: 'string', default: '1280x720'},
    playwright: {type: 'string'}, audio: {type: 'string'}, still: {type: 'string'},
  }});
  if (positionals.length !== 2) throw new Error(usage);
  if (process.env.MEGAPACK_TRUST_PAGE !== '1') throw new Error('Review the page and scripts before setting MEGAPACK_TRUST_PAGE=1.');
  const {playwright, size} = values, frames = Number(values.frames);
  if (!playwright || !isAbsolute(playwright) || playwright.startsWith('//') || !['playwright', 'playwright-core'].includes(basename(playwright))) {
    throw new Error('Pass --playwright with an absolute path to a trusted playwright or playwright-core directory.');
  }
  if (!/^\d+$/.test(values.frames) || frames < 2 || frames > 3600) throw new Error('Expected --frames 2 to 3600.');
  const [width, height] = size.split('x').map(Number);
  if (!/^\d+x\d+$/.test(size) || [width, height].some(n => n < 16 || n > 1920 || n % 2)) {
    throw new Error('Expected --size WIDTHxHEIGHT with even dimensions from 16 to 1920.');
  }
  const still = values.still === undefined ? null : Number(values.still);
  if (still !== null) {
    if (!/^\d+$/.test(values.still) || still >= frames) throw new Error('Expected a zero-based frame index below --frames.');
    if (values.audio !== undefined) throw new Error('A still does not take --audio.');
  }
  const page = input(positionals[0], /\.html?$/i, 8), output = local(positionals[1], still === null ? /\.mp4$/i : /\.png$/i);
  const audio = values.audio === undefined ? null : input(values.audio, /\.wav$/i, 64);
  if (lstatSync(output, {throwIfNoEntry: false})) throw new Error('Refusing to overwrite existing output.');
  if (!statSync(playwright).isDirectory()) throw new Error('Expected a Playwright package directory.');
  return {page, output, audio, playwright, frames, width, height, still};
}

async function bounded(work, step) {
  let timer;
  try {
    return await Promise.race([work, new Promise((_, reject) => {
      timer = setTimeout(() => reject(new Error(`Timed out during ${step}.`)), timeout);
    })]);
  } finally { clearTimeout(timer); }
}

async function* capture(browser, {page: html, frames, width, height, still}) {
  const page = await bounded(browser.newPage({viewport: {width, height}, deviceScaleFactor: 1,
    offline: true, serviceWorkers: 'block', acceptDownloads: false}), 'page creation');
  page.setDefaultTimeout(timeout);
  let failure, served = false;
  const fail = reason => { failure ??= new Error(reason); };
  page.on('pageerror', () => fail('Page script error.'));
  page.on('console', message => { if (message.type() === 'error') fail('Page script or resource error.'); });
  page.on('requestfailed', () => fail('Resource failed.'));
  page.on('popup', () => fail('Unexpected popup.'));
  page.on('dialog', dialog => { fail('Unexpected dialog.'); void dialog.dismiss().catch(() => {}); });

  // Fulfil just the document from memory. No file: privileges, server or remote assets.
  const url = 'https://render.invalid/';
  await page.context().route('**/*', route => {
    if (served || route.request().url() !== url) {
      fail('Blocked external resource or navigation.');
      return route.abort();
    }
    served = true;
    return route.fulfill({contentType: 'text/html; charset=utf-8', body: html, headers: {
      'Content-Security-Policy': "default-src 'none'; script-src 'unsafe-inline'; style-src 'unsafe-inline'; img-src data:; font-src data:; base-uri 'none'; form-action 'none'",
    }});
  });
  await page.goto(url, {waitUntil: 'load'});
  async function draw(i) {
    await bounded(page.evaluate(async seconds => {
      async function settle() {
        await Promise.all(Array.from(document.images, image => image.decode()));
        await document.fonts.ready;
        if ([...document.fonts].some(font => font.status === 'error')) throw Error('Font failed.');
      }
      if (seconds === 0) {
        await window.ready;
        if (typeof window.seek !== 'function') throw Error('Expected window.seek(timeSeconds).');
        await settle();
      }
      await window.seek(seconds);
      await settle();
      if (document.getAnimations().some(a => a.playState === 'running')) throw Error('Pause animations and seek them explicitly.');
    }, i / fps), `seek and resources at frame ${i}`);
    const png = await page.screenshot({type: 'png', timeout});
    if (failure) throw failure;
    if (page.url() !== url) throw new Error('Unexpected navigation.');
    return png;
  }
  const first = await draw(0);
  if (still !== null) {
    // A hold is valid in isolation. Revisit both positions without replaying the timeline.
    const selected = still === 0 ? first : await draw(still);
    if (!first.equals(await draw(0)) || (still !== 0 && !selected.equals(await draw(still)))) {
      throw new Error('Non-deterministic scene: repeated preview seek changed the image.');
    }
    yield selected;
    return;
  }
  yield first;
  let changed = false;
  for (let i = 1; i < frames; i++) {
    const png = await draw(i);
    changed ||= !first.equals(png);
    yield png;
  }
  if (!changed) throw new Error('Static scene: seek produced no changing frames.');
  if (!first.equals(await draw(0))) throw new Error('Non-deterministic scene: repeating seek(0) changed the first frame.');
}

async function checkAudio({audio, frames}, env) {
  const {stdout} = await exec('ffprobe', ['-v', 'error', '-protocol_whitelist', 'file', '-f', 'wav',
    '-show_entries', 'stream=codec_name,sample_rate,time_base,duration_ts', '-of', 'json', audio],
  {env, timeout, killSignal: 'SIGKILL'});
  const {streams} = JSON.parse(stdout), [track] = streams;
  // Compare integer samples rather than ffprobe's rounded duration in seconds.
  if (streams.length !== 1 || !/^pcm_/.test(track.codec_name) || !/^[1-9]\d*$/.test(track.sample_rate) ||
      track.time_base !== `1/${track.sample_rate}` || !Number.isSafeInteger(track.duration_ts) || track.duration_ts < 1) {
    throw new Error('Expected a PCM WAV with a known sample count.');
  }
  if (track.duration_ts * fps > frames * Number(track.sample_rate)) {
    throw new Error('WAV is longer than the video. Increase --frames or supply a shorter authorized recording.');
  }
}

async function encode(browser, options, target, env) {
  const {frames, audio} = options;
  const job = exec('ffmpeg', ['-v', 'error', '-xerror', '-nostdin', '-n', '-protocol_whitelist', 'pipe',
    '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'png', '-i', 'pipe:0',
    ...(audio ? ['-protocol_whitelist', 'file', '-f', 'wav', '-i', audio] : []),
    '-map', '0:v:0', '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-threads', '2', '-crf', '16',
    // Use a sample-accurate MP4 edit list instead of rounding AAC priming/padding to milliseconds.
    ...(audio ? ['-map', '1:a:0', '-c:a', 'aac', '-af', `aresample=${sampleRate},apad=whole_len=${frames * samplesPerFrame}`,
      '-movie_timescale', String(sampleRate), '-use_editlist', '1'] : []),
    '-map_metadata', '-1', '-map_chapters', '-1', '-movflags', '+faststart', target],
  {env, timeout: 600000, killSignal: 'SIGKILL'});
  try {
    await Promise.all([job, pipeline(capture(browser, options), job.child.stdin)]);
  } finally {
    if (job.child.exitCode === null) job.child.kill('SIGKILL');
    await job.catch(() => {});
  }
}

async function verify(target, {frames, width, height, audio}, env) {
  const limits = {env, timeout: 120000, killSignal: 'SIGKILL'};
  const {stdout} = await exec('ffprobe', ['-v', 'error', '-show_streams', '-of', 'json', target], limits);
  const {streams} = JSON.parse(stdout), [video, sound] = streams;
  if (streams.length !== (audio ? 2 : 1) || video.codec_name !== 'h264' || video.pix_fmt !== 'yuv420p' ||
      video.width !== width || video.height !== height || video.avg_frame_rate !== `${fps}/1` ||
      !(Math.abs(video.duration - frames / fps) < 0.00001) ||
      (audio && (sound.codec_name !== 'aac' || Number(sound.sample_rate) !== sampleRate ||
        sound.time_base !== `1/${sampleRate}` || sound.start_pts !== 0 || sound.duration_ts !== frames * samplesPerFrame ||
        !(Math.abs(sound.duration - frames / fps) < 1 / sampleRate)))) {
    throw new Error('Encoded streams do not match the requested film.');
  }
  const decoded = await exec('ffmpeg', ['-v', 'error', '-xerror', '-i', target, '-an', '-f', 'framehash', '-'], limits);
  const hashes = decoded.stdout.trim().split('\n').filter(line => !line.startsWith('#')).map(line => line.split(',').at(-1));
  if (hashes.length !== frames || new Set(hashes).size < 2) throw new Error('Decoded film is incomplete or static.');
}

async function main() {
  const config = options();
  const {frames, width, height, audio, still} = config;
  const dir = mkdtempSync(join(dirname(config.output), '.animate-'));
  const target = join(dir, still === null ? 'film.mp4' : 'frame.png');
  const cleanup = () => rmSync(dir, {recursive: true, force: true});
  process.once('exit', cleanup);
  try {
    process.env.TMPDIR = dir;
    const env = {PATH: process.env.PATH, TMPDIR: dir, HOME: dir};
    if (config.audio) {
      const wav = join(dir, 'input.wav');
      writeFileSync(wav, config.audio, {flag: 'wx', mode: 0o600});
      config.audio = wav;
      await checkAudio(config, env);
    }
    const {chromium} = createRequire(import.meta.url)(config.playwright + sep);
    const launch = {env, timeout, args: ['--disable-background-networking', '--disable-component-update', '--host-resolver-rules=MAP * ~NOTFOUND']};
    const browser = await chromium.launch({...launch, channel: 'chrome'}).catch(() => chromium.launch(launch));
    try {
      if (still === null) await encode(browser, config, target, env);
      else for await (const png of capture(browser, config)) writeFileSync(target, png, {flag: 'wx', mode: 0o600});
    } finally { await browser.close(); }
    if (still === null) await verify(target, config, env);
    linkSync(target, config.output); // Atomic create, never replace even if the destination appeared mid-render.
    console.log(JSON.stringify(still === null ? {frames, fps, width, height, audio: Boolean(audio)} : {still, fps, width, height}));
  } finally {
    cleanup();
    process.removeListener('exit', cleanup);
  }
}

main().catch(error => { console.error(error.message); process.exitCode = 1; });
