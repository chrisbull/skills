<!-- Changed from iart-ai/webgl-animation-skills@e4430a8 (MIT) -->

# WebGL motion

## Simulate particles

**Choose by workload.** Use the complete variants in `runtime/media/particle-system/references/particle-recipes.md` and measure on the target device.

- **Button confetti:** seeded, spinning flat rectangles with gravity and drag, not round dots. The bundled burst solves motion directly at time `t`; for interacting particles use the fixed-step replay below.
- **Constellation:** replace the O(n²) pair scan with the CPU grid below. Profile around 300 dots; at 2,000 start with the grid.
- **50,000 snowflakes:** one `THREE.Points` buffer, `ShaderMaterial`, vertex-shader motion and `depthWrite:false`. Use `glow:true` for additive blending on a dark field; the example uses `glow:false` for soft white snow. Compare a dense overlap: if light clips or swallows detail, use normal blending.

**Button burst and snow, ready to run.** Serve the bundled `runtime/media/particle-system/examples/particles.mjs` beside your reviewed page. Give `#burst` a dedicated transparent canvas covering its button, sized for the viewport and DPR, with `pointer-events:none` and `aria-hidden="true"`. Use the project’s approved Three.js runtime and renderer, not another render loop:

```js
import {wireBurst, createSnow} from './particles.mjs';
const burst = wireBurst(document.querySelector('#celebrate'), document.querySelector('#burst'), {seed:42});
const camera = new THREE.OrthographicCamera(-1, 1, 1, -1, .1, 10);
camera.position.z = 2;
const scene = new THREE.Scene();
const snow = createSnow(THREE, scene, {seed:42, count:50000, glow:false});
function draw(seconds) { snow.seek(seconds); renderer.render(scene, camera); }
function dispose() { burst.dispose(); snow.dispose(); }
```

`wireBurst` handles native button clicks (including keyboard activation). Each click restarts the same rotating rectangles; `burst.seek(.25)` freezes them at 250 ms without a live loop. Preserve dimensions for repeat captures. In the host clock call `draw(elapsedSeconds)`; pause it for user pause or reduced motion and show a still. For a repeatable combined frame call `burst.seek(t); draw(t)`. The snow-only scene submits one point draw per normal render pass. Stop calling `draw` before disposal; the renderer stays yours.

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

**Deterministic seek.** Reset state and the entire random stream, including any noise constructor, before replay. For a one-file demo implement `?t=N` in seconds; don't start the live loop for a still. Use a fixed tick count, not `while (elapsed < t)` with accumulated floating-point error. The following evaluates the completed steps at or before the requested instant with a one-minute demo limit; pass a recorded input stream keyed by tick for interactive work.

```js
function replay(seed, seconds, create, step, paintTrail) {
  if (!Number.isFinite(seconds) || seconds < 0 || seconds > 60) throw new RangeError('demo time');
  let value = seed >>> 0;
  const rand = () => ((value = (Math.imul(value, 1664525) + 1013904223) >>> 0) / 4294967296);
  const state = create(rand);
  const ticks = Math.floor(seconds * 60);
  for (let i = 0; i < ticks; i++) {
    step(state, 1/60, i, rand);
    paintTrail?.(state, i + 1);
  }
  return state;
}
```

`create` must allocate fresh state (a seeded generator such as mulberry32 is also fine). For dots, paint the result once at the end. A trail is itself **state**: clear its texture/canvas at reset and replay the fade and draw operation every tick, including during seek. For a purely ballistic burst with no drag, `x=x0+vx*t`, `y=y0+vy*t+g*t*t/2` is a cheaper direct seek. Don't expect this formula to match a discrete integrator exactly.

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
```

Validate finite, reasonably bounded coordinates in simulation units before binning. In `link(i,j,alpha)` draw one segment with `ctx.globalAlpha = alpha` and restore alpha before drawing dots. Compare the link set against brute force including coincident points, diagonals and edges. Count `tested` and links separately. Expected work is proportional to n plus candidates; a dense single cell is still quadratic. A budget on drawn links alone doesn't bound searches: reduce density/radius, sample candidates or cap per-cell occupancy when an approximation is acceptable. Report the visual trade-off.

**Customizing the cloud.** Upload seeded positions, phase and speed once as `BufferAttribute`s on a `BufferGeometry`. Pass the paired vertex and fragment shaders and their uniforms from the bundled GPU recipe as `shaders`. Add the returned `THREE.Points` to the scene. Use additive blending with `depthWrite:false` for luminous snow; for soft white flakes choose normal blending to avoid washing out the background. Retain depth testing for occlusion.

```js
function snowCloud(THREE, geometry, shaders, glow = true) {
  const material = new THREE.ShaderMaterial({
    ...shaders, transparent:true, depthWrite:false,
    blending:glow ? THREE.AdditiveBlending : THREE.NormalBlending
  });
  return new THREE.Points(geometry, material);
}
```

Advance `u_time` once. In the vertex shader use `fract(phase + u_time*speed)` to move each flake down its path and `sin(3.14159*age)` for fade. Clamp perspective size using `max(-mv.z,.001)` and `ALIASED_POINT_SIZE_RANGE`. In the fragment multiply fade by `1.0-smoothstep(.35,.5,length(gl_PointCoord-.5))`. Bound the full displaced path. For stateful GPU interactions swap separate input/output targets; avoid CPU readback every frame.

**Deliver and check.** One HTML demo with inline canvas code or an approved pinned local Three.js import map. Support a static field or omit decorative motion under reduce. For recorded frames set `window.__ready = true` after drawing; see `runtime/media.md`. On a reviewed local file use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1.5`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.5.png`. Check first, peak and settle, seek backward, repeat the seed, and test two DPRs. If blank, check sizes, emission, finite positions, alpha, clipping, load/console and shader status. Verify stable allocation, no leftover RAF, listeners or owned GL buffers after leaving.

## Write fragment shaders

**Black quad after pasting GLSL? Read the console first.** A compile or parse error is a common cause, not the only one. Check both shader stages and the program link. In a Three.js debug build enable `renderer.debug.checkShaderErrors = true` and set `renderer.debug.onShaderError = (gl, program, vs, fs) => checkProgram(gl, vs, fs, program)` before rendering; restore the previous hook afterwards. Use generated source lines including injected prefixes. In raw WebGL run the same check after `gl.linkProgram(program)`. Warnings alone don't establish failure.

```js
function checkProgram(gl, vertex, fragment, program) {
  const errors = [];
  for (const [label, stage] of [['vertex', vertex], ['fragment', fragment]]) {
    if (!gl.getShaderParameter(stage, gl.COMPILE_STATUS))
      errors.push(label + ': ' + (gl.getShaderInfoLog(stage) || 'compile failed'));
  }
  if (!gl.getProgramParameter(program, gl.LINK_STATUS))
    errors.push('link: ' + (gl.getProgramInfoLog(program) || 'link failed'));
  if (errors.length) throw new Error(errors.join('\n'));
}
```

1. **Failed compile:** read the first GLSL error and its generated line. Check the float precision declaration, duplicate `main`, shader version and missing chunks. Fix one error and recompile; later errors may be fallout. **Failed link:** compare vertex outputs with fragment inputs by name, type and precision.
2. **Both pass:** check for lost context and a zero-size drawing buffer, then replace the fragment result with opaque magenta. Still blank? Check the draw call, framebuffer completeness, viewport/scissor, culling, camera, depth, blending, alpha and CSS overlays.
3. **Magenta appears:** draw UV as colour, then sample a known single-pixel texture if needed. Check texture units, decoding, range and orientation. Restore uniforms and effect terms individually, freezing `u_time` at 0 and 1 s. A black frame is a symptom, not a diagnosis.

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
function draw(seconds) {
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
  const seconds = Number(q.get('t'));
  if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('time');
  draw(seconds);
  window.__ready = true;
  if (!q.has('t') && !reduce.matches) renderer.setAnimationLoop(ms => draw(ms/1000));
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

**Transitions with exact endpoints.** To adapt the quad above, replace its fragment program, not just the colour line. The original vertex shader doesn't pass UVs: declare `varying vec2 vUv` in both stages and assign `vUv=uv` in the vertex stage, or derive UV from `gl_FragCoord.xy` and drawing-buffer resolution. Bind `u_from`, `u_to` and `u_noise`. Fit both approved images with cover/contain UVs. Drive `u_progress` from seconds/duration or scroll, never both; changing `u_time` alone won't move this dissolve.

Tag sRGB images `THREE.SRGBColorSpace`; keep noise and displacement linear. For direct display use `toneMapped:false`, sRGB renderer output and `colorspace_fragment` **after** the linear mix (check the installed Three.js version). For a linear target defer encoding to the final output pass. Raw WebGL needs the destination transfer function instead of Three.js includes.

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

**Dissolve QA at progress 0, 0.5 and 1.** Freeze one draw per value with the same crop and noise. Keep these checks distinct:

- **Endpoints:** progress 0 must show only A and progress 1 only B. Even at the noise extremes the threshold travels beyond the feather. A flat sRGB 128 patch should read near 128, not 55 (linear written directly) or 188 (double encoding).
- **Midpoint:** inspect the moving edge for banding, seams, missing samples and NaN blow-out. To isolate the colour path, set noise and progress both to exactly 0.5. Opaque black and white should mix to linear 0.5, about sRGB 188/255 after one output conversion. Use a constant noise value for this check; 8-bit 128/255 is not exactly 0.5.
- **Transparent inputs:** the shader as written assumes opaque photos. For cutouts, decode straight RGB to linear light, premultiply by alpha, then mix RGB and alpha together. If the source is already premultiplied in sRGB, first divide by positive alpha in that space; at zero alpha set RGB to zero. Don't multiply a linear premultiplied input twice.
- **Linear intermediate:** halfway from opaque red to transparent black expect premultiplied RGBA `(0.5,0,0,0.5)` or straight `(1,0,0,0.5)`. Keep the former in a linear premultiplied target, with no display conversion.
- **Direct sRGB output:** use an alpha-enabled canvas and match its alpha convention. At both endpoints and every intermediate frame, divide the mixed linear RGB by alpha **only if alpha is positive**, else use zero RGB. Encode that straight RGB once (`colorspace_fragment`); never encode alpha. For a premultiplied canvas multiply the encoded RGB by alpha **after** conversion, exactly once. For straight output skip that multiplication. Encoding the premultiplied midpoint directly gives red ≈188 over alpha 128 and bright fringes.
- **Check premultiplied sRGB RGBA8** before any background blend. At progress 0, 0.5 and 1 with noise 0.5 expect `(255,0,0,255)` → `(128,0,0,128)` → `(0,0,0,0)`. As a separate endpoint test, straight linear red 0.5 at alpha 0.5 should give about `(94,0,0,128)`. Inspect edges over both black and white.

A negative base to `pow` or negative input to `log` can generate NaN, showing as white pixels, garbage colours or black flecks. `log(0)`, zero divisors and normalizing zero are unsafe too. In GLSL ES 3.00 flag `any(isnan(rgb)) || any(isinf(rgb))` before tone mapping. Guard the source operation, not the final colour. For finite unsigned intensity and a fixed positive exponent:

```glsl
float highlight = pow(max(intensity, 0.0), 2.2);
float exposure = log(max(luminance, 0.0001));
```

If negative values carry meaning, choose an explicit signed mapping instead of blindly clipping. Test inputs −1, 0 and 1 at a frozen time, visualize invalid intermediates, then compare after the fix. A black frame alone does not establish a compile error or a NaN.

For a wipe use UV.x instead of noise. For displacement sample `u_disp.r-.5` and shift A by `p*offset`, B by `-(1.0-p)*offset` before mixing. For a ripple use a radial wave along `v/max(length(v),.0001)` from the pointer. For glitch hash `floor(uv.y*rows)` and a quantized time, shift selected rows, sample R and B on opposite sides of G, and mix **both** images (see the bundled cookbook). Multiply all aberration offsets by `4.0*p*(1.0-p)` so entrance and exit remain clean. For postprocessing render the scene to a separate target and sample that texture, never the currently bound destination.

**Precision, portability and cost.**

- WebGL 1 / GLSL ES 1.00 has restrictive loop/index rules: use constant bounded loops for portability. Acquire `OES_standard_derivatives` and enable `#extension GL_OES_standard_derivatives : enable` before code for `fwidth` or supply a resolution-based edge. Non-power-of-two textures there require clamp-to-edge wrapping and non-mipmapped minification. This is **not** a blanket WebGL 2 restriction.
- Raw WebGL 2 / GLSL ES 3.00: put `#version 300 es` first, supply float precision, change vertex `attribute` to `in`, `varying` to paired `out`/`in`, `texture2D` to `texture`, and declare `out vec4 fragColor` instead of `gl_FragColor`. Dynamic loops, `texelFetch`, `textureLod` and integer operations are available; still bound cost. For Three.js `glslVersion: THREE.GLSL3` lets Three insert the version; don't insert it twice. Check the installed shader chunks before migrating.
- Request `highp` for large domains, time and noise. If unavailable, keep coordinates near zero and use a simpler fallback. Check gradient banding at actual precision. For heavy shaders test lower DPR, fewer samples/octaves, avoiding dependent reads or a half-size render target; update `u_resolution` for that target. Measure rather than assuming `mix` always beats a branch.

**Verify.** For a reviewed offline HTML file, follow `runtime/media.md`. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" shader.html 0 0.5 1` for a one-second transition and `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Compare progress 0, 0.5 and 1, repeated times, a narrow aspect, reduced motion and a missing texture. Check actual pixels as well as console and logs. Dispose owned maps, targets, geometry and materials, and only retire the renderer if this view owns it.

## Run and dispose Three.js scenes

**Choose one renderer and one clock.** For a hero or product viewer supply a sized host, a poster fallback and an approved local import map resolving `three` and `three/addons/` from the same release. A standalone demo can keep the setup in a single inline module. This scene takes its size from the container. `setAnimationLoop` provides a timestamp in milliseconds. Derive a single delta in seconds, not one clock read per object. If the installed project uses `clock.getDelta()`, call it once per frame instead. Cap long gaps and suspend nonessential work when hidden; don't assume the API handles every tab or XR lifecycle.

```js
import * as THREE from 'three';
function mountScene(host) {
  const renderer = new THREE.WebGLRenderer({antialias:true});
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(42,1,.1,100);
  camera.position.z = 5;
  const mesh = new THREE.Mesh(new THREE.BoxGeometry(), new THREE.MeshNormalMaterial());
  scene.add(mesh);
  host.append(renderer.domElement);
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  const query = new URLSearchParams(location.search);
  let elapsed = 0, last;
  function paint(t) { mesh.rotation.y = .7*t; renderer.render(scene,camera); }
  function frame(ms) {
    const dt = last == null ? 0 : Math.min(.05,(ms-last)/1000);
    last = ms; elapsed += dt; paint(elapsed);
  }
  function resize() {
    renderer.setAnimationLoop(null); last = undefined;
    const w = host.clientWidth, h = host.clientHeight;
    if (!w || !h) return;
    camera.aspect = w/h; camera.updateProjectionMatrix();
    renderer.setPixelRatio(Math.min(devicePixelRatio,2)); renderer.setSize(w,h);
    if (query.has('t')) elapsed = Number(query.get('t'));
    paint(elapsed); window.__ready = true;
    if (!query.has('t') && !reduce.matches && !document.hidden) renderer.setAnimationLoop(frame);
  }
  const observer = new ResizeObserver(resize); observer.observe(host);
  reduce.addEventListener('change',resize); document.addEventListener('visibilitychange',resize);
  resize();
  return () => {
    renderer.setAnimationLoop(null); observer.disconnect();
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
