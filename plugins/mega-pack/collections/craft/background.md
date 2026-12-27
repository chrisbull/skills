<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Motion backgrounds

## Put a slow, seamless motion layer behind readable text

**Size the neighbour search before drawing.** Direct all-pairs is a reasonable baseline up to about 120 dots (7,140 distinct distance checks per frame); this is a profiling guide, not a universal hardware limit. At 300, start with a uniform spatial hash. Compare both implementations on the same seeded scene: the set of linked index pairs must match even on a cell boundary. Measure frame time on a phone before increasing density.

**Test the repeat length, not just the duration.** If sampling a tiled field with repeat length L cells, the net translation after a period must be an integer multiple of L. For a one-cell tile, 0.37 cells leaves a 0.37-cell jump at the seam; one whole cell per period closes it. A whole cell alone does not fix nonperiodic noise. In that case use a circular sampling path in phase for every octave. Compare t=0 and t=T at the same resolution and seed, then inspect the final encoded frame into the first; do not encode the duplicate endpoint.

Where a CSS gradient suffices, deliver the CSS-only version first, without script. Separate any optional visibility adapter. Pause in hidden tabs and offscreen; explain when the host must supply that state rather than promising that CSS alone detects visibility. For a shader, freeze `uTime` at the requested time in seconds, derive the phase inside the shader and test both ends of a full period.

Use this for an ambient animated background behind a hero, a section, a login page or an empty state. The text must stay readable. Deliver one background layer, with a sample of foreground text on top to check contrast. A motion background ships as one `.html` file that opens directly in a browser, with its markup, background and any Three.js or canvas code inline.

**Pick the cheapest technique that gives the look**

| Look | Technique | Cost |
|---|---|---|
| Soft animated gradient or mesh | CSS gradients with keyframes | Cheapest, no JavaScript. Default. |
| Flowing aurora or organic noise | GLSL fragment shader on a full-screen plane (Three.js) | GPU, moderate |
| Constellation or drifting dots | Canvas 2D particles | CPU, grows with the count |
| Depth or parallax | Shader or particles with a mouse-driven offset | Moderate |

Use CSS whenever a gradient is enough.

**Apply the design rules**

- Keep it subtle: low contrast against content, loops of 8 to 30 seconds, nothing that competes with text.
- Never let the background out-contrast the text. If it does, add a scrim: a gradient overlay or backdrop.
- Use one motion driver: one keyframe set, one shader loop or one canvas loop. Do not stack them.
- Cap `devicePixelRatio` at 2. Uncapped retina or 4K sizes overload the GPU.

**Build the CSS mesh.** Stack three radial gradients on a base colour, make the layer larger than the viewport, and drift its position:

```css
.bg { position: fixed; inset: 0; z-index: -1; background-size: 200% 200%;
  background-image: radial-gradient(40% 50% at 20% 30%, #5b8cff55, transparent 60%),
    radial-gradient(45% 55% at 80% 20%, #b05bff55, transparent 60%),
    radial-gradient(50% 60% at 50% 80%, #2de1c255, transparent 60%), #0b0e1a;
  animation: meshmove 24s ease-in-out infinite; }
@keyframes meshmove { 0%, 100% { background-position: 0% 0%, 100% 0%, 50% 100%; }
  50% { background-position: 30% 20%, 70% 30%, 60% 70%; } }
```

For a softer look, use three absolutely positioned blobs with `filter: blur(80px)`, `opacity: .55` and `mix-blend-mode: screen`, each on its own 22 to 30 second drift.

**Build the shader (Three.js).** Draw a full-screen `PlaneGeometry(2, 2)` with `OrthographicCamera(-1, 1, 1, -1, 0, 1)`. The vertex shader only sets `gl_Position = vec4(position, 1.0)`. In the fragment shader, sum five octaves of value noise (fbm) and mix two colours by the result with `smoothstep`. Add parallax by offsetting `uv` by `(mouse - 0.5) * 0.06`. The render loop and resize handling are:

```js
const renderer = new THREE.WebGLRenderer({ antialias: false });
renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
const uniforms = { uTime: { value: 0 }, uRes: { value: new THREE.Vector2() } };
const material = new THREE.ShaderMaterial({ uniforms, vertexShader, fragmentShader }); // GLSL as strings
scene.add(new THREE.Mesh(new THREE.PlaneGeometry(2, 2), material));

function resize() {
  renderer.setSize(innerWidth, innerHeight);
  uniforms.uRes.value.set(innerWidth, innerHeight);
}
addEventListener("resize", resize); resize();

const clock = new THREE.Clock();
let running = true;
function loop() {
  if (running) { uniforms.uTime.value = clock.getElapsedTime(); renderer.render(scene, camera); }
  requestAnimationFrame(loop);
}
loop();
```

The Three.js module is imported from a CDN, pinned to one version, so the file stays standalone.

**Build the canvas constellation.** Use 80 to 120 dots, each a 2×2 px square in `#9db4ff`, drifting about ±0.15 px per frame on each axis and bouncing off the edges. Draw a line between dots closer than about 120 px, with alpha `1 - d / 120`. Repel dots within about 100 px of the cursor, and offset the layer by the mouse for parallax. As a rule of thumb, all-pairs is fine through about 120 dots (7,140 checks), but for 300 (44,850 checks) use a spatial hash. Rebuild buckets keyed by `floor(x / LINK),floor(y / LINK)` per frame. For each dot inspect just its cell plus its eight neighbours. Compare only larger point IDs and reject squared distances at or above `LINK * LINK` before the square root. Test two dots across a cell boundary and check for duplicate lines; a dense clump can still be quadratic.

```js
const COUNT = 80, LINK = 120;
const pts = Array.from({ length: COUNT }, () => ({
  x: Math.random() * W, y: Math.random() * H,
  vx: (Math.random() - 0.5) * 0.3, vy: (Math.random() - 0.5) * 0.3,   // about ±0.15 px per frame
}));
```

**Make the loop seamless**

- Canvas or JS: `phase = (t % PERIOD) / PERIOD * 2π`. Build motion only from `sin` or `cos` of the phase, so time wraps with no jump.
- Shader: pass `uPhase` and move the noise sample around a closed circle, `vec2(cos(phase), sin(phase)) * 0.6`.
- Noise scrolled in one direction: advance by a whole tile repeat length, not an arbitrary integer cell. If the noise is not periodic, use the closed-circle method.
- CSS: the first and last keyframes must match exactly.

**Handle reduced motion and hidden or offscreen states.** If `prefers-reduced-motion: reduce` matches, stop the loop and render one static frame, and watch the media query so the layer updates without a reload. Pause when the tab is hidden (`visibilitychange`) and when the canvas leaves the viewport (`IntersectionObserver`). Without the offscreen pause, the layer drains mobile batteries even when nobody sees it. While paused, skip rendering but keep the loop alive, so it resumes when conditions change.

**Freeze frames for verification.** Expose one frame-time parameter, such as `?t=12`, and match the mechanism to the technique: for CSS, set `animation-delay` to −t and `animation-play-state: paused`; for a shader, set the time uniform to t and render once; for canvas, seed the random generator, step the simulation to t, draw once and stop the loop. Set `window.__ready = true` when the frame is drawn, so the headless browser waits for it.

**Verify frames**

1. Open the file frozen at the start, the middle and the end of one period: `bg.html?t=0`, `?t=<period/2>` and `?t=<period>`.
2. For a reviewed page with this time harness, run `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" bg.html 0 6 12` for a 12-second period. Tile equal-height frames with `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-6.png frame-12.png`. Inspect each frame separately, too.
3. Check that the text stays readable in every frame, that gradients show no banding, that the t = 0 and t = period seam is invisible, and that the console shows no errors, including WebGL.

**Before you finish**

- The file opens standalone with no console, WebGL or CDN errors, and has one animation driver.
- The start, middle and end frames are clean, the foreground text stays readable, and the seam matches.
- Reduced motion shows one static frame, and hidden or offscreen states stop the work.
- `devicePixelRatio` is capped at 2, and the motion is slow and subtle, never out-contrasting the content.