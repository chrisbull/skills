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
