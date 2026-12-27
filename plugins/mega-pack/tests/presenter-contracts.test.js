'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const {registerHooks} = require('node:module');
const {spawnSync} = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');
const kit = path.resolve(__dirname, '../runtime/media/talking-head');
const tools = '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin';

function fixture(t) {
  const dir = fs.mkdtempSync(path.resolve(__dirname, '../../../.presenter-contract-'));
  t.after(() => fs.rmSync(dir, {recursive: true, force: true}));
  const file = name => path.join(dir, name);
  const put = (name, data) => { fs.writeFileSync(file(name), data); return file(name); };
  const json = name => JSON.parse(fs.readFileSync(file(name)));
  const plan = {language: 'English', voice_id: 'offline', images: ['card.png'], resolution: '480P', aspect_ratio: '16:9',
    scenes: [{id: 'intro', kind: 'talking', heading: 'Blue', text: 'Blue'},
      {id: 'end', kind: 'motion', heading: 'Green', text: 'Green', points: ['Square']} ]};
  put('card.png', 'synthetic placeholder');
  const planFile = put('plan.json', JSON.stringify(plan));
  return {dir, file, put, json, plan, planFile, out: file('run')};
}

function timestamps(text) {
  const characters = Array.from(text);
  return {characters, character_start_times_seconds: characters.map((_, i) => i / 20),
    character_end_times_seconds: characters.map((_, i) => (i + 1) / 20)};
}

async function offline(t) {
  const f = fixture(t);
  const {generate, recover} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
  const calls = [], control = {failed: null, duration: 3, status: 'COMPLETED'};
  const api = {
    tts: (_, text) => ({audio_base64: Buffer.alloc(128).toString('base64'), alignment: control.alignment ?? timestamps(text)}),
    upload: name => `https://fixture.invalid/${path.basename(name)}`,
    submit: () => ({request_id: control.id ?? 'offline-job-1'}), status: () => ({status: control.status}),
    result: () => ({video: {url: 'https://fixture.invalid/clip.mp4'}}), download: () => Buffer.from('local fixture'),
    transcribe: () => ({words: control.words ?? [{type: 'word', text: 'Blue', start: 0.05, end: 0.25}]}),
  };
  for (const [action, respond] of Object.entries(api)) {
    api[action] = (...args) => {
      calls.push(action);
      if (control.failed === action) throw new Error(`lost ${action} response`);
      return respond(...args);
    };
  }
  const runtime = {log() {}, probe: name => ({audio: true, video: name.endsWith('.mp4'), duration: control.duration})};
  const run = options => generate({planFile: f.planFile, out: f.out, waitSeconds: 0, ...options}, api, runtime);
  const adopt = () => recover({out: f.out, scene: 'intro', requestId: 'offline-job-1'});
  return {...f, calls, control, run, adopt, count: op => calls.filter(c => c === op).length};
}

test('the documented plan dry-runs with local placeholders and no provider access or run output', t => {
  const p = fixture(t);
  const body = fs.readFileSync(path.resolve(kit, '../../../collections/motion/talking.md'), 'utf8');
  const plan = JSON.parse(body.match(/```json\n([\s\S]*?)\n```/)[1]);
  assert.deepEqual(plan.images, ['inputs/person/portrait-01.jpg']);
  fs.mkdirSync(p.file('inputs/person'), {recursive: true});
  p.put(plan.images[0], 'synthetic placeholder');
  p.put('plan.json', JSON.stringify(plan));
  const block = p.put('offline.cjs', "globalThis.fetch = () => { throw Error('offline only'); };");
  const result = spawnSync(process.execPath, ['--require', block, path.join(kit, 'scripts/talking-head.mjs'),
    'generate', '--plan', 'plan.json', '--out', 'run', '--dry-run'], {cwd: p.dir, env: {PATH: tools}, encoding: 'utf8'});
  assert.equal(result.status, 0, result.stderr);
  assert.equal(JSON.parse(result.stdout).paidRequests, 0);
  assert.ok(!fs.existsSync(p.out));
});

test('a targeted retry cannot start a new billable run or target an unstarted operation', async t => {
  for (const flags of [{retryTts: 'intro'}, {retryTranscription: 'end'}, {retryTranscription: 'intro'}]) {
    const p = await offline(t);
    await assert.rejects(p.run(flags), /retry|unfinished|pending/i);
    assert.deepEqual(p.calls, []);
  }
  const p = await offline(t);
  p.control.failed = 'tts';
  await assert.rejects(p.run(), /lost tts/);
  p.control.failed = null;
  await assert.rejects(p.run({retryTts: 'intro', retryTranscription: 'intro'}), /retry|one operation/i);
  assert.deepEqual(p.calls, ['tts']);
});

test('a completed TTS retry cannot start uploads, H3 or another pending purchase', async t => {
  const p = await offline(t);
  p.control.duration = 5;
  await assert.rejects(p.run({maxVideoSeconds: 5}), /exceeding/);
  const before = p.json('run/state.json');
  assert.equal(before.scenes.intro.tts.status, 'done');
  await assert.rejects(p.run({retryTts: 'intro'}), /retry requires/i);
  assert.deepEqual(p.calls, ['tts', 'tts']);
  assert.deepEqual(p.json('run/state.json'), before);
  await p.run();
  const calls = [...p.calls];
  await assert.rejects(p.run({retryTranscription: 'intro'}), /retry requires/i);
  assert.deepEqual(p.calls, calls);
});

test('saved responses, even with a stale submitting marker, never authorize retries', async t => {
  for (const stage of ['tts', 'transcription']) {
    const p = await offline(t);
    if (stage === 'tts') p.control.alignment = timestamps(' ');
    else p.control.words = [];
    await assert.rejects(p.run(), /timing|alignment/i);
    const before = p.json('run/state.json'), calls = [...p.calls];
    const flags = stage === 'tts' ? {retryTts: 'intro'} : {retryTranscription: 'intro'};
    assert.equal(before.scenes.intro[stage].status, 'saved');
    await assert.rejects(p.run(flags), /retry requires/i);
    if (stage === 'tts') {
      // Simulate interruption after recording the response but before processing its audio.
      delete before.files['intro.mp3'];
      fs.unlinkSync(p.file('run/intro.mp3'));
    }
    before.scenes.intro[stage].status = 'submitting';
    p.put('run/state.json', JSON.stringify(before));
    await assert.rejects(p.run(flags), /retry requires/i);
    assert.deepEqual(p.json('run/state.json'), before);
    assert.deepEqual(p.calls, calls);
  }
});

test('the CLI refuses retry flags on cloning, H3 recovery, dry runs and ambiguous multiple targets', t => {
  const p = fixture(t);
  for (const args of [['clone-voice', '--allow-paid', '--consent'], ['recover'], ['generate', '--dry-run'],
    ['generate', '--allow-paid', '--retry-transcription', 'intro'], ['generate', '--allow-paid', '--retry-tts', 'end']]) {
    const result = spawnSync(process.execPath, [path.join(kit, 'scripts/talking-head.mjs'), ...args, '--retry-tts', 'intro'],
      {cwd: p.dir, env: {PATH: tools}, encoding: 'utf8'});
    assert.notEqual(result.status, 0);
    assert.match(result.stderr, /retry/i);
  }
});

test('only the expressly retried unfinished stage repeats; recovered jobs and completed runs never resubmit', async t => {
  const p = await offline(t);
  assert.equal((await p.run({dryRun: true})).paidRequests, 0);
  assert.ok(!fs.existsSync(p.out));
  p.control.failed = 'tts';
  await assert.rejects(p.run(), /lost tts/);
  await assert.rejects(p.run(), /--retry-tts/);
  assert.deepEqual(p.calls, ['tts']);
  p.control.failed = 'submit';
  await assert.rejects(p.run({retryTts: 'intro'}), /lost submit/);
  await assert.rejects(p.run(), /recover/);
  await p.adopt();
  await assert.rejects(p.adopt(), /only applies/);
  p.control.failed = 'transcribe';
  await assert.rejects(p.run(), /lost transcribe/);
  await assert.rejects(p.run(), /--retry-transcription/);
  assert.equal(p.count('transcribe'), 1);
  p.control.failed = null;
  const film = await p.run({retryTranscription: 'intro'});
  assert.equal(film.scenes[0].comparison.status, 'match');
  const history = [...p.calls];
  assert.deepEqual(await p.run(), film);
  assert.deepEqual(p.calls, history);
  assert.deepEqual(['tts', 'upload', 'submit', 'result', 'download', 'transcribe'].map(p.count), [3, 2, 1, 1, 1, 2]);
});

test('a malformed submission ID stays recoverable without polling it or buying a new take', async t => {
  const p = await offline(t);
  p.control.id = ['not-an-id'];
  await assert.rejects(p.run(), /request ID/i);
  assert.equal(p.count('status'), 0);
  await assert.rejects(p.run(), /recover/);
  await p.adopt();
  await p.run();
  assert.equal(p.count('submit'), 1);
});

test('recovery checks the original request record before attaching a dashboard ID', async t => {
  const p = await offline(t);
  p.control.failed = 'submit';
  await assert.rejects(p.run(), /lost submit/);
  const state = p.json('run/state.json');
  p.put('run/intro.request.json', '{}');
  await assert.rejects(p.adopt(), /request|changed|digest/i);
  assert.deepEqual(p.json('run/state.json'), state);
  assert.equal(p.count('submit'), 1);
});

test('actual lengths stop purchases, polling and read failures resume without new TTS or H3', async t => {
  const long = await offline(t);
  long.control.duration = 13;
  await assert.rejects(long.run(), /split/);
  await assert.rejects(long.run(), /split/);
  assert.deepEqual(long.calls, ['tts']);
  const p = await offline(t);
  p.control.duration = 5;
  await assert.rejects(p.run({maxVideoSeconds: 5}), /exceeding/);
  assert.deepEqual(p.calls, ['tts', 'tts']);
  p.control.status = 'IN_PROGRESS';
  await assert.rejects(p.run(), /Waiting limit/);
  p.control.status = 'FAILED';
  await assert.rejects(p.run(), /status|request/i);
  p.control.status = 'COMPLETED';
  for (const step of ['status', 'result', 'download']) {
    p.control.failed = step;
    await assert.rejects(p.run(), new RegExp(`lost ${step}`));
  }
  p.control.failed = null;
  await p.run();
  assert.equal(p.count('tts'), 2);
  assert.equal(p.count('submit'), 1);
  assert.equal(p.count('result'), 2);
  assert.equal(p.count('download'), 2);
  p.put('card.png', 'changed');
  const count = p.calls.length;
  await assert.rejects(p.run(), /changed/);
  assert.equal(p.calls.length, count);
});

test('invalid TTS alignment cannot trigger a video purchase or a second paid synthesis', async t => {
  for (const alignment of [timestamps(' '), {...timestamps('X'), character_start_times_seconds: [-1]},
    {...timestamps('X'), character_end_times_seconds: [15]}, {...timestamps('AB'), character_start_times_seconds: [0]},
    {...timestamps('A B'), character_start_times_seconds: [0.1, 0.2, 0]}]) {
    const p = await offline(t);
    p.control.alignment = alignment;
    await assert.rejects(p.run(), /alignment|timing/i);
    await assert.rejects(p.run(), /alignment|timing/i);
    assert.deepEqual(p.calls, ['tts']);
    assert.ok(fs.existsSync(p.file('run/intro.tts.json')));
    assert.ok(!fs.existsSync(p.file('run/film.json')));
  }
});

test('invalid returned word cues stay inspectable without silently rebuying a transcript', async t => {
  const word = {type: 'word', text: 'Blue', start: 0.2, end: 0.5};
  for (const words of [[{...word, text: ' '}], [{...word, end: 0.2}], [word, {...word, start: 0.1}], [{...word, end: 10}]]) {
    const p = await offline(t);
    p.control.words = words;
    await assert.rejects(p.run(), /word timings|transcript/i);
    await assert.rejects(p.run(), /word timings|transcript/i);
    assert.equal(p.count('transcribe'), 1);
    assert.ok(fs.existsSync(p.file('run/intro.transcript.json')));
    assert.ok(!fs.existsSync(p.file('run/film.json')));
  }
});

test('returned wording stays literal in captions and requires review without a replacement take', async t => {
  const p = await offline(t);
  p.control.words = [{type: 'word', text: '<Blue> & green', start: 0.1, end: 0.7}];
  const result = await p.run();
  assert.equal(result.scenes[0].comparison.status, 'review');
  assert.match(fs.readFileSync(p.file('run/speech.vtt'), 'utf8'), /&lt;Blue&gt; &amp; green/);
  assert.equal(p.json('run/verification.json').scenes[0].actual, '<Blue> & green');
  await p.run();
  assert.equal(p.count('submit'), 1);
  assert.equal(p.count('transcribe'), 1);
});

test('voice consent is explicit, verification survives resume, and concurrent writers cannot purchase twice', async t => {
  const {cloneVoice, withLock} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
  const p = fixture(t);
  let clones = 0;
  const options = {sample: p.put('sample.wav', Buffer.alloc(128)), name: 'Fixture', out: p.file('voice.json')};
  const api = {clone: () => { clones++; return {voice_id: 'offline', requires_verification: true}; }};
  const create = consent => cloneVoice({...options, consent}, api, {probe: () => ({audio: true})});
  await assert.rejects(create('false'), /consent/);
  await withLock(`${options.out}.lock`, () => assert.rejects(create(true), /Another run/));
  assert.equal(clones, 0);
  assert.equal((await create(true)).requires_verification, true);
  assert.equal((await create(true)).voice_id, 'offline');
  p.put('sample.wav', Buffer.alloc(129));
  await assert.rejects(create(true), /different clone/);
  assert.equal(clones, 1);
});

const canAssemble = registerHooks && ['ffmpeg', 'ffprobe'].every(tool =>
  spawnSync(tool, ['-version'], {env: {PATH: tools}}).status === 0);

test('offline adapters, short-reference padding and a real two-scene encode preserve source audio and review evidence',
  {skip: canAssemble ? false : 'requires FFmpeg and Node with synchronous module hooks'}, async t => {
    const p = fixture(t);
    // Nothing is loaded from the project or the host environment. Intercept both
    // SDK imports before requesting an adapter; fetch rejects every unexpected call.
    const environment = process.env;
    process.env = {PATH: tools, HOME: p.dir, TMPDIR: p.dir, FAL_KEY: 'mock-fal', ELEVENLABS_API_KEY: 'mock-voice'};
    t.after(() => { process.env = environment; delete globalThis.presenterDoubles; });
    function ff(...args) {
      const r = spawnSync('ffmpeg', ['-nostdin', '-n', '-v', 'error', ...args],
        {cwd: p.dir, env: {PATH: tools}, timeout: 30000});
      assert.ifError(r.error); assert.equal(r.status, 0, r.stderr.toString()); return r.stdout;
    }
    const png = color => ff('-f', 'lavfi', '-i', `color=${color}:s=1280x720,format=rgba`,
      '-frames:v', '1', '-c:v', 'png', '-f', 'image2pipe', 'pipe:1');
    const transparent = png('black@0'), green = png('lime');
    p.put('card.png', green);
    ff('-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono:d=0.6', 'silence.wav');
    ff('-i', 'silence.wav', '-c:a', 'libmp3lame', 'silence.mp3');
    ff('-f', 'lavfi', '-i', 'color=blue:s=320x180:r=30:d=5', '-f', 'lavfi', '-i',
      'sine=frequency=440:duration=5', '-c:v', 'libx264', '-c:a', 'aac', 'blue.mp4');
    const bytes = f => fs.readFileSync(p.file(f));
    const history = [], drawn = new Set();
    let fullFrame = false, firstPoll = true, unavailable = true;
    globalThis.presenterDoubles = {
      createFalClient({credentials}) {
        assert.equal(credentials, 'mock-fal');
        return {storage: {upload: async f => {
          history.push(`storage:${f.name}`);
          assert.ok(['card.png', 'intro.reference.mp3'].includes(f.name));
          assert.deepEqual(Buffer.from(await f.arrayBuffer()), bytes(f.name === 'card.png' ? f.name : `run/${f.name}`));
          return `https://fixture.invalid/${f.name}`;
        }}};
      },
      createCanvas(width, height) {
        assert.deepEqual([width, height], [1280, 720]);
        const ctx = {save() {}, restore() {}, clearRect() { fullFrame = false; },
          fillRect(x, y, w, h) { if (!x && !y && w === width && h === height) fullFrame = true; },
          fillText(text) { drawn.add(text); }, measureText: text => ({width: text.length * 10})};
        return {getContext: () => ctx, toBuffer: () => fullFrame ? green : transparent};
      },
    };
    const hooks = registerHooks({resolve(name, context, next) {
      const exports = name === '@fal-ai/client' ? 'createFalClient' : name === '@napi-rs/canvas' ? 'createCanvas, GlobalFonts' : '';
      if (!exports) return next(name, context);
      const code = `export const {${exports}} = globalThis.presenterDoubles;`;
      return {shortCircuit: true, url: `data:text/javascript,${encodeURIComponent(code)}`};
    }});
    t.after(() => hooks.deregister());
    t.mock.method(globalThis, 'fetch', async (url, options) => {
      const {hostname, pathname, searchParams} = new URL(url);
      history.push(pathname);
      assert.equal(options.redirect, 'error');
      assert.ok(options.signal instanceof AbortSignal);
      const headers = new Headers(options.headers);
      if (hostname === 'api.elevenlabs.io') {
        assert.equal(headers.get('xi-api-key'), 'mock-voice'); assert.equal(headers.has('authorization'), false);
        assert.equal(options.method, 'POST');
        if (pathname === '/v1/voices/add') {
          assert.equal(options.body.get('name'), 'Fixture');
          assert.deepEqual(Buffer.from(await options.body.get('files').arrayBuffer()), bytes('silence.wav'));
          return Response.json({voice_id: 'offline', requires_verification: false});
        }
        if (pathname === '/v1/text-to-speech/offline/with-timestamps') {
          const {text, model_id} = JSON.parse(options.body);
          assert.equal(model_id, 'eleven_multilingual_v2'); assert.equal(searchParams.get('output_format'), 'mp3_44100_128');
          return Response.json({audio_base64: bytes('silence.mp3').toString('base64'), normalized_alignment: timestamps(text)});
        }
        if (pathname === '/v1/speech-to-text') {
          assert.equal(options.body.get('model_id'), 'scribe_v2');
          assert.equal(options.body.get('timestamps_granularity'), 'word');
          assert.deepEqual(Buffer.from(await options.body.get('file').arrayBuffer()), bytes('blue.mp4'));
          return Response.json({text: 'Azure', words: [{type: 'word', text: 'Azure', start: 0.3, end: 0.6}]});
        }
      } else if (hostname === 'queue.fal.run') {
        assert.equal(headers.get('authorization'), 'Key mock-fal'); assert.equal(headers.has('xi-api-key'), false);
        if (pathname === '/minimax/h3/reference-to-video') {
          const body = JSON.parse(options.body);
          assert.equal(options.method, 'POST'); assert.equal(body.enable_safety_checker, true);
          assert.equal(body.prompt_expansion_mode, 'disabled'); assert.equal(body.duration, 5);
          assert.equal(body.aspect_ratio, '16:9'); assert.equal(body.resolution, '480P');
          assert.deepEqual(body.reference_image_urls, ['https://fixture.invalid/card.png']);
          assert.deepEqual(body.reference_audio_urls, ['https://fixture.invalid/intro.reference.mp3']);
          return Response.json({request_id: 'offline-job-1'});
        }
        if (pathname === '/minimax/h3/requests/offline-job-1/status') {
          const status = firstPoll ? 'IN_QUEUE' : 'COMPLETED'; firstPoll = false; return Response.json({status});
        }
        if (pathname === '/minimax/h3/requests/offline-job-1') {
          if (unavailable) return new Response('private response fixture', {status: 503});
          return Response.json({video: {url: 'https://fixture.invalid/blue.mp4'}}, {headers: {'x-fal-billable-units': '5'}});
        }
      } else if (url === 'https://fixture.invalid/blue.mp4') {
        assert.equal(headers.has('authorization') || headers.has('xi-api-key'), false);
        return new Response(bytes('blue.mp4'));
      }
      assert.fail('unexpected offline request');
    });
    const {providers} = await import('../runtime/media/talking-head/scripts/providers.mjs');
    const {generate, cloneVoice} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
    const {probe} = await import('../runtime/media/talking-head/scripts/core.mjs');
    const {renderFilm} = await import('../runtime/media/talking-head/scripts/render.mjs');
    const api = providers();
    await assert.rejects(api.download('http://fixture.invalid/not-https'), /HTTPS/);
    const options = {name: 'Fixture', consent: true, sample: p.file('silence.wav'), out: p.file('voice.json')};
    await cloneVoice(options, api); await cloneVoice(options, api);
    const run = () => generate({planFile: p.planFile, out: p.out}, api, {log() {}, sleep: async () => {}});
    await assert.rejects(run(), e => /HTTP 503/.test(e.message) && !e.message.includes('private response fixture'));
    unavailable = false;
    const film = await run();
    assert.equal(film.scenes[0].words[0].text, 'Azure');
    assert.equal(film.scenes[1].words[0].text, 'Green');
    assert.equal(p.json('run/verification.json').scenes[0].status, 'review');
    assert.equal(p.json('run/state.json').scenes.intro.fal.result.billable_units, '5');
    assert.ok(probe(p.file('run/intro.reference.mp3')).duration >= 2);
    assert.equal(history.filter(h => h === '/minimax/h3/reference-to-video').length, 1);
    assert.equal(history.filter(h => h === '/v1/voices/add').length, 1);
    assert.equal(history.filter(h => h.includes('with-timestamps')).length, 2);
    assert.equal(history.filter(h => h.startsWith('storage:')).length, 2);
    const before = [...history], sourceCaptions = bytes('run/speech.vtt');
    await run();
    delete process.env.FAL_KEY; delete process.env.ELEVENLABS_API_KEY;
    const render = {manifestFile: p.file('run/film.json'), out: p.file('reviewed.mp4')};
    const result = await renderFilm(render);
    const report = p.json('reviewed.report.json');
    assert.deepEqual(report.transcriptReview, ['intro']);
    assert.deepEqual([report.sceneCount, report.fps], [2, 30]);
    assert.ok(drawn.has('Blue') && drawn.has('Green'));
    assert.equal(fs.readdirSync(result.review).length, 6);
    const sound = time => ff('-ss', time, '-i', 'reviewed.mp4', '-t', '0.1', '-map', '0:a:0', '-f', 's16le', 'pipe:1');
    assert.ok(sound('0.4').some(x => x !== 0));
    assert.ok(sound('5.3').every(x => x === 0));
    const pixel = time => ff('-ss', time, '-i', 'reviewed.mp4', '-vf', 'scale=1:1', '-frames:v', '1', '-pix_fmt', 'rgb24', '-f', 'rawvideo', 'pipe:1');
    assert.ok(pixel('0.4')[2] > 220 && pixel('5.3')[1] > 220);
    assert.match(bytes('reviewed.vtt').toString(), /00:00:00\.300 --> 00:00:00\.600\nAzure/);
    assert.deepEqual(bytes('run/speech.vtt'), sourceCaptions);
    await assert.rejects(renderFilm(render), /overwrite|existing/i);
    assert.deepEqual(history, before);
  });
