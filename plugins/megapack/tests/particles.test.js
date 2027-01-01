'use strict';
const test = require('node:test');
const assert = require('node:assert/strict');
const particles = () => import('../runtime/media/particle-system/examples/particles.mjs');

function stage() {
  const button = new EventTarget(), preference = new EventTarget();
  button.getBoundingClientRect = () => ({left: 120, top: 210, width: 80, height: 40});
  const calls = [], frames = new Map();
  let next = 0;
  const host = {
    matchMedia: () => preference,
    requestAnimationFrame(callback) { frames.set(++next, callback); return next; },
    cancelAnimationFrame(id) { frames.delete(id); },
  };
  const context = {
    save() {}, restore() {},
    setTransform(...args) { calls.push(['scale', ...args]); },
    clearRect() { calls.length = 0; },
    translate(...args) { calls.push(['move', ...args]); },
    rotate(radians) { calls.push(['rotate', radians]); },
    fillRect(...args) { calls.push(['rect', ...args, this.fillStyle, this.globalAlpha]); },
  };
  const canvas = {width: 600, height: 500, ownerDocument: {defaultView: host},
    getBoundingClientRect: () => ({left: 10, top: 20, width: 300, height: 250}),
    getContext(type) { assert.equal(type, '2d'); return context; }};
  return {button, canvas, preference, frames, calls,
    click() { button.dispatchEvent(new Event('click')); },
    advance(ms) {
      assert.equal(frames.size, 1);
      const [id, draw] = frames.entries().next().value;
      frames.delete(id); draw(ms);
    }};
}

test('activation uses button coordinates, rotates coloured strips and reproduces a seek exactly', async () => {
  const {wireBurst} = await particles();
  const s = stage();
  const burst = wireBurst(s.button, s.canvas, {seed: 5, count: 20});
  assert.equal(s.frames.size, 0);
  s.click(); s.click(); s.advance(1100);
  assert.deepEqual(s.calls.find(c => c[0] === 'move'), ['move', 150, 210]);
  assert.ok(s.calls.some(c => c[0] === 'scale' && c[1] === 2 && c[4] === 2));
  assert.equal(s.calls.filter(c => c[0] === 'rotate').length, 20);
  const strips = s.calls.filter(c => c[0] === 'rect');
  assert.ok(strips.every(([, , , w, h]) => w > h && h > 0));
  assert.ok(new Set(strips.map(c => c[5])).size > 1);
  s.advance(1350);
  const quarter = s.calls.slice();
  burst.seek(0.75); assert.notDeepEqual(s.calls, quarter);
  burst.seek(0.25); assert.deepEqual(s.calls, quarter);
  assert.equal(s.frames.size, 0);
  burst.dispose();
  const second = wireBurst(s.button, s.canvas, {seed: 6, count: 20});
  second.seek(0.25); assert.notDeepEqual(s.calls, quarter);
  second.dispose();
});

test('burst terminates, respects live reduction and detaches on disposal', async () => {
  const {wireBurst} = await particles();
  const s = stage(), burst = wireBurst(s.button, s.canvas);
  s.click(); s.advance(0); s.advance(8000);
  assert.equal(s.frames.size, 0);
  assert.ok(!s.calls.some(c => c[0] === 'rect'));
  s.click(); s.advance(10000);
  s.preference.matches = true; s.preference.dispatchEvent(new Event('change'));
  s.click(); assert.equal(s.frames.size, 0);
  assert.ok(!s.calls.some(c => c[0] === 'rect'));
  s.preference.matches = false;
  burst.play(); assert.equal(s.frames.size, 1);
  burst.dispose(); burst.dispose(); s.click(); burst.play();
  assert.equal(s.frames.size, 0);
});

function three() {
  class Owned { disposed = 0; dispose() { this.disposed++; } }
  return {
    BufferAttribute: class { constructor(array, itemSize) { Object.assign(this, {array, itemSize}); } },
    BufferGeometry: class extends Owned { attributes = {}; setAttribute(k, a) { this.attributes[k] = a; } },
    ShaderMaterial: class extends Owned { constructor(options) { super(); Object.assign(this, options); } },
    Points: class { constructor(geometry, material) { Object.assign(this, {geometry, material}); } },
    NormalBlending: 1, AdditiveBlending: 2,
  };
}

test('one seeded cloud, one material and one clock update for 50,000 flakes; no per-frame upload', async () => {
  const {createSnow} = await particles();
  const THREE = three(), objects = [];
  const scene = {add(object) { objects.push(object); }, remove(object) { assert.equal(objects.pop(), object); }};
  const snow = createSnow(THREE, scene, {seed: 0});
  assert.deepEqual(objects, [snow.points]);
  assert.ok(snow.points instanceof THREE.Points);
  const {geometry, material} = snow.points;
  const {position} = geometry.attributes;
  assert.equal(position.array.length, 50000 * 3);
  const data = position.array.slice();
  assert.ok(material instanceof THREE.ShaderMaterial);
  assert.equal(material.depthWrite, false); assert.equal(material.transparent, true);
  assert.equal(material.blending, THREE.NormalBlending);
  assert.match(material.fragmentShader, /#include <colorspace_fragment>/);
  snow.seek(7); snow.seek(1.5);
  assert.equal(material.uniforms.u_time.value, 1.5);
  assert.equal(geometry.attributes.position, position); assert.deepEqual(data, position.array);
  snow.dispose(); snow.dispose();
  assert.equal(objects.length, 0); assert.equal(material.disposed, 1); assert.equal(geometry.disposed, 1);
  for (const seed of [0, 123]) {
    const again = createSnow(THREE, scene, {seed, glow: true});
    const sample = again.points.geometry.attributes.position.array;
    if (seed === 0) assert.deepEqual(sample, data);
    else assert.notEqual(sample[0], data[0]);
    assert.equal(again.points.material.blending, THREE.AdditiveBlending);
    again.dispose();
  }
});
