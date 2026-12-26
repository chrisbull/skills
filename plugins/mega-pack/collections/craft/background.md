<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Motion backgrounds

## Put a slow, seamless motion layer behind readable text

Use this for an ambient animated background behind a hero, a section, a login page or an empty state. The text must stay readable. Deliver one background layer, with a sample of foreground text on top to check contrast.

### Pick the cheapest technique that gives the look

| Look | Technique | Cost |
|---|---|---|
| Soft animated gradient or mesh | CSS gradients with keyframes | Cheapest, no JavaScript. Default. |
| Flowing aurora or organic noise | GLSL fragment shader on a full-screen plane (Three.js) | GPU, moderate |
| Constellation or drifting dots | Canvas 2D particles | CPU, grows with the count |
| Depth or parallax | Shader or particles with a mouse-driven offset | Moderate |

Use CSS whenever a gradient is enough.

### Apply the design rules

- Keep it subtle: low contrast against content, loops of 8 to 30 seconds, nothing that competes with text.
- Keep text readable. Never let the background out-contrast the text. If it does, add a scrim: a gradient overlay or backdrop.
- Loop seamlessly: drive motion with periodic functions, and make the first and last keyframes identical.
- Use one motion driver: one keyframe set, one shader loop or one canvas loop. Do not stack them.
- Cap `devicePixelRatio` at 2. Uncapped retina or 4K sizes overload the GPU.

### Build the CSS mesh

Stack three radial gradients on a base color, make the layer larger than the viewport, and drift its position:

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

### Build a shader or a particle field

Shader (Three.js):
- Draw a full-screen `PlaneGeometry(2, 2)` with `OrthographicCamera(-1, 1, 1, -1, 0, 1)`. The vertex shader only sets `gl_Position = vec4(position, 1.0)`.
- In the fragment shader, sum five to six octaves of value noise (fbm), then mix two or three colors by the result with `smoothstep`.
- Add parallax by offsetting `uv` by `(mouse - 0.5) * 0.06`.
- Call `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`.

Canvas constellation:
- Use 80 to 120 dots, each a 2×2 px square in `#9db4ff`, moving about ±0.15 px per frame on each axis and bouncing off the edges.
- Draw a line between dots closer than about 120 to 130 px, with alpha `1 - d / link`.
- Testing every pair is fine to about 120 dots. Above that, hash dots into grid cells the size of the link distance, and test only the nine neighboring cells.

### Make the loop seamless

- Canvas or JS: `phase = (t % PERIOD) / PERIOD * 2π`. Build motion only from `sin` or `cos` of phase, so time wraps with no jump.
- Shader: pass `uPhase` and move the noise sample around a closed circle, `vec2(cos(phase), sin(phase)) * 0.6`.
- Noise scrolled in one direction: advance by a whole number of noise cells per period. A fraction makes the seam jump.
- CSS: the first and last keyframes must match exactly.

### Handle reduced motion and hidden or offscreen states

- If `prefers-reduced-motion: reduce` matches, stop the loop and render one static frame. Watch the media query, so the layer updates without a reload.
- Pause when the tab is hidden (`visibilitychange`) and when the canvas leaves the viewport (`IntersectionObserver`). Without the offscreen pause, the layer drains mobile batteries even when nobody sees it.
- While paused, skip rendering but keep the loop alive, so it resumes when conditions change.

### Verify frames

1. Freeze the layer at 0, the middle and the end of one period. For CSS, set `animation-delay` to −t and `animation-play-state: paused`. For a shader, set the time uniform to t and render once. For canvas, seed the random generator, step the simulation to t, draw once and stop the loop. Make the page accept a frame time (for example `?t=12`) that applies this.
2. Screenshot each frame with a headless browser, for example `npx playwright screenshot --wait-for-timeout=600 "<url>?t=12" frame-mid.png`.
3. Check that the text stays readable in every frame, that gradients show no banding, that the t = 0 and t = period seam is invisible, and that the console shows no errors, including WebGL.

### Done when

- The motion is subtle, with loops of 8 to 30 seconds and low contrast behind the text.
- The start, middle and end frames are clean, and the seam matches.
- Reduced motion shows one static frame, and hidden or offscreen states stop the work.
- `devicePixelRatio` is capped at 2.
