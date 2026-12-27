'use strict';
// Only in-memory silence or seeded noise; no project media, credentials or network.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {spawnSync} = require('node:child_process');
const script = path.resolve(__dirname, '../runtime/media/soundtrack/scripts/import-audio.mjs');
const env = {PATH: process.env.PATH};
const ffmpeg = spawnSync('ffmpeg', ['-version'], {env}).status === 0;
const ffprobe = spawnSync('ffprobe', ['-version'], {env}).status === 0;
const event = row => `data: ${JSON.stringify(row)}\n\n`;
const choice = (delta, extra) => event({id: 'take-1', choices: [{index: 0, delta, ...extra}]});
const part = data => choice({audio: {id: 'voice-1', data}});
const stop = choice({}, {finish_reason: 'stop'});
const done = 'data: [DONE]\n\n';
const end = stop + done;

function setup(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'local-delivery-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const file = name => path.join(cwd, name);
  const put = data => fs.writeFileSync(file('take.sse'), data);
  function run(...args) {
    const r = spawnSync(process.execPath, [script, ...args], {cwd, env, timeout: 45000, encoding: 'utf8'});
    assert.ifError(r.error);
    assert.doesNotMatch(r.stdout + r.stderr, /PRIVATE-MARKER|\bat file:|UklGR/);
    assert.ok(!fs.readdirSync(cwd).some(name => name.startsWith('.media-')));
    return r;
  }
  function reject(body, reason, output = 'out.wav', ...options) {
    put(body);
    const r = run('take.sse', output, '--authorized', ...options);
    assert.equal(r.status, 1, `expected rejection: ${reason}`);
    assert.equal(r.stdout, '');
    assert.match(r.stderr, reason);
    assert.equal(fs.existsSync(file(output)), false);
  }
  return {file, put, run, reject};
}

function silence() {
  const data = Buffer.alloc(44 + 3200);
  data.write('RIFF'); data.writeUInt32LE(data.length - 8, 4); data.write('WAVEfmt ', 8);
  data.writeUInt32LE(16, 16); data.writeUInt16LE(1, 20); data.writeUInt16LE(1, 22);
  data.writeUInt32LE(8000, 24); data.writeUInt32LE(16000, 28); data.writeUInt16LE(2, 32);
  data.writeUInt16LE(16, 34); data.write('data', 36); data.writeUInt32LE(3200, 40);
  return data;
}
const chunk = part(silence().toString('base64'));

test('reject duplicate JSON keys, even escaped aliases, and malformed UTF-8 outside audio', t => {
  const {reject} = setup(t);
  reject(chunk.replace('"data":', '"d\\u0061ta":"PRIVATE-MARKER","data":') + end, /duplicate/i);
  reject(chunk.replace('"id":', '"id":"PRIVATE-MARKER","id":') + end, /duplicate/i);
  reject(Buffer.concat([Buffer.from(': '), Buffer.from([0xc0, 0x80]), Buffer.from('\n\n' + chunk + end)]), /UTF-8/i);
  reject(chunk + 'data: {"PRIVATE-MARKER"\n\n' + end, /JSON/i);
});

test('one complete SSE recording only: no mixed, failed, folded, truncated or ambiguous records', t => {
  const {reject} = setup(t);
  for (const [body, reason] of [
    [chunk + stop.replace('take-1', 'PRIVATE-MARKER') + done, /response ID/i],
    [chunk + choice({audio:{id:'PRIVATE-MARKER'}}) + end, /audio ID/i],
    [chunk.replace('"choices":', '"error":false,"choices":') + end, /response/i],
    [chunk + choice({refusal:'PRIVATE-MARKER'}) + end, /delta/i],
    [chunk + choice({}, {finish_reason:'stop', native_finish_reason:'error'}) + done, /finish/i],
    [chunk + event({choices: [{delta:{}}, {delta:{}}]}) + end, /response/i],
    [chunk + event({choices: [], error: {message: 'PRIVATE-MARKER'}}) + end, /response/i],
    [chunk + event({choices: []}) + end, /usage|accounting/i],
    [chunk.replace('"choices":', '"object":"error","choices":') + end, /response/i],
    [chunk.replace('"choices":', '"usage":{"details":{"error":1}},"choices":') + end, /usage|response/i],
    [chunk.replace('"data":', '"transcript":{"error":1},"data":') + end, /audio/i],
    [chunk + choice({}, {logprobs: {error:1}}) + end, /choice/i],
    [chunk + event({choices:[{delta:{content:'PRIVATE-MARKER'}}]}) + end, /delta/i],
    [chunk + stop + event({choices:[],usage:{}}).repeat(2) + done, /usage/i],
    [chunk + choice({audio:{format:'mp3',data:'AAAA'}}) + end, /format/i],
    [chunk.replace('\n\n', '\n') + end, /SSE/i],
    [chunk + end.slice(0, -1), /incomplete/i],
    [chunk + done, /incomplete/i], [chunk + stop, /incomplete/i], [end, /empty/i],
    [chunk + stop + chunk + done, /choice|stop/i], [chunk + end + done, /DONE/i],
    [part('AB==') + end, /base64/i], [part('AA==') + part('AA==') + end, /base64/i],
    [part('###') + end, /base64/i], [part(silence().subarray(0,-1).toString('base64')) + end, /WAVE/i]
  ]) reject(body, reason);
});

test('complete SSE events accept CR, LF, CRLF and mixed line endings without changing audio', {skip: !ffmpeg}, t => {
  const {file, put, run} = setup(t);
  for (const [name, body] of [
    ['cr', (chunk + end).replaceAll('\n','\r')],
    ['lf', chunk + end],
    ['crlf', (chunk + end).replaceAll('\n','\r\n')],
    ['mixed', chunk.replaceAll('\n','\r') + stop + done.replaceAll('\n','\r\n')]
  ]) {
    put(body);
    const result = run('take.sse', `${name}.wav`, '--authorized');
    assert.equal(result.status, 0, result.stderr);
    assert.deepEqual(fs.readFileSync(file(`${name}.wav`)), silence());
  }
});

test('a CRLF pair counts as one ending, never the required SSE blank line', t => {
  const {reject} = setup(t);
  for (const eol of ['\r','\n','\r\n']) {
    const body = (chunk + end).replaceAll('\n',eol);
    reject(body.slice(0,-eol.length), /incomplete/i);
    reject(body.slice(0,-2*eol.length), /incomplete/i);
    reject(body.replace(eol + eol, eol), /SSE event/i);
  }
});

test('ingest is opt-in, bounded and confined to fresh unlinked local filenames', t => {
  const {file, put, run} = setup(t);
  put(chunk + end);
  const refuse = (...args) => {
    const r = run(...args);
    assert.equal(r.status, 1, args.join(' '));
    assert.equal(r.stdout, '');
    return r.stderr;
  };
  assert.match(refuse('take.sse','safe.wav'), /--authorized/);
  assert.match(refuse('take.sse','safe.wav','--authorized','--authorized'), /usage/i);
  assert.match(refuse('take.sse','safe.wav','--authorized','--separate','--separate'), /usage/i);
  fs.mkdirSync(file('folder'));
  fs.symlinkSync('folder', file('alias'));
  fs.symlinkSync('take.sse', file('linked.sse'));
  fs.symlinkSync('missing.wav', file('linked.wav'));
  fs.writeFileSync(file('folder/take.sse'), chunk + end);
  fs.writeFileSync(file('old.wav'), 'preserve');
  for (const input of ['linked.sse','alias/take.sse','folder/../take.sse','https://invalid.test/take.sse', '.env', 'credentials.json']) {
    refuse(input, 'safe.wav', '--authorized');
  }
  for (const output of ['linked.wav','alias/new.wav','old.wav','folder/../new.wav']) refuse('take.sse',output,'--authorized');
  fs.linkSync(file('take.sse'), file('again.sse'));
  refuse('again.sse','safe.wav','--authorized');
  fs.unlinkSync(file('again.sse'));
  fs.truncateSync(file('take.sse'), (32 << 20) + 1);
  assert.match(refuse('take.sse','safe.wav','--authorized'), /32 MiB/);
  for (const name of ['safe.wav','missing.wav','folder/new.wav','new.wav']) assert.ok(!fs.existsSync(file(name)));
  assert.equal(fs.readFileSync(file('old.wav'),'utf8'), 'preserve');
});

test('preserves exact MP3 and WAV bytes in both documented chunk modes, reports counts, refuses a partial MP3', {skip: !ffmpeg}, t => {
  const {file, put, run, reject} = setup(t);
  const wave = silence();
  const encoded = spawnSync('ffmpeg', ['-nostdin','-v','error','-protocol_whitelist','pipe','-f','wav','-i','pipe:0',
    '-f','mp3','pipe:1'], {input: wave, env, timeout: 10000});
  assert.equal(encoded.status, 0, encoded.stderr?.toString());
  for (const [format, bytes] of [['mp3',encoded.stdout],['wav',wave]]) {
    const b64 = bytes.toString('base64');
    for (const separate of [false,true]) {
      const pieces = separate ? [bytes.subarray(0,1),bytes.subarray(1)].map(x => x.toString('base64')) : [b64.slice(0,7),b64.slice(7)];
      const body = ': keep-alive\n\n' + choice({role:'assistant'}) + pieces.map(part).join('') + stop +
        event({choices:[],usage:{audio_tokens:1}}) + done;
      put(body.replaceAll('\n', '\r\n'));
      const target = `${separate ? 'split' : 'joined'}.${format}`;
      const result = run('take.sse', target, '--authorized', ...(separate ? ['--separate'] : []));
      assert.equal(result.status,0,result.stderr);
      assert.equal(result.stderr,'');
      assert.match(result.stdout, new RegExp(`${bytes.length} bytes.*2 chunks`));
      assert.deepEqual(fs.readFileSync(file(target)),bytes);
      assert.equal(fs.statSync(file(target)).mode & 0o777,0o600);
    }
  }
  reject(part(encoded.stdout.subarray(0,-1).toString('base64')) + end, /MP3 frame/i,'short.mp3');
  // A tolerant demuxer can skip damaged leading bytes. They must not be mistaken for an ID3 tag.
  const masked = Buffer.from(encoded.stdout);
  if (masked.toString('latin1',0,3) === 'ID3') {
    masked[0] |= 0x80;
    reject(part(masked.toString('base64')) + end, /Layer III/i, 'masked.mp3');
  }
  reject(part(encoded.stdout.toString('base64')) + end, /WAVE/i);
  reject(part('AAAA') + part('AB==') + end, /base64/i,'bad.mp3','--separate');
});

test('a 40 s silent explainer keeps every picture packet and gets one trimmed, faded noise bed', {skip: !ffmpeg || !ffprobe}, t => {
  const {file, put, run} = setup(t);
  function tool(bin, ...args) {
    const r = spawnSync(bin, ['-v','error', ...args], {cwd: path.dirname(file('take.sse')), env, timeout: 15000, maxBuffer: 4 << 20});
    assert.ifError(r.error);
    assert.equal(r.status, 0, r.stderr.toString());
    return r.stdout;
  }
  const ff = (...args) => tool('ffmpeg', '-nostdin', '-n', ...args);
  const local = name => ['-protocol_whitelist','file','-i',name];
  const noise = ff('-f','lavfi','-i','anoisesrc=r=16000:d=41:a=0.1:s=17','-f','mp3','pipe:1');
  const b64 = noise.toString('base64');
  put(part(b64.slice(0,37)) + part(b64.slice(37)) + end);
  const result = run('take.sse','take.mp3','--authorized');
  assert.equal(result.status,0,result.stderr);
  assert.deepEqual(fs.readFileSync(file('take.mp3')),noise);
  ff('-f','lavfi','-i','color=black:s=32x32:r=10:d=40','-c:v','mpeg4','explainer.mp4');
  const graph = '[1:a:0]atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st=38.5:d=1.5,volume=0.8[bed]';
  const guide = fs.readFileSync(path.resolve(__dirname,'../collections/craft/soundtrack.md'),'utf8');
  assert.ok(guide.includes(`-filter_complex '${graph}'`));
  ff(...local('explainer.mp4'), ...local('take.mp3'), '-filter_complex',graph, '-map','0:v:0','-map','[bed]',
    '-c:v','copy','-c:a','aac','-shortest','-movflags','+faststart','final.mp4');
  const streams = JSON.parse(tool('ffprobe','-count_frames','-show_entries','stream=codec_type,duration,nb_read_frames',
    '-of','json',...local('final.mp4'))).streams;
  assert.deepEqual(streams.map(s => s.codec_type), ['video','audio']);
  assert.equal(+streams[0].nb_read_frames,400);
  assert.ok(streams.every(s => Math.abs(+s.duration - 40) < .05));
  const picture = name => ff(...local(name),'-map','0:v:0','-c:v','copy','-f','data','pipe:1');
  assert.deepEqual(picture('explainer.mp4'),picture('final.mp4'));
  const pcm = ff('-xerror',...local('final.mp4'),'-map','0:a:0','-ac','1','-ar','8000','-f','s16le','pipe:1');
  function checkBed(samples) {
    function energy(start) {
      let sum = 0;
      for (let i = 0; i < 800; i++) sum += samples.readInt16LE(2 * (Math.round(start*8000) + i)) ** 2;
      return sum;
    }
    assert.ok(energy(0) < energy(1) / 10 && energy(39.9) < energy(38) / 10 && energy(39) > 0);
    // Cover all 400 consecutive 100 ms windows; only the intended fades can be quiet.
    const floor = energy(1) / 10;
    for (let i = 0; i < 400; i++) {
      const start = i / 10;
      assert.ok(energy(start) > (start < 1 || start >= 38.5 ? 0 : floor), `Missing bed at ${start.toFixed(1)} s`);
    }
  }
  checkBed(pcm);
  const muted = Buffer.from(pcm);
  muted.fill(0, 20 * 8000 * 2, 20.5 * 8000 * 2);
  assert.throws(() => checkBed(muted), /missing bed at 20\.0 s/i);
});
