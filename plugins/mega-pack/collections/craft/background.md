<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Motion backgrounds

## Put a slow, seamless motion layer behind readable text

Start with the **actual foreground** and a static base that passes contrast. For soft light choose CSS; for linked dots choose 2D canvas; for shifting bands use a shader only if the target GPU handles it. Keep a single background below the content, decorative and noninteractive. Add a stationary scrim above it when necessary. Check the brightest and darkest patch behind each line, not the average scene. Keep a still available for reduced motion, missing libraries, lost contexts and weak devices.

Deliver the requested layer or a standalone local HTML example with the approved text. Inline reviewed code and local assets if a single file is required. No remote dependencies or automatic installs. Use **one** motion driver, subtle contrast and a period of about 8–30 seconds. Keep camera/pointer offsets small; they must never move the text or steal clicks.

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

### Canvas constellation: random access, not a random walk

Start with 80–120 dots and a 120 CSS px link distance. At 120 dots all-pairs costs 7,140 checks; at 300 it's 44,850. Profile on the target phone. For the larger field use a cell width equal to the link distance. Insert each point **after** searching its cell and eight neighbors: every pair has exactly one later endpoint. A dense clump can still be quadratic. Compare the edge set to brute force, including points across cell boundaries and negative coordinates.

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

**Budget the distance tests separately from drawing.** A 120-point all-pairs baseline costs `120 × 119 / 2 = 7,140` comparisons per frame (428,400/s at 60 fps). For a repeatable grid comparison use `points[i] = [80*(i%12), 80*Math.floor(i/12)]` with radius 120. `links` returns 852 candidate checks on this 12×10 arrangement and calls `line` 416 times. Brute force must draw the same 416 links. At 300 points in 20 columns the grid does 2,351 checks versus 44,850, drawing 1,097 links. A single crowded cell still costs all 7,140 at 120. Start with all-pairs up to about 120 if the full frame fits the 16.7 ms budget at 60 Hz; at 300 start with the grid. Time the same seeded frames on device, including bucket creation and strokes. These are counts, not measured speedups.

On resize, set `canvas.width` and `height` to rounded CSS dimensions times `dpr = Math.min(devicePixelRatio,2)` and reset `ctx.setTransform(dpr,0,0,dpr,0,0)`; keep all coordinates in CSS pixels. For hover, read pointer position relative to the host rectangle and reset to `null` on leave. For captures fix it to `null`. With the dimensions `w, h`, Canvas 2D context `ctx` and optional `pointer` in scope:

```js
function draw(seconds) {
  // Use CSS area, not device pixels: a narrow banner cannot support a full field.
  const count = Math.max(8, Math.min(100, Math.round(w*h/5000)));
  const p = Array.from({length: count}, (_,i) => dot(i,seconds,w,h,pointer));
  ctx.clearRect(0,0,w,h);
  ctx.fillStyle = ctx.strokeStyle = '#9ecfc5';
  links(p,120,(i,j,alpha) => {
    ctx.globalAlpha = 0.22*alpha;
    ctx.beginPath(); ctx.moveTo(...p[i]); ctx.lineTo(...p[j]); ctx.stroke();
  });
  ctx.globalAlpha = 0.65;
  for (const [x,y] of p) ctx.fillRect(x-1,y-1,2,2);
  ctx.globalAlpha = 1;
}
```

### Aurora: a closed path through a noise field

Check **repeat length**, not just elapsed time. A tiled field of width L cells must translate by a multiple of L each period. Moving 0.37 cells over a one-cell repeat jumps by 0.37 at the seam. An integer translation is not enough for nonperiodic noise: sample with a circular offset at every octave. The same approach works in canvas: pass `(x/scale + cos(a), y/scale + sin(a))` to a fixed seeded noise function, with `a = 2π × (t % period) / period`. Never add an unwrapped time term afterward.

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

For the 18 s examples use 0, 9 and 18. Inspect individual frames and the sheet for clipping, banding, console errors and readability with real copy. Compare the same seed at zero and a full period. For encoded loops render only frames `0…N−1`, then inspect `N−1 → 0` at speed. Check reduced motion, scrolled-away and background-tab states, return to the page and verify a single clock resumes.
