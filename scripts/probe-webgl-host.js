// Explicit, local QA only: node scripts/probe-webgl-host.js. Supply trusted absolute
// MEGAPACK_TEST_PLUGIN, MEGAPACK_TEST_THREE and MEGAPACK_TEST_PLAYWRIGHT package roots.
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');

function root(key) {
  const name = `MEGAPACK_TEST_${key}`, dir = process.env[name];
  assert(dir && path.isAbsolute(dir), `Set ${name} to a trusted absolute directory`);
  return fs.realpathSync(dir);
}
const read = (dir, file) => fs.readFileSync(path.join(dir, file), 'utf8');

// Run the guide's modules in Chrome, never in Node. Expose bindings after the initial reset().
function fixture(guide) {
  const blocks = [...guide.matchAll(/^```js\n([\s\S]*?)^```$/gm)].map(m => m[1]);
  function example(marker) {
    const hits = blocks.filter(s => s.includes(marker));
    assert.equal(hits.length, 1, `Expected one example containing ${marker}`);
    return hits[0];
  }
  return `${example('function reset()')}
    ${example('function checkProgram(')}
    function cloud() {
      ${example('function seeded(')}
      ${example('function addSnow(')}
      ${example('const snow = addSnow(')}
      return {scene, snow, draw};
    }
    window.host = {THREE, renderer, canvas, uniforms, scene, material, reduce, dispose,
      diagnoseDraw, cloud, field(t) { seconds = t; draw(); }};`;
}

function inspect() {
  const {THREE, renderer, canvas, uniforms, scene, material, reduce, dispose, diagnoseDraw, cloud, field} = window.host;
  const gl = renderer.getContext(), {width: w, height: h} = canvas, info = renderer.info;
  function check(ok, message) { if (!ok) throw new Error(message); }
  check(!navigator.onLine && gl instanceof WebGL2RenderingContext, 'expected offline WebGL2');
  check(renderer.outputColorSpace === THREE.SRGBColorSpace && uniforms.u_time.value === 0, 'expected pinned sRGB draw');
  check(canvas.clientWidth === innerWidth && canvas.clientHeight === innerHeight &&
    w === gl.drawingBufferWidth && h === gl.drawingBufferHeight, 'canvas size');

  // Read the default framebuffer synchronously, before Chrome can clear it for presentation.
  function frame(draw, time, points = 0) {
    diagnoseDraw(renderer, () => draw(time));
    const program = gl.getParameter(gl.CURRENT_PROGRAM);
    check(program && gl.getProgramParameter(program, gl.LINK_STATUS), 'program did not link');
    check(info.render.calls === 1 && info.render.points === points, 'unexpected draw count');
    const rgba = new Uint8Array(w * h * 4);
    gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
    check(gl.getError() === gl.NO_ERROR && !gl.isContextLost(), 'GL readback failed');
    return rgba;
  }
  function sequence(draw, t, next, points) {
    const a = frame(draw, t, points), b = frame(draw, next, points), replay = frame(draw, t, points);
    let changed = 0, lit = 0;
    for (let i = 0; i < a.length; i += 4) {
      if (a[i] || a[i+1] || a[i+2]) lit++;
      if (a[i] !== b[i] || a[i+1] !== b[i+1] || a[i+2] !== b[i+2]) changed++;
    }
    check(a.every((byte, i) => byte === replay[i]), 'repeated time changed pixels');
    check(lit > 100 && changed > 100, 'blank or static field');
    const center = 4 * (Math.floor(h / 2) * w + Math.floor(w / 2));
    return {lit, changed, center: [...a.slice(center, center + 4)]};
  }
  const ridge = sequence(field, 0, 1);
  // At t=0 near p=(0,0), linear (~.750,.297,.025) encodes once to sRGB.
  // Allow pixel-center offsets at both DPRs and small driver rounding differences.
  check(ridge.lit === w * h && [225, 148, 44, 255].every((v, i) => Math.abs(v - ridge.center[i]) <= 3),
    `unexpected sRGB field: ${JSON.stringify(ridge)}`);
  const flakes = cloud(), snow = sequence(flakes.draw, .25, .5, 50000);
  flakes.snow.dispose();
  check(!flakes.scene.children.length && info.memory.geometries === 1, 'snow not released');

  // A linked black draw must overwrite a nonblack clear; a syntax error must fail in the guide hook.
  renderer.setClearColor(0x00ff00);
  material.fragmentShader = 'void main(){gl_FragColor=vec4(0.,0.,0.,1.);}';
  material.needsUpdate = true;
  check(frame(field, 0).every((byte, i) => byte === (i % 4 === 3 ? 255 : 0)), 'not opaque black');
  material.fragmentShader = 'void main(){gl_FragColor=vec4(1. + );}';
  material.needsUpdate = true;
  let error = '';
  try { frame(field, 0); } catch (e) { error = e.message; }
  check(/^fragment:/m.test(error) && /^link:/m.test(error), 'missing compile/link diagnostics');

  const last = info.render.frame, release = renderer.dispose.bind(renderer);
  let releases = 0;
  renderer.dispose = () => { release(); releases++; };
  dispose();
  window.dispatchEvent(new Event('resize'));
  reduce.dispatchEvent(new Event('change'));
  check(releases === 1 && info.render.frame === last && !scene.children.length &&
    !info.memory.geometries && !info.programs.length, 'dispose left resources or listeners');
  return {revision: THREE.REVISION, buffer: [w, h], ridge, snow, controls: ['linked black', 'fragment + link failure'], disposed: true};
}

async function main() {
  const plugin = root('PLUGIN'), three = root('THREE'), pw = root('PLAYWRIGHT');
  const engine = JSON.parse(read(pw, 'package.json')), library = JSON.parse(read(three, 'package.json'));
  assert(['playwright', 'playwright-core'].includes(engine.name) && library.name === 'three', 'wrong test packages');
  const origin = 'https://probe.invalid';
  const files = new Map([
    ['/?t=0', `<!doctype html><style>body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
      <script type="importmap">{"imports":{"three":"/three.module.js"}}</script>
      <canvas></canvas><script type="module" src="/scene.js"></script>`],
    ['/scene.js', fixture(read(plugin, 'collections/webmotion/webgl.md'))],
    ['/three.module.js', read(three, 'build/three.module.js')],
    ['/three.core.js', read(three, 'build/three.core.js')],
  ]);
  const browser = await require(pw).chromium.launch({channel: 'chrome', chromiumSandbox: true,
    args: ['--host-resolver-rules=MAP * ~NOTFOUND'],
    // Remove Playwright defaults; never opt into unsafe software WebGL or disable the sandbox.
    ignoreDefaultArgs: ['--enable-unsafe-swiftshader', '--unsafely-disable-devtools-self-xss-warnings',
      '--disable-client-side-phishing-detection', '--disable-ipc-flooding-protection', '--disable-popup-blocking']});
  try {
    console.log(`Chrome ${browser.version()}, Three.js ${library.version}, ${engine.name} ${engine.version}`);
    for (const dpr of [1, 3]) for (const width of [320, 1280]) {
      const page = await browser.newPage({offline: true, serviceWorkers: 'block', acceptDownloads: false,
        deviceScaleFactor: dpr, viewport: {width: 640, height: 360}});
      const errors = [];
      page.on('pageerror', e => errors.push(e.message));
      await page.context().route('**/*', route => {
        const url = new URL(route.request().url()), key = url.pathname + url.search;
        if (url.origin !== origin || !files.has(key)) { errors.push('unexpected request'); return route.abort(); }
        return route.fulfill({body: files.get(key), contentType: key.endsWith('.js') ? 'text/javascript' : 'text/html'});
      });
      await page.goto(`${origin}/?t=0`);
      assert.deepEqual(errors, []);
      const ratio = Math.min(2, dpr);
      assert.deepEqual(await page.evaluate(() => [window.__ready, devicePixelRatio, host.canvas.width, host.canvas.height]),
        [true, dpr, 640 * ratio, 360 * ratio]);
      await page.setViewportSize({width, height: 540});
      await page.waitForFunction(([w, h]) => {
        const size = host.uniforms.u_resolution.value;
        return size.x === w && size.y === h && host.renderer.info.render.frame > 1;
      }, [width * ratio, 540 * ratio], {timeout: 5000});
      const result = await page.evaluate(inspect);
      assert.deepEqual(result.buffer, [width * ratio, 540 * ratio]);
      assert.deepEqual(errors, []);
      console.log(JSON.stringify({width, dpr, ...result}));
      await page.close();
    }
  } finally { await browser.close(); }
}

if (require.main === module) main().catch(error => { console.error(error); process.exitCode = 1; });
