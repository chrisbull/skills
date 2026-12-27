const test = require('node:test');
const assert = require('node:assert/strict');
const path = require('node:path');
const fs = require('node:fs');
const os = require('node:os');
const {spawnSync} = require('node:child_process');
const {pathToFileURL} = require('node:url');
const root = path.resolve(__dirname, '../runtime/media');
const engine = process.env.MEGAPACK_TEST_PLAYWRIGHT;

function setup(t) {
  const cwd = fs.mkdtempSync(path.join(os.tmpdir(), 'media-path-'));
  t.after(() => fs.rmSync(cwd, {recursive: true, force: true}));
  return cwd;
}

test('explicit media dependency must be absolute, available, reviewed and selected before adjacent packages', t => {
  const cwd = setup(t);
  fs.copyFileSync(path.join(root, 'browser.mjs'), path.join(cwd, 'browser.mjs'));
  const script = `const {loadChromium}=await import(${JSON.stringify(pathToFileURL(path.join(cwd,'browser.mjs')).href)}); console.log((await loadChromium()).fixture)`;
  for (const folder of ['node_modules/playwright-core', 'reviewed/playwright-core']) {
    fs.mkdirSync(path.join(cwd, folder), {recursive: true});
    fs.writeFileSync(path.join(cwd, folder, 'index.js'), `require('node:fs').writeFileSync('loaded','1');module.exports={chromium:{fixture:'${folder}',launch(){}}}`);
  }
  const chosen = path.join(cwd, 'reviewed/playwright-core');
  const load = (pkg,trust='1') => spawnSync(process.execPath, ['--input-type=module', '-e', script], {
    cwd, encoding:'utf8', timeout:5000, env:{...process.env, MEGAPACK_TRUST_PAGE:trust, MEGAPACK_PLAYWRIGHT:pkg},
  });
  for (const pkg of ['reviewed/playwright-core', chosen + '/index.js', path.join(cwd, 'absent/playwright-core')]) {
    assert.notEqual(load(pkg).status, 0);
    assert.equal(fs.existsSync(path.join(cwd, 'loaded')), false);
  }
  assert.notEqual(load(chosen, '0').status, 0);
  assert.equal(fs.existsSync(path.join(cwd, 'loaded')), false);
  const ok = load(chosen);
  assert.equal(ok.status, 0, ok.stderr);
  assert.equal(ok.stdout.trim(), 'reviewed/playwright-core');
});

// A bare '-' may select the fd protocol on new FFmpeg builds. Exercise the actual
// restricted input, not a mock that accepts any stdin URL.
for (const [kit, output] of [['lower-thirds','title.mov'], ['javascript-animation','scene.mp4'], ['talking-head-b-roll','film.mp4']]) {
  test(`${kit} encodes all canvas frames from a restricted stdin pipe`, {skip: !engine}, t => {
    const cwd = setup(t);
    const call = (cmd, args, options = {}) => {
      const result = spawnSync(cmd, args, {cwd, timeout: 40000, encoding: 'utf8', ...options});
      assert.equal(result.status, 0, result.error?.message || result.stderr || result.stdout);
      return result.stdout;
    };
    fs.writeFileSync(path.join(cwd, 'sample.html'), `<!doctype html><canvas width="160" height="96"></canvas><script>
      const ctx = document.querySelector('canvas').getContext('2d');
      Object.assign(window, {W:160, H:96, FPS:10, FRAMES:10, VIDEO:'base.mp4', FACE:[0,0,20,20],
        SCENES:[{from:0,to:1,kind:'overlay'}], draw(f) {
          ctx.clearRect(0,0,160,96);
          if (f > 0 && f < 9) {ctx.fillStyle='#fff'; ctx.fillRect(16+f,60,48,16);}
        }});
    </script>`);
    if (kit === 'talking-head-b-roll') {
      call('ffmpeg', ['-v','error','-nostdin','-n','-f','lavfi','-i','color=blue:s=160x96:r=10:d=1','-c:v','libx264','base.mp4']);
    }
    call(process.execPath, [path.join(root,kit,'scripts/render.mjs'), 'sample.html', output], {
      env: {PATH:process.env.PATH, HOME:cwd, TMPDIR:cwd, MEGAPACK_TRUST_PAGE:'1', MEGAPACK_PLAYWRIGHT:engine},
    });
    const {streams} = JSON.parse(call('ffprobe', ['-v','error','-count_frames','-show_entries',
      'stream=width,height,nb_read_frames,r_frame_rate','-of','json',output]));
    assert.equal(streams.length, 1);
    const {width, height, nb_read_frames, r_frame_rate} = streams[0];
    assert.deepEqual([width, height, nb_read_frames, r_frame_rate], [160, 96, '10', '10/1']);
    const pixels = call('ffmpeg', ['-v','error','-nostdin','-i',output,'-pix_fmt','rgba','-f','rawvideo','pipe:1'],
      {encoding: 'buffer'});
    const stride = width * height * 4;
    assert.equal(pixels.length, 10 * stride);
    // The exposed background must return after the white panel disappears.
    const offset = frame => frame * stride + (64 * width + 32) * 4;
    const channel = kit === 'lower-thirds' ? 3 : 0;
    assert.ok(pixels[offset(0) + channel] < 20 && pixels[offset(9) + channel] < 20);
    assert.ok(pixels[offset(5) + channel] > 230);
  });
}

test('the installed-style seek script captures distinct requested times with external local Playwright', {skip:!engine}, t => {
  const cwd = setup(t);
  fs.writeFileSync(path.join(cwd, 'scene.html'), `<!doctype html><title>Approved sample</title><script>
    document.documentElement.style.background = new URLSearchParams(location.search).get('t')==='0' ? '#fff' : '#123';
    window.__ready=true;</script>`);
  const out = spawnSync(path.join(root,'scripts/seek-shot.sh'), ['scene.html','0','1.5'], {
    cwd, timeout:30000, encoding:'utf8', env:{...process.env, MEGAPACK_TRUST_PAGE:'1', MEGAPACK_PLAYWRIGHT:engine},
  });
  assert.equal(out.status, 0, out.stderr);
  const frames = ['0','1.5'].map(t => fs.readFileSync(path.join(cwd, `frame-${t}.png`)));
  assert.ok(frames.every(f => f.readUInt32BE(0)===0x89504e47 && f.length>100));
  assert.equal(frames[0].equals(frames[1]), false);
});
