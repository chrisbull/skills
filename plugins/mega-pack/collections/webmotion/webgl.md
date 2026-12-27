<!-- Changed from iart-ai/webgl-animation-skills@e4430a8 (MIT) -->

# WebGL motion

## Simulate particles

**Size the work before drawing.** For n particles, comparing every unordered pair costs n(n−1)/2 distances per frame, O(n²). That is 44,850 at 300 (a practical warning point, not a universal device limit) and 1,999,000 at 2,000. With a 120 px radius, use 120 px cells, test the same and eight adjacent cells, retain only `other.id > id`, and compare squared distance against 14,400. Count candidate pairs and actual links, not just FPS. A dense single cell can still be quadratic: profile the worst cluster, bound links or lower density if necessary.

**Budget the neighbour search.** At 300 particles even a deduplicated all-pairs pass checks 44,850 pairs per frame, about 2.69 million per second at 60 fps. Treat this as a profiling threshold, not a universal device limit. Test both evenly distributed and tightly clustered positions; a grid with everything in one cell can still be quadratic.

A naive neighbourhood scan discovers the same pair from both ends. Within a cell compare only increasing indices. Between cells check just the forward half of the neighbourhood: east, southwest, south and southeast for a row-major 2D grid. This roughly halves pair work without dropping diagonals.

Use simple per-particle rules to get emergent, organic motion: confetti, sparks, snow, smoke, flow fields, connected-dot backgrounds and point clouds. Route here when the request names particles, confetti, snow, smoke, sparks, a constellation, a flow field or curl noise, or thousands of GPU points. Use a 2D canvas for hundreds of particles and GPU points for thousands.

**Simulate each particle once per frame**

1. Sum the forces into an acceleration, update velocity, then position (semi-implicit Euler, which stays stable for springs and drag). Apply drag, reduce life, and respawn when life reaches zero.
2. Scale every step by `dt`, and clamp it (`Math.min(dt, 1/30)`) so a stalled tab does not blow the simulation up.
3. A force is a function that returns `[fx, fy]`. Gravity is constant, and drag is proportional to velocity. Attraction is `strength / (d² + 100)`; the +100 softens the singularity. Repulsion is attraction with negative strength. A spring to a home position gives a settle-back.
4. Burst emission (confetti, sparks): spawn all particles at once inside a cone with an upward bias. Do not respawn them; remove each one when it dies. Continuous emission (snow, smoke): spawn at a steady rate and respawn at the source. Randomise within ranges: `angle = base + (rand − 0.5) × spread`.
5. Make the effect read as its subject. Confetti reads as confetti through rotation, flat rectangles, gravity and air drag, not round dots. Snow reads as snow through a slow fall, a gentle sideways sine sway and size-varied depth. Smoke grows and fades. Sparks are short-lived and fast-fading.

**Flow fields and connected dots**

- For organic flow, use a noise value as an angle, and add time to the noise input so the field evolves.
- For curl noise, which has no sources or sinks and so looks like fluid, take the finite-difference gradient of the noise (eps about 0.01) and return `(dN/dy, −dN/dx)`.
- For a constellation, do not compare every pair, which is O(n²) and can miss the frame budget around 300 particles. Bin the particles into a uniform grid whose cell size equals the link radius, and compare only the 3 by 3 neighbouring cells. Fade each line by `1 − d / radius`.

**Thousands of GPU points.** Put positions in a `BufferGeometry` (`new THREE.BufferAttribute(pos, 3)`) and render them as `Points`. Move them in the vertex shader. Use `AdditiveBlending` with `depthWrite: false` for a glowing look, and size points with `gl_PointSize = size × (10 / −mv.z)`. Make square points round by discarding fragments outside the point radius. For per-particle data such as `life` and `seed`, add custom attributes and read them in the shader.

**Recipes**

| Effect | Recipe |
|---|---|
| Confetti | burst, gravity, drag, rotating rectangles |
| Sparks | short-life burst, additive, fast fade |
| Snow | continuous top spawn, slow fall, sine sway |
| Smoke | continuous, upward, growing size, fading alpha |
| Flow field | curl of a noise potential (divergence-free) |
| Constellation | spatial grid, link within radius, fade by distance |

**Seed and freeze.** Replace `Math.random()` with a seeded generator such as mulberry32, so spawns, angles and bursts reproduce frame for frame. For a given time N, the seek harness (`?t=N`) re-seeds, steps the simulation with a fixed timestep (1/60 s) up to N, renders one frame, sets `window.__ready = true` and stops the loop.

**Deliver one HTML file.** A particle effect is one HTML file that opens in a browser. A canvas effect keeps its simulation and 2D draw loop in one inline script. A GPU effect pins `three` in an importmap and sets up `Points` inline. No build step is needed.

**Verify the frames.** Open the file at three instants: start, middle and settle. For a burst, use about 0, 0.5 and 1.5 seconds. Screenshot each with a headless browser, for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=600 "file://$PWD/particles.html?t=1.0" frame-mid.png`. For a reviewed page with a `?t=N` harness, wait for `window.__ready = true` after drawing. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1` with the actual file and times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`.

Check these artifacts:

- A blank canvas is an init error. Read the console.
- A particle that leaves the frame without a clamp or wrap.
- NaN positions, which make everything vanish.
- Particles bunched at the origin, which means the RNG is not wired.
- No console, WebGL or CDN errors.

**Routing detail.** Keep a stable ID, initial position, velocity, birth time and lifetime per particle. For deterministic bursts sample velocity once from a seeded generator, then evaluate position analytically from age. For a flow field integrate from the same seed with fixed steps. Use the grid above for local connections. Profile density before switching to a GPU point buffer; move age and seed to attributes, not per-frame geometry allocation.

**Done when** the effect matches its brief at all three times; it replays identically with the same seed and the same `?t=N` gives the same pixels; no NaN, blank canvas or console errors appear; and, when it leaves the page, the loop is stopped and the GPU resources are disposed (geometry, material and renderer).

**Reduced motion:** use fewer particles, or a static field, where the motion is decorative.

## Write fragment shaders

**Triage a black frame before tuning the palette.** Suspect a GLSL compile or parse error first, not the colour stops. Read the console with shader diagnostics enabled. For a raw WebGL reproduction inspect `COMPILE_STATUS` and `getShaderInfoLog` for both stages, then `LINK_STATUS` and `getProgramInfoLog`. Fix the first diagnostic at its generated source line. If the logs are clean, substitute an opaque constant fragment colour to separate geometry or camera problems from uniforms, precision and non-finite shader math. Restore the effect one term at a time.

**Diagnose bright or corrupt pixels.** A NaN can spread from a single invalid `pow`, `log` or division through the colour pipeline. Explain the failure chain when checking frozen frames: a negative input to `log` or a negative base to `pow` can produce NaN and then white blow-outs, black flecks or garbage colours; output is implementation dependent. In a WebGL 2 diagnostic pass flag `any(isnan(rgb)) || any(isinf(rgb))` before tone mapping. Fix the source operation, then remove the marker and compare the same frames.

Guard the domain as well as the divisor. Negative bases to `pow` and negative arguments to `log` can yield NaN or undefined results; clamp the base when nonnegative values are intended and keep logarithm arguments strictly positive. Test zero and negative inputs explicitly.

A fragment shader computes one pixel's colour, and every pixel runs in parallel. Use it for generative backgrounds, image transitions, distortion and post-processing. Route here when the request names a fragment shader, a GLSL gradient, noise or plasma, an image transition, an SDF shape or a `ShaderMaterial`.

**Build the shader**

1. Normalise the coordinates: `uv = gl_FragCoord.xy / u_resolution`, `p = uv * 2 − 1`, then correct the aspect with `p.x *= u_resolution.x / u_resolution.y`.
2. For an animated gradient, use an IQ cosine palette: `a + b * cos(2π * (c * t + d))`, with `a`, `b`, `c` and `d` as tunable vectors.
3. Use `smoothstep` and `mix` for the basic blocks. Antialias an SDF edge by one pixel: `px = fwidth(d)`, `mask = 1.0 - smoothstep(-px, px, d)`. An SDF is negative inside its shape and positive outside. Combine shapes with `min` (union), `max` (intersection) and `max(a, -b)` (subtraction). Round a shape by subtracting a radius: `sdBox(p, b) - r`.
4. Build organic texture with hash-based value noise and fractal noise (fbm). Keep fbm to five or six octaves. Domain warping, which feeds noise into noise, gives marbled, fluid looks.
5. For an image transition, sample both textures and blend them by the `u_progress` uniform from 0 to 1:
   - Dissolve: threshold noise against the progress value, and use the result as the mask.
   - Displacement: offset each UV by a displacement map scaled by the progress.
   - Glitch: shift each row by a row-hash value, and offset the red and blue channels in opposite directions.
6. Wire it into Three.js with a `ShaderMaterial` that has `u_time`, `u_resolution` and `u_mouse` uniforms. Draw a full-screen `PlaneGeometry(2, 2)` whose vertex shader outputs `vec4(position, 1.0)`, with a plain `Camera`. For a shader on real geometry, pass the UV through: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.0); }`.

**GLSL ES rules**

- Loop bounds must be constant.
- Use `mix`, `step` and `smoothstep` in hot paths rather than branches. Minimise texture reads.
- On mobile, use `mediump` where `highp` is not needed. Large coordinates and deep fbm need `highp`.
- Keep the shader a pure function of its uniforms. Drive everything from `u_time` (and `u_progress`). Derive randomness from `uv`, not from the wall clock.
- For WebGL 2, declare `#version 300 es`, write `in`, `out vec4 fragColor`, and use `texture`, `texelFetch` and `textureLod`. Migrating from GLSL ES 1.00 means replacing `gl_FragColor` and `texture2D`.

**Performance.** Cap the pixel ratio with `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`. For a heavy shader, render at a lower resolution (a pixel ratio of 1, or a smaller render target) and let CSS scale the canvas up. Avoid dependent texture reads where possible.

**Deliver one HTML file.** For a self-contained shader (a gradient, noise background, transition or generative loop), the deliverable is one HTML file that opens in a browser with no build step. An importmap pins `three` to one CDN version, and one inline module script holds the GLSL string, the `ShaderMaterial`, the full-screen quad and the render loop:

```html
<script type="importmap">
{ "imports": { "three": "https://cdn.jsdelivr.net/npm/three@0.160.0/build/three.module.js" } }
</script>
<script type="module"> /* GLSL string, ShaderMaterial, full-screen quad, render loop */ </script>
```

**Seek harness.** `?t=N` sets `u_time` (and `u_progress` for a transition) to N, renders one frame, sets `window.__ready = true` and stops the loop. Without `t`, the page runs the normal animation loop:

```js
const t = new URLSearchParams(location.search).get("t");
function frame(time) {
  uniforms.u_time.value = time;
  uniforms.u_progress.value = Math.min(time, 1);   // transitions only
  renderer.render(scene, camera);
}
if (t !== null) { frame(parseFloat(t)); window.__ready = true; }
else renderer.setAnimationLoop(() => frame(clock.getElapsedTime()));
```

**Verify the frames.** Freeze at the start, the middle and the end (for a transition, progress 0, 0.5 and 1). Screenshot each frozen frame with a headless browser, for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=600 "file://$PWD/shader.html?t=2.0" frame-mid.png`. Check the fidelity against the brief and these artifacts:

- A black or blank canvas is a shader compile or parse error. Read the GLSL log in the console.
- Banding in gradients.
- NaN blow-out, which shows as white or garbage pixels from `pow` or `log` of a negative number.
- A 404 on a texture or CDN script.

Also check reproducibility: the same N must give the same pixels, and `u_time` must be the only clock. For a reviewed page with a `?t=N` harness, wait for `window.__ready = true` after drawing. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1` with the actual file and times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`.

**More primitives.** Build more complex effects one primitive at a time. Debug distance fields by drawing the zero contour; combine with `min(a,b)` for union, `max(a,b)` for intersection and `max(a,-b)` for subtraction. For WebGL 2 put `#version 300 es` first and declare a fragment output instead of writing `gl_FragColor`. Recheck shader and link logs before adding texture inputs.

**Done when** the frozen frames match the brief with no black canvas, banding or NaN; the console shows no shader, CDN or texture errors; the same N reproduces the same pixels; and the shader is disposed when it leaves an SPA.

**Reduced motion:** freeze `u_time`, or slow it, where the motion is decorative.

## Run and dispose Three.js scenes

Use these rules for a scene that runs in a page: a hero, a WebGL background or a micro-scene. Route here when the request names a Three.js or React Three Fiber scene, GLTF clips, a camera move or scroll link, `InstancedMesh`, or a leak-free teardown.

**Set up and animate**

1. Cap the pixel ratio: `setPixelRatio(Math.min(devicePixelRatio, 2))`. It is the biggest single saving on retina and mobile screens.
2. Handle resize: on every resize, set `camera.aspect = innerWidth / innerHeight`, call `camera.updateProjectionMatrix()`, and call `renderer.setSize()`.
3. Use `renderer.setAnimationLoop()` rather than a raw `requestAnimationFrame`. Multiply every rate by `clock.getDelta()` so motion does not depend on the frame rate.
4. Damp the camera frame-rate-independently: `current.lerp(goal, 1 − Math.exp(−lambda × dt))`, with lambda between 3 and 8. Link scroll to the camera by mapping `scrollY / (scrollHeight − innerHeight)` to a goal position. For a curved fly-through, use `CatmullRomCurve3.getPointAt(p)`.
5. Load a GLTF model with `GLTFLoader` (from `three/addons/loaders/GLTFLoader.js`), then build an `AnimationMixer` from `gltf.scene` and its clips. Update the mixer with delta time every frame.
6. Crossfade between two clips: reset the incoming action, set its weight to 1 and play it, then fade the outgoing one. The helper is `from.crossFadeTo(to, duration, false)` (`warping=false` gives a linear weight ramp). For a one-shot clip such as a jump, set `LoopOnce` and `clampWhenFinished = true`, then listen for the mixer's `finished` event.
7. For many identical objects, use `InstancedMesh`: call `setMatrixAt()` for each instance and set `instanceMatrix.needsUpdate`. If you update every frame, call `setUsage(DynamicDrawUsage)`. For a per-instance colour, call `setColorAt(i, color)` and set `instanceColor.needsUpdate = true`.
8. Prefer material motion, such as a pulsing emissive, to moving many geometries. Use matcaps or baked lighting in place of many real-time lights, because each shadow-casting light is expensive. Merge static geometry.
9. In React Three Fiber, drive motion with `useFrame((state, delta) => …)` and cap the pixel ratio with `dpr={[1, 2]}`. Load models with drei's `useGLTF` and play clips with `useAnimations`. Use `@react-spring/three` for springs, and drei's `ScrollControls` with `useScroll` for scroll.

**Dispose and leak-test.** The GPU keeps what JavaScript garbage collection cannot free.

- `scene.remove(mesh)` only detaches the object. Its geometry, material and textures stay in video memory until you dispose them.
- Dispose each geometry and each material. `material.dispose()` does not dispose its textures, so loop over the material's properties and dispose every texture, including those in arrays.
- Teardown order: `setAnimationLoop(null)`, traverse and dispose, then `renderer.dispose()`.
- Do not dispose meshes, groups, scenes, vectors, matrices, colours, lights or cameras. They are plain JavaScript. Shadow-map render targets are the exception.
- In R3F, resources declared in JSX are disposed on unmount. Resources created with `new THREE.X()` are not: create them with `useMemo` and dispose them in a `useEffect` cleanup. For a shared resource reused across mounts, set `dispose={null}` on the JSX object and dispose it only at app shutdown.
- Test for leaks: mount and unmount ten times, then compare `renderer.info.memory` (in R3F, `useThree().gl.info.memory`). Geometries and textures must return to their baseline.

**Deliver one HTML file.** For a self-contained scene, the deliverable is one HTML file that opens in a browser, with Three.js from a CDN through an importmap that pins `three` and `three/addons` to one version. One inline module script holds the scene and the render loop. No build step is needed.

**Seek harness.** `?t=N` sets the elapsed time to N seconds, advances the scene to that instant, renders once, sets `window.__ready = true` and stops the loop. For a clip, call `mixer.setTime(t)`. Seed any randomness, such as instance placement, from a fixed seed so frames reproduce. For a reviewed page with a `?t=N` harness, wait for `window.__ready = true` after drawing. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1` with the actual file and times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`.

**Verify the frames.** Screenshot at start, middle and end with a headless browser, for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=600 "file://$PWD/scene.html?t=1.5" frame-mid.png`. Check the fidelity against the brief, then check for these artifacts:

- A black canvas is an init or parse error. Read the console.
- Clipped or off-frame geometry.
- NaN positions, which make objects vanish.
- A model or texture that fails to load, or a CDN 404.
- Console and WebGL errors.

**Done when** the canvas renders with no console, WebGL or CDN errors; the start, middle and end frames match the brief; the same time renders the same frame; and memory returns to its baseline after ten remounts.

**Reduced motion:** slow or halt rotation and autoplay where they are decorative.