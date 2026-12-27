'use strict';
// No service or project data. Opt into browser checks with MEGAPACK_TEST_PLAYWRIGHT.
const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const os = require('node:os');
const {spawnSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const media = path.resolve(__dirname, '../runtime/media');
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;
const codecs = ['ffmpeg', 'ffprobe'].every(tool => spawnSync(tool, ['-version']).status === 0);
const art = `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 80">
 <path fill="rgb(255, 247, 242)" d="M0 0H100V80H0Z"></path>
 <g transform="translate(0 0)"><path fill="#184963" d="M0 40 50 0 100 40 50 80Z"/>
 <circle fill="#fff" cx="50" cy="40" r="6"/><rect x="36" y="18" width="5" height="5" fill="#f9fbff"/></g></svg>`;

function setup(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'motion-test-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  const file = name => path.join(cwd, name);
  const put = (name, data) => fs.writeFileSync(file(name), data);
  function run(bin, args, input) {
    const r = spawnSync(bin, args, {cwd, input, timeout: 45000, maxBuffer: 8 << 20,
      env: {PATH: process.env.PATH, HOME: cwd, TMPDIR: cwd, MEGAPACK_PLAYWRIGHT: engine, MEGAPACK_TRUST_PAGE: '1'}});
    assert.ifError(r.error); return r;
  }
  const node = (script, ...args) => run(process.execPath, [path.join(media, script), ...args]);
  const sprite = (...args) => run('python3', ['-IB', path.join(media, 'illustration/sprite.py'), ...args]);
  const audio = (...args) => node('soundtrack/scripts/import-audio.mjs', ...args);
  const film = (script, ...args) => node(`javascript-animation/scripts/${script}.mjs`, ...args);
  put('art.svg', art);
  return {cwd, file, put, run, sprite, audio, film};
}
function ok(r) { assert.equal(r.status, 0, r.stderr.toString() + r.stdout.toString().slice(0, 250)); return r.stdout; }

test('inline three-stroke hero draws in order, then settles to the static SVG on motion reduction', {skip:!engine}, async t => {
  const guide = fs.readFileSync(path.join(media, '../../collections/craft/logo.md'), 'utf8');
  const markup = guide.match(/```svg\n(<svg class="mp-trace"[\s\S]*?<\/svg>)\n```/);
  assert.ok(markup, 'missing self-contained stroke reveal');
  const browser = await require(engine).chromium.launch({channel:'chrome',chromiumSandbox:true});
  t.after(() => browser.close());
  for (const width of [320,1280]) {
    const page = await browser.newPage({viewport:{width,height:200},offline:true,serviceWorkers:'block',reducedMotion:'no-preference'});
    await page.route('**/*', r => r.abort());
    await page.setContent(`<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'">${markup[1]}`);
    const paths = page.locator('.mp-trace path');
    assert.equal(await paths.count(),3);
    const offsets = () => paths.evaluateAll(nodes => nodes.map(n=>parseFloat(getComputedStyle(n).strokeDashoffset)));
    const timing = await paths.evaluateAll(nodes=>nodes.map(n=>{
      const [a] = n.getAnimations(); a.pause(); a.currentTime=550;
      const {duration,delay}=a.effect.getTiming();
      return [n.pathLength.baseVal,getComputedStyle(n).stroke,duration,delay];
    }));
    assert.deepEqual(timing,[0,100,200].map(d=>[1,'rgb(10, 132, 255)',1100,d]));
    const [a,b,c] = await offsets(); assert.ok(a>0 && a<b && b<c && c<1);
    const svg = page.locator('.mp-trace');
    const painted = async time => {
      await paths.evaluateAll((nodes,t)=>nodes.forEach(n=>{n.getAnimations()[0].currentTime=t;}),time);
      return svg.screenshot();
    };
    const mid = await painted(550), start = await painted(0), end = await painted(1300);
    assert.ok(!start.equals(mid) && !mid.equals(end) && !start.equals(end),'strokes must change the painted frame');
    for (let index=0; index<3; index++) {
      await paths.evaluateAll((nodes,i)=>nodes.forEach((n,j)=>{n.style.visibility=i===j?'visible':'hidden';}),index);
      const partial = await painted(index*100+550), complete = await painted(1300);
      assert.ok((await painted(0)).equals(start),`unexpected initial ink on stroke ${index}`);
      await paths.nth(index).evaluate(n=>{n.style.visibility='hidden';});
      assert.ok((await svg.screenshot()).equals(start),'all strokes must start hidden');
      assert.ok(!partial.equals(start) && !complete.equals(start) && !partial.equals(complete),`stroke ${index} did not draw`);
    }
    await paths.evaluateAll(nodes=>nodes.forEach(n=>n.style.removeProperty('visibility')));
    assert.match(guide,/remove both the `mp-trace` class and the `style` element/i);
    const fallback = markup[1].replace(' class="mp-trace"','').replace(/<style>[\s\S]*?<\/style>/,'');
    await page.locator('body').evaluate((body,code)=>body.insertAdjacentHTML('beforeend',code),fallback);
    const poster = page.locator('svg:not(.mp-trace)');
    assert.equal(await poster.evaluate(n=>n.getAnimations({subtree:true}).length),0);
    assert.ok(end.equals(await poster.screenshot()),'final reveal differs from the adjacent fallback');
    await poster.evaluate(n=>n.remove());
    assert.ok(mid.equals(await painted(550)));
    await page.emulateMedia({reducedMotion:'reduce'});
    assert.deepEqual(await offsets(),[0,0,0]);
    assert.equal(await page.evaluate(()=>document.getAnimations().length),0);
    const still = await svg.screenshot();
    assert.ok(still.equals(end),'motion changed the settled mark');
    await svg.locator('style').evaluate(el=>el.remove());
    assert.ok(still.equals(await svg.screenshot()),'static fallback differs');
    await paths.last().evaluate(n=>n.setAttribute('visibility','hidden'));
    assert.ok(!still.equals(await svg.screenshot()),'missing stroke escaped the paint check');
    await page.close();
  }
});

test('inspect literal near-white paint; remove only a confirmed sprite shape, never the full-width silhouette or highlights', t => {
  const {sprite, file, put} = setup(t);
  const candidates = JSON.parse(ok(sprite('inspect', 'art.svg')));
  assert.deepEqual(candidates.map(row => row.index), [0, 2, 3]);
  ok(sprite('strip', 'art.svg', 'clean.svg', '--remove', '0'));
  const clean = fs.readFileSync(file('clean.svg'), 'utf8');
  for (const s of ['#184963', '#fff', '#f9fbff', 'translate(0 0)', '0 0 100 80']) assert.ok(clean.includes(s));
  assert.ok(!clean.includes('255, 247, 242'));
  for (const i of ['1', '-1', '40']) assert.notEqual(sprite('strip', 'art.svg', 'bad.svg', '--remove', i).status, 0);
  assert.ok(!fs.existsSync(file('bad.svg')));
  assert.notEqual(sprite('strip', 'art.svg', 'clean.svg', '--remove', '2').status, 0);
  assert.equal(fs.readFileSync(file('clean.svg'), 'utf8'), clean);
  assert.equal(fs.readFileSync(file('art.svg'), 'utf8'), art);
  for (const bad of ['<script/>', '<g onload="alert(1)"/>', '<image href="file:///blocked"/>', '<path fill="url(https://invalid.test)"/>']) {
    put('bad.svg', art.replace('</svg>', bad + '</svg>'));
    assert.notEqual(sprite('scene', 'bad.html', 'bad.svg').status, 0);
  }
  assert.ok(!fs.existsSync(file('bad.html')));
});

test('sprite paths stay in the reviewed working directory and never follow links or special files', t => {
  const {sprite, file, put} = setup(t);
  for (const name of ['safe', '.hidden']) {
    fs.mkdirSync(file(name)); put(`${name}/art.svg`, art);
  }
  put('.private.svg', art); put('wrong.txt', art); put('large.svg', art);
  fs.truncateSync(file('large.svg'), (4 << 20) + 1);
  fs.symlinkSync('safe', file('linked-parent'));
  fs.symlinkSync('art.svg',file('linked.svg'));
  fs.linkSync(file('safe/art.svg'), file('second.svg'));
  ok(spawnSync('mkfifo',[file('stream.svg')]));
  put('safe/clean.svg', art);
  for (const name of [file('art.svg'), 'safe/../art.svg', '.private.svg', '.hidden/art.svg', 'linked-parent/clean.svg',
    'linked.svg', 'safe/art.svg', 'second.svg', 'stream.svg', 'safe', 'wrong.txt', 'large.svg']) {
    assert.notEqual(sprite('inspect', name).status, 0, name);
    assert.notEqual(sprite('scene', 'forbidden.html', name).status, 0, name);
    assert.ok(!fs.existsSync(file('forbidden.html')));
  }
  for (const target of [file('absolute.svg'), 'safe/../escape.svg', '.hidden/result.svg', '.private-out.svg',
    'linked-parent/result.svg', 'linked.svg', 'second.svg', 'stream.svg']) {
    assert.notEqual(sprite('strip','art.svg',target,'--remove','0').status, 0, target);
  }
  for (const bad of ['safe/result.svg','escape.svg','absolute.svg','.hidden/result.svg','.private-out.svg']) {
    assert.ok(!fs.existsSync(file(bad)),bad);
  }
  ok(sprite('strip', 'art.svg', 'safe/fresh.svg', '--remove', '0'));
  ok(sprite('scene', 'safe/fresh.html', 'safe/fresh.svg'));
  for (const name of ['safe/fresh.svg', 'safe/fresh.html']) {
    assert.equal(fs.statSync(file(name)).mode & 0o777, 0o600);
    assert.equal(fs.statSync(file(name)).nlink, 1);
  }
  assert.equal(fs.readFileSync(file('second.svg'), 'utf8'), art);
});

test('cross-procedure tooling requires permitted exact reads before its first use', () => {
  const root = path.resolve(media, '../../collections/craft');
  for (const name of ['illustration','canvas-review']) {
    const text = fs.readFileSync(path.join(root, `${name}.md`),'utf8');
    for (const [id, entry] of [['craft:javascript-animation','javascript-animation/scripts'],['craft:soundtrack','soundtrack/scripts']]) {
      const gate = text.indexOf(`playbook_read({"id":"${id}"})`);
      assert.ok(gate >= 0 && gate < text.indexOf(entry), `${name}: ${id}`);
    }
    assert.match(text, /disabled.*(?:skip|stop|do not)/i);
  }
});

const guideText = name => fs.readFileSync(path.resolve(media, `../../collections/craft/${name}.md`),'utf8');
function exercise(name, fn) {
  const block = [...guideText(name).matchAll(/```js\n([\s\S]*?)\n```/g)].find(m => m[1].includes(`function ${fn}(`));
  assert.ok(block, `missing executable ${name} study: ${fn}`);
  return require('node:vm').runInNewContext(`${block[1]}\n${fn}`, {}, {timeout:1000});
}

test('recipe timeline has exact half-beat onsets and a stable hold regardless of seek order', () => {
  const countAt = exercise('code', 'countAt');
  const onsets = [];
  for (let f=1; f<360; f++) if (countAt(f)!==countAt(f-1)) onsets.push(f);
  assert.deepEqual(onsets,[80,140,180,210,230,240]);
  assert.deepEqual([359,79,80,239,240,0].map(countAt), [64,1,2,32,64,1]);
  for (const f of onsets) assert.equal(f % 10,0);
});

test('illustration proof evaluates pixels and protected boxes even between contact-sheet samples', () => {
  const audit = exercise('illustration', 'checkFrame');
  const bg = new Uint8Array([43,56,80,255,43,56,80,255]);
  const art = new Uint8Array([43,56,80,255,32,42,92,255]);
  const boxes = [[0,0,1,1],[1,0,1,1]];
  assert.doesNotThrow(() => audit(11, art, bg, boxes, 2));
  assert.throws(() => audit(12, bg, bg, boxes, 2), /blank.*12/i);
  assert.throws(() => audit(13, art, bg, [[0,0,2,1],boxes[1]], 2), /overlap.*13/i);
  assert.throws(() => audit(14, art, bg.slice(0,4), boxes, 2), /pixels/i);
});

test('review recipes require explicit visual gates, consent, pose coverage and authorized action checks', () => {
  const review = guideText('canvas-review'), character = guideText('canvas-characters');
  assert.match(review, /asset-audit.*layout-check.*sync-check.*(?:before|until).*visual/i);
  assert.match(review, /two thirds.*(?:height|frame)/i);
  assert.match(review, /every visible action.*EVENTS.*CUES/i);
  assert.match(character, /isolated contact sheet.*every pose.*expression/i);
  assert.match(character, /rounded rectangle.*ellipse.*thumb/i);
  assert.match(character, /tummy time.*profile.*front/i);
  assert.match(character, /consent.*(?:subject|guardian)/i);
  for (const name of ['illustration','soundtrack']) {
    const text = guideText(name);
    assert.match(text, /concatenate.*base64.*decode once/i);
    assert.match(text, /--separate.*decode each.*bytes/i);
  }
  assert.match(guideText('illustration'), /tree canopy.*false positive/i);
  assert.match(guideText('soundtrack'), /downbeat.*\+6 dB/i);
});

test('build one standalone, seekable two-sprite scene without changing inputs or reusing a destination', t => {
  const {sprite, file} = setup(t);
  ok(sprite('scene', 'proof.html', 'art.svg', 'art.svg', '--size', '1080x1350', '--frames', '375'));
  const page = fs.readFileSync(file('proof.html'), 'utf8');
  assert.equal(page.match(/data:image\/svg\+xml;base64,/g).length, 2);
  for (const name of ['window.__T', 'window.ready', 'window.__ready', 'window.seek', 'window.draw', 'decode()']) assert.ok(page.includes(name), name);
  assert.notEqual(sprite('scene', 'proof.html', 'art.svg').status, 0);
  for (const args of [['--frames','0'], ['--size','1079x1080'], ['--size','1080x9999']]) {
    assert.notEqual(sprite('scene', 'wrong.html', 'art.svg', ...args).status, 0);
  }
  assert.ok(!fs.existsSync(file('wrong.html')));
});

test('compose a numbered portrait, mix a shorter narration fixture and decode the delivered streams',
  {skip: !engine || !codecs}, t => {
    const {sprite, film, run, file} = setup(t);
    ok(sprite('strip', 'art.svg', 'clean.svg', '--remove', '0'));
    // Keep the production frame count; use one-fifth dimensions for the recurring test.
    ok(sprite('scene', 'scene.html', 'clean.svg', '--size', '216x270', '--frames', '375'));
    ok(film('render', 'scene.html', 'frames', '--pngs'));
    assert.deepEqual(fs.readdirSync(file('frames')).sort(),
      Array.from({length:375}, (_,n) => String(n).padStart(6,'0') + '.png'));
    assert.notDeepEqual(fs.readFileSync(file('frames/000000.png')), fs.readFileSync(file('frames/000374.png')));
    const ff = (...args) => ok(run('ffmpeg', ['-nostdin','-n','-v','error', ...args]));
    const local = filename => ['-protocol_whitelist','file','-i', filename];
    ff('-framerate','30','-start_number','0', ...local('frames/%06d.png'), '-frames:v','375',
      '-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-movflags','+faststart','assembled.mp4');
    ok(run('python3', ['-IB', path.join(media,'soundtrack/scripts/bed.py'), '--seconds','12.5',
      '--bpm','96','--output','bed.wav']));
    ff('-f','lavfi','-i','anoisesrc=d=8:c=pink:r=48000:seed=1:a=0.2','narration.wav');
    const graph = '[1:a]asplit=2[v][key];[key]apad=whole_dur=12.5[k];[2:a]afade=t=in:d=1.2,' +
      'afade=t=out:st=11:d=1.5,volume=0.5[b];[b][k]sidechaincompress=threshold=0.04:ratio=5:' +
      'attack=15:release=250[d];[v][d]amix=inputs=2:duration=longest:normalize=0[m]';
    const guide = fs.readFileSync(path.resolve(media,'../../collections/craft/illustration.md'),'utf8');
    assert.ok(guide.includes(`-filter_complex '${graph}'`)); // Never execute a filter read from prose.
    ff(...local('assembled.mp4'), ...local('narration.wav'), ...local('bed.wav'), '-filter_complex', graph,
      '-map','0:v:0','-map','[m]','-c:v','copy','-c:a','aac','mixed.mp4');
    const streams = JSON.parse(ok(run('ffprobe', ['-v','error','-count_frames','-show_entries',
      'stream=codec_type,duration,width,height,nb_read_frames','-of','json', ...local('mixed.mp4')]))).streams;
    assert.deepEqual(streams.map(s => s.codec_type), ['video','audio']);
    assert.deepEqual([streams[0].width, streams[0].height, +streams[0].nb_read_frames], [216,270,375]);
    assert.ok(streams.every(s => Math.abs(+s.duration - 12.5) < 0.025));
    const pcm = name => ff(...local(name), '-map','0:a','-ac','1','-ar','48000','-f','s16le','pipe:1');
    const voice = pcm('narration.wav'), bed = pcm('bed.wav'), mixed = pcm('mixed.mp4');
    function correlation(input, second) {
      let a = 0, b = 0, cross = 0;
      for (let i = second*48000; i < (second+1)*48000; i++) {
        const x = input.readInt16LE(2*i), y = mixed.readInt16LE(2*i);
        a += x*x; b += y*y; cross += x*y;
      }
      return cross / Math.sqrt(a*b);
    }
    function rms(samples, second) {
      let sum = 0;
      for (let i = second*48000; i < (second+1)*48000; i++) sum += samples.readInt16LE(i*2)**2;
      return Math.sqrt(sum/48000);
    }
    const voiceLevel = rms(mixed,2) / rms(voice,2), tailLevel = rms(mixed,9) / rms(bed,9);
    assert.ok(voiceLevel > .65 && voiceLevel < 1.55, `mixed narration level: ${voiceLevel}`);
    assert.ok(tailLevel > .30 && tailLevel < .70, `mixed tail level: ${tailLevel}`);
    assert.ok(correlation(voice, 2) > .55, 'narration missing or out of sync');
    assert.ok(correlation(bed, 9) > .85, 'music tail missing or out of sync');
    assert.ok(Math.abs(correlation(bed, 2)) < correlation(voice, 2), 'voice masked by backing track');
  });

// A short mono PCM fixture: silence and one isolated nonperiodic sample.
function wave() {
  const bytes = Buffer.alloc(44 + 3200);
  bytes.write('RIFF'); bytes.writeUInt32LE(bytes.length - 8, 4); bytes.write('WAVEfmt ', 8);
  bytes.writeUInt32LE(16, 16); bytes.writeUInt16LE(1, 20); bytes.writeUInt16LE(1, 22);
  bytes.writeUInt32LE(8000, 24); bytes.writeUInt32LE(16000, 28); bytes.writeUInt16LE(2, 32);
  bytes.writeUInt16LE(16, 34); bytes.write('data', 36); bytes.writeUInt32LE(3200, 40); bytes.writeInt16LE(700, 816);
  return bytes;
}
const event = x => `data: ${JSON.stringify(x)}\r\n\r\n`;
const part = data => event({choices:[{index:0,delta:{audio:{data}}}]});
const endMarker = 'data: [DONE]\r\n\r\n';
const stop = event({choices:[{index:0, delta:{}, finish_reason:'stop'}]});
const done = stop + endMarker;

test('short narration does not discard the last fifteen seconds of an approved bed', {skip:!codecs}, t => {
  const {run} = setup(t);
  const guide = fs.readFileSync(path.resolve(media,'../../collections/craft/soundtrack.md'),'utf8');
  const graph = guide.match(/-filter_complex '([^']*sidechaincompress[^']*)'/)[1];
  assert.ok(!/movie|file|sendcmd|zmq|http|pipe/i.test(graph));
  const samples = ok(run('ffmpeg', ['-v','error','-protocol_whitelist','pipe','-f','lavfi','-i','anullsrc=r=8000:cl=mono:d=25',
    '-protocol_whitelist','pipe','-f','lavfi','-i','anoisesrc=r=8000:d=40:a=0.05:s=40',
    '-filter_complex',graph,'-map','[mix]','-ac','1','-ar','8000','-f','s16le','pipe:1']));
  assert.equal(samples.length, 40*16000);
  const peak = sec => {
    let max=0;
    for (let i=Math.round(sec*8000);i<Math.round(sec*8000)+400;i++) max=Math.max(max, Math.abs(samples.readInt16LE(2*i)));
    return max;
  };
  assert.ok(peak(38)>peak(39) && peak(39)>peak(39.94) && peak(39.94)>0);
});

test('a decodable audio file and a transport terminator do not prove a successful response', t => {
  const {audio, put, file} = setup(t);
  put('early.sse', part(wave().toString('base64')) + endMarker);
  const r = audio('early.sse', 'short.wav', '--authorized');
  assert.notEqual(r.status, 0);
  assert.match(r.stderr.toString(), /incomplete/i);
  assert.ok(!fs.existsSync(file('short.wav')));
});

test('the documented contact sheets include a final off-second frame after the first 16 samples', {skip:!codecs}, t => {
  const {run, file} = setup(t);
  const guide = fs.readFileSync(path.resolve(media, '../../collections/craft/illustration.md'), 'utf8');
  const line = guide.split('\n').find(l => l.startsWith('ffmpeg ') && l.includes('tile=4x4'));
  assert.ok(line);
  // Exercise the documented filter and output flags, not a shell or arbitrary command text.
  const filter = line.match(/-vf '([^']+)'/)[1].replace('374','599');
  assert.match(filter, /^select=not\(mod\(n\\,30\)\)\+eq\(n\\,599\),scale=270:-2,tile=4x4$/);
  assert.ok(line.endsWith('-fps_mode passthrough review-%03d.png'));
  ok(run('ffmpeg',['-v','error','-f','lavfi','-i',"color=black:s=32x32:r=30:d=20,drawbox=color=white:t=fill:enable='eq(n,599)'",
    '-vf',filter,'-fps_mode','passthrough','review-%03d.png']));
  assert.ok(fs.existsSync(file('review-001.png')) && fs.existsSync(file('review-002.png')));
  assert.ok(!fs.existsSync(file('review-003.png')));
  // Frame 599 lands in the fifth cell on the second sheet; every other cell is dark.
  const pixels = ok(run('ffmpeg',['-v','error','-i','review-002.png','-vf','scale=4:4:flags=area','-pix_fmt','gray','-f','rawvideo','pipe:1']));
  assert.deepEqual([...pixels].map(x => x > 128), Array.from({length:16}, (_,i) => i === 4));
});

test('authorized offline response import preserves byte identity across fragmented and individually padded chunks', {skip:!codecs}, t => {
  const {audio, file, put, run} = setup(t);
  const pcm = wave();
  const mp3 = ok(run('ffmpeg', ['-v','error','-i','pipe:0','-f','mp3','pipe:1'], pcm));
  for (const [name, bytes] of [['clip.wav', pcm], ['clip.mp3', mp3]]) {
    const text = bytes.toString('base64');
    put('stream.sse', ': heartbeat\r\n\r\n' + event({choices:[{delta:{role:'assistant'}}]}) + part(text.slice(0,7)) + part(text.slice(7)) + stop + event({choices:[],usage:{}}) + endMarker);
    ok(audio('stream.sse', name, '--authorized'));
    assert.deepEqual(fs.readFileSync(file(name)), bytes);
    assert.notEqual(audio('stream.sse', name, '--authorized').status, 0);
    put('stream.sse', part(bytes.subarray(0,1).toString('base64')) + part(bytes.subarray(1).toString('base64')) + done);
    ok(audio('stream.sse', 'separate-' + name, '--authorized', '--separate'));
    assert.deepEqual(fs.readFileSync(file('separate-' + name)), bytes);
  }
});

test('fail closed on missing consent, provider errors, bad choice, invalid base64, incomplete streams, undecodable or mislabeled audio', t => {
  const {put, audio, file} = setup(t);
  const valid = part(wave().toString('base64'));
  put('stream.sse', valid + done);
  assert.match(audio('stream.sse','clip.wav').stderr.toString(), /authorized/);
  assert.notEqual(audio('stream.sse','clip.mp3','--authorized').status, 0);
  assert.notEqual(audio('https://invalid.test/log','clip.wav','--authorized').status, 0);
  for (const body of [valid, done, valid + done + valid, valid + 'data: {bad\n\n' + done,
    valid + event({error:{message:'must-not-leak'}}) + done, valid + event({choices:[{finish_reason:'length',delta:{}}]}) + done,
    valid + event({choices:[{index:1,delta:{audio:{data:'AQ=='}}}]}) + done, valid + part('!') + done,
    part('VGhlIHRleHQ=') + done, part(wave().subarray(0, 100).toString('base64')) + done]) {
    put('stream.sse', body);
    const result = audio('stream.sse','clip.wav','--authorized');
    assert.notEqual(result.status, 0); assert.doesNotMatch(result.stderr.toString(), /must-not-leak/);
    assert.ok(!fs.existsSync(file('clip.wav')));
  }
  assert.ok(!fs.existsSync(file('clip.mp3')));
});

test('missing audio around a cue is inconclusive, not a deliberate cut to silence', {skip:!codecs}, t => {
  const {put, run, audio, file} = setup(t);
  put('short.sse', part(wave().toString('base64')) + done);
  ok(audio('short.sse','short.wav','--authorized'));
  ok(run('ffmpeg', ['-v','error','-f','lavfi','-i','color=c=white:size=64x64:rate=10:duration=3','-i','short.wav',
    '-map','0:v:0','-map','1:a:0','-c:v','libx264','-c:a','aac','short.mp4']));
  put('cue.json','[1.2]');
  const result = run(process.execPath, [path.join(media,'soundtrack/scripts/sync-check.mjs'), file('short.mp4'), '--cues-file','cue.json']);
  assert.equal(result.status, 2, result.stdout.toString()); assert.match(result.stderr.toString(), /inconclusive/i);
});

test('gradient drift respects both visibility gates, motion changes and disposal', {skip: !engine, timeout:20000}, async t => {
  const guide = fs.readFileSync(path.join(media, '../../collections/craft/background.md'), 'utf8');
  const css = guide.match(/```css\n(\.hero [\s\S]*?)\n```/);
  const adapter = guide.match(/```js\n(function observeDrift\([\s\S]*?)\n```/);
  assert.ok(css && adapter, 'missing standalone gradient or visibility adapter');
  const browser = await require(engine).chromium.launch({channel:'chrome', chromiumSandbox:true});
  t.after(() => browser.close());
  const page = await browser.newPage({offline:true, serviceWorkers:'block', viewport:{width:320,height:480}});
  await page.route('**/*', r => r.abort());
  await page.setContent(`<style>body{margin:0;height:220vh}.hero{padding:2rem}${css[1]}</style><main class="hero">Inside the gradient</main>`);
  await page.addScriptTag({content:adapter[1]});
  const state = () => page.evaluate(() => {
    const s = getComputedStyle(document.querySelector('.hero'), '::before');
    return [s.animationName,s.animationPlayState,document.documentElement.scrollWidth <= innerWidth];
  });
  const waitFor = async paused => page.waitForFunction(expected =>
    document.querySelector('.hero').hasAttribute('data-paused') === expected, paused, {timeout:4000});
  assert.deepEqual(await state(), ['tide','running',true]);
  await page.evaluate(() => { window.disposeDrift = observeDrift(document.querySelector('.hero')); });
  await waitFor(false);
  await page.evaluate(() => scrollTo(0, innerHeight));
  await waitFor(true);
  assert.deepEqual(await state(), ['tide','paused',true]);
  // Simulate tab visibility, independently of the real scroll observer.
  await page.evaluate(() => {
    Object.defineProperty(document, 'hidden', {value:true, configurable:true});
    document.dispatchEvent(new Event('visibilitychange')); scrollTo(0,0);
  });
  await page.evaluate(() => new Promise(resolve => new IntersectionObserver((entries, observer) => {
    if (entries.some(e => e.isIntersecting)) {observer.disconnect(); requestAnimationFrame(() => resolve(true));}
  }).observe(document.querySelector('.hero'))));
  assert.deepEqual(await state(), ['tide','paused',true]);
  await page.evaluate(() => {delete document.hidden; document.dispatchEvent(new Event('visibilitychange'));});
  await waitFor(false);
  await page.emulateMedia({reducedMotion:'reduce'});
  assert.equal((await state())[0], 'none');
  await page.emulateMedia({reducedMotion:'no-preference'});
  await page.setViewportSize({width:1280,height:720});
  assert.deepEqual(await state(), ['tide','running',true]);
  await page.evaluate(() => {disposeDrift(); document.dispatchEvent(new Event('visibilitychange'));});
  assert.deepEqual(await state(), ['tide','paused',true]);
});

test('real browser: independent paint tools have visible, repeatable pixels and skip degenerate path segments', {skip: !engine}, async t => {
  const {chromium} = require(engine);
  const browser = await chromium.launch({channel:'chrome'}); t.after(() => browser.close());
  const page = await browser.newPage({offline:true, viewport:{width:320,height:600}});
  const {sprite, file} = setup(t);
  ok(sprite('strip', 'art.svg', 'clean.svg', '--remove', '0'));
  ok(sprite('scene', 'scene.html', 'clean.svg', '--size', '320x240', '--frames', '30'));
  await page.goto(pathToFileURL(file('scene.html')).href);
  assert.ok(await page.evaluate(async () => {
    await window.ready;
    draw(29); const last = canvas.toDataURL();
    pen.getImageData(0,0,w,h); pen.getImageData(0,0,w,h);
    draw(0); const first = canvas.toDataURL();
    draw(29); return last !== first && last === canvas.toDataURL();
  }), 'sprite pixels must not change after inspection and backward seek');
  await page.goto(pathToFileURL(path.join(media,'javascript-animation/templates/starter.html')).href + '?render');
  const result = await page.evaluate(() => {
    const checks = [];
    const mask = circle(95, 95, 72);
    for (const paint of [() => printPlate(mask, '#14585b', {seed:8}), () => brushFill(mask, '#c29355'),
      () => engrave(95, 95, 75, (x,y) => y / 200), () => typeMask(mask,'PAPER'),
      () => typeRoute([[10,90],[10,90],[120,40],[195,90]], 'in transit')]) {
      function frame() {
        ctx.clearRect(0,0,W,H); paint();
        return ctx.getImageData(0,0,200,200).data;
      }
      const a = frame(); draw(77); const b = frame();
      checks.push([a.some((v,i) => i % 4 === 3 && v > 50), a.every((v,i) => v === b[i])]);
    }
    draw(FRAMES-1);
    const box = window.LAYOUT.find(o => o.id === 'box');
    const title = window.LAYOUT.find(o => o.id === 'caption');
    const ink = ctx.getImageData(title.x,title.y,title.w,title.h).data;
    const rows = new Set();
    for (let i=0; i<ink.length; i+=4) if (ink[i]<50) rows.add(Math.floor(i/4/title.w));
    return {checks, cues:cueTimes(EVENTS), overflow:document.documentElement.scrollWidth > innerWidth,
      letterHeight:rows.size*innerWidth/W, subject:box.h/H, gap:box.y-title.y-title.h};
  });
  assert.deepEqual(result.checks, Array(5).fill([true,true])); assert.equal(result.overflow,false);
  assert.deepEqual(result.cues,[2.25,4,4.5,5]);
  assert.ok(result.letterHeight >= 12 && result.subject >= .45 && result.gap > 0, JSON.stringify(result));
});

test('real offline capture waits for setup and each async frame; lossless sequence, cue sheet, movie and negative layout control', {skip: !engine || !codecs}, t => {
  const {put, file, run, sprite, film} = setup(t);
  ok(sprite('strip','art.svg','clean.svg','--remove','0'));
  ok(sprite('scene','frame.html','clean.svg','clean.svg','--size','320x240','--frames','12'));
  ok(film('render','frame.html','frames','--pngs'));
  assert.deepEqual(fs.readdirSync(file('frames')).sort(), Array.from({length:12}, (_, i) => `${String(i).padStart(6,'0')}.png`));
  assert.notDeepEqual(fs.readFileSync(file('frames/000000.png')), fs.readFileSync(file('frames/000011.png')));
  assert.notEqual(film('render','frame.html','frames','--pngs').status, 0);
  ok(film('render','frame.html','sheet.png','--sheet','.1'));
  ok(film('render','frame.html','movie.mp4'));
  const probe = JSON.parse(ok(run('ffprobe',['-v','error','-show_entries','stream=width,height,nb_frames,pix_fmt','-of','json','movie.mp4'])));
  assert.equal(probe.streams.length, 1);
  const [{width,height,nb_frames,pix_fmt}] = probe.streams;
  assert.deepEqual([width,height,nb_frames,pix_fmt], [320,240,'12','yuv420p']);
  put('late.html', `<canvas width="64" height="64"></canvas><script>
    window.ready=new Promise(resolve=>setTimeout(()=>{window.FRAMES=5;window.FPS=30;resolve()},80));
    window.draw=async f=>{await new Promise(r=>setTimeout(r,4));
      const c=document.querySelector('canvas').getContext('2d');c.fillStyle=f===4?'red':'blue';c.fillRect(0,0,64,64);
      window.LAYOUT=[{id:'a',kind:'text',x:0,y:0,w:20,h:10},{id:'b',kind:'text',x:f===4?0:28,y:0,w:20,h:10}]};
  </script>`);
  ok(film('render','late.html','late','--pngs'));
  const rgb = ok(run('ffmpeg',['-v','error','-i','late/000004.png','-pix_fmt','rgb24','-f','rawvideo','pipe:1']));
  assert.deepEqual([...rgb.subarray(0,3)],[255,0,0]);
  const collision = film('layout-check','late.html','--every','1');
  assert.equal(collision.status,1); assert.match(collision.stdout.toString(), /a × b/);
});

test('sprite RGB candidates accept bounded numeric channels, not mixed separators or excessive whitespace', t => {
  const {put, sprite} = setup(t);
  const colors = ['rgb(242 243.5 254)', 'RGB(255, 253, 252)', 'rgb(255, 250 250)',
    `rgb(255${' '.repeat(300)}255 255)`, 'rgb(241 255 255)', 'rgb(256 255 255)'];
  put('colors.svg', `<svg viewBox="0 0 10 10">${colors.map(fill=>`<rect width="5" height="5" fill="${fill}"/>`).join('')}</svg>`);
  const found = JSON.parse(ok(sprite('inspect','colors.svg')));
  assert.deepEqual(found.map(row => row.index), [0,1]);
});

test('offline canvas encoder rejects empty, corrupted, wrong-format and resized captures before publication', {skip:!engine}, t => {
  const {put, film, file} = setup(t);
  const cases = [
    ['empty', ['empty','--stills','0'], `return 'data:,'`],
    ['invalid', ['invalid','--pngs'], `return 'data:image/png;base64,YWJj'`],
    ['wrongKind', ['wrongKind','--stills','0'], `return encode.call(this,'image/png').replace('image/png','image/jpeg')`],
    ['wrongSize', ['wrongSize','--pngs'], `return encode.call(other,mime)`],
    ['wrongJpeg', ['wrongJpeg','--stills','0'], `return encode.call(other,mime)`],
    ['sheet', ['sheet.png','--sheet','.1'], `return 'data:,'`],
    ['again', ['again','--pngs'], `return ++calls===3 ? 'data:,' : encode.call(this,mime)`],
    ['oversized', ['oversized','--stills','0'], `return encode.call(other,mime)`, '32768'],
  ];
  for (const [name,args,body,width='32'] of cases) {
    put('capture.html', `<canvas width="${width}" height="32"></canvas><script>
      window.FRAMES=2;window.FPS=30;window.draw=()=>{};
      const encode=HTMLCanvasElement.prototype.toDataURL, other=document.createElement('canvas');
      other.width=8; other.height=12; let calls=0;
      HTMLCanvasElement.prototype.toDataURL=function(mime){${body}};
    </script>`);
    const result = film('render','capture.html',...args);
    assert.notEqual(result.status,0,name);
    assert.match(result.stderr.toString(), name==='oversized' ? /canvas dimensions/i : /canvas (?:payload|encoding|image)/i, name);
    assert.ok(!fs.existsSync(file(name+'-0000.jpg')) && !fs.existsSync(file(name+'.png')), name);
    if (fs.existsSync(file(name))) assert.deepEqual(fs.readdirSync(file(name)),[],name);
  }
  assert.ok(!fs.readdirSync(file('.')).some(x=>x.startsWith('.media-')));
});

test('the scrubber seeks one frame per input, including reverse seeks, without starting a clock', () => {
  const bindFrames = exercise('code', 'bindFrames');
  const slider = new EventTarget(), frames = [];
  bindFrames(slider, 360, f => frames.push(f));
  assert.deepEqual([slider.min, slider.max, slider.step].map(Number), [0,359,1]);
  for (const value of ['359','240','239','0']) {
    slider.value = value;
    slider.dispatchEvent(new Event('input'));
  }
  assert.deepEqual(frames, [0,359,240,239,0]);
});

test('illustration proof rejects clipped protected text even if another subject is visible', () => {
  const audit = exercise('illustration', 'checkFrame');
  const bg = new Uint8Array(4*12), art = bg.slice(); art[0] = 255;
  assert.doesNotThrow(() => audit(0,art,bg,[[0,1,4,2]],4));
  for (const box of [[-1,0,1,1],[0,-1,1,1],[3,0,2,1],[1,2,1,2]]) {
    assert.throws(() => audit(27,art,bg,[box],4), /clip.*27/i);
  }
  assert.throws(() => audit(28,art,bg,[],5), /pixels/i);
});

test('a supplied effect respects the original buffer and the remaining cue and fails on missing media', () => {
  const playEffect = exercise('soundtrack','playEffect');
  const starts = [], fades = [];
  const gain = {connect() {},gain: {setValueAtTime() {}, linearRampToValueAtTime: (...args) => fades.push(args)}};
  const src = {connect: () => gain, start: (...args) => starts.push(args)};
  const ac = {createBufferSource: () => src, createGain: () => gain};
  const clips = new Map([['tap',{duration:.25}]]);
  playEffect(ac, {name:'tap',start:2,length:.5}, clips);
  playEffect(ac, {name:'tap',start:3,length:.125}, clips);
  assert.equal(src.buffer,clips.get('tap'));
  assert.deepEqual(starts,[[2,0,.25],[3,0,.125]]);
  assert.deepEqual(fades,[[0,2.25],[0,3.125]]);
  assert.throws(() => playEffect(ac,{name:'absent',start:2,length:.1},clips),/missing/i);
  assert.equal(starts.length,2);
});

test('the blueprint construction line survives narrow-screen downsampling and gives way to the fill', {skip: !engine || !codecs}, async t => {
  const {run} = setup(t);
  const {chromium} = require(engine);
  const browser = await chromium.launch({channel:'chrome'}); t.after(() => browser.close());
  const page = await browser.newPage({offline:true,viewport:{width:320,height:180}});
  await page.goto(pathToFileURL(path.join(media,'javascript-animation/templates/starter.html')).href+'?render');
  const study = guideText('canvas-techniques').match(/```js\n([\s\S]*?flatMass\([\s\S]*?)\n```/)[1];
  await page.addScriptTag({content:`window.study = t => {${study}}`});
  async function darkPixels(time) {
    await page.evaluate(t => {
      ctx.drawImage(paper,0,0);
      withCamera({cx:0,cy:-120,k:3},()=>window.study(t));
    }, time);
    const png = await page.screenshot();
    const gray = ok(run('ffmpeg',['-v','error','-protocol_whitelist','pipe','-f','image2pipe','-i','pipe:0','-pix_fmt','gray','-f','rawvideo','pipe:1'],png));
    return gray.filter(v=>v<180).length;
  }
  assert.equal(await darkPixels(.9),0);
  const dashes = await darkPixels(1);
  // ~420 CSS pixels of perimeter. Corner specks alone are not a readable guide.
  assert.ok(dashes>100 && dashes<1500, `construction line: ${dashes} dark pixels`);
  assert.ok(await darkPixels(1.6)>9000);
  assert.equal(await darkPixels(1),dashes);
});

test('effects select audible action instances without losing silent picture events or masking missing clips', () => {
  const guide = guideText('soundtrack');
  const schedule = [...guide.matchAll(/```js\n([\s\S]*?)\n```/g)].find(m=>m[1].includes('window.SCORE'));
  assert.ok(schedule,'missing executable effects schedule');
  const template = fs.readFileSync(path.join(media,'soundtrack/templates/groove.js'),'utf8');
  const EVENTS = [[.5,'tap'],[1,'tap'],[2,'close']];
  const heard = [], clips = new Map([['tap',{}],['close',{}]]);
  const ctx = {window:{},DUR:3,BPM:90,EVENTS,clips,playEffect: (ac,hit,map)=>{
    assert.equal(map,clips);
    if (!map.has(hit.name)) throw Error('Missing effect');
    heard.push(hit.time);
  }};
  require('node:vm').runInNewContext(`${template}\n${schedule[1]}`,ctx,{timeout:1000});
  ctx.window.SCORE({currentTime:0});
  assert.deepEqual(heard,[.5,2]);
  assert.deepEqual(EVENTS,[[.5,'tap'],[1,'tap'],[2,'close']]);
  clips.delete('close');
  assert.throws(()=>ctx.window.SCORE({currentTime:0}),/missing/i);
});

test('illustration proof requires actual canvas width for portrait frame bounds', () => {
  const audit = exercise('illustration','checkFrame');
  const ground = new Uint8Array(1080*1350*4), art = ground.slice(); art[0]=255;
  assert.throws(()=>audit(1,art,ground,[]),/width/i);
  assert.doesNotThrow(()=>audit(2,art,ground,[[100,100,200,200]],1080));
  assert.throws(()=>audit(3,art,ground,[[1000,100,200,200]],1080),/clip.*3/i);
});

test('split frames use absolute event times and preserve all six edges in both directions', () => {
  const splitFrames=exercise('code','splitFrames'), countAt=exercise('code','countAt');
  const beats=[4,7,9,10.5,11.5,12];
  for (const [rate,bpm] of [[30,90],[24000/1001,87],[25,112]]) {
    assert.deepEqual([...splitFrames(rate,bpm)],beats.map(b=>Math.round(b*60*rate/bpm)));
  }
  for (const [i,f] of [...splitFrames(30,90)].entries()) {
    for (const delta of [-1,0,1,1,0,-1]) assert.equal(countAt(f+delta),2**(i+(delta>=0)));
  }
});

test('both canvas handoffs point to a runnable starter and the temporary pose shot draws the actor grid', {skip: !engine}, async t=>{
  const {put,file,film}=setup(t);
  const starter='runtime/media/javascript-animation/templates/starter.html';
  for (const name of ['code','canvas-characters']) {
    const text=guideText(name);
    for(const tag of [starter,'window.draw','window.FRAMES','window.FPS']) assert.ok(text.includes(tag),`${name}: ${tag}`);
  }
  const block=[...guideText('canvas-characters').matchAll(/```js\n([\s\S]*?)\n```/g)].find(m=>m[1].includes('function courier('));
  assert.ok(block && block[1].includes('function poseSheet('));
  const html=fs.readFileSync(path.resolve(media,'../..',starter),'utf8');
  const actor=html.replace('function world(t) {',`${block[1]}\nfunction world(t) { if (t===0) return poseSheet();`);
  put('actor.html',actor);
  const {chromium}=require(engine);
  const browser=await chromium.launch({channel:'chrome'});t.after(()=>browser.close());
  const page=await browser.newPage({offline:true});
  await page.goto(pathToFileURL(file('actor.html')).href+'?render');
  const proof=await page.evaluate(async()=>{
    await window.ready; await window.draw(0);
    const count=window.LAYOUT.filter(b=>b.id==='courier').length;
    const inside=window.LAYOUT.every(b=>b.x>=0 && b.y>=0 && b.x+b.w<=1920 && b.y+b.h<=1080);
    await window.draw(1);
    return [window.FRAMES,window.FPS,count,inside,window.LAYOUT.some(b=>b.id==='courier')];
  });
  assert.deepEqual(proof,[180,30,3,true,false]);
  ok(film('render','actor.html','poses','--stills','0'));
  assert.ok(fs.statSync(file('poses-0000.jpg')).size>1000);
});

test('illustrated explainer is an editable zero-asset film with repeatable shots and keyboard replay', {skip:!engine}, async t => {
  const browser = await require(engine).chromium.launch({channel:'chrome'});
  t.after(() => browser.close());
  const page = await browser.newPage({offline:true, reducedMotion:'reduce'});
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  const url = pathToFileURL(path.join(media, 'javascript-animation/templates/explainer.html')).href;
  for (const width of [320,1280]) {
    await page.setViewportSize({width, height:800});
    await page.goto(url + '?render');
    assert.equal(await page.evaluate(() => document.documentElement.scrollWidth), width);
    const result = await page.evaluate(() => {
      const canvas = document.querySelector('canvas');
      const snapshot = f => { window.draw(f); return canvas.toDataURL(); };
      const edges = [0,119,120,269,270,449,450,599];
      const images = edges.map(snapshot);
      window.draw(599);
      const bottom = canvas.getContext('2d').getImageData(452,469,56,18).data;
      for(let i=0;i<bottom.length;i+=4) {
        if (bottom[i] === 244 && bottom[i+1] === 180 && bottom[i+2] === 88) throw Error('Dough below bowl');
      }
      const repeatable = [...edges].reverse().every(f => snapshot(f) === images[edges.indexOf(f)]);
      return [window.FPS,window.FRAMES,new Set(images).size,repeatable,window.LAYOUT.every(b =>
        b.w > 0 && b.h > 0 && b.x >= 0 && b.x + b.w <= canvas.width && b.y >= 0 && b.y + b.h <= canvas.height)];
    });
    assert.deepEqual(result, [30,600,8,true,true]);
    const workshop = await page.evaluate(() => {
      const {BPM, SECTIONS, SHOTS, EVENTS} = window.STORYBOARD;
      const ctx = document.querySelector('canvas').getContext('2d');
      const height = f => { draw(f); return window.LAYOUT.find(b => b.id === 'dough').h - 8; };
      const sugars = f => {
        draw(f);
        const pixels = ctx.getImageData(350,175,260,105).data;
        let count = 0;
        for (let p=0; p<pixels.length; p+=4) {
          if (pixels[p]===196 && pixels[p+1]===82 && pixels[p+2]===51) count++;
        }
        return count;
      };
      return [BPM, SECTIONS, SHOTS.map(row => row.frame), EVENTS.every(e => Number.isInteger(e.beat * 2)),
        sugars(120) > sugars(210) && sugars(210) > sugars(269), height(450)/height(0), height(599)/height(450)];
    });
    assert.deepEqual(workshop, [120,[],[0,120,270,450],true,true,2,1]);
    await page.goto('about:blank');
    const template = fs.readFileSync(path.join(media,'javascript-animation/templates/explainer.html'),'utf8');
    await page.setContent(template.replace("[270,'", "[300,'"));
    const retimed = await page.evaluate(() => {
      const {SHOTS, EVENTS} = window.STORYBOARD;
      const height = f => { draw(f); return window.LAYOUT.find(b => b.id === 'dough').h - 8; };
      return [SHOTS.map(s => s.beat), EVENTS.map(e => e.beat), window.CUES, [299,300,375,450].map(height)];
    });
    assert.deepEqual(retimed, [[0,8,20,30],[0,8,20,30],[4,10,15],[64,64,96,128]]);
    await page.goto(url);
    await page.keyboard.press('Tab');
    await page.keyboard.press('Enter');
    assert.equal(await page.locator('button').innerText(),'Pause');
    await page.keyboard.press('Space');
    assert.equal(await page.locator('button').innerText(),'Play');
  }
  assert.deepEqual(errors, []);
});
