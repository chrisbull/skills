'use strict';
const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {spawnSync} = require('node:child_process');

const entry = path.resolve(__dirname, '../runtime/media/talking-head/scripts/talking-head.mjs');
const tools = '/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin';
const hasTools = ['ffmpeg', 'ffprobe'].every(tool => {
  const result = spawnSync(tool, ['-hide_banner', '-protocols'], {env: {PATH: tools}, encoding: 'utf8'});
  return result.status === 0 && /^\s*fd\s*$/m.test(result.stdout);
});
const offline = {skip: !hasTools && 'needs local ffmpeg and ffprobe with fd: support'};

function fixture(t) {
  const cwd = fs.mkdtempSync(path.resolve(__dirname, '../../../.presenter-fixture-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const file = name => path.join(cwd, name);
  fs.mkdirSync(file('inputs'));
  function run(tool, args, env = {}) {
    const p = spawnSync(tool, args, {cwd, env: {PATH: tools, ...env}, timeout: 20000});
    assert.ifError(p.error);
    return p;
  }
  function media(tool, args) {
    const p = run(tool, ['-v', 'error', ...args]);
    assert.equal(p.status, 0, p.stderr.toString());
    return p.stdout;
  }
  // One second of red followed by one of blue. No faces or speech.
  function record(name = 'inputs/me.mov', {audio = true, video = true, hdr = false} = {}) {
    media('ffmpeg', ['-nostdin', '-n',
      ...video ? ['-f', 'lavfi', '-i', 'color=red:s=160x96:r=10:d=2,drawbox=color=blue:t=fill:enable=gte(t\\,1)'] : [],
      ...audio ? ['-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=stereo:d=2', '-c:a', 'pcm_s16le'] : [],
      ...video ? ['-c:v', 'mpeg4', '-q:v', '2'] : [],
      ...hdr ? ['-color_trc', 'smpte2084', '-color_primaries', 'bt2020', '-colorspace', 'bt2020nc'] : [],
      '-metadata', 'title=not-for-export', '-movflags', '+write_colr', name]);
  }
  function cli(args, env) {
    return run(process.execPath, [entry, 'prepare-person', ...args], env);
  }
  function prepare(out, extra = [], input = 'inputs/me.mov', env) {
    return cli(['--consent', '--video', input, '--out', out, ...extra], env);
  }
  function inspect(name) {
    return JSON.parse(media('ffprobe', ['-show_streams', '-show_format', '-of', 'json', name]));
  }
  function pixel(name) {
    return media('ffmpeg', ['-i', name, '-vf', 'scale=1:1', '-pix_fmt', 'rgb24', '-frames:v', '1', '-f', 'rawvideo', 'pipe:1']);
  }
  return {file, cwd, record, cli, prepare, inspect, pixel, media};
}

function refused(p, reason) {
  assert.notEqual(p.status, 0, `unexpected success: ${p.stdout}`);
  assert.match(p.stderr.toString(), reason);
  assert.equal(p.stdout.length, 0);
}

test('prepare-person requires presenter consent before looking up any recording, including direct callers', async t => {
  const {file, cli} = fixture(t);
  const args = ['--video', 'inputs/me.mov', '--out', 'person'];
  refused(cli(args), /--consent/);
  refused(cli([...args, '--consent', '--allow-paid']), /--allow-paid|local only/);
  const {preparePerson} = await import('../runtime/media/talking-head/scripts/prepare-person.mjs');
  await assert.rejects(preparePerson({video: 'inputs/me.mov', out: 'person', consent: 'false'}), /--consent/);
  assert.ok(!fs.existsSync(file('person')));
});

test('preparation produces reviewable portraits, a contact sheet and mono PCM from a local recording', offline, t => {
  const {file, cwd, record, prepare, inspect, pixel} = fixture(t);
  record();
  const original = fs.readFileSync(file('inputs/me.mov'));
  for (const tool of ['ffmpeg', 'ffprobe']) {
    fs.writeFileSync(file(`inputs/${tool}`), '#!/bin/sh\nexit 1\n', {mode: 0o700});
  }
  const p = prepare('inputs/person', [], 'inputs/me.mov', {
    PATH: `${file('inputs')}:${tools}`, FFREPORT: 'file=unexpected-report.log:level=32',
  });
  assert.equal(p.status, 0, p.stderr.toString());
  const dir = 'inputs/person';
  const manifest = JSON.parse(fs.readFileSync(file(`${dir}/person.json`)));
  assert.deepEqual(JSON.parse(p.stdout), manifest);
  assert.ok(!p.stdout.includes(cwd) && !p.stdout.includes('not-for-export'));
  assert.equal(path.resolve(file(dir), manifest.source), file('inputs/me.mov'));
  assert.equal(manifest.source_duration, 2);
  assert.deepEqual(manifest.frames.map(f => f.time), [0.2, 1, 1.8]);
  assert.deepEqual(manifest.images, ['portrait-01.jpg', 'portrait-02.jpg', 'portrait-03.jpg']);
  assert.deepEqual(manifest.frames.map(f => f.file), manifest.images);
  assert.equal(manifest.voice_sample, 'voice.wav');
  assert.equal(manifest.contact_sheet, 'frames.jpg');
  assert.match(manifest.review, /listen/i);
  assert.deepEqual(fs.readdirSync(file(dir)).sort(), ['frames.jpg', 'person.json', ...manifest.images, 'voice.wav']);
  for (const name of [dir, ...fs.readdirSync(file(dir)).map(f => `${dir}/${f}`)]) {
    assert.equal(fs.statSync(file(name)).mode & 0o077, 0);
  }
  assert.ok(pixel(`${dir}/portrait-01.jpg`)[0] > 210);
  assert.ok(pixel(`${dir}/portrait-03.jpg`)[2] > 210);
  assert.equal(inspect(`${dir}/frames.jpg`).streams[0].width, 960);
  const wav = inspect(`${dir}/voice.wav`);
  assert.equal(wav.streams[0].codec_name, 'pcm_s16le');
  assert.equal(wav.streams[0].channels, 1);
  assert.equal(wav.streams[0].sample_rate, '44100');
  assert.equal(Number(wav.format.duration), 2);
  assert.ok(!JSON.stringify(wav).includes('not-for-export'));
  assert.ok(!fs.existsSync(file('unexpected-report.log')));
  refused(prepare(dir), /already exists|fresh/);
  assert.deepEqual(fs.readFileSync(file('inputs/me.mov')), original);
  assert.deepEqual(JSON.parse(fs.readFileSync(file(`${dir}/person.json`))), manifest);
});

test('chosen frame order and voice interval are honored, not just copied into the manifest', offline, t => {
  const {prepare, record, pixel, inspect} = fixture(t);
  record();
  const p = prepare('take', ['--frame-times', '1.2,0.3', '--audio-start', '0.25', '--audio-duration', '0.5']);
  assert.equal(p.status, 0, p.stderr.toString());
  assert.deepEqual(JSON.parse(p.stdout).frames.map(f => f.time), [1.2, 0.3]);
  assert.ok(pixel('take/portrait-01.jpg')[2] > 210);
  assert.ok(pixel('take/portrait-02.jpg')[0] > 210);
  assert.equal(inspect('take/frames.jpg').streams[0].width, 640);
  assert.equal(Number(inspect('take/voice.wav').format.duration), 0.5);
});

for (const [origin, videoStart, audioStart] of [[0, 0, 2], [3, 0, 2], [3, 2, 0]]) {
  test(`seek on the movie timeline: origin ${origin}, video +${videoStart}, audio +${audioStart}`, offline, t => {
    const {media, inspect, prepare, pixel, file} = fixture(t);
    // On the movie clock the picture turns blue at 8s and the tone runs from 8.25 to 8.75s.
    media('ffmpeg', ['-nostdin', '-n', '-itsoffset', String(videoStart), '-f', 'lavfi', '-i',
      `color=red:s=160x96:r=10:d=${10 - videoStart},drawbox=color=blue:t=fill:enable=gte(t\\,${8 - videoStart})`,
      '-itsoffset', String(audioStart), '-f', 'lavfi', '-i',
      `aevalsrc='0.1*sin(2*PI*440*t)*between(t,${8.25 - audioStart},${8.75 - audioStart})':d=${10 - audioStart}:s=44100`,
      '-c:v', 'mpeg4', '-c:a', 'pcm_s16le', '-output_ts_offset', String(origin), 'inputs/me.mov']);
    const input = inspect('inputs/me.mov');
    assert.equal(Number(input.format.start_time), origin);
    assert.deepEqual(input.streams.map(s => Number(s.start_time)), [origin + videoStart, origin + audioStart]);
    const p = prepare('take', ['--audio-start', '8', '--audio-duration', '1', '--frame-times', '7.5,8.5']);
    assert.equal(p.status, 0, p.stderr.toString());
    assert.ok(pixel('take/portrait-01.jpg')[0] > 210);
    assert.ok(pixel('take/portrait-02.jpg')[2] > 210);
    const pcm = media('ffmpeg', ['-i', 'take/voice.wav', '-f', 's16le', 'pipe:1']);
    assert.equal(pcm.length, 44100 * 2);
    assert.ok(pcm.subarray(0, 17640).every(x => x === 0));
    assert.ok(pcm.subarray(35280, 52920).some(x => x !== 0));
    assert.ok(pcm.subarray(-17640).every(x => x === 0));
    const standard = prepare('default');
    assert.equal(standard.status, 0, standard.stderr.toString());
    const manifest = JSON.parse(standard.stdout);
    assert.equal(manifest.audio_start, audioStart);
    assert.equal(manifest.audio_duration, 10 - audioStart);
    assert.ok(manifest.frames.every(f => f.time >= videoStart && f.time < 10));
    const early = audioStart ? ['--audio-start', '1', '--audio-duration', '1'] : ['--frame-times', '1'];
    refused(prepare('early', early), audioStart ? /audio-start/ : /frame-times/);
    assert.ok(!fs.existsSync(file('early')));
  });
}

for (const [origin, videoStart, audioStart] of [[0, 0, 0], [3, 0.4, 0], [3, 0, 0.4]]) {
  test(`short default selection uses real frames only: origin ${origin}, video +${videoStart}, audio +${audioStart}`, offline, t => {
    const {media, prepare, pixel, file} = fixture(t);
    // The very last frame is blue; its predecessor and all earlier frames are red.
    media('ffmpeg', ['-nostdin', '-n', '-itsoffset', String(videoStart), '-f', 'lavfi', '-i',
      `color=red:s=160x96:r=10:d=${2 - videoStart},drawbox=color=blue:t=fill:enable=eq(n\\,${19 - videoStart * 10})`,
      '-itsoffset', String(audioStart), '-f', 'lavfi', '-i', `anullsrc=r=44100:cl=mono:d=${2 - audioStart}`,
      '-c:v', 'mpeg4', '-c:a', 'pcm_s16le', '-output_ts_offset', String(origin), 'inputs/me.mov']);
    const tail = ['--audio-start', '1.8', '--audio-duration', '0.2'];
    const two = prepare('two', tail);
    assert.equal(two.status, 0, two.stderr.toString());
    assert.deepEqual(JSON.parse(two.stdout).frames.map(f => f.time), [1.8, 1.9]);
    assert.ok(pixel('two/portrait-01.jpg')[0] > 210);
    assert.ok(pixel('two/portrait-02.jpg')[2] > 210);
    assert.ok(!fs.existsSync(file('two/portrait-03.jpg')));
    const one = prepare('one', ['--audio-start', '1.8', '--audio-duration', '0.1']);
    assert.equal(one.status, 0, one.stderr.toString());
    assert.deepEqual(JSON.parse(one.stdout).frames.map(f => f.time), [1.8]);
    assert.ok(pixel('one/portrait-01.jpg')[0] > 210);
    refused(prepare('none', ['--audio-start', '1.95', '--audio-duration', '0.05']), /frame/i);
    refused(prepare('exact', [...tail, '--frame-times', '1.98']), /extract frame/i);
    assert.ok(!fs.existsSync(file('none')) && !fs.existsSync(file('exact')));
  });
}

test('fractional movie origin preserves both sides of an exact frame boundary', offline, t => {
  const {media, prepare, file, inspect} = fixture(t);
  media('ffmpeg', ['-nostdin', '-n', '-f', 'lavfi', '-i', 'color=blue:s=160x96:r=10:d=2',
    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono:d=2', '-c:v', 'mpeg4', '-c:a', 'pcm_s16le',
    '-video_track_timescale', '1000', '-output_ts_offset', '2.007', 'inputs/me.mov']);
  assert.equal(Number(inspect('inputs/me.mov').format.start_time), 2.007);
  refused(prepare('before', ['--audio-start', '0.05', '--audio-duration', '0.05']), /frame/i);
  assert.ok(!fs.existsSync(file('before')));
  const present = prepare('at', ['--audio-start', '0.1', '--audio-duration', '0.05']);
  assert.equal(present.status, 0, present.stderr.toString());
  assert.deepEqual(JSON.parse(present.stdout).frames.map(f => f.time), [0.1]);
});

test('rounded microsecond timestamps cannot pull an earlier frame into a short selection', offline, t => {
  const {media, prepare, file} = fixture(t);
  media('ffmpeg', ['-nostdin', '-n', '-f', 'lavfi', '-i', 'color=red:s=160x96:r=30:d=1',
    '-f', 'lavfi', '-i', 'anullsrc=r=44100:cl=mono:d=1', '-c:v', 'mpeg4', '-c:a', 'pcm_s16le', 'inputs/me.mov']);
  // 2/30 is before 0.066667, despite displaying as 0.066667 in ffprobe's pts_time.
  refused(prepare('after', ['--audio-start', '0.066667', '--audio-duration', '0.02']), /frame/i);
  assert.ok(!fs.existsSync(file('after')));
  const earlier = prepare('before', ['--audio-start', '0.066666', '--audio-duration', '0.02']);
  assert.equal(earlier.status, 0, earlier.stderr.toString());
  assert.ok(Math.abs(JSON.parse(earlier.stdout).frames[0].time - 2 / 30) < 1e-10);
});

test('the 45-second portrait workflow extracts the requested 30 seconds and handles a multi-row sheet', offline, t => {
  const {prepare, inspect, media, file} = fixture(t);
  media('ffmpeg', ['-nostdin', '-n', '-f', 'lavfi', '-i', 'color=teal:s=90x160:r=10:d=45',
    '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono:d=45', '-c:v', 'mpeg4', '-c:a', 'aac', 'inputs/me.mov']);
  const p = prepare('inputs/person', ['--frame-times', '3,12,24,40', '--audio-start', '2', '--audio-duration', '30']);
  assert.equal(p.status, 0, p.stderr.toString());
  assert.equal(JSON.parse(p.stdout).source_duration, 45);
  assert.equal(inspect('inputs/person/frames.jpg').streams[0].height, 640);
  assert.equal(Number(inspect('inputs/person/voice.wav').format.duration), 30);
  fs.linkSync(file('inputs/me.mov'), file('inputs/alias.mov'));
  refused(prepare('second', [], 'inputs/alias.mov'), /unlinked/);
  assert.ok(!fs.existsSync(file('second')));
});

test('refuse HDR, missing tracks and empty or out-of-range selections without partial exports', offline, t => {
  const {record, file, prepare} = fixture(t);
  for (const [name, options, reason] of [
    ['hdr.mov', {hdr: true}, /HDR.*SDR/], ['silent.mov', {audio: false}, /no audio track/i],
    ['sound.mov', {video: false}, /no video track/i],
  ]) {
    record(name, options);
    refused(prepare('take', [], name), reason);
  }
  record();
  for (const extra of [['--audio-start', 'NaN'], ['--audio-start', ''], ['--audio-duration', '0'],
    ['--audio-duration', '1.5', '--audio-start', '1'], ['--frame-times', '1,,2'],
    ['--frame-times', '2'], ['--frame-times', '0,0,0,0,0,0,0,0,0,0']]) {
    refused(prepare('take', extra), /audio|frame|seconds/);
  }
  // The timeline extends to 2s, but there is no decodable frame after the final 1.9s sample.
  refused(prepare('take', ['--frame-times', '0,1.99']), /frame|extract/i);
  assert.ok(!fs.existsSync(file('take')));
});

test('URLs, playlists disguised as clips, oversized files and linked paths are rejected before decoding', t => {
  const {prepare, file, cwd} = fixture(t);
  fs.writeFileSync(file('inputs/list.mov'), 'ffconcat version 1.0\nfile missing.mov\n');
  fs.writeFileSync(file('inputs/big.mov'), '');
  fs.truncateSync(file('inputs/big.mov'), 1024 ** 3);
  fs.symlinkSync('inputs', file('alias'));
  fs.symlinkSync('list.mov', file('inputs/link.mov'));
  fs.mkdirSync(file('existing'));
  const before = fs.readdirSync(cwd);
  for (const input of ['file:inputs/list.mov', 'https://example.invalid/clip.mov', '.env.mov', 'secrets/clip.mov', '../outside.mov']) {
    refused(prepare('new', [], input), /local.*path/i);
  }
  refused(prepare('new', [], 'inputs/list.mov'), /reviewed MOV/);
  refused(prepare('new', [], 'inputs/big.mov'), /512 MiB/);
  refused(prepare('new', [], 'inputs/link.mov'), /unlinked/);
  refused(prepare('new', [], 'alias/list.mov'), /without links/);
  assert.deepEqual(fs.readdirSync(cwd), before);
});

test('output must be a new local directory under an existing, unlinked project parent', offline, t => {
  const {prepare, record, file} = fixture(t);
  record();
  fs.symlinkSync('inputs', file('alias'));
  fs.mkdirSync(file('existing'));
  fs.writeFileSync(file('existing/person.json'), 'keep');
  for (const out of ['alias', 'alias/new', 'missing/new', 'file:take', 'existing', 'inputs/../take']) {
    refused(prepare(out), /local|path|directory|folder|parent|fresh|exist|link/i);
  }
  assert.equal(fs.readFileSync(file('existing/person.json'), 'utf8'), 'keep');
  assert.deepEqual(fs.readdirSync(file('inputs')), ['me.mov']);
  assert.ok(!fs.existsSync(file('take')));
});
