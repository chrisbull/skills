<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Animate a brand mark

## Animate a logo with one technique and a clean settle

Start from an approved, editable mark. Keep an untouched reference of the intended final geometry for comparison (the supplied asset, not a newly traced interpretation). Separate compound subpaths only when that preserves counters, fill rule and stroke joins. Preserve the original viewBox and aspect ratio; an oversized stroke or clipped overshoot can breach clearspace even when the final frame is perfect. For an idle symbol test the 2.8 s shared spin/pulse seam. A one-shot splash instead ends on a hold.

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

Every delivery defaults to the static, fully revealed mark with reduced motion. No spin, scale, drift or automatic pulse. Only if someone explicitly opts into a nonspatial status cue, allow a slight opacity change on the loading indicator, never movement of the mark. Keep a stop control and a text status. Without that opt-in, draw once and do not schedule more frames.

**A matching endpoint isn't proof of a seamless loop.** A splash can hold its final pose; an idle loop must also carry speed and direction through the join. At 30 fps the 2.8 s cycle has 84 samples. Render frames 0–83, not 0–84. Duplicating the first pose at the end introduces a one-frame stall. Compare the signed steps `82→83`, `83→0` and `0→1` with wrap accounted for. Two 1.4 s turns should advance by 1/42 turn each step. The pulse should reverse smoothly at its minimum. If the export must have identical physical first and last frames, disclose the extra hold rather than promising continuous motion.

```js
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
