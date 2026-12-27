<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Animate a brand mark

## Animate a logo with one technique and a clean settle

**Choose the stopping rule first.** Start with approved artwork and export a static final mark. Preserve its viewBox, counters, joins and aspect ratio. Treat an idle loop and a splash as separate timelines.

- **Idle loader:** repeat the symbol's spin **1.4 s linear infinite** and opacity pulse **2.8 s ease-in-out infinite**. Key 0 s → 1.4 s → 2.8 s at 0 → 1 → 2 turns and opacity 0.85 → 1 → 0.85. First and end keys look identical; omit the duplicate endpoint from the file. Keep the wordmark fixed. A plain circle won't show rotation: use an approved asymmetric detail or pulse alone.
- **Reduced motion:** remove rotation, scale and travel. Show the static mark and loading text by default. If the user opts into a loading pulse, keep only opacity 0.96 → 1 → 0.96 over 2.8 s (`allowPulse` below); offer Stop. End the loop on success or error. Never pulse the splash.
- **One-shot splash:** reveal the symbol before the wordmark, preserve their final lockup, then hold. For Lottie set `loop: false`, `autoplay: !reduce`; on load with reduced motion seek to `totalFrames - 1` without playing.

### 1. Pick one technique

Choose draw, build or morph for this logo. Do not combine them.

| Technique | Best for | Mechanism |
|---|---|---|
| Stroke draw-on | Line marks, monograms, signatures | Animate stroke-dashoffset from 1 to 0 |
| Mask wipe or reveal | Filled shapes, gradients | Animate a clipPath or mask rect |
| Build-on stagger | Multi-piece marks, grids | Staggered opacity and transform per group |
| Morph | Icon to wordmark, shape to logo | GSAP MorphSVG, or matched path interpolation |
| Idle loop | Loading indicators | Seamless cyclic rotate or pulse |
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
- Idle alternative: for a breathing mark instead of a spin, scale to 1.03 over 1.4 s, sine.inOut, yoyo. Disable this spatial motion in reduced mode.
- Lottie: export from After Effects with Bodymovin as .json or .lottie. Use DotLottie or lottie-web (SVG renderer for sharp vectors). Set loop false and autoplay to `!reduce`. Keep layers Bodymovin-safe (no native blurs or expressions unless baked), name the layers, and ask the designer for a poster PNG of the final frame.

### 5. Sample the mark at any time

For three approved single-contour strokes set `pathLength="1"`, `stroke-dasharray="1"` and `fill="none"`. This alternative to CSS uses a smooth progress curve, 1.1 s per path and 0.1 s spacing. The third finishes at 1.3 s. Supply positive `fps` and the **loaded** animation's actual frame count. `frame` is for the player variant, not another animation on top of SVG.

```js
function logoPose(seconds, count, frames, fps, reduced) {
  if (!Number.isFinite(seconds) || !Number.isInteger(frames) || frames < 1 || !Number.isFinite(fps) || !(fps > 0))
    throw new RangeError('Wait for valid timing metadata');
  const t = Math.max(0,seconds);
  const offsets = Array.from({length:count}, (_,i) => {
    const u = reduced ? 1 : Math.min(1,Math.max(0,(t - .1*i)/1.1));
    return 1 - u*u*(3 - 2*u);
  });
  // An exact seek such as 2.05 s at 60 fps can multiply back to 122.99999999999999.
  const raw = Math.min(frames - 1, t * fps);
  const nearest = Math.round(raw);
  const exact = Math.abs(raw - nearest) <= 4 * Number.EPSILON * Math.max(1, raw);
  const frame = reduced ? frames - 1 : exact ? nearest : Math.floor(raw);
  return {offsets,frame};
}
```

For SVG, use `paths.forEach((p,i) => p.style.strokeDashoffset = pose.offsets[i])` on an ordered array. Keep the plain SVG complete by default; initialize offsets only when the animation driver is ready. For a filled mark instead animate the rect of a user-space clip from `(x,y,0,height)` to the full viewBox, using `width * progress`; don't convert a solid mark into an outline. Use unique clip IDs for repeated instances. A build-on can assign that same local progress to group opacity and a **uniform** scale around a fixed pivot. For morphs match winding, starting vertex, holes and segment counts before interpolating corresponding coordinates. If correspondence breaks, switch to a wipe; restore the exact final `d` string at the end.

For an authorized sync cue, work backwards from the required **settle**, not the start. At 30 fps a cue at 1.2 s is frame 36. A five-frame settle runs from 31 (1.04×) to 36 (1.00× and opaque). Hold through at least frame 47. If an approved sound has its own peak after onset, subtract that lead time. Trigger live cues only after playback is permitted and once on crossing the cue, never on a seek, reduced-motion poster or repeated callback. Otherwise deliver silent.

### 6. Choose the delivery

- Web, interactive or hero: inline SVG with CSS or GSAP. Smallest payload, crisp at any size, scriptable.
- Product or app, designer-made: Lottie with lottie-web or @lottiefiles/dotlottie-web. Set loop, autoplay and a poster frame.
- Video intro or outro: Remotion or After Effects, rendered to ProRes or H.264, pre-rendered at 2× for crispness.

### 7. Ship reduced motion

Listen for changes to `prefers-reduced-motion`, not just its initial value. Cancel the running timeline, clear residual transforms and draw the final static mark once. Only `allowPulse = true` on an explicitly requested loading cue should keep scheduling opacity updates (0.96–1) in reduced mode.

**Close the cycle at the output rate.** Key frame N to match frame 0, then export `[0,N)`. At 30 fps that's 84 samples: compare `82→83`, `83→0` and `0→1`. Each should advance 1/42 turn. Encoding frame 84 too adds a one-frame hold. For other rates round one turn to an integer frame count, double it for a pulse and sample by phase so velocity stays continuous. Use `loaderFrame(i,fps,reduce)` for export or `idlePose(seconds,reduce)` for a live clock.

```js
function loaderFrame(i, fps, reduced, allowPulse = false) {
  if (!(fps >= 1 && Number.isFinite(fps))) throw new RangeError('Check output rate');
  const n = 2 * Math.round(1.4 * fps);
  return idlePose(2.8 * (i % n) / n, reduced, allowPulse);
}
function idlePose(seconds, reduced, allowPulse = false) {
  if (reduced && !allowPulse) return {turn:0, opacity:1};
  const cycle = (seconds % 2.8) / 2.8;
  const light = (1 - Math.cos(2*Math.PI*cycle))/2;
  return {turn: reduced ? 0 : (2*cycle)%1,
          opacity: reduced ? .96 + .04*light : .85 + .15*light};
}
```

- CSS or SVG: inside `@media (prefers-reduced-motion: reduce)`, set the final state (stroke-dashoffset 0, full width, opacity 1) and animation none. Stop idle rotation too. Use a static status by default; if a loading indicator genuinely needs a pulse, keep it subtle, optional and separately stoppable.
- Lottie: when `reduce` is true, jump to the last frame (`setFrame(totalFrames − 1)` or `goToAndStop`) and do not play.
- Video: serve a poster of the last frame; autoplay only when motion is allowed.
- JavaScript: check `matchMedia("(prefers-reduced-motion: reduce)").matches` before building any timeline.

### 8. Verify with a frozen frame

For web, supply an offline `.html` with inline SVG, reviewed code and approved local dependencies only. If a chosen player needs a separately loaded WASM module, assets or a local server, disclose that requirement; offer inline SVG for a true single-file result. Choose one animation driver. Use the query string's `t` in seconds, treating a missing parameter differently from zero. Reject negative or nonfinite values. For captures pause autoplay **before** starting a timeline. Wait for fonts, paths and player load, then select one method:

- CSS: pause each animation from `mark.getAnimations({subtree:true})` and set its `currentTime = t * 1000`. This preserves stagger delays. Overwriting every delay with `−t` destroys them.
- GSAP: `tl.pause(); tl.seek(t, true)` on the single timeline, suppressing cue callbacks.
- SMIL: `svg.pauseAnimations(); svg.setCurrentTime(t)`.
- Lottie: derive `pose.frame` as above; call dotLottie's `setFrame(pose.frame)` or lottie-web's `goToAndStop(pose.frame, true)`. Wait for the player to draw before capture. On preference changes stop the active driver and show the approved static state; unsubscribe on disposal.
- Set `window.__ready = true` only once the requested frame has been drawn. Keep it unset if loading fails.

Verify loop: render, freeze, screenshot, check, fix.

1. Open the file at `?t=0`, `?t=duration/2` and `?t=duration`.
2. Read `runtime/media.md`. In a fresh working folder after reviewing the offline page and dependencies, for a 1.4 s example run `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" logo.html 0 0.7 1.4` and `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.7.png frame-1.4.png`. Test a late seek followed by an early one; the early image must match a fresh load.
3. Check fidelity (one clear technique, matches the mark) and artifacts: geometry undistorted, clearspace clear, no half-drawn strokes at the end frame, and the final frame is the true logo.
4. If a check fails, fix the dashoffset, duration or easing, re-render the same `?t=N`, and re-screenshot. Repeat until every frame is clean.

For a video sting, skip the HTML loop: render the video and check the same three moments in it.

For a loop, compare the mathematical endpoint with zero but encode only `0…N−1`. Check the transition from the last encoded pose to zero in motion, not just two identical stills. Report the driver, inspected times, static fallback, missing host tests and any mismatch. Do not call it verified until the offline page or decoded file has been inspected.
