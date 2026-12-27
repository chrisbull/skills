const test = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');

const guide = fs.readFileSync(path.join(__dirname, '../collections/webmotion/webgl.md'), 'utf8');
function example(marker, language = 'js') {
  const blocks = [...guide.matchAll(/^```(js|glsl)\n([\s\S]*?)^```$/gm)]
    .filter(([, lang, code]) => lang === language && code.includes(marker));
  assert.equal(blocks.length, 1, `expected one example containing ${marker}`);
  return blocks[0][2];
}
function recipe(name, prelude = '') {
  return vm.runInNewContext(`${prelude}\n${example(`function ${name}(`)}\n${name}`, {}, {timeout: 1000});
}

test('seeking exact video frames never loses a tick and never rounds a partial tick up', () => {
  const replay = recipe('replay');
  const at = seconds => replay(7, seconds, () => ({ticks: 0}), (state, dt, i) => {
    assert.equal(i, state.ticks++);
    assert.equal(dt, 1 / 60);
  }).ticks;
  for (const frame of [0, 1, 123, 245, 246, 507, 3599, 3600]) {
    assert.equal(at(frame / 60), frame);
    if (frame) assert.equal(at(frame / 60 - 1e-10), frame - 1);
  }
  for (const time of [-1, 61, NaN, Infinity]) assert.throws(() => at(time), /time/);
});

test('one grid pass draws each link once, restores opacity and exposes dense-cell cost', () => {
  const drawLinks = recipe('drawLinks');
  const strokes = [];
  const ctx = {globalAlpha: .8, save() { this.old = this.globalAlpha; }, restore() { this.globalAlpha = this.old; },
    beginPath() {}, moveTo(x, y) { this.start = [x, y]; }, lineTo(x, y) { this.end = [x, y]; },
    stroke() { strokes.push([...this.start, ...this.end, this.globalAlpha]); }};
  // Adjacent cells across both positive and negative boundaries, plus a pair at exactly the radius.
  const nodes = Array.from({length: 2000}, (_, i) => ({x: 119 + (i % 50) * 200, y: Math.floor(i / 50) * 200}));
  nodes[1].x = 179; nodes[2].x = -1; nodes[3].x = -61;
  const {tested, drawn} = drawLinks(ctx, nodes, 120);
  assert.ok(tested >= drawn && tested < 2000 * 8, `tested ${tested} of 1,999,000 possible pairs`);
  assert.equal(drawn, 2);
  assert.deepEqual(strokes, [[119, 0, 179, 0, .5], [-1, 0, -61, 0, .5]]);
  assert.equal(ctx.globalAlpha, .8);
  const dense = drawLinks(ctx, Array(300).fill({x: 0, y: 0}), 120);
  assert.equal(dense.tested, 44850); assert.equal(dense.drawn, 44850);
  assert.throws(() => drawLinks(ctx, [{x: NaN, y: 0}], 120), /cell/);
  assert.equal(ctx.globalAlpha, .8);
});

test('the inline cloud supplies seeded attributes, both shader stages and an absolute time uniform', () => {
  const addSnow = recipe('addSnow', example('function replay('));
  const freed = [];
  const THREE = {AdditiveBlending: 2, NormalBlending: 1,
    BufferGeometry: class { setAttribute(name, data) { this[name] = data; } dispose() { freed.push('geometry'); } },
    BufferAttribute: class { constructor(array, size) { this.array = array; this.itemSize = size; } },
    ShaderMaterial: class { constructor(spec) { Object.assign(this, spec); } dispose() { freed.push('material'); } },
    Points: class { constructor(geometry, material) { Object.assign(this, {geometry, material}); } }};
  const children = new Set();
  const scene = {add: x => children.add(x), remove: x => children.delete(x)};
  function cloud(seed, glow) {
    const snow = addSnow(THREE, scene, seed, glow);
    assert.equal(children.size, 1);
    const [points] = children;
    assert.ok(points instanceof THREE.Points);
    const {material, geometry: {position}} = points;
    assert.ok(material instanceof THREE.ShaderMaterial);
    assert.equal(position.itemSize, 3); assert.equal(position.array.length, 50000 * 3);
    assert.ok(position.array.every(Number.isFinite));
    assert.equal(material.transparent, true); assert.equal(material.depthWrite, false);
    assert.equal(material.blending, glow ? THREE.AdditiveBlending : THREE.NormalBlending);
    assert.match(material.vertexShader, /gl_PointSize/); assert.match(material.fragmentShader, /gl_PointCoord/);
    for (const t of [.25, 9, .25]) { snow.seek(t); assert.equal(material.uniforms.u_time.value, t); }
    assert.throws(() => snow.seek(NaN), /time/);
    snow.dispose(); assert.equal(children.size, 0);
    return position.array;
  }
  const first = cloud(0, true);
  assert.deepEqual(cloud(0, false), first); assert.notDeepEqual(cloud(9, true), first);
  assert.deepEqual(freed, Array(3).fill(['geometry', 'material']).flat());
});

test('one delta per frame drives the mixer with Timer, timestamps or a borrowed legacy clock', () => {
  const runLoop = recipe('runLoop');
  for (const mode of ['timer', 'timestamp', 'legacy']) {
    let callback, updates = 0, reads = 0, disposed = 0;
    class Timer {
      update(ms) { this.dt = (ms - this.last) / 1000; this.last = ms; updates++; }
      getDelta() { reads++; return this.dt; }
      dispose() { disposed++; }
    }
    const renderer = {setAnimationLoop(fn) { callback = fn; }};
    const clock = mode === 'legacy' ? {getDelta() { reads++; return .03; }} : undefined;
    const deltas = [];
    const stop = runLoop(mode === 'timestamp' ? {} : {Timer}, renderer, dt => deltas.push(dt), clock);
    for (const ms of [5000, 5016, 5036, 9200]) callback(ms);
    assert.deepEqual(deltas, mode === 'legacy' ? [0, .03, .03, .03] : [0, .016, .02, .05]);
    assert.equal(updates, mode === 'timer' ? 4 : 0); assert.equal(reads, mode === 'timestamp' ? 0 : 4);
    stop(); assert.equal(callback, null); assert.equal(disposed, mode === 'timer' ? 1 : 0);
  }
});

test('report generated shader lines and link failures without leaving a renderer hook installed', () => {
  const diagnoseDraw = recipe('diagnoseDraw');
  const previous = {checkShaderErrors: false, onShaderError() { throw Error('previous hook'); }};
  const renderer = {debug: {...previous}};
  const gl = {COMPILE_STATUS: 1, LINK_STATUS: 2, getShaderParameter: s => s.ok, getProgramParameter: p => p.ok,
    getShaderInfoLog: s => s.log, getProgramInfoLog: p => p.log, getShaderSource: s => s.code};
  const ok = {ok: true, log: 'warning'};
  const broken = {ok: false, log: 'ERROR: 0:2: syntax', code: 'prefix\nbad_line;'};
  let finished = false;
  assert.throws(() => diagnoseDraw(renderer, () => {
    assert.equal(renderer.debug.checkShaderErrors, true);
    renderer.debug.onShaderError(gl, {ok: false, log: 'link mismatch'}, ok, broken);
    finished = true;
  }), /fragment.*syntax[\s\S]*bad_line[\s\S]*link mismatch/);
  assert.ok(finished, 'report after the renderer finishes handling the GL error');
  assert.deepEqual(renderer.debug, previous);
  assert.throws(() => diagnoseDraw(renderer, () => { throw Error('other failure'); }), /other failure/);
  assert.deepEqual(renderer.debug, previous);
  diagnoseDraw(renderer, () => renderer.debug.onShaderError(gl, ok, ok, ok));
  assert.deepEqual(renderer.debug, previous);
});

const playwright = process.env.MEGAPACK_TEST_PLAYWRIGHT;
test('offline Chrome: repeatable narrow/wide burst, reduced motion and real GLSL failure controls',
  {skip: !playwright && 'requires approved local Playwright and Chrome'}, async t => {
    assert.ok(path.isAbsolute(playwright) && ['playwright', 'playwright-core'].includes(path.basename(playwright)));
    const browser = await require(playwright).chromium.launch({channel: 'chrome'});
    t.after(() => browser.close());
    const page = await browser.newPage({offline: true, serviceWorkers: 'block', reducedMotion: 'no-preference'});
    await page.setContent(`<style>body{margin:0}canvas{position:absolute;inset:0;pointer-events:none}
      button{position:absolute;top:60%;left:50%;transform:translate(-50%,-50%)}</style>
      <button>Celebrate</button><canvas aria-hidden="true"></canvas>`);
    await page.addScriptTag({content: example('function mountBurst(')});
    for (const width of [320, 1280]) {
      await page.setViewportSize({width, height: 540});
      const {blank, moving, stable} = await page.evaluate(() => {
        // A new backing context per size exercises the first read as well as repeated captures.
        const canvas = document.createElement('canvas'); canvas.width = innerWidth; canvas.height = innerHeight;
        canvas.setAttribute('aria-hidden', 'true'); document.querySelector('canvas').replaceWith(canvas);
        window.burst = mountBurst(document.querySelector('button'), canvas, 12, true);
        const ctx = canvas.getContext('2d');
        const at = t => { burst.seek(t); return ctx.getImageData(0, 0, canvas.width, canvas.height).data; };
        const peak = at(.25), later = at(.5), again = at(.25);
        const moving = peak.some(Boolean) && later.some(Boolean) && peak.some((v, i) => v !== later[i]);
        const stable = peak.every((v, i) => v === again[i]);
        burst.seek(3); return {blank: canvas.toDataURL(), moving, stable};
      });
      assert.ok(moving, 'burst must draw and move');
      assert.ok(stable, 'backward seek must reproduce every pixel after repeated canvas readback');
      await page.getByRole('button').press('Enter');
      await page.waitForFunction(empty => document.querySelector('canvas').toDataURL() !== empty, blank);
      await page.emulateMedia({reducedMotion: 'reduce'});
      await page.getByRole('button').press('Enter');
      assert.ok(await page.evaluate(empty => {
        burst.seek(.25); return document.querySelector('canvas').toDataURL() === empty;
      }, blank));
      await page.evaluate(() => burst.dispose());
      await page.emulateMedia({reducedMotion: 'no-preference'});
    }
    await t.test('a 0.8 DPR burst clears the lower right without changing the caller transform', async () => {
      const scaled = await browser.newPage({offline: true, serviceWorkers: 'block', reducedMotion: 'no-preference',
        viewport: {width: 640, height: 500}, deviceScaleFactor: .8});
      await scaled.setContent(`<button style="position:fixed;right:8px;bottom:8px">Celebrate</button>
        <canvas style="position:fixed;inset:0;width:100%;height:100%;pointer-events:none"></canvas>`);
      await scaled.addScriptTag({content: example('function mountBurst(')});
      const {dpr, ...checks} = await scaled.evaluate(() => {
        const canvas = document.querySelector('canvas'), dpr = devicePixelRatio;
        canvas.width = Math.round(innerWidth * dpr); canvas.height = Math.round(innerHeight * dpr);
        const burst = mountBurst(document.querySelector('button'), canvas, 12, true);
        const ctx = canvas.getContext('2d'); ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
        const initial = ctx.getTransform().toString();
        const pixels = () => ctx.getImageData(0, 0, canvas.width, canvas.height).data;
        const at = t => { burst.seek(t); return pixels(); };
        const first = at(.25), later = at(.5), replay = at(.25);
        const corner = first.some((v, i) => v && i % 4 === 3 && (i >> 2) % canvas.width > .8 * canvas.width &&
          (i >> 2) > .8 * canvas.width * canvas.height);
        const preserved = ctx.getTransform().toString() === initial;
        burst.dispose();
        return {dpr, corner, moved: first.some((v, i) => v !== later[i]), stable: first.every((v, i) => v === replay[i]),
          transparent: !pixels().some(Boolean), restored: preserved && ctx.getTransform().toString() === initial};
      });
      await scaled.close();
      assert.ok(Math.abs(dpr - .8) < 1e-5);
      assert.deepEqual(checks, {corner: true, moved: true, stable: true, transparent: true, restored: true});
    });
    await page.addScriptTag({content: example('function checkProgram(')});
    const result = await page.evaluate(({guards, dissolve}) => {
      const canvas = document.createElement('canvas'); canvas.width = canvas.height = 1;
      const gl = canvas.getContext('webgl2', {antialias: false});
      function stage(type, src) {
        const shader = gl.createShader(type); gl.shaderSource(shader, '#version 300 es\n' + src);
        gl.compileShader(shader); return shader;
      }
      function program(shader) {
        const vert = stage(gl.VERTEX_SHADER, `out vec2 vUv;
          void main(){vUv=vec2(.5);gl_Position=vec4(0,0,0,1);gl_PointSize=1.;}`);
        const frag = stage(gl.FRAGMENT_SHADER, shader);
        const prog = gl.createProgram(); gl.attachShader(prog, vert); gl.attachShader(prog, frag);
        gl.linkProgram(prog); checkProgram(gl, vert, frag, prog); gl.useProgram(prog); return prog;
      }
      let error;
      try { program('void main(){ notValid; }'); } catch (e) { error = e.message; }
      const prog = program(`precision highp float; out vec4 color; uniform float x; ${guards}
        void main(){vec2 v=safeLight(x,x);bool bad=any(isnan(v))||any(isinf(v));
          color=bad?vec4(1,0,1,1):vec4(v.x,1.,step(v.y,-9.2),1.);}`);
      function read(program, name, value) {
        gl.uniform1f(gl.getUniformLocation(program, name), value); gl.drawArrays(gl.POINTS, 0, 1);
        const pixel = new Uint8Array(4); gl.readPixels(0, 0, 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, pixel);
        return [...pixel];
      }
      const pixels = [-1, 0, 1].map(x => read(prog, 'x', x));
      // Probe linear blend weights before Three's display transform, not encoded photo colours.
      const blend = program(`precision highp float; out vec4 color;
        #define gl_FragColor color
        #define texture2D texture
        #define varying in
        ${dissolve.replace('#include <colorspace_fragment>', '')}`);
      for (const [unit, name, red] of [[0, 'u_from', 0], [1, 'u_to', 255], [2, 'u_noise', 128]]) {
        gl.activeTexture(gl.TEXTURE0 + unit); gl.bindTexture(gl.TEXTURE_2D, gl.createTexture());
        gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.NEAREST);
        gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([red, 0, 0, 255]));
        gl.uniform1i(gl.getUniformLocation(blend, name), unit);
      }
      const sample = p => read(blend, 'u_progress', p)[0];
      const ramp = Array.from({length: 33}, (_, i) => .45 + .1*i/32);
      const levels = values => new Set(values.map(sample)).size;
      return {error, pixels, ends: [sample(0), sample(1)], smooth: levels(ramp),
        banded: levels(ramp.map(p => Math.round(p * 16) / 16))};
    }, {guards: example('vec2 safeLight(', 'glsl'), dissolve: example('vec4 dissolve(', 'glsl')});
    assert.match(result.error, /fragment.*ERROR/i);
    assert.deepEqual(result.pixels, [[0, 255, 255, 255], [0, 255, 255, 255], [255, 255, 0, 255]]);
    assert.deepEqual(result.ends, [0, 255]);
    assert.ok(result.smooth > 20 && result.banded <= 3, 'a quantized drive should visibly collapse the feather');
  });
