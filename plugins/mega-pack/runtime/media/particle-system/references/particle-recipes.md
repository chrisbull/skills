<!-- Changed from iart-ai/webgl-animation-skills@e4430a8 (MIT) -->

# Particle Recipes

Choose a recipe to integrate with the canvas setup or an existing Three.js scene. Use only trusted local dependencies. For repeatable seeking, replace random calls with a seeded generator, pass the same generator to the noise constructor, and simulate fixed steps from the start to the requested frame. For a frozen frame, do not start the live animation loop.

## Canvas boilerplate

Choose **one** pair of update/render functions from below and wire it to `start` after initialization. This canvas uses backing-store pixels throughout; convert pointer coordinates accordingly. The still-frame replay method in `webmotion:particle-system` is a separate path, not another live driver.

```js
const canvas = document.querySelector('canvas');
const ctx = canvas.getContext('2d');
let W, H, DPR = Math.min(devicePixelRatio, 2);
function resize() {
  DPR = Math.min(devicePixelRatio, 2);
  W = canvas.width = Math.round(innerWidth * DPR);
  H = canvas.height = Math.round(innerHeight * DPR);
  canvas.style.width = innerWidth + 'px';
  canvas.style.height = innerHeight + 'px';
}
resize(); addEventListener('resize', resize);

function start(update, render, trails = false) {
  let previous, id, elapsed = 0;
  function frame(now) {
    const dt = previous === undefined ? 0 : Math.min(.05, (now-previous)/1000);
    previous = now;
    elapsed += dt;
    update(dt, elapsed);
    if (!trails) ctx.clearRect(0, 0, W, H);
    render();
    id = requestAnimationFrame(frame);
  }
  id = requestAnimationFrame(frame);
  return () => { cancelAnimationFrame(id); removeEventListener('resize', resize); };
}
// After the chosen setup: const stop = start(updateSnow, renderSnow);
// Or use start(updateFlow, renderFlow, true) to preserve trails.
```

Call `stop()` when leaving, remove any additional event handlers, and don't start the live driver for a reduced-motion still. When resizing across displays rescale particle state or respawn with the new dimensions; rebuild cached DPR-dependent values.

## Confetti burst

```js
let confetti = [];
function fireConfetti(x, y, n = 150) {
  for (let i = 0; i < n; i++) {
    const a = Math.random() * Math.PI * 2;
    const s = (200 + Math.random() * 400) * DPR;
    confetti.push({
      x, y,
      vx: Math.cos(a) * s,
      vy: Math.sin(a) * s - 250 * DPR,               // initial upward bias
      w: (6 + Math.random() * 6) * DPR,
      h: (3 + Math.random() * 4) * DPR,
      rot: Math.random() * Math.PI * 2,
      vr: (Math.random() - 0.5) * 12,
      color: `hsl(${Math.random() * 360}, 90%, 60%)`,
      life: 1,
    });
  }
}
function updateConfetti(dt) {
  const G = 900 * DPR;
  for (const p of confetti) {
    p.vy += G * dt;
    const drag = Math.exp(-0.6 * dt);
    p.vx *= drag; p.vy *= drag;
    p.x += p.vx * dt; p.y += p.vy * dt;
    p.rot += p.vr * dt;
    p.life -= dt * 0.35;
  }
  confetti = confetti.filter(p => p.life > 0 && p.y < H + 50);
}
function renderConfetti() {
  for (const p of confetti) {
    ctx.save();
    ctx.translate(p.x, p.y); ctx.rotate(p.rot);
    ctx.globalAlpha = Math.min(1, p.life * 2);
    ctx.fillStyle = p.color;
    ctx.fillRect(-p.w / 2, -p.h / 2, p.w, p.h * Math.abs(Math.cos(p.rot))); // flutter
    ctx.restore();
  }
  ctx.globalAlpha = 1;
}
```
The `Math.abs(Math.cos(p.rot))` height squash simulates a flat sheet flipping edge-on — the detail that makes confetti read as paper, not squares.

## Snow

```js
const snow = Array.from({ length: 400 }, () => spawnFlake(true));
function spawnFlake(anywhere) {
  const depth = Math.random();                        // 0 far .. 1 near
  return {
    x: Math.random() * W,
    y: anywhere ? Math.random() * H : -10,
    r: (1 + depth * 3) * DPR,                          // near flakes bigger
    vy: (20 + depth * 50) * DPR,                       // and faster
    sway: Math.random() * Math.PI * 2,
    swaySpeed: 0.5 + Math.random(),
    swayAmp: (10 + depth * 30) * DPR,
    alpha: 0.4 + depth * 0.6,
  };
}
function updateSnow(dt, t) {
  for (const f of snow) {
    f.y += f.vy * dt;
    f.x += Math.cos(t * f.swaySpeed + f.sway) * f.swayAmp * dt;
    if (f.y > H + 10) Object.assign(f, spawnFlake(false));
  }
}
function renderSnow() {
  ctx.fillStyle = '#fff';
  for (const f of snow) {
    ctx.globalAlpha = f.alpha;
    ctx.beginPath(); ctx.arc(f.x, f.y, f.r, 0, 6.28318); ctx.fill();
  }
  ctx.globalAlpha = 1;
}
```
Depth-varied size/speed/alpha creates a parallax illusion of a 3D snowfall from a 2D system.

## Smoke

```js
let smoke = [];
function emitSmoke(x, y) {
  smoke.push({
    x: x + (Math.random() - 0.5) * 20 * DPR, y,
    vx: (Math.random() - 0.5) * 20 * DPR,
    vy: -(30 + Math.random() * 30) * DPR,
    size: (10 + Math.random() * 10) * DPR,
    growth: (30 + Math.random() * 30) * DPR,
    life: 1, maxLife: 1 + Math.random(),
  });
}
function updateSmoke(dt) {
  for (const s of smoke) {
    s.vx *= Math.exp(-1.2*dt); s.vy *= Math.exp(-.6*dt);
    s.x += s.vx * dt; s.y += s.vy * dt;
    s.size += s.growth * dt;                           // expand as it rises
    s.life -= dt / s.maxLife;
  }
  smoke = smoke.filter(s => s.life > 0);
}
function renderSmoke() {
  ctx.globalCompositeOperation = 'lighter';           // or 'source-over' for dark smoke
  for (const s of smoke) {
    const a = s.life * 0.15;
    const g = ctx.createRadialGradient(s.x, s.y, 0, s.x, s.y, s.size);
    g.addColorStop(0, `rgba(200,200,200,${a})`);
    g.addColorStop(1, 'rgba(200,200,200,0)');
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(s.x, s.y, s.size, 0, 6.28318); ctx.fill();
  }
  ctx.globalCompositeOperation = 'source-over';
}
let credit = 0;
function plume(dt) {
  credit += 90 * dt;
  while (credit >= 1) { emitSmoke(W/2, H-20); credit--; }
  updateSmoke(dt);
}
// start(plume, renderSmoke)
```
Soft radial gradients that grow + fade are the core of smoke/fog/dust. Emit small puffs per second, carrying the fractional remainder across frames.

## Mouse attraction / repulsion

```js
const mouse = { x: W / 2, y: H / 2, active: false };
function aim(e) {
  const rect = canvas.getBoundingClientRect();
  if (!rect.width || !rect.height) return;
  mouse.x = (e.clientX-rect.left)*W/rect.width;
  mouse.y = (e.clientY-rect.top)*H/rect.height;
  mouse.active = true;
}
function resetMouse() { mouse.active = false; }
const pointer = new AbortController();
canvas.addEventListener('pointermove', aim, {signal:pointer.signal});
for (const type of ['pointerleave','pointercancel']) {
  canvas.addEventListener(type, resetMouse, {signal:pointer.signal});
}
// On teardown: pointer.abort(); resetMouse();
function applyMouse(p, dt, strength = 1) {
  if (!mouse.active) return;
  const dx = mouse.x - p.x, dy = mouse.y - p.y;
  const d2 = dx*dx + dy*dy + 400;
  const f = strength * 40000 / d2;                    // negative strength = repel
  p.vx += (dx / Math.sqrt(d2)) * f * dt;
  p.vy += (dy / Math.sqrt(d2)) * f * dt;
}
```

## Flow field with simplex noise

```js
import { createNoise3D } from 'simplex-noise';
const noise3D = createNoise3D();
const SCALE = 0.0015, SPEED = 90 * DPR;

const flow = Array.from({ length: 1500 }, () => ({
  x: Math.random() * W, y: Math.random() * H,
  px: 0, py: 0, hue: Math.random() * 60 + 180,
}));

function updateFlow(dt, t) {
  for (const p of flow) {
    p.px = p.x; p.py = p.y;
    const angle = noise3D(p.x * SCALE, p.y * SCALE, t * 0.1) * Math.PI * 2;
    p.x += Math.cos(angle) * SPEED * dt;
    p.y += Math.sin(angle) * SPEED * dt;
    if (p.x < 0 || p.x > W || p.y < 0 || p.y > H) {   // wrap/respawn
      p.x = Math.random() * W; p.y = Math.random() * H;
      p.px = p.x; p.py = p.y;
    }
  }
}
function renderFlow() {
  ctx.fillStyle = 'rgba(0,0,0,0.04)';                  // trail fade instead of clearRect
  ctx.fillRect(0, 0, W, H);
  ctx.lineWidth = 1.2 * DPR;
  for (const p of flow) {
    ctx.strokeStyle = `hsla(${p.hue}, 70%, 60%, 0.6)`;
    ctx.beginPath(); ctx.moveTo(p.px, p.py); ctx.lineTo(p.x, p.y); ctx.stroke();
  }
}
```
Drawing line segments from previous to current position (instead of dots) plus a translucent fill-over-clear leaves silky trails that reveal the field structure.

### Curl noise variant (divergence-free, fluid)

```js
const noise2D = createNoise3D();  // reuse with fixed z, or createNoise2D
function curlVel(x, y, t, eps = 1.0) {
  const n1 = noise2D(x * SCALE, (y + eps) * SCALE, t);
  const n2 = noise2D(x * SCALE, (y - eps) * SCALE, t);
  const n3 = noise2D((x + eps) * SCALE, y * SCALE, t);
  const n4 = noise2D((x - eps) * SCALE, y * SCALE, t);
  return [(n1 - n2) / (2 * eps), -(n3 - n4) / (2 * eps)];
}
// usage: const [cx, cy] = curlVel(p.x, p.y, t); p.x += cx * SPEED * dt; p.y += cy * SPEED * dt;
```
The exact curl of a smooth potential has zero divergence. Step size, interpolation, clipping and respawn can still create clusters. Compare density at two integration step sizes.

## Connected-dot constellation (full)

```js
const NODES = 120;
const nodes = Array.from({ length: NODES }, () => ({
  x: Math.random() * W, y: Math.random() * H,
  vx: (Math.random() - 0.5) * 30 * DPR,
  vy: (Math.random() - 0.5) * 30 * DPR,
}));
function updateNodes(dt) {
  for (const node of nodes) {
    node.x += node.vx*dt; node.y += node.vy*dt;
    if (node.x < 0 || node.x > W) node.vx *= -1;
    if (node.y < 0 || node.y > H) node.vy *= -1;
    node.x = Math.min(W,Math.max(0,node.x));
    node.y = Math.min(H,Math.max(0,node.y));
  }
}
function renderNodes(radiusCSS = 120) {
  if (!Number.isFinite(radiusCSS) || radiusCSS <= 0) throw new RangeError('link radius');
  const radius = radiusCSS*DPR;
  const seen = new Map();
  let tested = 0, drawn = 0;
  ctx.strokeStyle = '#6cf'; ctx.lineWidth = DPR;
  for (const point of nodes) {
    const col = Math.floor(point.x/radius), row = Math.floor(point.y/radius);
    for (let du=-1; du<=1; du++) for (let dv=-1; dv<=1; dv++) {
      const cell = seen.get(`${col+du}:${row+dv}`);
      if (!cell) continue;
      for (const other of cell) {
        tested++;
        const dx = point.x-other.x, dy = point.y-other.y;
        const squared = dx*dx + dy*dy;
        if (squared >= radius*radius) continue;
        ctx.globalAlpha = 1-Math.sqrt(squared)/radius;
        ctx.beginPath(); ctx.moveTo(other.x,other.y); ctx.lineTo(point.x,point.y); ctx.stroke();
        drawn++;
      }
    }
    const key = `${col}:${row}`;
    if (!seen.has(key)) seen.set(key, []);
    seen.get(key).push(point);
  }
  ctx.globalAlpha = 1; ctx.fillStyle = '#9df';
  for (const point of nodes) {
    ctx.beginPath(); ctx.arc(point.x,point.y,2*DPR,0,2*Math.PI); ctx.fill();
  }
  return {tested, drawn};
}

// This owner replaces the boilerplate resize handler. Do not also start another loop.
function mountConstellation(radiusCSS = 120) {
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  const paint = () => renderNodes(radiusCSS);
  let stop;
  function preference() {
    stop?.();
    stop = media.matches ? undefined : start(updateNodes, paint);
  }
  function fit() {
    const w = W, h = H, scale = DPR;
    resize(); // Reallocating the backing store erases even a motionless frame.
    for (const node of nodes) {
      if (w && W) node.x *= W/w;
      if (h && H) node.y *= H/h;
      node.vx *= DPR/scale; node.vy *= DPR/scale;
    }
    paint();
  }
  fit();
  removeEventListener('resize', resize);
  addEventListener('resize', fit);
  media.addEventListener('change', preference);
  preference();
  return () => {
    stop?.(); removeEventListener('resize', fit);
    media.removeEventListener('change', preference);
  };
}
// const dispose = mountConstellation();  // dispose() on teardown
```

`NODES` is the demo population, **not** a performance limit. Set it to 2,000 for the target fixture. Use the boilerplate's backing-pixel coordinates. `renderNodes()` links distances strictly below 120 CSS px; a 60 px link gets half opacity. For a different radius use e.g. `mountConstellation(80)`. Mount once on a dedicated canvas: reduce stops motion, and resize repaints the still without starting a loop. Inspect `{tested, drawn}` from `renderNodes` separately: a faster search doesn't make hundreds of thousands of strokes cheap.

A point sees only earlier points, so every unordered pair is considered at most once. The two-part key prevents an out-of-range column from aliasing a cell in an adjacent row. The cost is proportional to nodes plus candidate pairs: near linear at bounded density, quadratic when all nodes occupy a single cell. Compare sparse and crowded runs, measuring links and paint time too.

## GPU Points with per-particle life and respawn

```js
import * as THREE from 'three';
const N = 80000;
const positions = new Float32Array(N * 3);
const seeds = new Float32Array(N);
const speeds = new Float32Array(N);
for (let i = 0; i < N; i++) {
  positions[i*3] = (Math.random()-0.5)*10;
  positions[i*3+1] = Math.random()*10;
  positions[i*3+2] = (Math.random()-0.5)*10;
  seeds[i] = Math.random();
  speeds[i] = 0.5 + Math.random();
}
const geo = new THREE.BufferGeometry();
geo.setAttribute('position', new THREE.BufferAttribute(positions, 3));
geo.setAttribute('aSeed', new THREE.BufferAttribute(seeds, 1));
geo.setAttribute('aSpeed', new THREE.BufferAttribute(speeds, 1));

const mat = new THREE.ShaderMaterial({
  uniforms: { u_time: { value: 0 }, u_size: { value: 8 } },
  transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
  vertexShader: `
    uniform float u_time, u_size;
    attribute float aSeed, aSpeed;
    varying float vAlpha;
    void main(){
      // life cycles 0..1; particle falls then respawns at top
      float life = fract(aSeed + u_time * 0.15 * aSpeed);
      vec3 p = position;
      p.y = 10.0 - life * 12.0;                         // fall down
      p.x += sin(u_time * aSpeed + aSeed * 6.28) * 0.3; // sway
      vAlpha = sin(life * 3.14159);                     // fade in/out over life
      vec4 mv = modelViewMatrix * vec4(p, 1.0);
      gl_PointSize = u_size * (8.0 / max(-mv.z, 0.001));
      gl_Position = projectionMatrix * mv;
    }`,
  fragmentShader: `
    varying float vAlpha;
    void main(){
      float d = length(gl_PointCoord - 0.5);
      if (d > 0.5) discard;
      float soft = 1.0 - smoothstep(0.0, 0.5, d);
      gl_FragColor = vec4(0.7, 0.85, 1.0, soft * vAlpha);
    }`,
});
const points = new THREE.Points(geo, mat);
// Bound the entire shader path, not only the CPU seed positions.
geo.boundingSphere = new THREE.Sphere(new THREE.Vector3(0,4,0),10);
scene.add(points);
// loop: mat.uniforms.u_time.value = clock.getElapsedTime();
```
The shader computes repeating lifetimes with `fract()` from one time uniform. The example count is a load to test, not a performance target. Profile point size, overdraw, blending and draw-buffer resolution on target devices. For stateful GPU updates, alternate read and write targets (ping-pong) with a supported texture format. Keep simulation on the CPU when synchronous CPU access is essential; reading the GPU back each frame can stall both processors. Stop the clock on teardown, detach `points` and dispose its owned geometry and material.
