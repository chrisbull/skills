'use strict';
// Offline fixtures only. Never run a user's page, a real renderer, or a provider.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const os = require('node:os');
const path = require('node:path');
const vm = require('node:vm');
const {spawnSync} = require('node:child_process');
const root = path.resolve(__dirname, '..');
const kits = path.join(root, 'runtime/media');
const read = file => fs.readFileSync(path.join(kits, file), 'utf8');

function fixture(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'media test '));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const env = {HOME: cwd, TMPDIR: cwd, PATH: `${cwd}:/usr/bin:/bin`};
  function put(file, data) {
    const target = path.join(cwd, file);
    fs.mkdirSync(path.dirname(target), {recursive: true});
    fs.writeFileSync(target, data, {mode: 0o700});
    return target;
  }
  function run(program, args, extra = {}) {
    const result = spawnSync(program, args, {cwd, encoding: 'utf8', timeout: 10000, env: {...env, ...extra}});
    assert.ifError(result.error);
    return result;
  }
  const cli = (name, args, extra) => run(process.execPath, [path.join(kits, name), ...args], extra);
  return {cwd, put, run, cli};
}

test('playbook lookup locates shipped media kits without exposing host paths or running them', t => {
  const {run} = fixture(t);
  for (const [id, entry] of Object.entries({
    'motion:ad-creative-video': 'scripts/probe-mp4.sh',
    'motion:talking-head-b-roll': 'talking-head-b-roll/templates/b-roll.html',
    'motion:talking-head': 'talking-head/scripts/talking-head.mjs',
    'craft:javascript-animation': 'javascript-animation/templates/starter.html',
    'craft:soundtrack': 'soundtrack/scripts/sync-check.mjs',
    'craft:lower-thirds': 'lower-thirds/templates/lower-third.html',
    'craft:after-effects': 'after-effects/scripts/batch-rename.jsx',
    'webmotion:ascii-animation': 'ascii-animation/scripts/img-to-ascii.mjs',
    'webmotion:gsap-web': 'gsap-web/examples/standalone-template.html',
    'webmotion:particle-system': 'particle-system/references/particle-recipes.md',
    'webmotion:shader-glsl': 'shader-glsl/references/glsl-cookbook.md',
    'webmotion:accessible-animation': 'scripts/seek-shot.sh',
  })) {
    const p = run('python3', ['-IB', path.join(root, 'runtime/pack.py'), 'playbook', '--show', '--', id]);
    assert.equal(p.status, 0, p.stderr);
    const {media_kit: kit, status} = JSON.parse(p.stdout);
    assert.equal(status, 'matched', id);
    assert.equal(kit.guide, 'runtime/media.md');
    assert.ok(fs.existsSync(path.join(root, kit.guide)));
    assert.equal(kit.root, 'runtime/media');
    assert.equal(kit.directory, entry.startsWith('scripts/') ? '.' : entry.split('/')[0]);
    assert.ok(fs.statSync(path.join(root, kit.root, entry)).isFile());
  }
});

test('shared verification helpers accept spaces, reject wrong specs and fail before invoking missing tools', t => {
  const {cwd, put, run} = fixture(t);
  const script = (name, ...args) => run('/bin/bash', [path.join(kits, `scripts/${name}.sh`), ...args]);
  put('clip a.mp4', 'dummy');
  put('ffprobe', `#!/bin/sh
case "$*" in *width*) echo 1080;; *height*) echo 1920;; *codec_name*) echo h264;; *frame_rate*) echo 30000/1001;; *duration*) echo 10;; *) exit 1;; esac`);
  assert.equal(script('probe-mp4', 'clip a.mp4', '1080x1920', '30').status, 0);
  assert.notEqual(script('probe-mp4', 'clip a.mp4', '1080x1920', '24').status, 0);
  assert.notEqual(script('probe-mp4', 'clip a.mp4', '1920x1080', '30').status, 0);
  put('a b.png', 'still');
  assert.equal(script('contact-sheet', 'sheet.png', 'a b.png').status, 0);
  assert.equal(fs.readFileSync(path.join(cwd, 'sheet.png'), 'utf8'), 'still');
  assert.notEqual(script('contact-sheet', 'sheet.png', 'a b.png').status, 0);
  fs.symlinkSync('a b.png', path.join(cwd, 'linked.png'));
  assert.notEqual(script('contact-sheet', 'other.png', 'linked.png').status, 0);
  put('ffmpeg', '#!/bin/sh\nprintf "%s\\n" "$@" > args\nfor last do :; done\nprintf tile > "$last"');
  assert.equal(script('contact-sheet', 'tile.png', 'a b.png', 'sheet.png').status, 0);
  assert.equal(fs.readFileSync(path.join(cwd, 'tile.png'), 'utf8'), 'tile');
  assert.match(fs.readFileSync(path.join(cwd, 'args'), 'utf8'), /a b\.png\n[\s\S]*hstack=inputs=2/);
  put('page.html', '');
  for (const bad of ['../escape', '-1', 'NaN', '1&other=2']) {
    assert.notEqual(script('seek-shot', 'page.html', bad).status, 0);
  }
  assert.doesNotMatch(read('scripts/seek-shot.sh'), /\bnpx\b|\binstall\b/);
});

test('presenter dry-run validates a local plan; paid operations and executable artwork require explicit opt-in', t => {
  const {cli, put, cwd} = fixture(t);
  const entry = 'talking-head/scripts/talking-head.mjs';
  const plan = {language: 'English', voice_id: 'fake', images: ['face.png'], resolution: '480P',
    aspect_ratio: '16:9', scenes: [{id: 'intro', kind: 'talking', text: 'Hello there.', heading: 'Intro'}]};
  put('face.png', 'fixture');
  put('plan.json', JSON.stringify(plan));
  const args = ['generate', '--plan', 'plan.json', '--out', 'work'];
  const dry = cli(entry, [...args, '--dry-run']);
  assert.equal(dry.status, 0, dry.stderr);
  assert.equal(JSON.parse(dry.stdout).scenes[0].id, 'intro');
  for (const command of [args, ['clone-voice', '--consent']]) {
    const blocked = cli(entry, command);
    assert.notEqual(blocked.status, 0);
    assert.match(blocked.stderr, /--allow-paid/);
  }
  assert.match(cli(entry, ['render', '--manifest', 'film.json']).stderr, /--trust-artwork/);
  const unsupported = cli(entry, ['clone-voice', '--consent', '--allow-paid', '--dry-run']);
  assert.notEqual(unsupported.status, 0);
  assert.match(unsupported.stderr, /--dry-run/);
  const invalid = cli(entry, [...args, '--dry-run', '--wait-seconds', 'Infinity']);
  assert.notEqual(invalid.status, 0);
  assert.ok(!fs.existsSync(path.join(cwd, 'work')));
  put('plan.json', JSON.stringify({...plan, scenes: []}));
  assert.notEqual(cli(entry, [...args, '--dry-run']).status, 0);
});

test('b-roll defaults to local word timing even when a provider variable is present', t => {
  const {cli, put, cwd} = fixture(t);
  put('ffprobe', `#!/bin/sh\necho '{"streams":[{"codec_type":"video","width":120,"height":90,"avg_frame_rate":"30/1"},{"codec_type":"audio"}],"format":{"duration":"3"}}'`);
  put('ffmpeg', '#!/bin/sh\nexit 0');
  put('whisper-cli', `#!/bin/sh
while [ "$1" != '-of' ]; do shift; done
printf '%s' '{"transcription":[{"text":"One.","offsets":{"from":100,"to":600}}]}' > "$2.json"`);
  put('talk.mp4', 'fixture');
  const entry = 'talking-head-b-roll/scripts/transcribe.mjs';
  const env = {WHISPER_MODEL: put('model.bin', 'fake'), ELEVENLABS_API_KEY: 'unused-fixture'};
  put('no-network.cjs', "globalThis.fetch = () => { throw Error('network forbidden'); };");
  env.NODE_OPTIONS = '--require=./no-network.cjs';
  const result = cli(entry, ['talk.mp4'], env);
  assert.equal(result.status, 0, result.stderr);
  const transcript = JSON.parse(fs.readFileSync(path.join(cwd, 'transcript.json')));
  assert.equal(transcript.engine, 'whisper');
  assert.equal(transcript.words[0].text, 'One.');
  assert.equal(transcript.video.fps, 30);
  assert.match(cli(entry, ['talk.mp4', '--engine', 'elevenlabs'], env).stderr, /--allow-paid/);
  const invalid = cli(entry, ['talk.mp4', '--engine', 'elevenlabs', '--language', '--allow-paid'], env);
  assert.notEqual(invalid.status, 0);
  assert.doesNotMatch(invalid.stderr, /network forbidden|a\.mp3/);
  assert.ok(!fs.readdirSync(cwd).some(file => file.startsWith('tr-')));
});

test('offline seek encodes paths, waits for readiness, and captures only validated times', t => {
  const {put, run, cwd} = fixture(t);
  for (const name of ['browser.mjs', 'local.mjs', 'seek.mjs', 'scripts/seek-shot.sh']) put(name, read(name));
  fs.symlinkSync(process.execPath, path.join(cwd, 'node'));
  put('scene #1.html', 'not executed');
  put('node_modules/playwright-core/package.json', '{"type":"module","main":"index.js"}');
  put('node_modules/playwright-core/index.js', `
    import {writeFileSync} from 'node:fs';
    import {strict as assert} from 'node:assert';
    export const chromium = {launch: async () => ({close() {}, newPage(options) {
      assert.equal(options.offline, true); assert.equal(options.serviceWorkers, 'block');
      let ready, url;
      return {on() {}, goto(value) { url = value; ready = false; }, evaluate() {},
        waitForFunction(fn) { assert.match(fn.toString(), /__ready/); ready = true; },
        screenshot({path}) { assert.ok(ready); writeFileSync(path, url); }};
    }})};`);
  const args = ['scripts/seek-shot.sh', 'scene #1.html', '0', '1.5'];
  const denied = run('/bin/bash', args);
  assert.notEqual(denied.status, 0);
  assert.match(denied.stderr, /MEGAPACK_TRUST_PAGE/);
  const result = run('/bin/bash', args, {MEGAPACK_TRUST_PAGE: '1'});
  assert.equal(result.status, 0, result.stderr);
  for (const time of ['0', '1.5']) {
    const url = fs.readFileSync(path.join(cwd, `frame-${time}.png`), 'utf8');
    assert.ok(url.endsWith(`/scene%20%231.html?t=${time}`), url);
  }
});

test('fake presenter jobs resume without a second submission, using the bundled editable artwork', async t => {
  const {cwd, put} = fixture(t);
  const {generate} = await import('../runtime/media/talking-head/scripts/pipeline.mjs');
  put('face.png', 'fixture');
  const planFile = put('sample.json', JSON.stringify({language: 'English', voice_id: 'test',
    aspect_ratio: '9:16', images: ['face.png'], resolution: '480P',
    scenes: [{id: 'intro', kind: 'talking', heading: 'Start', text: 'Hi'}]}));
  let submitted = 0, spoken = 0, pending = true;
  const api = {
    tts() { spoken++; return {audio_base64: Buffer.alloc(120).toString('base64'), alignment: {
      characters: ['H', 'i'], character_start_times_seconds: [0, 0.1], character_end_times_seconds: [0.1, 0.2]}}; },
    upload: () => 'fake', submit() { submitted++; return {request_id: 'fixture'}; },
    status: () => ({status: pending ? 'IN_QUEUE' : 'COMPLETED'}),
    result: () => ({video: {url: 'fake'}}), download: () => Buffer.from('fixture'),
    transcribe: () => ({words: [{type: 'word', text: 'Hi', start: 0, end: 0.2}]}),
  };
  const out = path.join(cwd, 'run');
  const job = () => generate({planFile, out, waitSeconds: 0}, api,
    {log() {}, probe: () => ({audio: true, video: true, duration: 3})});
  await assert.rejects(job(), /Waiting limit/);
  pending = false;
  const film = await job();
  assert.equal(film.scenes[0].comparison.status, 'match');
  assert.equal(submitted, 1);
  assert.equal(spoken, 1);
  assert.equal(fs.readFileSync(path.join(out, 'visuals.mjs'), 'utf8'), read('talking-head/templates/visuals.mjs'));
});

test('asset audit cannot certify a failed page or a second file with the same path prefix', t => {
  const {put, run} = fixture(t);
  const file = 'javascript-animation/scripts/asset-audit.mjs';
  for (const name of [file, 'browser.mjs', 'local.mjs']) put(name, read(name));
  put('still.html', '<canvas></canvas>');
  put('node_modules/playwright-core/package.json', '{"type":"module","main":"index.js"}');
  put('node_modules/playwright-core/index.js', `
    export const chromium = {launch: async () => ({close() {}, newPage() {
      const listeners = {};
      const draws = [];
      return {on(key, cb) { listeners[key] = cb; }, waitForTimeout() {},
        async evaluate(fn, frame) {
          globalThis.document = {fonts: {ready: Promise.resolve()}};
          globalThis.window = {FRAMES: 7, FPS: 30, draw(f) {
            draws.push(f);
            if (process.env.MODE === 'draw' && f === 3) listeners.request({url: () => 'file:///fixture.png'});
          }};
          const result = await fn(frame);
          if (frame === 6 && draws.join() !== '0,3,6') throw Error('missing representative frame');
          return result;
        }, goto(url) {
        listeners.request({url: () => url});
        if (process.env.MODE === 'extra') listeners.request({url: () => url.split('?')[0] + '.css'});
        if (process.env.MODE === 'broken') listeners.pageerror?.(new Error('page failed'));
      }};
    }})};`);
  for (const mode of ['ok', 'extra', 'broken', 'draw']) {
    const p = run(process.execPath, [file, 'still.html'], {MEGAPACK_TRUST_PAGE: '1', MODE: mode});
    assert.equal(p.status, mode === 'ok' ? 0 : 1, mode + p.stderr);
    assert.equal(p.stdout.includes('CLEAN:'), mode === 'ok');
    if (mode === 'ok') assert.match(p.stdout, /^SAMPLE CLEAN: .*sampled start, middle and end/);
  }
});

test('installed ASCII CLI explains its local filename requirement without native tools', t => {
  const {put, run} = fixture(t);
  const file = put('image.mjs', read('ascii-animation/scripts/img-to-ascii.mjs'));
  const result = run(process.execPath, [file]);
  assert.equal(result.status, 1);
  assert.equal(result.stdout, '');
  assert.match(result.stderr, /Usage:.*--cols.*--invert.*--ramp/);
  assert.match(result.stderr, /filename.*working directory/i);
});

test('After Effects helpers edit only the synthetic selection and balance undo groups', () => {
  class CompItem {}
  class AVLayer {}
  const comp = new CompItem(), effects = [];
  comp.frameDuration = 1 / 25;
  comp.selectedLayers = [new AVLayer(), new AVLayer()];
  for (const layer of comp.selectedLayers) {
    layer.startTime = 1;
    layer.property = () => ({canAddProperty: () => true, addProperty: name => effects.push(name)});
  }
  let opened = 0, closed = 0;
  const app = {project: {activeItem: comp}, beginUndoGroup() { opened++; }, endUndoGroup() { closed++; }};
  for (const name of ['batch-rename', 'sequential-offset', 'apply-effect-to-layers']) {
    vm.runInNewContext(read(`after-effects/scripts/${name}.jsx`), {app, CompItem, AVLayer});
  }
  assert.equal(opened, 3); assert.equal(closed, opened);
  assert.notEqual(comp.selectedLayers[0].name, comp.selectedLayers[1].name);
  assert.equal(comp.selectedLayers[1].startTime, 1.08);
  assert.deepEqual(effects, ['ADBE Gaussian Blur 2', 'ADBE Gaussian Blur 2']);
});

test('the instructions name the required opt-ins and the files actually bundled', () => {
  const collection = file => fs.readFileSync(path.join(root, 'collections', file), 'utf8');
  const talking = collection('motion/talking.md');
  assert.match(talking, /clone-voice [^`]*--consent --allow-paid/);
  assert.match(talking, /generate --plan [^`]*--max-video-seconds 30 --allow-paid/);
  assert.match(talking, /render --manifest [^`]*--trust-artwork/);
  assert.match(talking, /--engine elevenlabs --allow-paid/);
  assert.doesNotMatch(collection('craft/lower-third.md'), /not bundled/);
  assert.match(collection('craft/soundtrack.md'), /templates\/groove\.js.*templates\/score\.js/);
  assert.doesNotMatch(collection('webmotion/dom-motion.md'), /examples\/hero-timeline\.js/);
});

test('both original timing templates follow project cues without audio hardware', () => {
  const clock = {currentTime: 2};
  const scope = vm.createContext({});
  for (const name of ['groove', 'score']) vm.runInContext(read(`soundtrack/templates/${name}.js`), scope);
  const bars = [], hits = [];
  scope.buildScore(clock, {dur: 6, cues: [4, 0, 4], bar: 2, playBar: (_, b) => bars.push(b.start)});
  assert.deepEqual(bars, [2, 4, 6]);
  scope.buildGroove(clock, {dur: 3, bpm: 120, sections: [[0, 2, ['test']]], events: [[1.5, 'cue']],
    play: (_, hit) => hits.push([hit.start, hit.name])});
  assert.deepEqual(hits, [[2, 'test'], [2.5, 'test'], [3, 'test'], [3.5, 'test'], [3.5, 'cue'], [4, 'test'], [4.5, 'test']]);
  assert.throws(() => scope.buildGroove(clock, {dur: 1, bpm: 0}));
});

function inlineScript(file) {
  return [...read(file).matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi)].map(m => m[1]).join('\n');
}

test('canvas fixtures draw deterministic frame states with simulated fonts and drawing calls', async () => {
  for (const [folder, template] of [['lower-thirds', 'lower-third'], ['talking-head-b-roll', 'b-roll'], ['javascript-animation', 'starter']]) {
    const painted = [], warnings = [], trace = [];
    let surfaceId = 0;
    const canvas = () => {
      const id = surfaceId++;
      const ctx = {globalAlpha: 1, fillText: (...args) => { painted.push(String(args[0])); trace.push([id, 'fillText', ...args]); },
        getTransform: () => ({a: 1, b: 0, c: 0, d: 1, e: 0, f: 0}),
        createRadialGradient: () => ({addColorStop() {}}), measureText: text => ({width: String(text).length * 18})};
      for (const fn of ('arc beginPath clearRect clip closePath drawImage fill fillRect lineTo moveTo quadraticCurveTo ' +
        'rect restore rotate roundRect save scale setLineDash setTransform stroke strokeRect translate').split(' ')) {
        ctx[fn] = (...args) => { trace.push([id, fn, ...args]); };
      }
      const recorder = new Proxy(ctx, {set(target, key, value) {
        if (typeof value !== 'function') trace.push([id, 'set', key, value]);
        target[key] = value; return true;
      }});
      return {getContext: () => recorder, width: 1920, height: 1080};
    };
    const surface = canvas(), window = {};
    const document = {getElementById: () => surface, querySelector: () => surface, createElement: canvas,
      documentElement: {style: {setProperty() {}}}, fonts: {load: async font => [{weight: font.split(' ')[0], style: 'normal'}]}};
    const context = vm.createContext({window, document, URLSearchParams,
      location: {search: '?render&scale=0.5'}, console: {warn: s => warnings.push(s)}});
    vm.runInContext(inlineScript(`${folder}/templates/${template}.html`), context, {timeout: 2000});
    await window.ready;
    assert.equal(warnings.length, 0);
    assert.equal(window.FPS, 30);
    const draw = frame => { painted.length = trace.length = 0; window.draw(frame); return [...painted]; };
    const operations = frame => { draw(frame); return JSON.stringify(trace); };
    const hold = template === 'b-roll' ? 120 : Math.floor(window.FRAMES / 2);
    const expected = operations(hold);
    assert.match(expected, /setTransform/);
    assert.notEqual(operations(window.FRAMES - 1), expected);
    assert.equal(operations(hold), expected, 'same transforms, alpha, paths, clipping and text after seek');
    if (template === 'lower-third') {
      const normal = trace.filter(x => x[1] === 'fillRect').length;
      vm.runInContext('delete CARDS[0].sub', context);
      assert.equal(draw(hold).length, 1);
      assert.ok(trace.filter(x => x[1] === 'fillRect').length < normal, 'no empty accent tab');
      vm.runInContext('CARDS[0].sub = "  "', context);
      assert.equal(draw(hold).length, 1);
    }
    if (template === 'starter') {
      assert.deepEqual(Array.from(window.CUES), [4]);
      draw(0); draw(window.FRAMES - 1);
      assert.ok(window.LAYOUT.length > 0);
    } else {
      assert.deepEqual([surface.width, surface.height], [960, 540]);
      assert.deepEqual(draw(0), []);
      const frame = template === 'b-roll' ? 90 : Math.floor(window.FRAMES / 2);
      if (template === 'b-roll') assert.deepEqual(draw(frame - 1), [], 'no word before its spoken timestamp');
      const visible = draw(frame);
      assert.ok(visible.length > 0);
      assert.deepEqual(draw(window.FRAMES - 1), []);
      assert.deepEqual(draw(frame), visible, 'seek back to the same frame');
    }
  }
});

test('GSAP template seeks and skips spatial motion on a simulated reduced-motion device', () => {
  function check(script, reduce) {
    const calls = [], window = {};
    const tl = {from() { calls.push('move'); return this; }, pause() { calls.push('pause'); },
      seek(t) { calls.push(t); }, duration: () => 2};
    vm.runInNewContext(script, {window, document: {}, URLSearchParams, location: {search: '?t=1.5'},
      matchMedia: () => ({matches: reduce}), gsap: {set() { calls.push('static'); }, timeline: () => tl}, console: {log() {}}});
    assert.equal(window.__ready, true);
    assert.deepEqual(calls, reduce ? ['static', 'pause', 1.5] : ['move', 'move', 'move', 'pause', 1.5]);
  }
  const script = inlineScript('gsap-web/examples/standalone-template.html');
  check(script, false); check(script, true);
  assert.throws(() => check(script.replace('if (reduce)', 'if (false)'), true), assert.AssertionError);
});

test('offline templates and scripts parse; no sample media, network-loaded assets or extra packages', t => {
  const {run, put} = fixture(t);
  const fixtureSnippet = code => put('snippet.mjs', code);
  function visit(dir) {
    for (const file of fs.readdirSync(dir, {withFileTypes: true})) {
      const full = path.join(dir, file.name);
      if (file.isDirectory()) { visit(full); continue; }
      assert.ok(file.isFile());
      const body = fs.readFileSync(full, 'utf8');
      if (file.name.endsWith('.md')) {
        assert.ok(['particle-system/references/particle-recipes.md', 'shader-glsl/references/glsl-cookbook.md']
          .includes(path.relative(kits, full).split(path.sep).join('/')));
        assert.doesNotMatch(body, /https?:|<script|data:.*base64|!\[.*?\]\(/i);
        const snippets = [...body.matchAll(/```(js|glsl)\n([\s\S]*?)\n```/g)];
        assert.ok(snippets.length >= 8);
        for (const [, language, code] of snippets) {
          if (language === 'js') {
            const p = run(process.execPath, ['--check', fixtureSnippet(code)]);
            assert.equal(p.status, 0, p.stderr);
          } else assert.equal(code.split('{').length, code.split('}').length);
        }
        continue;
      }
      if (dir === path.join(kits, 'handbook')) {
        assert.match(file.name, /^[a-z0-9-]+\.json$/);
        const card = JSON.parse(body);
        assert.deepEqual(Object.keys(card).sort(), ['attribution', 'topics']);
        assert.match(card.attribution, /^Changed from iart-ai\/[a-z-]+@[a-f0-9]{7,40} \(MIT\)$/);
        assert.ok(Buffer.byteLength(body) <= 128 * 1024);
        assert.doesNotMatch(body, /https?:\/\/|data:.*base64/i);
        assert.ok(card.topics.overview);
        for (const [id, text] of Object.entries(card.topics)) {
          assert.match(id, /^[a-z0-9-]{1,64}$/);
          assert.equal(typeof text, 'string');
          assert.ok(text.trim());
        }
        continue;
      }
      assert.match(file.name, /\.(mjs|js|sh|py|html|jsx)$|^(package\.json|pnpm-lock\.yaml)$/);
      if (file.name.endsWith('.html')) {
        assert.doesNotMatch(body, /(?:src|href)=["']https?:/);
        for (const [, script] of body.matchAll(/<script[^>]*>([\s\S]*?)<\/script>/gi)) new vm.Script(script);
      } else if (file.name.endsWith('.jsx')) new vm.Script(body);
      else if (/\.m?js$/.test(file.name)) {
        const p = run(process.execPath, ['--check', full]); assert.equal(p.status, 0, p.stderr);
      } else if (file.name.endsWith('.py')) {
        const p = run('python3', ['-IB', '-c', 'import ast,sys;ast.parse(open(sys.argv[1]).read())', full]); assert.equal(p.status, 0, p.stderr);
      }
    }
  }
  visit(kits);
});
