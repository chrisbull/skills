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
  assert.doesNotThrow(() => audit(11, art, bg, boxes));
  assert.throws(() => audit(12, bg, bg, boxes), /blank.*12/i);
  assert.throws(() => audit(13, art, bg, [[0,0,2,1],boxes[1]]), /overlap.*13/i);
  assert.throws(() => audit(14, art, bg.slice(0,4), boxes), /pixels/i);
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
