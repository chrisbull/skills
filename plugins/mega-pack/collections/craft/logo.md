<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Animate a brand mark

## Animate a logo with one technique and a clean settle

For an idle symbol, start with a 1.4 s linear infinite spin and a 2.8 s ease-in-out opacity pulse (0.85 to 1 and back). Test the shared seam at 2.8 s. With reduced motion disable the spin and keep only the gentle pulse; supply a static option too. The separate one-shot splash should settle on its last frame without playing when motion is reduced.

Use this to bring a brand mark to life for a web hero, an SVG or Lottie loader, a video intro or outro, or an app splash. Build on one clear idea and on-brand geometry, end on a crisp settle, and ship a static end-frame fallback with every delivery.

Done when the mark animates with one technique, the reveal runs 0.8–2.5 s, the geometry is undistorted, the final frame is the clean mark, and reduced motion shows that same mark with no motion.

### 1. Pick one technique

Choose draw, build or morph for this logo. Do not combine them.

| Technique | Best for | Mechanism |
|---|---|---|
| Stroke draw-on | Line marks, monograms, signatures | Animate stroke-dashoffset from 1 to 0 |
| Mask wipe or reveal | Filled shapes, gradients | Animate a clipPath or mask rect |
| Build-on stagger | Multi-piece marks, grids | Staggered opacity and transform per group |
| Morph | Icon to wordmark, shape to logo | GSAP MorphSVG, or matched path interpolation |
| Idle loop | Loaders, ambient splash | Seamless cyclic rotate or pulse |
| Wordmark | Logotypes | Per-letter mask or translate stagger |

### 2. Set the timing

| Beat | Duration | Easing |
|---|---|---|
| Stroke draw-on, per path | 0.6–1.2 s | cubic-bezier(.65,0,.35,1) |
| Mask wipe | 0.5–0.9 s | cubic-bezier(.22,1,.36,1) |
| Build-on, per piece | 0.4–0.6 s; stagger 0.06–0.10 s | back.out(1.5) |
| Morph | 0.6–1.0 s | power2.inOut |
| Final settle | 0.12–0.20 s; scale 1.04 → 1.00 | power2.out |
| Full reveal | 0.8–2.5 s total | — |
| Idle loop | 1.5–4 s, infinite | sine.inOut; linear for spin |

- Simple icons: 0.8–1.4 s. Wordmarks and detailed monograms: 2.0–2.5 s.
- Hold the settled mark at least 0.4 s before any sign-off cut.

### 3. Keep the brand intact

- Clearspace: keep a margin equal to the mark's cap height, or the brand's defined unit, free of particles, wipes and overshoot.
- No distortion: scale uniformly, fade, translate, rotate on an axis and mask. Avoid non-uniform scale, skew and squash on the final mark. A squash-and-settle is allowed only as a micro-overshoot under 0.2 s that returns to 1.0.
- Colour: reveal in brand colour, or go grey to brand as one approved beat. Never shift brand colour away from spec mid-reveal.
- Lockup: the symbol leads and the wordmark follows; both land in the exact locked relationship.

### 4. Build each technique

- Stroke draw-on: set `pathLength="1"`, `stroke-dasharray: 1` and `stroke-dashoffset: 1`; animate to 0 over 1.1 s with cubic-bezier(.65,0,.35,1), forwards. Stagger several paths with animation-delay. To fill after the draw, fade the fill from transparent to brand colour over 0.3 s, starting at 0.9 s, with stroke-width 0. In GSAP, drawSVG 0% → 100% over 1.0 s, power2.inOut, stagger 0.15.
- Mask wipe: start a clipPath rect at width 0 and grow it to full width over 0.8 s with cubic-bezier(.22,1,.36,1). For a top-down build, animate y and height; for an iris, grow a circle.
- Build-on timeline (GSAP, default back.out(1.6)): reveal the base first, from scale 0.8 and opacity 0 over 0.5 s; then the accents, from scale 0.7 over 0.45 s, staggered 0.08 s and starting 0.2 s early; then the wordmark last, from yPercent 120 and opacity 0 over 0.4 s, staggered 0.04 s and starting 0.15 s early, power3.out, so the eye lands on the name. Finish with the mark scaling 1.04 over 0.12 s and back to 1.0 over 0.14 s.
- Morph: MorphSVG from a start shape to the logo path, shapeIndex "auto", 0.9 s, power2.inOut. Without the plugin, interpolate with Flubber (maxSegmentLength 2) and step it with requestAnimationFrame over 900 ms, easeInOutQuad.
- Idle loop: frame 0 must equal frame N. Spin 1.4 s linear infinite, with pulse opacity 0.85 ↔ 1 over 2.8 s ease-in-out. For a breathing mark, scale 1.03 over 1.4 s, sine.inOut, yoyo, repeat forever.
- Lottie: export from After Effects with Bodymovin as .json or .lottie. Use DotLottie or lottie-web (SVG renderer for sharp vectors). Set loop false and autoplay to `!reduce`. Keep layers Bodymovin-safe (no native blurs or expressions unless baked), name the layers, and ask the designer for a poster PNG of the final frame.

### 5. Sync the settle to sound

- Decide the audio first, then find its peak timecode.
- Time the reveal so the mark reaches full opacity and scale on that frame. A 1.0 s reveal that lands on a 1.2 s mnemonic feels premium; a settle that floats free of the sound feels cheap.
- Add a 1.04 → 1.00 settle over about 0.15 s on the beat.
- In Lottie, fire the audio once when the current frame reaches the settle frame.

### 6. Choose the delivery

- Web, interactive or hero: inline SVG with CSS or GSAP. Smallest payload, crisp at any size, scriptable.
- Product or app, designer-made: Lottie with lottie-web or @lottiefiles/dotlottie-web. Set loop, autoplay and a poster frame.
- Video intro or outro: Remotion or After Effects, rendered to ProRes or H.264, pre-rendered at 2× for crispness.

### 7. Ship reduced motion

Every delivery degrades to the static, fully revealed mark.

- CSS or SVG: inside `@media (prefers-reduced-motion: reduce)`, set the final state (stroke-dashoffset 0, full width, opacity 1) and animation none. For an idle loop, drop the rotation and keep the pulse.
- Lottie: when `reduce` is true, jump to the last frame (`setFrame(totalFrames − 1)` or `goToAndStop`) and do not play.
- Video: serve a poster of the last frame; autoplay only when motion is allowed.
- JavaScript: check `matchMedia("(prefers-reduced-motion: reduce)").matches` before building any timeline.

### 8. Verify with a frozen frame

For web, SVG or Lottie, ship one standalone `.html` that opens directly in a browser: the inline SVG or Lottie canvas, the reveal in inline style or script, and at most one CDN GSAP script. Use one animation driver only: CSS keyframes, or one GSAP timeline, never both.

Add a freeze harness. Read `t` from the query string and pause there:

- CSS: set each element's animationDelay to −t seconds and animationPlayState to paused.
- GSAP: `tl.pause(); tl.seek(t)`.
- SMIL: `svg.pauseAnimations(); svg.setCurrentTime(t)`.
- Lottie: `setFrame(Math.round(t × fps))`.
- Set `window.__ready = true` as the ready signal.

Verify loop: render, freeze, screenshot, check, fix.

1. Open the file at `?t=0`, `?t=duration/2` and `?t=duration`.
2. Screenshot each frame, for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/logo.html?t=1.1" frame-mid.png`.
3. Check fidelity (one clear technique, matches the mark) and artifacts: geometry undistorted, clearspace clear, no half-drawn strokes at the end frame, and the final frame is the true logo.
4. If a check fails, fix the dashoffset, duration or easing, re-render the same `?t=N`, and re-screenshot. Repeat until every frame is clean.

For a video sting, skip the HTML loop: render the video and check the same three moments in it.

Before you finish, confirm: the file opens with no console errors or missing CDN; there is one driver and `?t=N` freezes the exact frame; the start, mid and end screenshots are clean; reduced motion shows the static mark, with a static end-frame fallback shipped; and the reveal is 2.5 s or less, with the settle on the sound peak if there is audio. Done when all of these hold.
