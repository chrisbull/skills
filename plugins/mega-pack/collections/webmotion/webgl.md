<!-- Changed from iart-ai/webgl-animation-skills@e4430a8 (MIT) -->

# WebGL motion

## Simulate particles

**Choose the work you actually need.** The examples below run without a particle library. Use the project's approved Three.js for the snow only.

- **Button confetti:** `mountBurst` spins flat rectangles under gravity and air drag. For a screenshot, stop playback, recreate from the seed, advance fixed 1/60 s steps up to the requested time, then render **one** frame. Seeding alone won't fix variable time steps.
- **Constellation:** use `drawLinks` with a uniform grid, not an O(n²) scan. All-pairs can already stutter around 300 dots; measure rather than treating 300 as a hardware limit. At 2,000 dots and a 120 px reach, start with 120 px cells.
- **50,000 snowflakes:** `addSnow` uses one `THREE.Points` and a `ShaderMaterial`. The vertex shader moves the flakes from absolute time; no CPU simulation or per-frame buffer upload. Use additive blending and `depthWrite:false` for luminous snow over dark backgrounds. Choose normal blending for opaque-looking white flakes when additive overlap washes out detail.

**Set the units.** For CSS-pixel physics size the canvas style to its container and its backing store to rounded CSS size × capped DPR. After every resize reset `ctx.setTransform(dpr,0,0,dpr,0,0)` and continue drawing in CSS pixels; don't multiply positions twice. For an unscaled canvas convert `clientX - rect.left` by `canvas.width / rect.width` and similarly for Y. Use the same units for radius, velocity and pointer. Clamp or wrap resized positions. Account for the origin (down is positive Y on canvas).

**Use one clock.** Store ID, current/previous position, velocity, birth, lifetime, seed, size, angle and optional home. In seconds accumulate forces per unit mass, integrate velocity before position (semi-implicit Euler), apply exponential drag and age once per step. Test the stiffest spring at your step size; small steps help but don't guarantee stability. Use a small positive softening length so a pointer on top of a particle cannot divide by zero. Here `strength` is signed, `gravity` pixels/s², `drag` per second. Clear the pointer force on leave and cancellation.

```js
function advance(p, target, dt, strength, gravity, drag) {
  const dx = target.x-p.x, dy = target.y-p.y;
  const falloff = strength / (dx*dx + dy*dy + 64) ** 1.5;
  const keep = Math.exp(-drag*dt);
  p.vx = (p.vx + dt*dx*falloff)*keep;
  p.vy = (p.vy + dt*(dy*falloff + gravity))*keep;
  p.x += p.vx*dt; p.y += p.vy*dt;
  p.age += dt;
}
```

For a home spring substitute `k*(homeX-x) - damping*vx` per axis. In a live loop accumulate clamped wall-time deltas (e.g. at most 0.1 s), take 1/60 s substeps and keep the remainder. Pause offscreen, reset the previous timestamp after a hidden tab and bound catch-up work. Never feed absolute elapsed time into a delta integrator.

**Deterministic seek.** Reset state and the entire random stream, including any noise constructor, before replay. Use the seeded 32-bit generator below (or a fixed version of mulberry32), not `Math.random()`. For a one-file demo implement `?t=N` in seconds; don't start the live loop for a still. Use a fixed tick count, not `while (elapsed < t)` with accumulated floating-point error. The following evaluates the completed steps at or before the requested instant with a one-minute demo limit; pass a recorded input stream keyed by tick for interactive work.

```js
function seeded(seed) {
  if (!Number.isSafeInteger(seed)) throw new RangeError('seed');
  let value = seed >>> 0;
  return () => (value = (Math.imul(value, 1664525) + 1013904223) >>> 0) / 4294967296;
}
function replay(seed, seconds, create, step, paintTrail) {
  if (!Number.isFinite(seconds) || seconds < 0 || seconds > 60) throw new RangeError('demo time');
  const rand = seeded(seed), state = create(rand);
  // 123/60 * 60 can be 122.999… . Compare the candidate's time, not a rounded-up fraction.
  const nearest = Math.round(seconds * 60);
  const ticks = nearest/60 > seconds ? nearest - 1 : nearest;
  for (let i = 0; i < ticks; i++) {
    step(state, 1/60, i, rand);
    paintTrail?.(state, i + 1);
  }
  return state;
}

// Short, bounded burst: replay from zero even during playback so live and stills agree.
function mountBurst(button, canvas, seed = 42, readback = false) {
  const ctx = canvas.getContext('2d', {willReadFrequently: readback});
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let frame;
  function spawn(rand) {
    return Array.from({length: 96}, () => ({x: 0, y: 0, vx: (rand()-.5)*520, vy: -190-rand()*340,
      angle: rand()*6.28, spin: (rand()-.5)*28, colour: `hsl(${rand()*360} 90% 62%)`}));
  }
  function step(pieces, dt) {
    const drag = Math.exp(-1.3*dt);
    for (const p of pieces) {
      p.vx *= drag; p.vy = (p.vy + 900*dt)*drag;
      p.x += p.vx*dt; p.y += p.vy*dt; p.angle += p.spin*dt;
    }
  }
  function clear() {
    // Clear in backing pixels, even if a CSS-pixel transform scales below 1.
    ctx.save();
    try {
      ctx.resetTransform();
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    } finally { ctx.restore(); }
  }
  function draw(t) {
    clear();
    if (reduce.matches || t >= 2) return false;
    const box = canvas.getBoundingClientRect(), b = button.getBoundingClientRect();
    if (!box.width || !box.height) return false;
    const pieces = replay(seed, t, spawn, step);
    ctx.save(); ctx.setTransform(canvas.width/box.width, 0, 0, canvas.height/box.height, 0, 0);
    ctx.translate(b.left + b.width/2 - box.left, b.top + b.height/2 - box.top);
    ctx.globalAlpha = Math.min(1, (2-t)*3);
    for (const p of pieces) {
      ctx.save(); ctx.translate(p.x, p.y); ctx.rotate(p.angle);
      ctx.fillStyle = p.colour; ctx.fillRect(-5, -1.5, 10, 3); ctx.restore();
    }
    ctx.restore(); return true;
  }
  function stop() { cancelAnimationFrame(frame); clear(); }
  function play() {
    stop(); if (reduce.matches) return;
    let start;
    function tick(ms) {
      start ??= ms;
      if (draw((ms-start)/1000)) frame = requestAnimationFrame(tick);
    }
    frame = requestAnimationFrame(tick);
  }
  button.addEventListener('click', play); reduce.addEventListener('change', stop);
  return {
    seek(t) {
      if (!Number.isFinite(t) || t < 0) throw new RangeError('time');
      cancelAnimationFrame(frame); draw(t);
    },
    dispose() { stop(); button.removeEventListener('click', play); reduce.removeEventListener('change', stop); }
  };
}
```

Use a native button and a dedicated, transparent viewport canvas (`position:fixed;inset:0;width:100%;height:100%;pointer-events:none`, `aria-hidden="true"`, no border). Size its backing store as above; this recipe owns its transform. Call `const burst = mountBurst(button, canvas, 42)`. Click or press Enter twice: each click restarts the same burst. `burst.seek(.25)` cancels playback, integrates 15 steps, then paints once. Call `burst.dispose()` on exit.

For repeated `getImageData` comparisons use `mountBurst(button, canvas, 42, true)` on a **fresh** canvas. Let it acquire the first context: readback hints on later calls don't change an existing context. A browser can otherwise switch rasterizers mid-test and change antialiasing. Keep the browser, rendering mode, seed, viewport, button location and DPR fixed; don't assume byte-identical pixels across devices.

For long-running physics use the live accumulator above; reserve replay from zero for seeks or restore a checkpoint including RNG state. A trail is itself **state**: clear its texture/canvas at reset and replay the fade and draw operation every tick, including during seek. Prefer an existing module? `runtime/media/particle-system/examples/particles.mjs` exports `wireBurst(button,canvas,{seed:42})` and `createSnow(THREE,scene,{seed:42,count:50000,glow:true})` with the same seek/dispose interface. Use these **instead of** the inline versions. `wireBurst` solves gravity and drag analytically; don't expect different integrators to give identical frames. More variants: `runtime/media/particle-system/references/particle-recipes.md`.

**Select a recipe.** Use `life = clamp(age / lifetime,0,1)` for fades, a positive lifetime and a bounded pool. For continuous emission keep a fractional budget `credit += rate*dt`, emit the integer part then subtract it. For a fixed population recycle dead entries instead. A burst emits once: no respawn.

| Effect | Spawn, simulate and draw |
|---|---|
| Confetti | Sample `a = -Math.PI/2 + spread*(rand()-.5)` and a speed once; set velocity to speed × `(cos(a),sin(a))`. Gravity, drag and angular velocity; `save`, translate, rotate, fill a flat rectangle, restore. Cull expired or fallen pieces. |
| Sparks and rain | Sparks: short-lived cone with a steep `(1-life)^3` fade and `globalCompositeOperation='lighter'` inside save/restore. Rain: continuous top spawn, wind and a streak from previous position. Reset both endpoints on wrap. |
| Snow | Spread initial flakes over the full view; respawn at the top. Vary radius and speed with depth. Derive lateral sway from `baseX + amplitude*sin(phase + frequency*t)` rather than adding the same offset each frame. |
| Smoke | Renew near a source; use negative Y acceleration, a slow sideways force and expanding radial gradients fading to transparent. Fade in before fading out. Cache sprites if gradient creation dominates. |
| Flow field | Use seeded continuous noise, e.g. `createNoise3D(rand)` from the project's simplex-noise, and angle `2*Math.PI*noise(x*s,y*s,t*.1)`. Integrate the unit direction × speed. Fade the old canvas with translucent background and join previous to current position. Reset previous position after respawn. |
| Curl | For scalar potential `N`, take centred finite differences with the same time and small spatial epsilon `h`: velocity `((N(x,y+h)-N(x,y-h))/(2*h), (N(x-h,y)-N(x+h,y))/(2*h))`. Tune gain in the sampled units. Continuous curl is divergence-free; discretization, wrapping and other forces can still cluster particles. |
| Form text then scatter | Await the font, draw fitted text to an offscreen mask, sample nontransparent cells, seeded-shuffle their coordinates and assign stable targets. Blend a damped home spring with ambient flow; on release add one radial impulse. Recompute targets on resize. Keep a semantic text equivalent. For a glow draw a subset to a low-resolution halo layer and retain sharp core dots. |

**Connected dots: size the search.** O(n²) all-pairs can already miss a frame budget around 300 particles (44,850 unique distances per frame); use this as a profiling checkpoint, not a cutoff. At 2,000, a directed scan does 3,998,000 checks and draws A→B and B→A. `j > i` halves that to 1,999,000, still quadratic. At 60 Hz all simulation, draw calls and painting together have about 16.7 ms.

For a 120 px link radius use 120 px cells and a squared cutoff of 14,400. Rebuild after moving the points. Use signed cell coordinates, not a row index that aliases across edges. Pick **one** deduplication rule:

- The code below queries the current cell and eight neighbours **before** inserting this point. Each unordered pair is tested once.
- For a complete grid, compare each same-cell pair once, then only four forward neighbours (E, SW, S, SE). Never combine this with incremental insertion: it drops links.

Check dots at (119,60) and (179,60): different cells, one link, alpha `1 − distance/120 = 0.5`. At exactly 120 px separation skip the line.

```js
function connect(nodes, radius, link) {
  if (!(radius > 0) || !Number.isFinite(radius)) throw new RangeError('radius');
  const cells = new Map();
  let tested = 0;
  nodes.forEach(({x,y}, j) => {
    const cx = Math.floor(x/radius), cy = Math.floor(y/radius);
    if (!Number.isSafeInteger(cx) || !Number.isSafeInteger(cy)) throw new RangeError('cell');
    for (let a = -1; a <= 1; a++) {
      for (let b = -1; b <= 1; b++) {
        const candidates = cells.get(`${cx+a},${cy+b}`);
        if (!candidates) continue;
        for (const i of candidates) {
          tested++;
          const dx = nodes[i].x-x, dy = nodes[i].y-y;
          const squared = dx*dx + dy*dy;
          if (squared < radius*radius) link(i, j, 1-Math.sqrt(squared)/radius);
        }
      }
    }
    const key = `${cx},${cy}`;
    if (!cells.has(key)) cells.set(key, []);
    cells.get(key).push(j);
  });
  return tested;
}
function drawLinks(ctx, nodes, radius = 120) {
  let drawn = 0;
  ctx.save();
  try {
    const tested = connect(nodes, radius, (i, j, alpha) => {
      ctx.globalAlpha = alpha; ctx.beginPath();
      ctx.moveTo(nodes[i].x, nodes[i].y); ctx.lineTo(nodes[j].x, nodes[j].y);
      ctx.stroke(); drawn++;
    });
    return {tested, drawn};
  } finally { ctx.restore(); }
}
```

After clearing and updating positions, set the stroke colour, call `drawLinks(ctx, nodes, 120)` and paint dots on top. Compare the link set against brute force including coincident points, diagonals and edges. Record `tested` versus 1,999,000 and time drawing separately. The grid costs O(n + candidate pairs), **not** unconditionally O(n). If all 2,000 dots occupy one cell, you still test 1,999,000 pairs. If `tested` falls but `drawn` remains high, stroke cost can dominate. Reduce density or radius; cap bucket occupancy or sample candidates only if missing links are acceptable. A line budget alone doesn't bound the search.

**Find the first missed budget on your device.** Treat roughly 300 particles as a warning to measure the quadratic loop, not as a universal failure threshold. Going from 300 to 2,000 multiplies the unique distance tests by **44.6**, not 6.7. Even cutting a double scan in half leaves that growth. Determine whether the search itself exceeds your available milliseconds before blaming the renderer.

Copy `seeded` and `connect` above, then this probe into a local test page. Keep the tab visible. It uses the **same frozen points** and strict radius in three passes, counting each link once without painting:

- `directed` models a common slow implementation: full distance via `Math.hypot` in both directions. It suppresses the duplicate **after** doing the distance work.
- `pairs` visits one direction and rejects by squared distance. This changes both the arithmetic and the number of tests. Don't attribute the whole speedup to the grid.
- `grid` uses the same squared test as `pairs`, including grid construction. Compare these last two to isolate the effect of spatial lookup.

```js
function field(width, height) {
  const rand = seeded(42);
  return Array.from({length: 2000}, () => ({x: rand()*width, y: rand()*height}));
}
function directedScan(nodes, radius, link) {
  let tested = 0;
  for (let j = 0; j < nodes.length; j++) {
    for (let i = 0; i < nodes.length; i++) {
      if (i === j) continue;
      const distance = Math.hypot(nodes[i].x - nodes[j].x, nodes[i].y - nodes[j].y);
      tested++;
      if (distance < radius && i < j) link(i, j, 1 - distance/radius);
    }
  }
  return tested;
}
function pairScan(nodes, radius, link) {
  let tested = 0;
  for (let j = 1; j < nodes.length; j++) {
    for (let i = 0; i < j; i++) {
      const dx = nodes[i].x - nodes[j].x, dy = nodes[i].y - nodes[j].y;
      const d2 = dx*dx + dy*dy;
      tested++;
      if (d2 < radius*radius) link(i, j, 1 - Math.sqrt(d2)/radius);
    }
  }
  return tested;
}
async function profileLinks(nodes, {samples = 20, budgetMs = 1000/60, radius = 120} = {}) {
  if (!Number.isInteger(samples) || samples < 1 || samples > 300) throw new RangeError('samples');
  if (!Number.isFinite(budgetMs) || budgetMs <= 0) throw new RangeError('budget');
  if (!Number.isFinite(radius) || radius <= 0) throw new RangeError('radius');
  const rows = [{name: 'directed', scan: directedScan, times: []},
    {name: 'pairs', scan: pairScan, times: []}, {name: 'grid', scan: connect, times: []}];
  for (let k = -3; k < samples; k++) {
    await new Promise(requestAnimationFrame);
    for (let i = 0; i < 3; i++) {
      const row = rows[(k + 3 + i) % 3]; // rotate which method runs first
      let links = 0;
      const start = performance.now();
      row.tested = row.scan(nodes, radius, () => links++);
      const ms = performance.now() - start;
      row.links = links;
      if (k >= 0) row.times.push(ms);
    }
    if (rows.some(row => row.links !== rows[0].links)) throw new Error('link count differs');
  }
  return rows.map(({name, tested, links, times}) => {
    times.sort((a,b) => a-b);
    const percentile = p => times[Math.ceil(p*samples)-1];
    return {name, n: nodes.length, tested, links, p50: percentile(.5), p95: percentile(.95),
      over: times.filter(ms => ms > budgetMs).length, samples, budgetMs};
  });
}
```

**Verify the edges before timing.** Counts alone can agree even if one edge is drawn twice and a different one disappears. With `pairScan` and `connect` above, run this one-time check on a frozen copy, **outside** the animation loop. It compares pair identities and fade values, not callback order. The reference scan is intentionally quadratic. Store one byte per unordered pair (1,999,000 bytes at 2,000 points); above the diagnostic limit take a representative subset including edge cells and a dense cluster. Passing a subset is not proof for the full field.

```js
function verifyLinks(nodes, radius, scan = connect) {
  const n = nodes.length;
  if (n > 4096) throw RangeError('Verify at most 4096 dots at once');
  if (!Number.isFinite(radius) || radius <= 0 || nodes.some(p => !Number.isFinite(p.x) || !Number.isFinite(p.y))) {
    throw RangeError('Expected finite positions and a positive radius');
  }
  const edges = new Uint8Array(n*(n-1)/2);
  const key = (i,j) => j*(j-1)/2 + i; // row j contains i = 0 through j-1
  let expected = 0, links = 0;
  pairScan(nodes, radius, (i,j) => { edges[key(i,j)] = 1; expected++; });
  const tested = scan(nodes, radius, (i,j,alpha) => {
    if (!Number.isInteger(i) || !Number.isInteger(j) || i < 0 || i >= j || j >= n) {
      throw Error('Expected ordered point indices');
    }
    const k = key(i,j);
    if (edges[k] === 0) throw Error(`unexpected edge ${i},${j}`);
    if (edges[k] === 2) throw Error(`duplicate edge ${i},${j}`);
    const distance = Math.hypot(nodes[i].x-nodes[j].x, nodes[i].y-nodes[j].y);
    if (!Number.isFinite(alpha) || Math.abs(alpha - (1-distance/radius)) > 1e-9) {
      throw Error(`wrong alpha for ${i},${j}`);
    }
    edges[k] = 2; links++;
  });
  if (links !== expected) throw Error(`${expected-links} missing edges`);
  return {tested, links};
}
```

```js
// In a module or an async function. Replace the fixture with a copy of your live coordinates next.
const frozen = field(innerWidth, innerHeight);
console.log(verifyLinks(frozen, 120));
for (const n of [300, 2000]) console.table(await profileLinks(frozen.slice(0, n)));
```

**Measured example, not a speed target.** One sandboxed, headless Chrome 159 run on macOS arm64 (Apple M6), DPR 1, seed 42, radius 120 CSS px. Each refresh rotates the three methods; discard three warmups and take 20 samples per method. Times below are median / 95th percentile milliseconds, rounded to 0.1 ms. Repeat on your target: timings vary, the counts should reproduce.

| CSS size | Dots | Directed | Pairs | Grid | Grid tests | Links (all methods) |
|---|---:|---:|---:|---:|---:|---:|
| 320×540 | 300 | 1.9 / 3.5 | 0.2 / 0.4 | 0.3 / 0.6 | 20,438 | 9,162 |
| 320×540 | 2,000 | 35.8 / 36.1 | 5.3 / 5.4 | 3.5 / 3.6 | 901,628 | 397,551 |
| 1280×540 | 300 | 2.0 / 3.8 | 0.2 / 0.3 | 0.4 / 0.8 | 6,565 | 2,525 |
| 1280×540 | 2,000 | 27.1 / 27.5 | 2.6 / 2.7 | 2.1 / 2.3 | 287,525 | 113,459 |

At both sizes the directed search **alone** exceeded the full 60 Hz budget in 0/20 samples at 300 and 20/20 at 2,000. Neither optimized search exceeded it here; the grid was slower than `pairs` at 300. `over` counts slow **searches**, not dropped frames. If other work consumes 12 ms, rerun with `{budgetMs: 1000/60 - 12}`; use measured costs and target refresh rate. Sweep smaller count increments around the first miss. As a negative control, put 300 points at `(1,1)`: `pairs` and `grid` must both test and link 44,850 pairs.

Finally profile the **real animation** with just one method active, first with strokes off and then on. Check frame intervals and paint in the performance trace. A fast search that still emits 397,551 lines can stall during drawing. If the grid misses too, reduce density or radius and repeat; don't present the search timing as end-to-end FPS.

**Snow in one draw.** Copy `seeded` above and the block below. `position` stores initial X, fall phase and relative depth, **not** the final position. Upload once. Keep depth testing for occlusion but don't write transparent depths. Use one `u_time` for the whole field.

```js
function snowCloud(THREE, geometry, shaders, glow = true) {
  const material = new THREE.ShaderMaterial({
    ...shaders, transparent:true, depthWrite:false,
    blending:glow ? THREE.AdditiveBlending : THREE.NormalBlending
  });
  return new THREE.Points(geometry, material);
}
function addSnow(THREE, scene, seed = 42, glow = true) {
  const rand = seeded(seed), data = new Float32Array(50000 * 3);
  for (let i = 0; i < data.length; i += 3) {
    data[i] = 2*rand()-1; data[i+1] = rand(); data[i+2] = rand();
  }
  const geometry = new THREE.BufferGeometry();
  geometry.setAttribute('position', new THREE.BufferAttribute(data, 3));
  const time = {value: 0};
  const points = snowCloud(THREE, geometry, {
    uniforms: {u_time: time, u_opacity: {value: glow ? .32 : .85}}, toneMapped: false,
    vertexShader: `
      uniform float u_time;
      varying float fade;
      void main() {
        float age = fract(position.y + u_time*mix(.04,.18,position.z));
        float x = position.x + .03*sin(u_time + 6.283185*position.y);
        fade = sin(3.14159265*age);
        gl_PointSize = mix(1.5,4.0,position.z);
        gl_Position = projectionMatrix * modelViewMatrix * vec4(x,1.-2.*age,position.z,1.);
      }`,
    fragmentShader: `
      uniform float u_opacity;
      varying float fade;
      void main() {
        float disc = 1.0-smoothstep(.20,.50,length(gl_PointCoord-vec2(.5)));
        gl_FragColor = vec4(.68,.84,1.,u_opacity*fade*disc);
        #include <colorspace_fragment>
      }`
  }, glow);
  points.frustumCulled = false; // phase-based bounds would miss displaced flakes
  scene.add(points);
  return {
    seek(t) {
      if (!Number.isFinite(t) || t < 0) throw new RangeError('time');
      time.value = t;
    },
    dispose() { scene.remove(points); geometry.dispose(); points.material.dispose(); }
  };
}
```

```js
const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera(-1,1,1,-1,.1,10);
camera.position.z = 2;
const snow = addSnow(THREE, scene, 42, true); // false for normal blending
function draw(seconds) { snow.seek(seconds); renderer.render(scene, camera); }
```

Use the host's **one** loop for `draw(elapsedSeconds)`; under reduce draw a still. For captures, stop the loop, call `burst.seek(t); draw(t)` and mark ready only after rendering. Compare .25 → .5 → .25 seconds and verify one draw call for the snow-only pass. Stop drawing before `snow.dispose()`; the renderer stays yours. For perspective points clamp size using `max(-mv.z,.001)` and `ALIASED_POINT_SIZE_RANGE`. For stateful GPU interactions swap separate input/output targets; avoid CPU readback every frame.

**Deliver and check.** One HTML demo with inline canvas code or an approved pinned local Three.js import map. Support a static field or omit decorative motion under reduce. For recorded frames set `window.__ready = true` after drawing; see `runtime/media.md`. On a reviewed local file use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1.5`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.5.png`. Check first, peak and settle, seek backward, repeat the seed, and test two DPRs. If blank, check sizes, emission, finite positions, alpha, clipping, load/console and shader status. Verify stable allocation, no leftover RAF, listeners or owned GL buffers after leaving.

## Write fragment shaders

**Black quad after pasting GLSL? Read the console first.** Suspect a shader compile or parse error first; don't infer one from black pixels. Check *both* stage logs and the program link status. In raw WebGL call `checkProgram(gl, vertex, fragment, program)` after linking. For Three.js wrap the **first synchronous draw with the new shader** in `diagnoseDraw(renderer, () => renderer.render(scene, camera))` and inspect the reported error. Cached programs may not compile again. This temporarily replaces the debug hook and reports only failed statuses, not harmless warnings.

```js
function checkProgram(gl, vertex, fragment, program) {
  const errors = [];
  for (const [label, stage] of [['vertex', vertex], ['fragment', fragment]]) {
    if (gl.getShaderParameter(stage, gl.COMPILE_STATUS)) continue;
    const log = gl.getShaderInfoLog(stage) || 'compile failed';
    errors.push(label + ': ' + log);
    // If the driver supplies ERROR: source:line, inspect generated GLSL, not the JS template.
    const line = Number(/ERROR:\s*\d+:(\d+)/.exec(log)?.[1]);
    const code = line && gl.getShaderSource?.(stage)?.split('\n')[line-1];
    if (code) errors.push(`${line}: ${code}`);
  }
  if (!gl.getProgramParameter(program, gl.LINK_STATUS))
    errors.push('link: ' + (gl.getProgramInfoLog(program) || 'link failed'));
  if (errors.length) throw new Error(errors.join('\n'));
}
function diagnoseDraw(renderer, draw) {
  const debug = renderer.debug;
  const {checkShaderErrors, onShaderError} = debug;
  const failures = [];
  debug.checkShaderErrors = true;
  debug.onShaderError = (gl, program, vs, fs) => {
    try { checkProgram(gl, vs, fs, program); }
    catch (error) { failures.push(error.message); }
  };
  try { draw(); }
  finally { Object.assign(debug, {checkShaderErrors, onShaderError}); }
  if (failures.length) throw new Error(failures.join('\n'));
}
```

1. **Failed compile:** read the first GLSL error and its generated line. Check the float precision declaration, duplicate `main`, shader version and missing chunks. Fix one error and recompile; later errors may be fallout. **Failed link:** compare vertex outputs with fragment inputs by name, type and precision.
2. **Both pass:** check for lost context and a zero-size drawing buffer, then replace the fragment result with opaque magenta. Still blank? Check the draw call, framebuffer completeness, viewport/scissor, culling, camera, depth, blending, alpha and CSS overlays.
3. **Magenta appears:** draw UV as colour, then sample a known single-pixel texture if needed. Check texture units, decoding, range and orientation. Restore uniforms and effect terms individually, freezing `u_time` at 0 and 1 s. A black frame is a symptom, not a diagnosis.

**Prove which kind of black you're seeing.** A failed compile or link can leave a black cleared framebuffer because the new program never drew. A correct program can also write opaque black. To see the difference without a framework, put `checkProgram` above and this WebGL 2 probe in a local module. Give it a fresh, dedicated canvas with nonzero backing dimensions, **not** a renderer-owned context. It draws a full-screen triangle and reads one pixel synchronously, for debugging only.

```js
function probeQuad(canvas, fragmentSource, clear = [0,1,0,1]) {
  // A zero-sized canvas can still have a 1-pixel WebGL allocation. Check both sizes.
  if (!canvas.width || !canvas.height) throw new Error('empty canvas backing dimensions');
  if (!Array.isArray(clear) || clear.length !== 4 ||
      [...clear].some(c => !Number.isFinite(c) || c < 0 || c > 1)) throw new RangeError('clear RGBA');
  const gl = canvas.getContext('webgl2', {antialias: false});
  if (!gl || gl.isContextLost()) throw new Error('WebGL 2 unavailable or lost');
  const w = gl.drawingBufferWidth, h = gl.drawingBufferHeight;
  if (!w || !h) throw new Error('empty drawing buffer');
  const vs = gl.createShader(gl.VERTEX_SHADER), fs = gl.createShader(gl.FRAGMENT_SHADER);
  const program = gl.createProgram();
  try {
    if (!vs || !fs || !program) throw new Error('WebGL allocation failed');
    gl.viewport(0, 0, w, h);
    gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
    gl.shaderSource(vs, `#version 300 es
      out vec2 vUv;
      void main() {
        vUv = vec2(gl_VertexID == 1 ? 2.0 : 0.0, gl_VertexID == 2 ? 2.0 : 0.0);
        gl_Position = vec4(2.0*vUv - 1.0, 0.0, 1.0);
      }`);
    gl.shaderSource(fs, fragmentSource);
    for (const s of [vs, fs]) { gl.compileShader(s); gl.attachShader(program, s); }
    gl.linkProgram(program);
    const vertexOK = gl.getShaderParameter(vs, gl.COMPILE_STATUS);
    const fragmentOK = gl.getShaderParameter(fs, gl.COMPILE_STATUS);
    const linked = gl.getProgramParameter(program, gl.LINK_STATUS);
    let log = '';
    if (!linked) {
      try { checkProgram(gl, vs, fs, program); } catch (error) { log = error.message; }
    } else {
      // A valid opaque fragment overwrites this control; discard leaves it untouched.
      gl.clearColor(...clear); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.useProgram(program); gl.drawArrays(gl.TRIANGLES, 0, 3);
    }
    const rgba = new Uint8Array(4);
    gl.readPixels(Math.floor(w/2), Math.floor(h/2), 1, 1, gl.RGBA, gl.UNSIGNED_BYTE, rgba);
    if (gl.isContextLost() || gl.getError() !== gl.NO_ERROR) throw new Error('invalid WebGL probe');
    return {vertexOK, fragmentOK, linked, log, pixel: [...rgba]};
  } finally {
    gl.useProgram(null); gl.deleteProgram(program); gl.deleteShader(vs); gl.deleteShader(fs);
  }
}
function probeSource(body, input = 'vec2') {
  return `#version 300 es
precision highp float;
in ${input} vUv;
out vec4 color;
void main() { ${body} }`;
}
const quadControls = {
  syntax: probeSource('color = vec4(1.0 + );'),
  mismatch: probeSource('color = vec4(vUv, 1.0);', 'vec3'),
  black: probeSource('color = vec4(0,0,0,1);'),
  discard: probeSource('if (vUv.x >= 0.0) discard; color = vec4(1.0);'),
  magenta: probeSource('color = vec4(1,0,1,1);')
};
```

```js
const probe = document.body.appendChild(document.createElement('canvas'));
probe.width = innerWidth; probe.height = innerHeight;
for (const [name, source] of Object.entries(quadControls)) console.log(name, probeQuad(probe, source));
```

- `syntax` → black clear, `fragmentOK:false`, `linked:false`. Read the **fragment** log first. Chrome 159 reported `ERROR: 0:5: ')' : syntax error` at the broken expression. A link complaint here is usually fallout.
- `mismatch` → the same black, but both stages compile. The **program** log reported `Types of varying 'vUv' differ between VERTEX and FRAGMENT shaders.` Driver wording varies. Change the input back to `vec2` and write `color = vec4(vUv,0.,1.);` to see the UV gradient.
- `black` → `[0,0,0,255]` **with** a linked program, overwriting the green control. `discard` links too but leaves green. `magenta` must replace the whole field. Use a different clear colour if your shader can produce that same green. Only the last draw remains visible; run a case alone to inspect it.

**Clear-colour collision:** a shader writing solid green looks just like a discarded fragment over the default green clear. For the same deterministic source `src`, compare `probeQuad(probe, src)` with `probeQuad(probe, src, [1,0,1,1])`. Check both links first. With default WebGL state and no blending, green twice means the shader wrote green at the sampled pixel. Green then magenta means the pixel tracked the clear; check discard or missing coverage. Try `src = probeSource('color = vec4(0.,1.,0.,1.);')` and then `src = quadControls.discard`. Don't infer anything from the colour of a failed link.

To isolate your own colour math call `probeQuad(probe, probeSource('color = vec4(vUv,0.,1.);'))` then replace one term at a time. This probe supplies only `vUv`, no automatic uniforms, textures or Three.js chunks. For the actual Three.js program use `diagnoseDraw` on its first render; don't feed a Three.js template directly to raw WebGL. Neither a single readback nor a clean compiler log proves the whole scene is visible.

**A complete full-screen field.** Use an approved local `three` module via the project's import map in a standalone HTML file with a `<canvas>` sized by CSS, e.g. `display:block;width:100vw;height:100vh`. Use one renderer, a plain Camera and a 2×2 PlaneGeometry. Write clip-space position directly rather than projecting a plane through a camera at the same depth. The code below uses Three's ShaderMaterial GLSL1-style inputs; the fragment outputs linear colours and applies the renderer output conversion once.

```js
import * as THREE from 'three';
const canvas = document.querySelector('canvas');
const renderer = new THREE.WebGLRenderer({canvas});
const scene = new THREE.Scene(), camera = new THREE.Camera();
const uniforms = {u_resolution:{value:new THREE.Vector2()}, u_time:{value:0}};
const material = new THREE.ShaderMaterial({
  uniforms, depthTest:false, depthWrite:false,
  vertexShader:`void main(){ gl_Position = vec4(position, 1.0); }`,
  fragmentShader:`
    uniform vec2 u_resolution;
    uniform float u_time;
    void main() {
      vec2 p = (2.0*gl_FragCoord.xy - u_resolution) / u_resolution.y;
      float ridge = p.y - 0.19*sin(3.0*p.x + u_time);
      float light = exp(-5.0*abs(ridge));
      vec3 hue = 0.5 + 0.5*cos(6.2831853*(0.12*p.x + 0.06*u_time + vec3(.1,.7,.5)));
      gl_FragColor = vec4(vec3(.008,.014,.025) + .82*light*hue, 1.0);
      #include <colorspace_fragment>
    }`
});
const quad = new THREE.Mesh(new THREE.PlaneGeometry(2,2), material);
quad.frustumCulled = false;
scene.add(quad);
const q = new URLSearchParams(location.search);
const reduce = matchMedia('(prefers-reduced-motion: reduce)');
let seconds = Number(q.get('t'));
if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('time');
function draw() {
  uniforms.u_time.value = seconds;
  renderer.render(scene,camera);
}
function reset() {
  renderer.setAnimationLoop(null);
  const w = canvas.clientWidth, h = canvas.clientHeight;
  if (!w || !h) return;
  renderer.setPixelRatio(Math.min(devicePixelRatio,2));
  renderer.setSize(w,h,false);
  renderer.getDrawingBufferSize(uniforms.u_resolution.value);
  draw();
  window.__ready = true;
  let last;
  if (!q.has('t') && !reduce.matches) renderer.setAnimationLoop(ms => {
    if (last != null) seconds += Math.min(.05, Math.max(0, (ms-last)/1000));
    last = ms; draw();
  });
}
window.addEventListener('resize',reset);
reduce.addEventListener('change',reset);
reset();
function dispose() {
  window.removeEventListener('resize',reset); reduce.removeEventListener('change',reset);
  renderer.setAnimationLoop(null); quad.removeFromParent();
  quad.geometry.dispose(); material.dispose(); renderer.dispose();
}
```

In an SPA call `dispose()` when the owning scene leaves. `__ready` signals a draw, **not** proof of correct pixels. For a texture shader await all `TextureLoader.loadAsync` results before that draw; report failures and keep a fallback. Supply `u_mouse` in the same units as the shader: subtract canvas rect origin, divide by CSS dimensions, flip Y when needed, then scale by drawing-buffer dimensions. For actual 3D geometry pass `vUv=uv` and use `projectionMatrix * modelViewMatrix * vec4(position,1.0)` instead of the clip-space shortcut.

**Compose the effect.** `runtime/media/shader-glsl/references/glsl-cookbook.md` provides local implementations of palette, value, gradient and simplex noise, fbm, domain warp, distance functions and texture transitions. Include each dependency once; a single fragment must have just one `main`. Use the following contracts when combining them:

- IQ-style cosine palette `a + b*cos(2π*(c*t+d))`: RGB vectors `a,b,c,d` control offset, amplitude, repetition and phase. For an aurora feed a slow band displaced by multi-scale noise; for plasma sum waves of different spatial axes before colouring. Keep one pinned `u_time`.
- Value noise interpolates four hashed cell values with `f*f*(3.0-2.0*f)` for local fraction `f`. Gradient noise interpolates dot products of gradient directions and corner offsets; simplex uses weighted triangle corners. Normalize signed noise before thresholding. Build fbm by accumulating several octaves (double frequency, halve amplitude, divide by weight sum); profile starting at three. For marble compute two offset fields, then sample `fbm(p + amount*vec2(nx,ny))`. Hash spatial coordinates, not wall time.
- SDFs are negative inside: circle `length(p)-r`, segment distance to the clamped projection (guard zero-length segments), rounded box `sdBox(p,b-r)-r` for outer half-extents `b`. Union = `min(a,b)`, intersection = `max(a,b)`, A minus B = `max(a,-b)`; check the helper's operand order. For smooth union use a strictly positive blend width. Inspect the zero contour then fill with `float w=max(.5*fwidth(d),.00001); float mask=1.0-smoothstep(-w,w,d);`. Never reverse `smoothstep` edges.

**Photo dissolve, not the time-driven field.** Keep the sized renderer. Use a separate quad with UVs and no aurora loop. Supply three loaded maps: two opaque sRGB photos pre-cropped to the viewport aspect (`THREE.SRGBColorSpace`) and one fixed grayscale noise texture (`THREE.NoColorSpace`). Pass the GLSL block below as a string. For direct display use sRGB renderer output and `colorspace_fragment` **after** the linear mix. For a linear target defer encoding to the final output pass. Raw WebGL needs the destination transfer function instead of Three.js includes.

```js
function photoDissolve(THREE, renderer, from, to, noise, fragmentShader) {
  const scene = new THREE.Scene(), camera = new THREE.Camera(), progress = {value: 0};
  const material = new THREE.ShaderMaterial({
    uniforms: {u_from: {value: from}, u_to: {value: to}, u_noise: {value: noise}, u_progress: progress},
    depthTest: false, depthWrite: false, toneMapped: false,
    vertexShader: `varying vec2 vUv; void main(){ vUv=uv; gl_Position=vec4(position,1.0); }`,
    fragmentShader
  });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2,2), material);
  quad.frustumCulled = false; scene.add(quad);
  return {
    draw(p) {
      if (!Number.isFinite(p)) throw new RangeError('progress');
      progress.value = Math.min(1, Math.max(0, p)); renderer.render(scene, camera);
    },
    dispose() { scene.remove(quad); quad.geometry.dispose(); material.dispose(); }
  };
}
```

```glsl
// Three.js ShaderMaterial. Bind a fixed grayscale noise map as data, not sRGB colour.
precision highp float;
uniform sampler2D u_from, u_to, u_noise;
uniform float u_progress;
varying vec2 vUv;
vec4 dissolve(sampler2D a, sampler2D b, vec2 uv, float p, float n) {
  float edge = mix(-0.06, 1.06, clamp(p,0.0,1.0));
  float amount = smoothstep(n-0.05, n+0.05, edge);
  return mix(texture2D(a,uv), texture2D(b,uv), amount);
}
void main() {
  float n = texture2D(u_noise, vUv).r;
  gl_FragColor = dissolve(u_from, u_to, vUv, u_progress, n);
  #include <colorspace_fragment>
}
```

Call `const fx = photoDissolve(THREE, renderer, a, b, noise, fragmentShader)`. Drive `fx.draw(seconds / duration)` with positive duration **or** normalized scroll, never both. `u_progress` moves a soft threshold through the noise; `u_time` alone won't animate this transition. `fx.dispose()` releases the quad; the caller owns the textures and renderer.

**Dissolve QA at progress 0, 0.5 and 1.** Freeze one `fx.draw(p)` per value with the same crop and noise. Check for banding and NaN blow-out even when the program linked. Isolate failures before adding more effects:

- **Endpoints:** progress 0 must show only A and progress 1 only B. Even at the noise extremes the threshold travels beyond the feather. A flat sRGB 128 patch should read near 128, not 55 (linear written directly) or 188 (double encoding).
- **Midpoint:** low-noise regions show B first, high-noise regions still show A. To isolate the colour path, set noise and progress both to exactly 0.5. Opaque black and white should mix to linear 0.5, about sRGB 188/255 after one output conversion. Use a constant noise value for this check; 8-bit 128/255 is not exactly 0.5.
- **Banding:** visible steps across a soft gradient are not a compile error. Inspect noise alone, then the grayscale `amount` mask. Replace the noise sample with `vUv.x` to separate coarse or compressed input from shader precision. Try `highp`, a higher-precision source or intermediate, and a wider feather. If only the final 8-bit output bands, try fixed spatial dither of about ±0.5/255 in display space, away from the exact endpoints. Keep the dither fixed across frames and check for flicker during playback.
- **Transparent inputs:** the shader as written assumes opaque photos. For cutouts, decode straight RGB to linear light, premultiply by alpha, then mix RGB and alpha together. If the source is already premultiplied in sRGB, first divide by positive alpha in that space; at zero alpha set RGB to zero. Don't multiply a linear premultiplied input twice.
- **Linear intermediate:** halfway from opaque red to transparent black expect premultiplied RGBA `(0.5,0,0,0.5)` or straight `(1,0,0,0.5)`. Keep the former in a linear premultiplied target, with no display conversion.
- **Direct sRGB output:** use an alpha-enabled canvas and match its alpha convention. At both endpoints and every intermediate frame, divide the mixed linear RGB by alpha **only if alpha is positive**, else use zero RGB. Encode that straight RGB once (`colorspace_fragment`); never encode alpha. For a premultiplied canvas multiply the encoded RGB by alpha **after** conversion, exactly once. For straight output skip that multiplication. Encoding the premultiplied midpoint directly gives red ≈188 over alpha 128 and bright fringes.
- **Check premultiplied sRGB RGBA8** before any background blend. At progress 0, 0.5 and 1 with noise 0.5 expect `(255,0,0,255)` → `(128,0,0,128)` → `(0,0,0,0)`. As a separate endpoint test, straight linear red 0.5 at alpha 0.5 should give about `(94,0,0,128)`. Inspect edges over both black and white.

**NaN blow-out:** negative bases in `pow` or negative inputs to `log` are outside the GLSL domain. They can produce NaN and show up as white pixels, garbage colours or black flecks; the exact result is undefined. `log(0)`, `pow(0.0, e)` for `e <= 0.0`, zero divisors and normalizing zero are unsafe too. In GLSL ES 3.00 paint `any(isnan(rgb)) || any(isinf(rgb))` magenta **before** clamping or encoding. Inspect earlier operands too: invalid math need not propagate a NaN. Guard the source operation, not the final colour. For finite inputs representing nonnegative light and a fixed positive exponent:

```glsl
vec2 safeLight(float intensity, float luminance) {
  float highlight = pow(max(intensity, 0.0), 2.2);
  float exposure = log(max(luminance, 0.0001));
  return vec2(highlight, exposure);
}
```

If negative values carry meaning, choose an explicit signed mapping instead of blindly clipping. Test inputs −1, 0 and 1 at a frozen time, visualize invalid intermediates, then compare after the fix. A black frame alone does not establish a compile error or a NaN.

For a wipe use UV.x instead of noise. For displacement sample `u_disp.r-.5` and shift A by `p*offset`, B by `-(1.0-p)*offset` before mixing. For a ripple use a radial wave along `v/max(length(v),.0001)` from the pointer. For glitch hash `floor(uv.y*rows)` and a quantized time, shift selected rows, sample R and B on opposite sides of G, and mix **both** images (see the bundled cookbook). Multiply all aberration offsets by `4.0*p*(1.0-p)` so entrance and exit remain clean. For postprocessing render the scene to a separate target and sample that texture, never the currently bound destination.

**Precision, portability and cost.**

- WebGL 1 / GLSL ES 1.00 has restrictive loop/index rules: use constant bounded loops for portability. Acquire `OES_standard_derivatives` and enable `#extension GL_OES_standard_derivatives : enable` before code for `fwidth` or supply a resolution-based edge. Non-power-of-two textures there require clamp-to-edge wrapping and non-mipmapped minification. This is **not** a blanket WebGL 2 restriction.
- Raw WebGL 2 / GLSL ES 3.00: put `#version 300 es` first, supply float precision, change vertex `attribute` to `in`, `varying` to paired `out`/`in`, `texture2D` to `texture`, and declare `out vec4 fragColor` instead of `gl_FragColor`. Dynamic loops, `texelFetch`, `textureLod` and integer operations are available; still bound cost. For Three.js `glslVersion: THREE.GLSL3` lets Three insert the version; don't insert it twice. Check the installed shader chunks before migrating.
- Request `highp` for large domains, time and noise. If unavailable, keep coordinates near zero and use a simpler fallback. Check gradient banding at actual precision. For heavy shaders test lower DPR, fewer samples/octaves, avoiding dependent reads or a half-size render target; update `u_resolution` for that target. Measure rather than assuming `mix` always beats a branch.

**Verify.** For a reviewed offline HTML file, follow `runtime/media.md`. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" shader.html 0 0.5 1` for a one-second transition and `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Compare progress 0, 0.5 and 1, repeated times, a narrow aspect, reduced motion and a missing texture. Check actual pixels as well as console and logs. Dispose owned maps, targets, geometry and materials, and only retire the renderer if this view owns it.

## Run and dispose Three.js scenes

**Choose one renderer and one clock.** In vanilla Three.js use `renderer.setAnimationLoop`, not frame counts. On current releases `THREE.Clock` is deprecated: use `THREE.Timer`, call `timer.update(ms)` once with the loop timestamp in milliseconds, then share `timer.getDelta()` in **seconds**. If `Timer` isn't available, difference the timestamps. For a project already supplying an older `Clock`, pass it as the fourth argument below: use `clock.getDelta()` exactly once per frame **instead**. In React Three Fiber use `useFrame`'s delta; never install this extra loop there.

```js
function runLoop(THREE, renderer, render, clock) {
  const timer = !clock && typeof THREE.Timer === 'function' ? new THREE.Timer() : null;
  let last;
  renderer.setAnimationLoop(ms => {
    timer?.update(ms);
    const seconds = clock ? clock.getDelta() : timer ? timer.getDelta() : (ms-last)/1000;
    const dt = last == null ? 0 : Math.max(0, Math.min(.05, seconds));
    last = ms;
    render(dt);
  });
  return () => { renderer.setAnimationLoop(null); timer?.dispose(); };
}
```

**5,000 repeated trees plus a walking character:** one `InstancedMesh` per compatible geometry/material group, one mixer for the independent character and one frame loop for both. Use `place(0)` once for static trees. With the `clips` and `place` recipes below, `rig.play('Idle')` at load and `rig.play('Walk')` on change start the crossfade. Use `const stop = runLoop(THREE, renderer, dt => { rig.mixer.update(dt); renderer.render(scene, camera); })`. For wind, accumulate `t += dt` and call `place(t)` before rendering. On a 4K retina screen cap DPR at 2, then compare 1: instancing saves draw calls, not fill rate. Call `stop()` before disposing the rig. Never run two callbacks on the same renderer.

**Standalone starter.** Supply a sized host, a poster fallback and an approved local import map resolving `three` and `three/addons/` from the same release. Put `runLoop` above and this starter in one module. Suspend when hidden; restart with a zero delta so time in another tab doesn't teleport the model.

```js
import * as THREE from 'three';
function mountScene(host) {
  const query = new URLSearchParams(location.search);
  let elapsed = Number(query.get('t')), stop;
  if (!Number.isFinite(elapsed) || elapsed < 0) throw new RangeError('time');
  const renderer = new THREE.WebGLRenderer({antialias:true});
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42,1,.1,100);
  camera.position.z = 5;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshNormalMaterial());
  scene.add(mesh);
  host.append(renderer.domElement);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  function paint(t) { mesh.rotation.y = .7*t; renderer.render(scene,camera); }
  function frame(dt) { elapsed += dt; paint(elapsed); }
  function resize() {
    stop?.(); stop = undefined;
    const w = host.clientWidth, h = host.clientHeight;
    if (!w || !h) return;
    camera.aspect = w/h; camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(w,h);
    paint(elapsed); window.__ready = true;
    if (!query.has('t') && !reduce.matches && !document.hidden) stop = runLoop(THREE, renderer, frame);
  }
  const observer = new ResizeObserver(resize); observer.observe(host);
  reduce.addEventListener('change',resize); document.addEventListener('visibilitychange',resize);
  resize();
  return () => {
    stop?.(); observer.disconnect();
    reduce.removeEventListener('change',resize); document.removeEventListener('visibilitychange',resize);
    mesh.removeFromParent(); mesh.geometry.dispose(); mesh.material.dispose();
    renderer.dispose(); renderer.domElement.remove();
  };
}
```

Call `const stop = mountScene(host)` after layout; call `stop()` when leaving. Give the host independent CSS width/height, not dimensions derived from the child canvas. `MeshNormalMaterial` makes the first geometry test independent of lights. For a lit GLTF use `MeshStandardMaterial` with a key light and environment, or baked lighting/matcaps to reduce shadow passes. Check object scale, camera near/far, bounds, colour management and asset errors before replacing a black scene.

**GLTF clip lifecycle.** Load via `GLTFLoader` from `three/addons/loaders/GLTFLoader.js`, e.g. `await new GLTFLoader().loadAsync(url)` inside a guarded async setup. Show a poster on failure. If the component has gone away when loading finishes, release the unused result according to cache ownership; do not attach it to a stale scene. Add `gltf.scene` and create one mixer per independent animated root. `gltf.animations` is an array: inspect names, durations and tracks before selecting Idle/Walk. Avoid guessing a missing clip or silently overwriting duplicate names.

```js
function clips(THREE, gltf) {
  const mixer = new THREE.AnimationMixer(gltf.scene);
  const actions = new Map();
  for (const clip of gltf.animations) {
    if (actions.has(clip.name)) throw new Error('Duplicate clip: '+clip.name);
    actions.set(clip.name, mixer.clipAction(clip));
  }
  let active, returnTo;
  function play(name, next = null) {
    const target = actions.get(name);
    if (!target || (next !== null && !actions.has(next))) throw new Error('Missing clip');
    if (active === target && !target.paused && returnTo === next) return;
    const previous = active;
    returnTo = next; active = target;
    target.reset().setEffectiveTimeScale(1).setEffectiveWeight(1);
    target.setLoop(next === null ? THREE.LoopRepeat : THREE.LoopOnce, next === null ? Infinity : 1);
    target.clampWhenFinished = next !== null;
    target.play();
    if (previous && previous !== target) previous.crossFadeTo(target,.24,false);
  }
  function finished(event) {
    if (event.action === active && returnTo !== null) play(returnTo);
  }
  mixer.addEventListener('finished',finished);
  return {mixer, play, dispose() {
    mixer.removeEventListener('finished',finished); mixer.stopAllAction();
    mixer.uncacheRoot(gltf.scene);
  }};
}
```

Call `rig.play('Idle')` at load, `rig.play('Walk')` on change and `rig.play('Jump','Idle')` for a one-shot. In the **existing** loop call `rig.mixer.update(dt)` before rendering, never pass elapsed time. Serialize rapid commands or explicitly cancel superseded fades. For a partial-body layer filter tracks to the intended bones first, then set effective weights on simultaneously playing actions; weighting alone is not a body mask. Extract a frame range with `THREE.AnimationUtils.subclip(clip,name,startFrame,endFrame,fps)`. On teardown run `rig.dispose()` before releasing the root. For a frozen single clip start a fresh action and use `mixer.setTime(seconds)`; for blends, physics or a damped camera replay the same transition events and fixed deltas from reset instead.

**Camera and instances.** Clamp `scrollY / Math.max(1, scrollHeight-innerHeight)` to 0–1. Store this goal on scroll, not layout reads per object. Use `camera.position.lerp(goal,1-Math.exp(-5*dt))` and `camera.lookAt(focus)`, or evaluate a `CatmullRomCurve3` via `curve.getPointAt(progress, goal)`. Use a static framing under reduce. For a forest share one mesh/material pair per compatible geometry/material group. Merge static compatible geometry with `BufferGeometryUtils.mergeGeometries` or use `InstancedMesh` for repeated geometry. Reuse one transform and colour; `positions` contains seeded Vector3s:

```js
const forest = new THREE.InstancedMesh(geometry, material, positions.length);
const pose = new THREE.Object3D(), tint = new THREE.Color();
forest.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
function place(t) {
  positions.forEach((point, i) => {
    pose.position.copy(point); pose.rotation.z = .03*Math.sin(t+i);
    pose.updateMatrix(); forest.setMatrixAt(i,pose.matrix);
    forest.setColorAt(i,tint.setHSL(.27,.5,.33+.05*Math.sin(t+i)));
  });
  forest.instanceMatrix.needsUpdate = true;
  if (forest.instanceColor) forest.instanceColor.needsUpdate = true;
}
place(0); forest.computeBoundingSphere(); scene.add(forest);
```

Set dynamic usage before first upload only for changing data. For a static forest run once. For animation call `place(t)` before rendering and recompute or conservatively expand bounds when motion changes the envelope. Profile `renderer.info.render.calls`, triangles and fill rate separately; a draw-call reduction cannot fix every fragment bottleneck.

**React Three Fiber.** Use `<Canvas dpr={[1,2]}>`, declarative meshes and `useFrame` inside Canvas. Mutate refs with delta, not `setState` per frame. Negative callback priorities order work without taking over rendering; a positive priority requires someone to render. With drei, `useGLTF(url)` may share an object; clone independently animated skinned instances with `SkeletonUtils.clone` and keep shared maps alive. Bind `useAnimations(animations, group)` to the rendered root and fade actions on state changes; it already updates its mixer. Don't add a second mixer loop.

```jsx
function Rail({curve}) {
  const scroll = useScroll();
  useFrame(({camera}) => {
    curve.getPointAt(scroll.offset, camera.position);
    camera.lookAt(0, -scroll.range(.2,.5)*2, 0);
  });
  return null;
}
// Inside Canvas: <ScrollControls pages={3} damping={.18}><Rail curve={curve}/></ScrollControls>
```

Use `scroll.curve(start,length)` for a bell-shaped fade and `<Scroll html>` for accompanying DOM content. Don't combine camera controls that fight for the same transform. Under reduced motion avoid the moving rail. For costly scenes start with a measured DPR cap, compare 1 vs 2, then use drei `PerformanceMonitor` callbacks to lower or raise Canvas DPR with bounds and hysteresis. Avoid reacting to a single slow frame.

**Pointer follow, separate from the scroll rail.** Mount `PointerScene` in a sized container (try 320×240), passing the live reduced-motion flag as `reduce`. Use the project's approved React, Three and `@react-three/fiber` packages. This decorative marker follows Canvas pointer coordinates, not DOM pixels: +Y points up. It trails the last pointer, not the camera, and never drives selection.

```js
import { createElement as h, useLayoutEffect, useRef } from 'react';
import { Canvas, useFrame, useThree } from '@react-three/fiber';

function axis(value) {
  return Number.isFinite(value) ? Math.max(-1, Math.min(1, value)) : 0;
}
function Marker({reduce}) {
  const mark = useRef(null);
  const invalidate = useThree(state => state.invalidate);
  useLayoutEffect(() => {
    if (reduce && mark.current) {
      mark.current.position.x = mark.current.position.y = 0;
      invalidate();
    }
  }, [reduce, invalidate]);
  useFrame(({pointer}, delta) => {
    if (reduce || !mark.current) return;
    const p = mark.current.position;
    const dt = Number.isFinite(delta) ? Math.min(.05, Math.max(0, delta)) : 0;
    const gain = -Math.expm1(-10 * dt);
    p.x += (.6 * axis(pointer.x) - p.x) * gain;
    p.y += (.4 * axis(pointer.y) - p.y) * gain;
  });
  return h('mesh', {ref:mark}, h('sphereGeometry', {args:[.12, 24, 16]}),
    h('meshBasicMaterial', {color:'#40e0c0', toneMapped:false}));
}
export function PointerScene({reduce = true}) {
  return h(Canvas, {'aria-hidden':true, dpr:[1,2], camera:{position:[0,0,3], fov:50},
    frameloop:reduce ? 'demand' : 'always'},
    h(Marker, {reduce}), h('color', {attach:'background', args:['#102331']}));
}
```

Hold the pointer at top right: the centre approaches `(0.6, 0.4)` world units, covering about 63% of the distance in 100 ms at 30, 60 or 120 Hz. The 50 ms delta cap limits jumps after a hidden tab. Verify rapid reversal, both axes, and a live switch to reduce: centre immediately, redraw once on demand, then ignore pointer motion. Don't add a second RAF loop.

**Postprocessing.** For Three's addons instantiate `EffectComposer(renderer)`, add `new RenderPass(scene,camera)`, then `new UnrealBloomPass(new THREE.Vector2(w,h),.7,.3,.9)`, optional `new BokehPass(scene,camera,{focus:5,aperture:.0002,maxblur:.01})` and a final `OutputPass` for output conversion. Render with `composer.render(dt)` **instead of** `renderer.render`. On resize sync `composer.setPixelRatio(renderer.getPixelRatio())` and `composer.setSize(w,h)`. Use HDR emissive values above the bloom threshold and verify focus against the camera distance. In R3F the corresponding `@react-three/postprocessing` pipeline nests `<Bloom luminanceThreshold={.9} intensity={.7}/>` and `<DepthOfField focusDistance={.05} focalLength={.03} bokehScale={2}/>` inside its `<EffectComposer>`. The parameters aren't interchangeable between libraries. Compare passes one at a time at target resolution.

**Dispose by ownership, not by reachability.** `scene.remove(mesh)` only detaches it. `material.dispose()` doesn't free texture maps. Record **exclusively owned** objects when acquiring them; a set deduplicates shared slots, not consumers. Never infer exclusive ownership just because a node is reachable. For a privately loaded scene record geometries, materials, texture maps (including shader uniform textures), skeletons and any instanced meshes in `owned`. For shared or cached resources use leases/reference counts outside this set. A render target owns its attachments: don't separately register its texture. This traversal covers ordinary materials and uniform arrays; release external resources separately.

```js
function releaseRoot(root, owned) {
  function release(resource) {
    if (resource && owned.delete(resource)) resource.dispose();
  }
  function texture(value) {
    if (Array.isArray(value)) value.forEach(texture);
    else if (value?.isTexture) release(value);
  }
  root.removeFromParent();
  root.traverse(node => {
    release(node.geometry);
    for (const mat of [node.material].flat()) {
      if (!mat) continue;
      Object.values(mat).forEach(texture);
      for (const uniform of Object.values(mat.uniforms || {})) texture(uniform?.value);
      release(mat);
    }
    release(node.skeleton);
    if (node.isInstancedMesh) release(node);
  });
}
```

1. Stop your loop (`setAnimationLoop(null)` for a dedicated renderer), unsubscribe input, resize, timers, observers and controls, and stop/uncache mixer actions. Guard late loader results. Don't stop a shared Canvas for one component.
2. Detach and release owned roots. Ordinary Object3D, Mesh, Group, Scene, cameras and math objects generally need no disposal. InstancedMesh buffers, skeleton bone textures (via `skeleton.dispose()`), light shadows, helpers and specialized objects can require it. Check `scene.environment`, `background`, custom uniform structs, depth materials, loaders and owned ImageBitmap sources not reachable through the main material. Close exclusive bitmaps after their final consumer.
3. Dispose independent render targets and owned passes (`pass.dispose?.()`), then `composer.dispose()` for its internal targets; avoid double-freeing attachments. Release remaining owned resources and inspect unexpected leftovers. On final retirement only, `renderer.dispose()` and remove its canvas. `forceContextLoss()` is optional for a permanently discarded private context, **not** routine shared-view teardown.
4. R3F usually disposes attached declarative resources. A borrowed `<primitive object={scene}/>` and imperative allocations outside its tree need an owner. Prefer effect-owned creation/cleanup for disposable work; if using `useMemo` to stabilize a private geometry, pair `useEffect(() => () => geometry.dispose(), [geometry])` with that exact instance. For ref-owned resources capture the actual object in setup instead of reading a later `ref.current` on cleanup. `dispose={null}` disables automatic subtree disposal, so assign a final owner. Use `useGLTF.clear(url)` or `useLoader.clear(GLTFLoader,url)` only after all consumers release; evicting a cache is **not** GPU disposal. Test development remounts and dependency changes.

**Leak test and delivery.** On the **same** live renderer, warm up, record `renderer.info.memory` (R3F `useThree().gl.info.memory` inside Canvas), mount, render the loaded scene, unmount, allow pending disposals and render again. Repeat ten times and compare geometry/texture counts, programs, canvas count, listeners and frame callbacks to the warmed baseline. Persistent caches can leave a nonzero plateau; investigate a rising trend rather than promising zero or comparing brand-new renderers. Check that another consumer still renders the same shared model after its sibling leaves.

For a reviewed local standalone scene wait for assets and actual render before `window.__ready = true`. Follow `runtime/media.md`: `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Check seeded replay, clipping, resize, reduced motion and missing asset fallback. Capture a real clip crossfade and verify disposal; three frozen frames alone do not demonstrate a leak-free live scene.
