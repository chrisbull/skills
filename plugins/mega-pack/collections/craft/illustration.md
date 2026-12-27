<!-- Changed from iart-ai/generative-illustration-skills@0663e9c (MIT) -->
# Generative illustration

## Animate generated illustration as separate, meaningful parts

Use this for a visual metaphor, illustrated motion poem or small brand scene, including previously generated artwork supplied for this use. Work with original local drawings or authorized files, no uploads or service calls. Use the chart, type or 3D workflow when the main problem is data, a headline or volumetric motion. If simple marks explain the idea by themselves, `craft:javascript-animation` needs no image assets.

**Permission gate for additional tools.** Before using the JavaScript animation renderer, obtain a permitted exact read with `playbook_read({"id":"craft:javascript-animation"})`. Before any audio import, mix or sync tool, separately obtain `playbook_read({"id":"craft:soundtrack"})`. Require a matched result for the exact ID and follow its current restrictions. If a procedure is disabled, excluded or unavailable, skip that toolchain; never bypass the decision by opening files, invoking scripts directly or using another alias. The independent illustration workflow can still deliver silent output through the permitted direct capture route.

### Design the change before making assets

Sketch three frames: starting state, contact or decision, consequence. The input must visibly change something at its point of arrival. Eliminate unrelated moving parts; dim or desaturate the crowd so a single surviving item reads. Let the action finish, hold a beat of stillness, then bring in the closing line. Use short editable words, not text baked into the art. If some attempts fail on screen, use process labels such as “draft” and “revision”, not the product's features.

Choose motion from the mechanism, not a reusable growth symbol:

- **Compounding:** code dots and a live counter, not a tree or sprout. Choose a bounded number of doublings `K`; at normalized time `p`, use `k = floor(K*p*p)` and `count = 2**k`. The ease-in accelerates the changes. Draw the same count you display, derive positions from stable indices, and transition to a density field before individual dots become illegible. Separate illustrative timing from factual quantities.
- **Breaking a blank page:** leave the cursor alone until the first word appears. Let rows of text flood out from that exact baseline, then hold. A supplied bird might cross the margin as a punctuation mark, not drive a second unrelated plot.
- **Attention:** multiply overlapping windows around a fixed task, close the distractions in reverse order and lift the task into contrast. A botanical opening belongs to an actual botanical subject. For a settling value use ease-out; reserve small overshoot for a physical snap.

**Reject a generic growing metaphor.** If a sprout could replace the action without changing the explanation, the mechanism is missing. A tree getting taller does not show compounding: split each dot into two at the parent's location, move the children apart and update the counter on that very frame. For a beat-locked variant at 90 BPM and 30 fps, schedule 1 → 2 → 4 → 8 → 16 → 32 → 64 at frames 80, 140, 180, 210, 230 and 240. Every onset is a multiple of 10 frames (a half-beat). Shorter intervals create the acceleration; ease each separation inside its interval, never add random start delays. Keep seeded variation spatial. Check frame 239 against 240, then hold before revealing the closing line.

### Prepare independent local elements

Give each moving part a separate file or deliberately named group, with a pivot, z-order and scale. Don't assume a flat export has semantic layers or infer arms by clustering nearby paths. Separate overlapping shapes by hand first. For crisp contours use simple SVG geometry; for a brush wash or paper texture use a still transparent PNG. An asset brief should specify a recognizable subject, posture, one identifying feature, camera angle and material: e.g. “one folded red paper boat, right-facing, raised seam and pale triangular underside, isolated, no text, transparent background”. If only a plain white ground is possible, request a separate ground shape. Keep the lettering in code.

Set `$media` to the absolute bundled `runtime/media` directory. Run the helper from a fresh private working directory containing only approved art. Give it nonhidden relative input and output names below that directory; parent folders must already exist. No absolute asset paths, traversal, links (including hard links), devices or pipes. Outputs must be fresh and are private (0600), limited to 4 MiB for SVG or 48 MiB for HTML. The standard-library helper reads static SVG geometry (including grouped, transformed and paired or self-closing paths) or packs reviewed still PNGs. It neither traces a flat scene nor guesses which white pixels to erase.

```sh
sprite="$media/illustration/sprite.py"
python3 -IB "$sprite" inspect boat.svg
# Only after checking that listed shape 0 really is the backing, not a highlight:
python3 -IB "$sprite" strip boat.svg cutout.svg --remove 0
python3 -IB "$sprite" scene scene.html cutout.svg wake.png --size 1080x1350 --frames 375
```

`inspect` lists zero-based **shape** indices in document order, excluding group nodes. It recognizes explicit near-white `#rgb`, `#rrggbb`, `rgb()` and white, requiring channels ≥242. Match the near-white **fill**, not path order or a bounding box. A dark tree canopy spanning the viewBox is a false positive for a size test: deleting it destroys the subject. Conversely, a white eye highlight matches the fill but must survive. For a white backing, dark canopy and white highlight in that order, inspect candidates 0 and 2, confirm the backing visually and remove only 0; never select 1 by its bounds. Check the original and new copy over light, dark and checkerboard backgrounds; look for lost white highlights, halos and clipped edges. Repeat `--remove` only for additional confirmed indices. With no confirmed backing, skip stripping. The helper rejects active content, CSS, gradients, external references, declarations such as DTDs and unsupported elements rather than discarding them. Flatten unsupported art to a reviewed static PNG locally. These checks are not a sanitizer. Use up to eight files, 4 MiB each; PNGs up to 4096 px per side. Check for private metadata before embedding.

### Adapt the working scene, then seek it

`scene` makes a single **embedded-asset** HTML study, not a zero-asset movie or the finished choreography. It arranges parts separately, then settles them on a baseline. Replace `compose(seconds)` and the `pivots` entries to give each item a role. For the boat, keep its bottom centre on the waterline, trail the wake behind it, then hold the joint pose. Draw the rear layer first. In `place`, save, translate to the world pivot, rotate, scale, draw at `(-u*width,-v*height)` and restore; `[.5,1]` is bottom centre, `[.5,.5]` the centre. Fit from natural dimensions without stretching. Use a seeded static speckle layer for paper grain. If a simulation is needed, reset its seed and replay a fixed number of steps to the requested frame; do not carry mutable state across arbitrary seeks.

At 30 fps, 12.5 seconds is 375 frames, indices 0–374. `window.__T` is seconds. `window.ready` waits for image decode and fonts, installs `window.seek(seconds)` / `window.__seek(seconds)` and `window.draw(frame)`, and draws the `?t=...` still before setting the boolean `window.__ready`. The study is a seekable page, not autoplay. Never animate it with CSS or a competing `requestAnimationFrame` clock. To adapt an existing page, create a real setup Promise, bridge its draw function to these names, and propagate decode failures. Inspect the same time reached from both directions, including after the last frame.

### Choose one offline capture route

Read `runtime/media.md` and `toolkit/visual/ANIMATE.md`. Set `$VISUAL` to the bundled `toolkit/visual` directory and `$PLAYWRIGHT` to an absolute trusted installed Playwright package directory. Use local Chrome/Chromium, ffmpeg and ffprobe; don't auto-install. Inspect all code and image inputs before setting the trust flag. Browser isolation isn't a sandbox. Set the canvas backing store and viewport to the requested even dimensions, for example 1080×1350 portrait or 1080×1080 square. The study uses 16–1920 px per side and 2–3600 frames.

```sh
# Direct MP4: 30 fps PNG stream, H.264 yuv420p CRF 16; no retained frame directory.
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" scene.html silent.mp4 --frames 375 --size 1080x1350 --playwright "$PLAYWRIGHT"

# Alternatively retain lossless canvas frames and assemble H.264 CRF 18 from a NEW directory.
MEGAPACK_TRUST_PAGE=1 MEGAPACK_PLAYWRIGHT="$PLAYWRIGHT" node "$media/javascript-animation/scripts/render.mjs" scene.html frames --pngs
ffmpeg -nostdin -n -v error -framerate 30 -start_number 0 -protocol_whitelist file -i frames/%06d.png -frames:v 375 -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart assembled.mp4
```

Both paths start at `f/30` and repeat frame zero to catch drift. The direct path captures the viewport and checks for changing imagery. The numbered path captures only the first canvas and refuses to reuse a directory. Verify the count, first and last filenames, no gaps or resizes and enough free disk space. Never clear an existing folder. Use the first canvas for all visible content if the two outputs must agree.

### Check every frame, then read the whole sequence

A contact sheet can miss a one-frame blank or overlap. On **every frame**, including both endpoints, seek `f/30`, read the full canvas RGBA pixels with `getImageData(0,0,w,h).data`, and compare against a clean ground-only render of that same time (same seed, grain and camera). Pass the screen-space `[x,y,width,height]` boxes for all mutually exclusive text rows, counter and protected subjects after transforms. Do not include deliberately intersecting parts of the same silhouette as separate exclusion zones.

```js
function checkFrame(f, pixels, ground, boxes) {
  if (!pixels.length || pixels.length % 4 || pixels.length !== ground.length) throw Error('Invalid pixels');
  if (!pixels.some((v,i) => Math.abs(v-ground[i]) > 8)) throw Error(`Blank frame ${f}`);
  for (const [i, [x,y,w,h]] of boxes.entries()) {
    if (![x,y,w,h].every(Number.isFinite) || w <= 0 || h <= 0) throw Error(`Invalid box ${f}`);
    for (const [u,v,a,b] of boxes.slice(i+1)) {
      if (x < u+a && u < x+w && y < v+b && v < y+h) throw Error(`Overlap at frame ${f}`);
    }
  }
}
```

The 8-level tolerance is a starting point, not a visibility guarantee: a stray pixel or surviving label can hide a missing hero. Run the same comparison on the expected subject region, check boxes against viewport bounds and inspect suspect frames at full size. Record intentional dips explicitly. Build a full-duration contact sheet from the encoded movie, review it for blanks, overlapping rows and whether cause → effect reads, then fix, rerender and repeat both checks.

### Inspect the result, not just the first few seconds

Export silent by default. For an authorized, already supplied `stream: true` response, `node "$media/soundtrack/scripts/import-audio.mjs" take.sse take.mp3 --authorized` validates and decodes `choices[0].delta.audio.data` offline. For a single encoded payload, concatenate the ordered base64 fragments from that field, then decode once after a successful `finish_reason: "stop"` and the `data: [DONE]` marker; an event may split a four-character group. For documented independently encoded parts only, `--separate` means decode each part strictly and append the resulting bytes in order. Never concatenate whole recordings or guess missing chunks. See `craft:soundtrack` for supported framing, consent and local mix patterns. A file extension or generated provenance is not clearance. For an existing narrator retain their stream, trim the bed to picture length, start around .5 gain, fade in over 1.2 s and out over 1.5 s, and duck under speech. For the 12.5 s example start the fade-out at 11 s. Verify duration and intelligibility. The direct tool's optional `--audio` expects a single prepared matching PCM WAV, not a narration mixer.

```sh
"$media/scripts/probe-mp4.sh" silent.mp4 1080x1350 30
# Sample every second plus the last frame; substitute the actual filename and final index.
ffmpeg -nostdin -n -v error -protocol_whitelist file -i silent.mp4 -vf 'select=not(mod(n\,30))+eq(n\,374),scale=270:-2,tile=4x4' -fps_mode passthrough review-%03d.png
```

Use a fresh private output directory. Inspect **every numbered sheet** from `review-001.png` through the last, including a partial last grid. At 30 fps, frame indices 0, 30, …, 570 plus 599 give 21 samples across two sheets. Do not count the unused trailing cells as blank frames. For other rates change the sampling interval; count the last frame only once. Can you identify the cause, the effect and the payoff without playback? Inspect full-size action frames, the intentional hold, overlapping rows, sprite pivots, outlines and blank frames. Recheck after changes, using fresh names. Report what was actually inspected and whether audio was supplied, separately mixed or absent.
