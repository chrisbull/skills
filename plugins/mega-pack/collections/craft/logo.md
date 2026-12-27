<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Animate a brand mark

## Animate a logo with one technique and a clean settle

**Choose the stopping rule first.** Start with approved artwork and export a static final mark. Preserve its viewBox, counters, joins and aspect ratio. Treat an idle loop and a splash as separate timelines.

- **Idle loader:** repeat the symbol's spin **1.4 s linear infinite** and opacity pulse **2.8 s ease-in-out infinite**. Key 0 s → 1.4 s → 2.8 s at 0 → 1 → 2 turns and opacity 0.85 → 1 → 0.85. First and end keys look identical; omit the duplicate endpoint from the file. Keep the wordmark fixed. A plain circle won't show rotation: use an approved asymmetric detail or pulse alone.
- **Reduced motion:** remove rotation, scale and travel. Show the static mark and loading text by default. If the user opts into a loading pulse, keep only opacity 0.96 → 1 → 0.96 over 2.8 s (`allowPulse` below); offer Stop. End the loop on success or error. Never pulse the splash.
- **One-shot splash:** at 30 fps reveal the symbol on frames 0–15 and the wordmark on 9–35. Hold the exact lockup on 36–47. Export a separate 48-frame Lottie, not the loader. Set `loop: false`, `autoplay: !reduce`; on load with reduced motion seek to frame 47 (`totalFrames - 1`) without playing.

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

### A silent, three-stroke hero in CSS

For a line monogram, use one draw-on and no sound, fill effect or second reveal. Replace the sample geometry with three approved open paths, ordered by pen stroke. Inline this SVG or save it as a standalone vector. For the static end frame, remove both the `mp-trace` class and the `style` element. Otherwise another inline instance on the same page could animate the poster. The visible default also survives blocked CSS. Each path takes 1.1 s; the last ends at 1.3 s. The backwards fill during each delay keeps the later strokes hidden until their turn.

```svg
<svg class="mp-trace" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 180 96"
     width="180" height="96" role="img" aria-label="Sample line monogram"
     fill="none" stroke="#0A84FF" stroke-width="8" stroke-linejoin="round">
  <style>
    @keyframes mp-pen-stroke {
      from { stroke-dashoffset: 1; }
      to { stroke-dashoffset: 0; }
    }
    .mp-trace > path {
      stroke-dasharray: 1 1;
      animation: mp-pen-stroke 1.1s cubic-bezier(.65,0,.35,1) both;
    }
    .mp-trace > path:nth-of-type(2) { animation-delay: .1s; }
    .mp-trace > path:nth-of-type(3) { animation-delay: .2s; }
    @media (prefers-reduced-motion: reduce) {
      .mp-trace > path { animation: none; stroke-dashoffset: 0; }
    }
  </style>
  <path pathLength="1" d="M16 80 L44 16 L72 80"/>
  <path pathLength="1" d="M26.5 56 H61.5"/>
  <path pathLength="1" d="M88 80 V16 L126 60 L164 16 V80"/>
</svg>
```

Test on the actual background, then switch to reduced motion halfway through: all three strokes must immediately match the static end frame. If CSS is not permitted, deliver the static asset. Use the time sampler below **instead of** the CSS animation when the output must seek to a specific frame.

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

**Separate video job: a one-second wipe of a filled wordmark.** Work backwards from an authorized nonmusical cue at 1.200 s. At 30 fps, keep the mark hidden through frame 6 (0.200 s). Grow the mask from empty at 6 to full at 36: exactly 30 frame intervals. Inside the mask keep the original fill and full opacity. Scale the clipped group uniformly around the lockup center. The five-frame settle from 1.04× at 31 to 1.00× at 36 **overlaps** the end of the wipe; don't add it afterward. Hold through frame 47. This is not the Lottie splash below.

```js
function wipePose(frame) {
  const wipe = Math.max(0, Math.min(1, (frame - 6) / 30));
  const u = Math.max(0, 1 - Math.abs(frame - 31) / 5);
  return {wipe, scale: 1 + .04 * u*u*(3 - 2*u)};
}
```

Use `wipe * artworkWidth` for the local clip width. Render 48 opaque, composited PNGs at **2×** (3840×2160 for 1920×1080), named `wipe-0000.png` through `wipe-0047.png`. Inspect the overshoot for clipping. For live cues, trigger only after playback is permitted and once on crossing the cue, never on a seek, reduced-motion poster or repeated callback. Without authorized sound, deliver silent.

### 6. Choose the delivery

- Web, interactive or hero: inline SVG with CSS or GSAP. Smallest payload, crisp at any size, scriptable.
- Product or app, designer-made: Lottie with lottie-web or @lottiefiles/dotlottie-web. Set loop, autoplay and a poster frame.
- Video intro or outro: Remotion or After Effects, rendered to ProRes or H.264, pre-rendered at 2× for crispness.

**Downsample and sync the filled wipe.** In a fresh directory with the approved PNGs and a local mono 48 kHz PCM `cue.wav`, measure the intended transient relative to the cue's start. If it's the unique absolute peak at sample 4,800 (100 ms), delay the file by 1,200 − 100 = **1,100 ms**. This command halves both dimensions once and writes an opaque ProRes 422 HQ master with PCM. For silent delivery omit the second input, audio mapping and audio options; add `-an` and skip the audio check.

```sh
ffmpeg -nostdin -n -protocol_whitelist file -framerate 30 -start_number 0 -i wipe-%04d.png \
  -protocol_whitelist file -i cue.wav -map 0:v:0 -map 1:a:0 -t 1.6 \
  -vf scale=iw/2:ih/2:flags=lanczos -c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le \
  -af adelay=1100:all=1,apad -ar 48000 -ac 1 -c:a pcm_s16le wipe.mov
```

Step through the **decoded** movie. Check the overshoot at 31, incomplete edge at 35 and full, opaque, correctly sized mark at 36. Compare 36 with 47 and the approved still. If the first settled frame isn't 36, fix the picture before measuring sync. For this single-peak PCM example compare the decoded sample time with frame 36's presentation timestamp (PTS), not just `36/30`. Include any difference in stream start times. Positive error means late audio. Reject a miss greater than half a frame; correct the delay and recheck a fresh export. For a multi-peak cue isolate the intended transient first.

```python
import array, json, subprocess, sys

def frames(track):
    out = subprocess.check_output(['ffprobe','-v','error','-select_streams',track,
        '-show_entries','frame=best_effort_timestamp_time,nb_samples','-of','json','wipe.mov'])
    return json.loads(out)['frames']

video, audio = frames('v:0'), frames('a:0')
if len(video) != 48 or not audio:
    raise SystemExit('Check duration and streams')
raw = subprocess.check_output(['ffmpeg','-v','error','-nostdin','-i','wipe.mov',
    '-map','0:a:0','-ac','1','-ar','48000','-f','s16le','pipe:1'])
samples = array.array('h', raw)
if sys.byteorder != 'little': samples.byteswap()
peak = max(range(len(samples)), key=lambda i: abs(samples[i]))
if not samples[peak]: raise SystemExit('Silent cue')
for block in audio:
    if peak < block['nb_samples']:
        at = float(block['best_effort_timestamp_time']) + peak / 48000
        break
    peak -= block['nb_samples']
else: raise SystemExit('Check decoded audio sample count')
error = at - float(video[36]['best_effort_timestamp_time'])
print(f'Peak minus settle: {1000*error:+.1f} ms')
if abs(error) > .5/30: raise SystemExit('Out of sync')
```

### 7. Ship reduced motion

Listen for changes to `prefers-reduced-motion`, not just its initial value. Cancel the running timeline, clear residual transforms and draw the final static mark once. Only `allowPulse = true` on an explicitly requested loading cue should keep scheduling opacity updates (0.96–1) in reduced mode.

**Close the cycle at the output rate.** Key frame N to match frame 0, then export `[0,N)`. At 30 fps that's 84 samples: compare `82→83`, `83→0` and `0→1`. Each should advance 1/42 turn. Encoding frame 84 too adds a one-frame hold. For other rates round one turn to an integer frame count, double it for a pulse and sample by phase so velocity stays continuous. Use `loaderFrame(i,fps,reduce)` for export or `idlePose(seconds,reduce)` for a live clock.

```js
function loaderCount(fps) {
  if (!Number.isFinite(fps) || fps < 2 || fps > 240) throw RangeError('Use a rate from 2 to 240');
  return 2 * Math.round(1.4 * fps);
}
function loaderFrame(i, fps, reduced, allowPulse = false) {
  if (!Number.isSafeInteger(i) || i < 0) throw RangeError('Use a nonnegative frame index');
  const n = loaderCount(fps);
  return idlePose(2.8 * ((i % n) / n), reduced, allowPulse);
}
function idlePose(seconds, reduced, allowPulse = false) {
  if (!Number.isFinite(seconds) || seconds < 0) throw RangeError('Check elapsed time');
  if (reduced && allowPulse !== true) return {turn:0, opacity:1};
  // A time like 8.4 s can divide to just over six turns. Snap only rounding noise.
  const turns = seconds / 1.4, whole = Math.round(turns);
  const exact = Math.abs(turns - whole) <= 4 * Number.EPSILON * Math.max(1,turns);
  const cycle = ((exact ? whole : turns) % 2) / 2;
  // Match CSS ease-in-out on each half of the pulse, not a linear triangle.
  const u = 1 - Math.abs(2*cycle - 1);
  let light = u;
  if (u > 0 && u < 1) {
    let lo = 0, hi = 1;
    for (let i = 0; i < 24; i++) {
      const t = (lo + hi)/2;
      const x = 3*t*(1-t)*(.42*(1-t) + .58*t) + t*t*t;
      if (x < u) lo = t; else hi = t;
    }
    const t = (lo + hi)/2;
    light = t*t*(3 - 2*t);
  }
  return {turn: reduced ? 0 : (2*cycle)%1,
          opacity: reduced ? .96 + .04*light : .85 + .15*light};
}
function loaderCycle(fps, reduced, allowPulse = false) {
  const count = loaderCount(fps);
  const pose = i => loaderFrame(i, fps, reduced, allowPulse);
  const rotationKeys = [0,1,2].map(n => [n * count/2, reduced ? 0 : n * 360]);
  return {samples:Array.from({length:count}, (_,i) => pose(i)),
          endKey:pose(count), rotationKeys, duration:count/fps};
}
```

**30 fps handoff.** `loaderCycle(30,false)` gives two ways to draw the same spin. For a keyframe editor import `rotationKeys` as `[frame, degrees]` with **linear** interpolation: `[0,0]`, `[42,360]`, `[84,720]`. The first and last keys look identical but their angles preserve both forward turns. Don't interpolate the wrapped `turn` values: the angle would run backward at the seam. For a frame sequence draw the 84 `samples` directly. Compare `endKey` with sample zero but never append it. Rotate the symbol, not the text. The 1.4 s linear spin repeats twice per 2.8 s ease-in-out pulse. At other rates use the returned duration, not a hard-coded 2.8 s. Both helpers accept 2–240 fps. At 1 fps the rounded turn has just one pose and looks stationary; two poses would make direction ambiguous. The 2 fps floor gives three distinct positions per turn (six samples, 3 s). Use 24 fps or higher for a smoother delivery.

| Frame | Turns before wrapping | Opacity | Reduced, pulse opted in |
|---|---|---|---|
| 0 | 0 | 0.85 | 0.96 |
| 21 | 0.5 | 0.925 | 0.98 |
| 42 | 1 | 1 | 1 |
| 63 | 1.5 | 0.925 | 0.98 |
| 84 (comparison only) | 2 | 0.85 | 0.96 |

In reduced mode all turns are zero. `loaderCycle(30,true,true)` keeps **only** the opted-in pulse. Without that opt-in use a single opaque frame; don't encode or schedule 84 copies of a still.

- CSS or SVG: inside `@media (prefers-reduced-motion: reduce)`, set the final state (stroke-dashoffset 0, full width, opacity 1) and animation none. Stop idle rotation too. Use a static status by default; if a loading indicator genuinely needs a pulse, keep it subtle, optional and separately stoppable.
- Lottie: when `reduce` is true, jump to the last frame (`setFrame(totalFrames − 1)` or `goToAndStop`) and do not play.
- Video: serve a poster of the last frame; autoplay only when motion is allowed.
- JavaScript: check `matchMedia("(prefers-reduced-motion: reduce)").matches` before building any timeline.

**Live loader, CSS alternative.** Keep the name and loading status stationary. Replace this generic open ring with approved art. The identical first and last **keyframes** close a 2.8 s cycle: two linear turns and one eased pulse. Stop removes both animations. Remove the loader when the request finishes or fails. In reduced mode the unchecked “Allow gentle pulse” control is the opt-in; Stop always wins. If the app already has an explicit pulse preference, replace that opt-in control with `data-pulse` on `.idle` only while the preference is enabled. Use a unique checkbox ID per instance.

```html
<div class="loading">
  <span class="idle" role="status">
    <svg viewBox="0 0 24 24" width="24" height="24" aria-hidden="true">
      <circle cx="12" cy="12" r="9" fill="none" stroke="currentColor"
              stroke-width="3" stroke-dasharray="44 13" stroke-linecap="round"/>
    </svg>
    Loading…
  </span>
  <input id="idle-stop" class="idle-stop" type="checkbox"><label for="idle-stop">Stop animation</label>
  <label class="pulse-option"><input class="idle-pulse" type="checkbox">Allow gentle pulse</label>
</div>
```

```css
.pulse-option { display:none }
.idle svg { vertical-align:middle; transform-origin:center;
  animation:idle-turn 1.4s linear infinite, idle-light 2.8s ease-in-out infinite }
@keyframes idle-turn { from { transform:rotate(0turn) } to { transform:rotate(1turn) } }
@keyframes idle-light { 0%,100% { opacity:var(--low,.85) } 50% { opacity:1 } }
@media (prefers-reduced-motion:reduce) {
  .idle svg { animation:none }
  .pulse-option { display:block }
  .idle:is([data-pulse=""],[data-pulse="true"]) svg, .loading:has(.idle-pulse:checked) .idle svg {
    --low:.96; animation:idle-light 2.8s ease-in-out infinite
  }
}
.loading:has(.idle-stop:checked) .idle svg { animation:none }
```

**One-time Lottie splash, not the loader.** In Bodymovin export the shape layers, masks and opacity keys of the splash comp as JSON. Bake unsupported expressions and inspect the animation in the target renderer. For a web preview, pass an already available lottie-web instance, an empty container, reviewed self-contained animation data and `matchMedia('(prefers-reduced-motion: reduce)')` to this adapter. Keep a separate final-frame poster visible while loading and on failure. For native players use their own reduced-motion signal and frame API.

```js
function mountSplash(lottie, container, animationData, motion) {
  let reduce = motion.matches;
  const player = lottie.loadAnimation({container, renderer:'svg', animationData,
                                     loop:false, autoplay:!reduce});
  let parked = false;
  function finish() {
    if (!reduce || parked || !(player.totalFrames > 0)) return;
    player.goToAndStop(player.totalFrames - 1, true); // frame index, not milliseconds
    parked = true;
  }
  function change() {
    if (!motion.matches) return; // never restart a one-shot
    reduce = true;
    player.autoplay = false;
    player.pause();
    if (player.isLoaded) finish();
  }
  player.addEventListener('DOMLoaded', finish);
  motion.addEventListener('change', change);
  if (player.isLoaded) finish();
  return () => {
    motion.removeEventListener('change', change);
    player.removeEventListener('DOMLoaded', finish);
    player.destroy();
  };
}
```

Call the returned cleanup function on dismissal. Test initial reduction, switching while loading and switching mid-reveal. Never use the loader's repeating animation to fill a gap after the splash.

**Complete example: ZILV**, a fictional mark on a transparent 320 × 112 canvas. Show it over a light surface. These are paths, not text: no font, image, expression or asset fetch. Pass the parsed object as `animationData` to `mountSplash` above. The teal disc fades in first. The four outlined letters start nine frames later; their geometry is already aligned, so neither part slides after the reveal. `op` is exclusive: the last valid frame is 47.

```json
{
  "v":"5.12.2","fr":30,"ip":0,"op":48,"w":320,"h":112,"ddd":0,"nm":"ZILV splash","assets":[],
  "layers":[
    {"ind":1,"ty":4,"nm":"Disc","ip":0,"op":48,"st":0,"sr":1,"ddd":0,"bm":0,
     "ks":{"a":{"a":0,"k":[0,0,0]},"p":{"a":0,"k":[0,0,0]},"s":{"a":0,"k":[100,100,100]},"r":{"a":0,"k":0},
           "o":{"a":1,"k":[{"t":0,"s":[0],"e":[100],"o":{"x":[0.22],"y":[1]},"i":{"x":[0.36],"y":[1]}},{"t":15,"s":[100]}]}},
     "shapes":[
       {"ty":"el","d":1,"p":{"a":0,"k":[58,56]},"s":{"a":0,"k":[56,56]}},
       {"ty":"fl","c":{"a":0,"k":[0.04,0.49,0.45,1]},"o":{"a":0,"k":100},"r":1}
     ]},
    {"ind":2,"ty":4,"nm":"ZILV outlines","ip":0,"op":48,"st":0,"sr":1,"ddd":0,"bm":0,
     "ks":{"a":{"a":0,"k":[0,0,0]},"p":{"a":0,"k":[0,0,0]},"s":{"a":0,"k":[100,100,100]},"r":{"a":0,"k":0},
           "o":{"a":1,"k":[{"t":9,"s":[0],"e":[100],"o":{"x":[0.22],"y":[1]},"i":{"x":[0.36],"y":[1]}},{"t":35,"s":[100]}]}},
     "shapes":[
       {"ty":"sh","nm":"Z","ks":{"a":0,"k":{"c":true,
         "v":[[108,34],[150,34],[150,42],[122,69],[150,69],[150,78],[107,78],[107,70],[135,43],[108,43]],
         "i":[[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0]],
         "o":[[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0]]}}},
       {"ty":"sh","nm":"I","ks":{"a":0,"k":{"c":true,"v":[[164,34],[174,34],[174,78],[164,78]],
         "i":[[0,0],[0,0],[0,0],[0,0]],"o":[[0,0],[0,0],[0,0],[0,0]]}}},
       {"ty":"sh","nm":"L","ks":{"a":0,"k":{"c":true,"v":[[190,34],[200,34],[200,69],[227,69],[227,78],[190,78]],
         "i":[[0,0],[0,0],[0,0],[0,0],[0,0],[0,0]],"o":[[0,0],[0,0],[0,0],[0,0],[0,0],[0,0]]}}},
       {"ty":"sh","nm":"V","ks":{"a":0,"k":{"c":true,"v":[[231,34],[242,34],[257,66],[272,34],[283,34],[262,78],[252,78]],
         "i":[[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0]],"o":[[0,0],[0,0],[0,0],[0,0],[0,0],[0,0],[0,0]]}}},
       {"ty":"st","c":{"a":0,"k":[0.08,0.16,0.24,1]},"o":{"a":0,"k":100},"w":{"a":0,"k":2.5},"lc":2,"lj":2}
     ]}
  ]
}
```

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
