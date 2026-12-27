'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
const {spawnSync} = require('node:child_process');
const media = path.resolve(__dirname, '../runtime/media');
const read = name => fs.readFileSync(path.join(media, name), 'utf8');
function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'kit-safety-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const file = name => path.join(cwd, name);
  const put = (name, bytes) => {
    fs.mkdirSync(path.dirname(file(name)), {recursive: true});
    fs.writeFileSync(file(name), bytes, {mode: 0o700}); return file(name);
  };
  const run = (name, args, extra = {}) => {
    const env = {HOME: cwd, TMPDIR: cwd, PATH: `${cwd}:/usr/bin:/bin`, ...extra};
    const p = spawnSync(process.execPath, [path.resolve(media, name), ...args], {cwd, env, encoding: 'utf8', timeout: 4000});
    assert.ifError(p.error); return p;
  };
  return {cwd, file, put, run};
}

async function presenter(t, id = 'intro') {
  const {file, put} = fixture(t);
  const {generate, recover} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
  put('face.png', 'tiny placeholder');
  const planFile = put('plan.json', JSON.stringify({language: 'English', voice_id: 'fixture', resolution: '480P',
    aspect_ratio: '16:9', images: ['face.png'], scenes: [{id, kind: 'talking', heading: 'Title', text: 'A'}]}));
  const out = file('work'), calls = {tts: 0, submit: 0, transcribe: 0};
  let failAt;
  const record = name => { calls[name]++; if (failAt === name) throw Error('lost response'); };
  const api = {
    tts() { record('tts'); return {audio_base64: Buffer.alloc(100).toString('base64'), alignment: {
      characters: ['A'], character_start_times_seconds: [0], character_end_times_seconds: [0.1]}}; },
    upload: () => 'local-fixture', submit() { record('submit'); return {request_id: 'test-id-1'}; },
    status: () => ({status: 'COMPLETED'}), result: () => ({video: {url: 'local-fixture'}}),
    download: () => Buffer.from('our generated video'),
    transcribe(name, bytes) { record('transcribe'); assert.equal(bytes.toString(), 'our generated video');
      return {words: [{type: 'word', text: 'A', start: 0, end: 0.1}]}; },
  };
  const job = options => generate({planFile, out, ...options}, api, {log() {}, probe: () => ({audio: true, video: true, duration: 3})});
  return {job, calls, file, put, fail: name => { failAt = name; }, recover: () => recover({out, scene: id, requestId: 'test-id-1'})};
}

test('reject reserved scene names, unknown outputs and altered media before sending anything', async t => {
  const reserved = await presenter(t, 'film');
  await assert.rejects(reserved.job({dryRun: true}), /reserved/i);
  const coerced = await presenter(t, ['film']);
  await assert.rejects(coerced.job({dryRun: true}), /scene id/i);
  const fresh = await presenter(t);
  fresh.put('work/intro.mp4', 'not a generated file');
  await assert.rejects(fresh.job(), /unowned|empty|existing/i);
  assert.deepEqual(fresh.calls, {tts: 0, submit: 0, transcribe: 0});
  const resume = await presenter(t);
  resume.fail('transcribe'); await assert.rejects(resume.job(), /lost response/);
  resume.put('work/intro.mp4', 'other data'); resume.fail(null);
  await assert.rejects(resume.job({retryTranscription: 'intro'}), /changed|digest|unowned/i);
  assert.equal(resume.calls.transcribe, 1);
});

for (const phase of ['tts', 'submit', 'transcribe']) {
  test(`a lost ${phase} response cannot repeat a charge, even with a constructor scene`, async t => {
    const p = await presenter(t, 'constructor');
    p.fail(phase); await assert.rejects(p.job(), /lost response/);
    const {scenes} = JSON.parse(fs.readFileSync(p.file('work/state.json'), 'utf8'));
    assert.ok(Object.hasOwn(scenes, 'constructor'));
    const step = {tts: 'tts', submit: 'fal', transcribe: 'transcription'}[phase];
    assert.equal(scenes.constructor[step].status, 'submitting');
    p.fail(null); await assert.rejects(p.job(), /not saved|started|unknown/);
    assert.equal(p.calls[phase], 1);
    if (phase === 'submit') {
      await p.recover(); await p.job(); await p.job();
      assert.deepEqual(p.calls, {tts: 1, submit: 1, transcribe: 1});
    }
  });
}

test('a damaged recovery map cannot silently restart a paid operation', async t => {
  const p = await presenter(t);
  p.fail('tts'); await assert.rejects(p.job(), /lost response/);
  const state = JSON.parse(fs.readFileSync(p.file('work/state.json'), 'utf8'));
  delete state.scenes;
  p.put('work/state.json', JSON.stringify(state)); p.fail(null);
  await assert.rejects(p.job(), /saved format|corrupt/);
  assert.equal(p.calls.tts, 1);
});

test('never issue requests for a job with evidence but missing or contradictory stages', async t => {
  const p = await presenter(t);
  await p.job();
  const saved = fs.readFileSync(p.file('work/state.json'), 'utf8');
  for (const key of ['tts', 'fal', 'transcription', 'all', 'invalid']) {
    const state = JSON.parse(saved);
    if (key === 'all') state.scenes.intro = {};
    else if (key === 'invalid') state.scenes.intro.fal.status = 'unknown';
    else delete state.scenes.intro[key];
    p.put('work/state.json', JSON.stringify(state));
    await assert.rejects(p.job(), /inconsistent|corrupt/i);
    assert.deepEqual(p.calls, {tts: 1, submit: 1, transcribe: 1});
  }
});

test('reject hard-linked references before synthesis', async t => {
  const p = await presenter(t);
  fs.linkSync(p.file('face.png'), p.file('alias.png'));
  await assert.rejects(p.job(), /aliased|hard link/i);
  assert.deepEqual(p.calls, {tts: 0, submit: 0, transcribe: 0});
});

test('media playbooks do not use install-on-demand runners or rely on absent upstream scripts', () => {
  for (const family of ['craft', 'motion', 'webmotion']) {
    const dir = path.join(media, '../../collections', family);
    for (const file of fs.readdirSync(dir).filter(x => x.endsWith('.md'))) {
      const body = fs.readFileSync(path.join(dir, file), 'utf8');
      assert.equal(/\bnpx\s|if the upstream scripts are present/i.test(body), false, file);
    }
  }
});

test('clone requires consent, rejects video and never repeats an uncertain submission', async t => {
  const {file, put} = fixture(t);
  const {cloneVoice} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
  const args = {sample: put('placeholder.wav', 'not real audio'), name: 'Fixture', out: file('result.json')};
  let calls = 0, video = true;
  const api = {clone() { calls++; throw Error('lost response'); }};
  const job = consent => cloneVoice({...args, consent}, api, {probe: () => ({video, audio: true})});
  await assert.rejects(job(false), /consent/); await assert.rejects(job(true), /audio-only|video/i);
  assert.equal(calls, 0); video = false;
  await assert.rejects(job(true), /lost response/); await assert.rejects(job(true), /not saved/);
  assert.equal(calls, 1);
});

test('cloning checks the same immutable audio snapshot it submits', async t => {
  const {file, put} = fixture(t);
  const {cloneVoice} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
  const args = {sample: put('sample.wav', 'authorized fixture'), name: 'Fixture', out: file('voice.json'), consent: true};
  let calls = 0;
  const api = {clone(name, path, bytes) {
    calls++; assert.equal(bytes.toString(), 'authorized fixture'); return {voice_id: 'fixture'};
  }};
  const runtime = {probe(bytes) {
    assert.ok(Buffer.isBuffer(bytes)); put('sample.wav', 'unrelated replacement'); return {audio: true};
  }};
  await cloneVoice(args, api, runtime);
  assert.equal(calls, 1);
});

test('transcription refuses aliases before probing or billing', t => {
  const {run, file, put} = fixture(t);
  put('ffprobe', '#!/bin/sh\ntouch probed; exit 1');
  const original = put('original.mp4', 'unchanged');
  fs.symlinkSync(original, file('soft.json')); fs.linkSync(original, file('hard.json'));
  for (const dest of ['soft.json', 'hard.json']) {
    const p = run('talking-head-b-roll/scripts/transcribe.mjs', ['original.mp4', dest, '--engine', 'elevenlabs', '--allow-paid']);
    assert.notEqual(p.status, 0); assert.match(p.stderr, /exist|overwrite|EEXIST/i);
  }
  assert.ok(!fs.existsSync(file('probed'))); assert.equal(fs.readFileSync(original, 'utf8'), 'unchanged');
});

test('empty and filtered cues are inconclusive, and every media input is file-only', t => {
  const {run, put, file} = fixture(t);
  const script = 'soundtrack/scripts/sync-check.mjs';
  put('ffprobe', `#!/bin/sh\nprintf '%s\\n' "$*" >> audit\ncase "$*" in *r_frame_rate*) echo '{"streams":[{"r_frame_rate":"1/1"}]}' ;; *) echo 1 ;; esac`);
  put('ffmpeg', `#!/bin/sh\nprintf '%s\\n' "$*" >> audit\ncase "$*" in *rawvideo*) dd if=/dev/zero bs=4096 count=2 2>/dev/null ;; *) dd if=/dev/zero bs=240 count=200 2>/dev/null ;; esac`);
  assert.notEqual(run(script, ['https://invalid.test/not-a-file']).status, 0);
  assert.ok(!fs.existsSync(file('audit'))); put('local.mp4', 'fixture');
  for (const cues of [[], [0, 1.98]]) {
    put('cues.json', JSON.stringify(cues));
    const p = run(script, ['local.mp4', '--cues-file', 'cues.json']);
    assert.equal(p.status, 2, p.stderr); assert.match(p.stderr, /inconclusive/i);
  }
  for (const item of fs.readFileSync(file('audit'), 'utf8').trim().split('\n')) assert.match(item, /-protocol_whitelist file(?: |$)/);
});

test('frame checks fail closed on invalid numbers, empty ink, short decodes and missing words', async () => {
  const {checkClock, samples, checkAlpha, checkHold, checkWords} = await import('../runtime/media/local.mjs');
  for (const n of [0, -2, Infinity, NaN]) {
    assert.throws(() => checkClock(5, n)); assert.throws(() => checkClock(n, 30));
    assert.throws(() => samples(5, 30, n));
  }
  assert.throws(() => samples(5, 30, 1e-100));
  assert.throws(() => checkHold([{ink: 0}, {ink: 0}, {ink: 0}]));
  assert.throws(() => checkAlpha(Buffer.alloc(0), 2, 2));
  assert.throws(() => checkAlpha(Buffer.alloc(16), 2, 2));
  const frame = Buffer.alloc(16); frame[3] = 255;
  assert.equal(checkAlpha(frame, 2, 2), .75);
  for (const words of [null, [], [{text: 'a', start: 1, end: 0}]]) assert.throws(() => checkWords(words, 2));
  checkWords([{text: 'a', start: 0, end: 1}], 2);
});

test('a preexisting sidecar, still or symlink prevents the entire output batch', async t => {
  const {file, put} = fixture(t);
  const {destinations} = await import('../runtime/media/local.mjs');
  const source = put('source', 'original');
  for (const suffix of ['.mp4', '.wav', '.cues.json', '.silent.mp4', '-0001.jpg']) {
    const target = file('clip' + suffix); fs.symlinkSync(source, target);
    assert.throws(() => destinations([file('new.mp4'), target]), /existing|overwrite/i);
    assert.equal(fs.existsSync(file('new.mp4')), false);
  }
  assert.equal(fs.readFileSync(source, 'utf8'), 'original');
});

test('staged publication never replaces a file that appears after preflight', async t => {
  const {file, put} = fixture(t);
  const {stage} = await import('../runtime/media/local.mjs');
  const batch = stage([file('clip.mp4'), file('clip.wav')]);
  fs.writeFileSync(batch.file('clip.mp4'), 'encoded');
  fs.writeFileSync(batch.file('clip.wav'), 'audio');
  put('clip.wav', 'unrelated');
  assert.throws(() => batch.publish(), /overwrite/);
  assert.equal(fs.existsSync(file('clip.mp4')), false);
  assert.equal(fs.readFileSync(file('clip.wav'), 'utf8'), 'unrelated');
});

// Run the real CLIs with tiny page, encoder and probe doubles. No browser or codec required.
function renderer(t) {
  const {file, put, run} = fixture(t);
  put('page.html', 'fixture'); put('video.mp4', 'not real video');
  put('local.mjs', read('local.mjs'));
  put('browser.mjs', `export const pageOptions = {offline: true};
    export const loadChromium = async () => ({launch: async () => ({close() {}, newPage: async () => ({
      on() {}, goto() {}, async evaluate(fn, arg) {
        const src = String(fn);
        if (src.includes('const frames = []')) return Array.from({length: 3}, () => ({ink: 0, cover: 0}));
        if (src.includes('const out = []')) return Array.from({length: 3}, () => ({any: 0, face: 0, texts: []}));
        if (src.includes('window.FRAMES')) return {FRAMES: 3, FPS: Number(process.env.FPS || 1), w: 2, h: 2,
          W: 2, H: 2, hasDraw: true, hasScore: true, CUES: [1], VIDEO: 'video.mp4', SCENES: []};
        if (typeof arg === 'number' || Array.isArray(arg)) return 'YWJj';
      }
    })})});`);
  put('ffprobe', `#!/bin/sh
    case "$*" in *'-protocol_whitelist file'*) ;; *) exit 41 ;; esac
    case "$*" in *pix_fmt*) printf 'pix_fmt=yuva444p' ;; *) printf '%s' '{"streams":[{"codec_type":"video","width":2,"height":2}],"format":{"duration":3}}';; esac`);
  put('ffmpeg', `#!/bin/sh
    for last do :; done
    case "$*" in *'-protocol_whitelist pipe'*) /bin/cat >/dev/null ;; *'-protocol_whitelist file'*) ;; *) exit 42 ;; esac
    case "$last" in -|pipe:1) exit 0 ;; *) printf 'output' > "$last" ;; esac`);
  const invoke = (kit, args, env, script = 'render') => {
    const name = kit + '/scripts/' + script + '.mjs';
    return run(put(name, read(name)), ['page.html', ...args], env);
  };
  return {file, put, invoke};
}

test('renderer CLIs preflight every target, reject unsafe clocks and publish only fresh files', t => {
  const {file, put, invoke} = renderer(t);
  const js = 'javascript-animation';
  const sentinel = put('source', 'original');
  for (const [kit, args, blocked] of [
    [js, ['output.mp4'], 'output.cues.json'], [js, ['audio.mp4'], 'audio.wav'], [js, ['mux.mp4'], 'mux.silent.mp4'],
    [js, ['frame', '--stills', '0,1'], 'frame-0001.jpg'], ['lower-thirds', ['title.mov'], 'title.mov'],
    ['talking-head-b-roll', ['talk', '--stills', '0,1'], 'talk-1.00s.jpg'],
  ]) {
    fs.symlinkSync(sentinel, file(blocked));
    const r = invoke(kit, args); assert.notEqual(r.status, 0); assert.match(r.stderr, /overwrite/, r.stderr);
  }
  for (const name of ['output.mp4', 'audio.mp4', 'mux.mp4', 'frame-0000.jpg', 'talk-0.00s.jpg']) assert.equal(fs.existsSync(file(name)), false);
  assert.equal(fs.readFileSync(sentinel, 'utf8'), 'original');
  for (const every of ['0', '-2', '1e-100']) {
    assert.match(invoke(js, ['sheet.png', '--sheet', every]).stderr, /sampling interval/);
    assert.match(invoke(js, ['--every', every], {}, 'layout-check').stderr, /sampling interval/);
  }
  assert.match(invoke(js, ['output.mp4'], {FPS: 'Infinity'}).stderr, /frame count and rate/);
  const result = invoke(js, ['fresh.mp4']); assert.equal(result.status, 0, result.stderr);
  for (const suffix of ['.mp4', '.wav', '.cues.json']) assert.ok(fs.statSync(file('fresh' + suffix)).size);
  assert.equal(fs.existsSync(file('fresh.silent.mp4')), false);
});

test('render commands refuse invisible titles, missing decoded frames and unverified speech', t => {
  const {file, put, invoke} = renderer(t);
  const title = invoke('lower-thirds', ['--check']);
  assert.equal(title.status, 2, title.stderr); assert.match(title.stdout, /No visible content/);
  const video = invoke('lower-thirds', ['incomplete.mov']);
  assert.notEqual(video.status, 0); assert.match(video.stderr, /Incomplete decoded alpha frame/, video.stderr);
  assert.equal(fs.existsSync(file('incomplete.mov')), false);
  for (const transcript of [null, {words: []}, {words: [{text: 'test', start: 0, end: 1}]}]) {
    if (transcript) put('transcript.json', JSON.stringify(transcript));
    const speech = invoke('talking-head-b-roll', ['--check']);
    assert.equal(speech.status, 2, speech.stderr); assert.match(speech.stderr, /inconclusive/i);
    assert.doesNotMatch(speech.stdout, /speech anchors between words/);
  }
});

test('shader wiring initializes both stages, uses ordered edges and links when glslang is installed', t => {
  const glsl = read('shader-glsl/references/glsl-cookbook.md');
  const code = glsl.split('## Three.js wiring')[1].split('```js\n')[1].split('```')[0];
  let material;
  const THREE = {TextureLoader: class {load(name) { return name; }}, ShaderMaterial: class {constructor(options) { material = options; }}};
  vm.runInNewContext(code.replace(/^import .*$/m, ''), {THREE});
  assert.match(material.vertexShader, /void main/); assert.match(material.fragmentShader, /void main/);
  const recipe = read('particle-system/references/particle-recipes.md');
  assert.doesNotMatch(recipe, /smoothstep\(0\.5,\s*0\.0/);
  const particle = {vertexShader: recipe.split('vertexShader: `')[1].split('`')[0],
    fragmentShader: recipe.split('fragmentShader: `')[1].split('`')[0]};
  const {cwd, put} = fixture(t);
  for (const [name, shaders] of Object.entries({material, particle})) {
    const prelude = '#version 100\nprecision highp float;\n';
    const attributes = 'attribute vec3 position; attribute vec2 uv; uniform mat4 projectionMatrix, modelViewMatrix;\n';
    const vert = put(name + '.vert', prelude + attributes + shaders.vertexShader);
    const frag = put(name + '.frag', prelude + shaders.fragmentShader);
    const r = spawnSync('glslangValidator', ['-l', vert, frag], {cwd, timeout: 4000, encoding: 'utf8',
      env: {PATH: '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin', TMPDIR: cwd, HOME: cwd}});
    if (r.error?.code === 'ENOENT') { t.diagnostic('No local glslangValidator: native shader link not checked.'); break; }
    assert.ifError(r.error); assert.equal(r.status, 0, r.stdout + r.stderr);
  }
});
