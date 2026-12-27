<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Motion backgrounds

## Put a slow, seamless motion layer behind readable text

Start with real copy over a static base. Check contrast against the brightest and darkest patch behind each line; add a stationary scrim if needed. Choose one noninteractive layer:

- **Soft pools of light:** layered CSS gradients with transform keyframes are the cheapest starting point here: one moving layer, no canvas, simulation or JavaScript. Drift over 8–30 s. Check paint time on the target device; blur, oversized layers and many gradients can erase that advantage.
- **Linked dots:** 2D canvas. All-pairs is usually fine up to about 120 dots. Above that, switch to a spatial hash; at 300 use a grid, not 44,850 pair tests per frame. Cap device pixel ratio at 2 and keep distances in CSS pixels.
- **Flowing bands:** one shader pass if the target GPU can sustain it; otherwise use the still.

Use one clock. Stop when hidden or offscreen; draw one static frame for reduced motion. For a standalone page inline only reviewed local code and assets. No remote dependencies or automatic installs.

### First choice: a CSS mesh without JavaScript

Use a relatively positioned, isolated `.hero`, and place the message in a positioned child above the pseudo-element. The negative inset covers the full travel. The gradient layer moves as one rather than rebuilding its stops every frame.

```css
.hero { position:relative; isolation:isolate; overflow:hidden; background:#132430; color:white }
.hero::before {
  content:""; position:absolute; z-index:-1; inset:-12%; pointer-events:none;
  background:
    radial-gradient(ellipse at 24% 38%, #368d816b, transparent 52%),
    radial-gradient(ellipse at 72% 18%, #7769b354, transparent 46%),
    radial-gradient(ellipse at 64% 82%, #ad633641, transparent 48%);
  animation: tide 18s ease-in-out infinite;
}
@keyframes tide { 0%,100% {transform:translate(0)} 50% {transform:translate(5%,4%)} }
.hero[data-paused]::before { animation-play-state: paused }
@media (prefers-reduced-motion:reduce) { .hero::before { animation:none } }
```

For softer overlapping pools, instead position three empty circles, each about half the container width, at the gradient centers. Blur them as a group, e.g. 48 px, and keep the same transform on their wrapper. Size the bleed to include the blur radius. Check paint cost before using blend modes. CSS alone doesn't know whether this specific hero is offscreen: let the host toggle `data-paused` for hidden or non-intersecting states. Leave that adapter separate for a CSS-only request.

**Optional host adapter.** The CSS still works with no script. If explicit pauses are required, give the host sole ownership of `data-paused`. Mount once per layer with `const stopDrift = observeDrift(hero)` and call `stopDrift()` before removing it. Keep any user pause control independent (for example, `.hero[data-user-paused]::before { animation-play-state: paused }`) so coming back onscreen never overrides it. With no visibility signals, leave the layer still. Reduced motion is handled by the CSS above.

```js
function observeDrift(hero) {
  hero.setAttribute('data-paused', '');
  if (!('hidden' in document) || typeof IntersectionObserver !== 'function') return () => {};
  let visible = false, disposed = false;
  const sync = () => hero.toggleAttribute('data-paused', disposed || document.hidden || !visible);
  const observer = new IntersectionObserver(entries => {
    visible = entries[entries.length - 1].isIntersecting;
    sync();
  });
  document.addEventListener('visibilitychange', sync);
  observer.observe(hero);
  return () => {
    disposed = true;
    document.removeEventListener('visibilitychange', sync);
    observer.disconnect();
    sync();
  };
}
```

Check the combined gates: scroll the hero out, hide the tab, scroll back while hidden, then reveal. The layer must stay paused until both conditions clear. Switch reduced motion on while visible: one static background, no drift. Without an adapter do not claim an offscreen pause just because a browser may throttle work.

### Canvas constellation: random access, not a random walk

`draw(seconds)` budgets 8–100 dots by CSS area. To set an explicit density use `draw(seconds,300)` or pass `t => draw(t,300)` to the clock. Use a fixed, tested count, not raw URL input. For the larger field, make grid cells one link radius (120 CSS px) wide. Insert each dot **after** testing its cell and eight neighbors so no pair is drawn twice. Compare against brute force across cell boundaries and negative coordinates.

```js
function dot(i, seconds, w, h, pointer = null) {
  const unit = k => { const n = Math.sin((i+1)*73 + k*17)*10007; return n-Math.floor(n); };
  const a = 2*Math.PI*((seconds % 12)/12 + unit(0));
  let x = w*unit(1) + 13*Math.cos(a), y = h*unit(2) + 8*Math.sin(2*a);
  if (pointer) {
    const dx = x-pointer[0], dy = y-pointer[1], d = Math.hypot(dx,dy);
    const push = 16*Math.max(0,1-d/100)/Math.max(1,d);
    x += dx*push; y += dy*push;
  }
  return [x,y];
}
function links(points, radius, line) {
  const cells = new Map();
  let checks = 0;
  points.forEach(([x,y],i) => {
    const cx = Math.floor(x/radius), cy = Math.floor(y/radius);
    for(let u=cx-1;u<=cx+1;u++) for(let v=cy-1;v<=cy+1;v++) {
      for(const j of cells.get(`${u}:${v}`) || []) {
        checks++;
        const dx=x-points[j][0], dy=y-points[j][1];
        if (dx*dx+dy*dy < radius*radius) line(j,i,1-Math.hypot(dx,dy)/radius);
      }
    }
    const key = `${cx}:${cy}`;
    if (!cells.has(key)) cells.set(key,[]);
    cells.get(key).push(i);
  });
  return checks;
}
```

**Check the search.** Lay dots 80 px apart in 12 columns: `points[i] = [80*(i%12), 80*Math.floor(i/12)]`. With radius 120 and 120 dots, all-pairs costs `120 × 119 / 2 = 7,140` checks. `links` tests 852 candidates; both draw 416 lines. With 300 dots in 20 columns, expect 2,351 grid checks vs 44,850, drawing 1,097 lines. A single crowded cell is still quadratic. These are counts, not speedups. Time the whole frame including buckets and strokes against 16.7 ms at 60 Hz on the target phone.

On resize, set `canvas.width` and `height` to rounded CSS dimensions times `dpr = Math.min(devicePixelRatio,2)` and reset `ctx.setTransform(dpr,0,0,dpr,0,0)`; keep all coordinates in CSS pixels. For hover, read pointer position relative to the host rectangle and reset to `null` on leave. For captures fix it to `null`. With the dimensions `w, h`, Canvas 2D context `ctx` and optional `pointer` in scope:

```js
function draw(seconds, count = Math.max(8, Math.min(100, Math.round(w*h/5000)))) {
  // Fail before allocation, not by silently thinning the requested field.
  if (!Number.isInteger(count) || count < 1 || count > 1000)
    throw new RangeError('Use 1–1000 dots or profile a larger budget first');
  const radius = 120;
  const p = Array.from({length: count}, (_,i) => dot(i,seconds,w,h,pointer));
  ctx.clearRect(0,0,w,h);
  ctx.fillStyle = ctx.strokeStyle = '#9ecfc5';
  function line(i,j,alpha) {
    ctx.globalAlpha = 0.22*alpha;
    ctx.beginPath(); ctx.moveTo(...p[i]); ctx.lineTo(...p[j]); ctx.stroke();
  }
  if (count > 120) links(p,radius,line);
  else for (let i=0; i<count; i++) for (let j=0; j<i; j++) {
    const d = Math.hypot(p[i][0]-p[j][0], p[i][1]-p[j][1]);
    if (d < radius) line(j,i,1-d/radius);
  }
  ctx.globalAlpha = 0.65;
  for (const [x,y] of p) ctx.fillRect(x-1,y-1,2,2);
  ctx.globalAlpha = 1;
}
```

### Aurora: a closed path through a noise field

Check **repeat length** before changing speed. Wrapping the clock hides the error at exactly 12 s: just before reset, the sample has advanced 0.37 cells, not returned to its start.

- **Tiled scroll:** move a whole number of *tiles* per loop. For a one-cell repeat, replace 0.37 with 1 cell per 12 s (1/12 cell/s). For a four-cell repeat use 4, 8, … cells, not 1. Wrap lattice neighbours at tile boundaries and check every octave.
- **Nonperiodic noise:** no whole-cell shift guarantees a match. Instead sample a fixed seeded field at `(x/scale + cos(a), y/scale + sin(a))` with `a = 2π × (t % period) / period`. Use that orbit at every octave; no extra linear time drift. The shader below uses **18 s**. For **12 s**, change both `18.` constants in the phase calculation to `12.`; keep `uTime` in seconds.

For a local Three.js project, store the following GLSL as `fragmentShader`. The dark base stays stable even when the band moves across text. Use a WebGL-compatible shader material with the project's normal color-space output handling; check the emitted values on the target renderer.

```glsl
uniform vec2 resolution, cursor;
uniform float uTime;
float sampleCell(vec2 i) {
  vec3 q = fract(vec3(i, i.x) * vec3(.123, .137, .171));
  q += dot(q, q.yzx + 19.1);
  return fract((q.x + q.z)*q.y);
}
float field(vec2 p) {
  vec2 i = floor(p), k = smoothstep(vec2(0.),vec2(1.),fract(p));
  float lo = mix(sampleCell(i), sampleCell(i+vec2(1.,0.)), k.x);
  float hi = mix(sampleCell(i+vec2(0.,1.)), sampleCell(i+vec2(1.)), k.x);
  return mix(lo,hi,k.y);
}
void main() {
  vec2 p = (gl_FragCoord.xy - resolution*.5)/resolution.y + cursor*.025;
  float a = 6.2831853 * mod(uTime,18.) / 18.;
  vec2 orbit = .35*vec2(cos(a),sin(a));
  vec2 q = p*2.7;
  float n = 0., weight = .5;
  for(int i=0; i<5; ++i) {
    n += weight * field(q + orbit);
    q = q*2.03 + 7.; weight *= .5;
  }
  float band = 1. - smoothstep(.02,.36,abs(p.y + .52*(n-.5)));
  vec3 tint = mix(vec3(.025,.085,.095),vec3(.065,.04,.12),n);
  gl_FragColor = vec4(mix(vec3(.006,.014,.025),tint,band),1.);
  #include <colorspace_fragment>
}
```

```js
function aurora(THREE, canvas, fragmentShader) {
  const gpu = new THREE.WebGLRenderer({canvas, antialias:false});
  const scene = new THREE.Scene(), camera = new THREE.Camera();
  const uniforms = {resolution:{value:new THREE.Vector2()}, cursor:{value:new THREE.Vector2()}, uTime:{value:0}};
  const material = new THREE.ShaderMaterial({uniforms, fragmentShader,
    vertexShader:'void main(){gl_Position=vec4(position.xy,0.,1.);}'});
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2,2),material);
  quad.frustumCulled = false; scene.add(quad);
  return {
    resize(w,h) {
      gpu.setPixelRatio(Math.min(devicePixelRatio,2));
      gpu.setSize(w,h,false); gpu.getDrawingBufferSize(uniforms.resolution.value);
    },
    pointer(x,y) { uniforms.cursor.value.set(x,y); },
    draw(t) { uniforms.uTime.value=t; gpu.render(scene,camera); },
    destroy() { quad.geometry.dispose(); material.dispose(); gpu.dispose(); }
  };
}
```

Call `resize` with positive element dimensions before the first draw and whenever they change. Normalize the pointer to −1…1, y positive up; reset to `(0,0)` on leave and for stills. Check shader compilation, including the color chunk against the installed revision. On failure keep the CSS still and report the missing capability rather than retrying the GPU every frame.

### One clock for either canvas

Use the 2D `draw` **or** `aurora(...).draw`. Exclude hidden time, cancel work instead of polling, and recompute all visibility gates together. A preference change should freeze at one safe frame and turning motion back on must not create another loop.

```js
function motionClock(draw, request = requestAnimationFrame, cancel = cancelAnimationFrame) {
  let ticket = null, last = null, seconds = 0;
  function tick(now) {
    if (last !== null) seconds += (now-last)/1000;
    last = now; draw(seconds); ticket = request(tick);
  }
  return {update(visible, reduced) {
    if (!visible || reduced) {
      if (ticket !== null) cancel(ticket);
      ticket = last = null;
      if (visible && reduced) draw(0);
    } else if (ticket === null) ticket = request(tick);
  }};
}
```

```js
function attach(host, draw) {
  const mq = matchMedia('(prefers-reduced-motion: reduce)'), clock = motionClock(draw);
  let inside = false, disposed = false;
  const sync = () => clock.update(!disposed && inside && !document.hidden, mq.matches);
  const io = new IntersectionObserver(([entry]) => { inside = entry.isIntersecting; sync(); });
  io.observe(host);
  mq.addEventListener('change',sync); document.addEventListener('visibilitychange',sync);
  return () => {
    disposed = true; sync(); io.disconnect();
    mq.removeEventListener('change',sync); document.removeEventListener('visibilitychange',sync);
  };
}
```

Use `const stop = attach(host,draw)` only for live motion. On teardown call `stop()`, disconnect resize and pointer handlers and release GPU resources. For reduced motion after a resize, redraw the static frame. If visibility APIs are absent, draw a still.

### Freeze and inspect

For a reviewed standalone page, read `const raw = new URLSearchParams(location.search).get('t')` before attaching a clock. Absent means live; `?t=0` means **frozen**. Await local assets and `document.fonts.ready`, size once and, for finite nonnegative seconds, call `draw(Number(raw))` just once. This sets `uTime` directly for the shader. For the CSS preview, pause the hero's animations via `hero.getAnimations({subtree:true})` and set each `currentTime = 1000 * Number(raw)`; don't ship that optional test adapter as a second driver. Set `window.__ready = true` only after drawing, not on error.

Read `runtime/media.md` first. From a new working directory with a trusted offline page, for the 12 s example:

```sh
MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" bg.html 0 6 12
"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-6.png frame-12.png
```

For the unchanged 18 s shader use 0, 9 and 18. With seed, pointer and viewport fixed, require matching pixels at zero and one period. Also compare adjacent steps across the seam: for 12 s at 30 fps inspect frames 358 → 359 → 0 → 1. Reject a jump, stall or velocity change; export 0…359 only. Inspect the sheet for clipping, banding and legibility with real copy. Check console errors, reduced motion, offscreen and hidden tabs; verify a single clock resumes.
