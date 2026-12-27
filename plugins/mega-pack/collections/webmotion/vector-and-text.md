<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Vector and text motion

## Draw, morph and move SVG

**Pick one driver.** CSS suits a single icon or stroke reveal. SMIL (`<animate>`, `<animateTransform>`, `<animateMotion>`) can live inside the SVG with no JS; check support in the actual embedding context. Use Web Animations for controlled browser playback, or GSAP for coordinated scrub and complex motion paths. Inline trusted, sanitized SVG if the page must address its parts; CSS on the host page can't select a path inside an `<img>`. A Bodymovin export uses the Lottie workflow instead.

**Draw, erase and scroll.** `stroke-dashoffset` moves a dash, not a fill. For a solid logo recover the intended centerline and apply a visible stroke with `fill="none"`, or reveal its original fill with a stroked mask. A silhouette converted blindly to an outline draws both edges. For normalized distances use `pathLength="1"`, dasharray `1`, dashoffset `1` at start and `0` at finish. Use numbers, not percentages (SVG dash percentages refer to the viewport). Keep the static base visible if animation is disabled.

```css
@media (prefers-reduced-motion:no-preference) {
  .ink { stroke-dasharray:1; animation:write 1.1s ease-out both;
         animation-delay:calc(var(--order, 0) * 90ms); }
  @keyframes write { from { stroke-dashoffset:1; } to { stroke-dashoffset:0; } }
}
```

Reverse the keyframes to erase. To reverse the draw direction instead, flip the starting offset sign or reverse the path in the editor. Dash patterns restart at each subpath: split multiple `M` contours into separate paths and stagger `--order` for sequential lettering. `getTotalLength()` returns local geometry units, not CSS-scaled pixels. Use a geometry element (convert text to outlines and keep an accessible text equivalent); inspect line caps and add a tiny length margin if a seam stays visible. Do not mix the measured value and a normalized `pathLength` on the same path.

For scroll, remove the timeline above. Read `const length = path.getTotalLength()` once per changed `d`, set `path.style.strokeDasharray = String(length)` and use a passive listener coalesced into one RAF. In that callback read the section box once and pass `(innerHeight - rect.top) / (innerHeight + rect.height)` as progress, then write all paths. Call on initial load and resize too. Remove listeners and cancel the frame on teardown. Under reduce use progress 1 and no scroll listener.

```js
function drawProgress(path, length, progress) {
  const p = Math.max(0, Math.min(1, progress));
  path.style.strokeDashoffset = String((1 - p) * length);
}
```

**Morph without twisting.** A native `d` interpolation needs corresponding commands of the same types and count in the same order; also check winding, starting vertex, closure and holes. Author the same control points at both ends. For a menu icon avoid `d` interpolation entirely: on three horizontal lines centred 6 units apart, use `transform-box:fill-box; transform-origin:center` and animate the top line to `translateY(6px) rotate(45deg)`, the bottom to `translateY(-6px) rotate(-45deg)` and the middle to opacity zero in an unscaled 24-unit icon. Keep the button's name and `aria-expanded` in sync. Swap directly on reduce.

- **Arbitrary shapes in GSAP:** register `MorphSVGPlugin`; run `MorphSVGPlugin.convertToPath` on any circle, rect or line before selecting the resulting paths. Then `gsap.to(source,{duration:.6,ease:'power2.inOut',morphSVG:{shape:target,shapeIndex:'auto',type:'rotational'}})`. Inspect halfway; if twisting persists choose a numeric start index. For compound shapes try matching by `map:'position'` vs `'size'` or separate holes and animate corresponding contours individually.
- **Without GSAP:** `const at = interpolate(pathA, pathB, {maxSegmentLength:4})` from Flubber yields a path string for each progress via `at(p)`. Smaller segments increase cost. In Motion use `const progress = useMotionValue(0); const d = useTransform(progress, p => at(p))` with `<motion.path d={d}/>` and animate `progress`. Memoize the interpolator and stop the animation on teardown. Keep the actual end geometry for the static state.

For a single closed outline with incompatible points, pass the approved local Flubber `interpolate` export below. Build the interpolator once per path pair. If that dependency is not approved, use matched native commands or a direct swap instead of installing it. Exact endpoints retain the original commands. For a reduced-motion toggle call `path.setAttribute('d', at(1))` immediately; otherwise feed normalized progress and inspect halfway for twisting.

```js
function morphPath(from, to, interpolate) {
  const between = interpolate?.(from, to, {maxSegmentLength:4});
  return p => p <= 0 ? from : p >= 1 ? to : between ? between(p) : from;
}
// const at = morphPath(pathA, pathB, interpolate);
// path.setAttribute('d', at(.5));
```

**Travel along a route.** Use a group with its origin at the marker's anchor. `rotate="auto"` aligns its X axis to the tangent; `auto-reverse` faces backward. For static SVG embedding place the shape at the route start by default and only include or enable animated travel for users who allow it.

```html
<g transform="translate(12 42)">
  <path id="road" d="M0 0 Q38 -42 76 0" fill="none" stroke="currentColor"/>
  <g><circle r="3"/>
    <animateMotion id="trip" begin="indefinite" dur="2s" rotate="auto" fill="freeze">
      <mpath href="#road"/>
    </animateMotion>
  </g>
</g>
```

For inline SVG call `trip.beginElement()` on the motion node when travel is allowed. With no JS the marker stays at the translated start. For an autonomous SVG asset use an authored `begin="0s"` instead and select a static asset under reduce. For a deterministic SMIL preview start the timeline at zero before beginning the path and setting the requested time.

- CSS alternative: `offset-path:path('M12 42 Q50 0 88 42'); offset-rotate:auto;` then animate `offset-distance` from `0%` to `100%`. Check path coordinate origin at each responsive size.
- GSAP: register `MotionPathPlugin` and use `gsap.to(marker,{duration:2,ease:'none',motionPath:{path:road,align:road,alignOrigin:[.5,.5],autoRotate:true}})`. For a route from waypoints pass an array of `{x,y}` positions. Rebuild responsive alignment after resize.
- For a sheen move the gradient, not the object. Put `<animateTransform attributeName="gradientTransform" type="translate" values="-1 0;1 0" dur="1s"/>` in a `linearGradient` with transparent outer stops. Animate `stop-color` or `stop-opacity` for tint. For glow blur the alpha with `feGaussianBlur`, tint with `feFlood`/`feComposite`, then merge the original on top. Allow filter bounds beyond the viewBox and profile the repaint, especially for displacement.

**Keep the SVG addressable.** Preserve `viewBox` and use CSS sizes. Pin the installed SVGO config: in `preset-default` disable `cleanupIds`, `mergePaths`, `convertShapeToPath`, `removeHiddenElems` and `inlineStyles` when those plugins exist and would break selectors, alternate states or morph topology. Keep `removeViewBox` off even in older presets. Avoid `convertPathData` on matched command lists. Use `removeDimensions` only if sizing is otherwise defined. Prefix IDs per inline instance and update every `href`, mask, URL and selector together. Compare optimized and original endpoint **and midpoint** geometry.

**Freeze and verify.** In a one-file demo parse `?t=N` in seconds (including zero). After fonts load pause SMIL with `svg.pauseAnimations(); svg.setCurrentTime(t)`, GSAP with `tl.pause(t)`, or CSS/WAAPI with `anim.pause(); anim.currentTime = t * 1000`. Mark `window.__ready = true` after drawing. Read `runtime/media.md`; for a reviewed file run `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" icon.html 0 0.5 1` at the actual start, midpoint and end, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Check clipped ends, stale offsets, direction, a first-paint flash, morph seams and console. Gate **continuous loops and large travel** with `prefers-reduced-motion: no-preference`; on a live change stop the driver and render the correct final state. CSS alone won't stop SMIL.

## Play Lottie and After Effects exports

**Choose by target.** A zipped `.lottie` can package multiple animations, assets, named themes and state machines. Prefer it for distribution where supported but compare actual bytes, including player/WASM and HTTP compression, against raw Bodymovin `.json`. `@lottiefiles/dotlottie-web` renders on canvas; `lottie-web` supports JSON and an SVG renderer for addressable shapes. Match APIs to the **specific player/version**, not just the file extension. Use approved local assets and runtime binaries; verify that any WASM fetch resolves offline before promising a one-file demo.

**Compare the same scene on a cold load and a repeat visit.** Zipped dotLottie often shrinks uncompressed JSON and bundles related assets into one request. A 35 KB archive plus a new 100 KB decoder costs more on first load than 50 KB of Brotli-compressed JSON with an already cached renderer. On a second view with both players cached the archive may win. Measure transfer, decode time and first visible frame; an archive containing unused scenes or already-compressed images can erase savings. Keep JSON when an existing target needs its layer data or lacks archive support.

**Export deliberately.** In After Effects set the work area and frame rate, shorten holds, reduce redundant keys and vertices, and name layers, segments and markers. Convert Illustrator artwork to shape layers. Prefer shapes, transforms, parenting, masks, basic gradients and Trim Paths. Trim Paths is the AE equivalent of drawing a stroke; CSS dash tricks won't alter a canvas. Check track mattes, repeaters and merge paths per renderer. Bake expressions, auto-orient and time remaps into tested keys; simplify 3D, cameras, layer styles, blend modes and unsupported effects, or pre-render a small approved raster fallback. Avoid giant embedded bitmaps and unnecessary nested precomps.

Open Window → Extensions → Bodymovin, select the comp and output, decide whether to export glyph outlines or supply the approved fonts, include hidden layers only when referenced, and package or copy images with matching relative paths. Render the JSON, inspect assets and unsupported-feature warnings, then package if needed. Test missing-font and missing-image cases on a clean target, not just the authoring machine. Compare alpha, gradients, masks and timing at matching frames before accepting the conversion.

**Canvas lifecycle.** Give the real `<canvas>` CSS dimensions and a static fallback next to it. After the player loads, use its actual `totalFrames` and `duration`. Choose interpolation deliberately (`useFrameInterpolation:false` for authored frame steps). Here is an independent scroll driver for the complete trip from the viewport bottom to the viewport top. Change the denominator for a pinned story. Pause autoplay so playback doesn't fight scroll.

```js
function scrollFrame(top, height, viewport, frames) {
  if (!(frames >= 1) || !(height + viewport > 0)) return null;
  const p = Math.min(1, Math.max(0, (viewport - top) / (viewport + height)));
  return Math.round((frames - 1) * p);
}
```

```js
// DotLottie is imported from @lottiefiles/dotlottie-web. Use scrollFrame above.
function mountScrub(canvas, section, src, reportFailure) {
  const player = new DotLottie({canvas, src, autoplay:false, loop:false,
    renderConfig:{autoResize:true, devicePixelRatio:Math.min(devicePixelRatio, 2)}});
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  let loaded = false, visible = true, raf = 0;
  function draw() {
    raf = 0;
    if (!loaded || !visible) return;
    const {top,height} = section.getBoundingClientRect();
    const n = player.totalFrames;
    const frame = scrollFrame(top, height, innerHeight, n);
    if (frame !== null) player.setFrame(media.matches ? n - 1 : frame);
  }
  function queue() { if (!raf && visible && loaded) raf = requestAnimationFrame(draw); }
  function ready() { loaded = true; if (!visible) player.freeze(); queue(); }
  function fail(event) { loaded = false; reportFailure(event); }
  const observer = new IntersectionObserver(([entry]) => {
    visible = entry.isIntersecting;
    if (!loaded) return;
    if (visible) { player.unfreeze(); queue(); } else player.freeze();
  });
  player.addEventListener('load', ready);
  player.addEventListener('loadError', fail);
  observer.observe(section);
  media.addEventListener('change', queue);
  window.addEventListener('scroll', queue, {passive:true});
  window.addEventListener('resize', queue);
  return () => {
    observer.disconnect(); cancelAnimationFrame(raf);
    window.removeEventListener('scroll', queue); window.removeEventListener('resize', queue);
    media.removeEventListener('change', queue);
    player.removeEventListener('load', ready); player.removeEventListener('loadError', fail);
    player.destroy();
  };
}
```

For many illustrations, delay creation until near visibility. Treat `freeze()` as a rendering optimization, not an instruction to pause time; for autonomous playback save whether it was playing, `pause()` while hidden and `play()` again only if allowed. Never resume over a manual pause. Keep the static fallback on `loadError` or unsupported WASM. In React the wrapper owns destruction; use `const [player,setPlayer] = useState(null)` and `<DotLottieReact src="/intro.lottie" autoplay={false} dotLottieRefCallback={setPlayer}/>` from `@lottiefiles/dotlottie-react`. In `useEffect` depending on `player`, handle the already-loaded case (`player.isLoaded`) and pair each `addEventListener` with `removeEventListener` on the **same instance**. Avoid setting React state every `frame`.

**Playback and interaction.**

- `play()`, `pause()`, `stop()`, `setSpeed(1.25)`, `setMode('reverse')` or `'forward'`, `'bounce'`, `'reverse-bounce'`. Use `play`, `pause`, `loop` and `complete` to sync controls; `complete` is not a per-loop event. After load inspect `player.manifest?.animations` and use `player.loadAnimation(id)` for another embedded clip. Wait for its own metadata and avoid repeatedly loading the same ID from a load handler.
- For loading → success, author nonoverlapping frame ranges within bounds. Example: `player.setSegment(0,29); player.setLoop(true); player.play()` while waiting. On success `player.pause(); player.setLoop(false); player.setSegment(30,49); player.setFrame(30); player.play()`. A `complete` listener filtered by current state settles the success icon. Ignore stale network results, handle failure separately and remove the listener. Do not combine a scrubber, segment loop and state machine on one clock.
- For an authored state machine, verify the ID and runtime's support; call `stateMachineLoad(id)` then `stateMachineStart()` only on success. Connect a real button to the author's named input (e.g. `stateMachineSetBooleanInput('selected', checked)` where available). Stop on disposal. No compatible machine? Select frame ranges from the same semantic state instead.
- For a compatible `lottie-web` integration use `LottieInteractivity.create({mode:'scroll',player:animation,actions:[{visibility:[0,.2],type:'stop',frames:[0]},{visibility:[.2,1],type:'seek',frames:[0,49]}]})` with the loaded animation instance supported by that package. In cursor mode normalize pointer X against the **element** rect and clamp the fraction to seek. Pair hover play/reset with focus, click toggles with keyboard, and chain clips only on verified completion. Don't assume an unrelated canvas object implements the required player interface.

**Colour changes.** Prefer authored theme IDs from `manifest.themes` and `setTheme('dark')` after load; check the return value and verify a frame. For external theme data use the installed player's `setThemeData` schema. If editing raw JSON, clone it first, select the named fill/stroke in `layers[].shapes[]`, recurse through groups (`it`) and referenced precomps in `assets` with a visited set. Only replace **static** `c.k` arrays of normalized RGB(A) numbers, preserving alpha. Skip keyframes, gradients and expression controls. Reinitialize with the modified copy and compare both themes. For an SVG-only renderer consider authored classes instead.

**Mobile parity.** Test the same visible first, midpoint and last frames, segment boundaries and theme on each actual runtime. iOS `LottieAnimationView` supports `currentProgress` and `play(fromFrame:toFrame:...)`; Android `LottieAnimationView` uses `setMinAndMaxFrame` and `progress`, or Compose `LottieAnimation`; React Native `LottieView` can bind `progress` to an animated value. Confirm archive support, frame origin, end inclusivity and feature parity independently. Supply a still and explicit play control under reduced motion; don't autoplay loops.

**Seek correctly.** In the offline demo keep `autoplay:false`, skip interactive handlers during capture, and wait for `load`, the chosen animation/theme and actual render. Expose `?frame=N` for exact frame indices. For the shared `?t=N` seconds harness use `Math.min(totalFrames-1, Math.max(0, Math.floor(t * sourceFps)))` with the authored frame rate, then `player.setFrame(frame)` or `anim.goToAndStop(frame,true)` in lottie-web. Install the render listener before seeking, handle an already rendered frame zero and set `window.__ready = true` only on success. For 61 frames at 30 fps capture 0, 1 and 2 s via `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" icon.html 0 1 2` (see `runtime/media.md`). Check equal-height stills with `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.png frame-2.png` for clipping, blank first frame, expected theme and DPR sharpness. Repeat live, offscreen and with slow or failed asset loads.

## Render motion as characters

**Choose the surface.** Start with a single `<pre>` and one `textContent` write per frame for selectable, monochrome fields. Roughly 120×60 cells at 30 fps is a starting **experiment**, not a browser limit. Test layout and frame times on target hardware. For coloured cells or larger grids compare canvas `fillText`, not thousands of DOM nodes. Lower grid resolution or update rate under load. Give decorative output `aria-hidden="true"` and meaningful art a stable text alternative, not a live region per frame.

For example, set `pre.textContent = field(seconds,120,60)` once per update with `white-space:pre` and a fixed monospace line height. At 30 fps the whole frame has about 33.3 ms. Record generation, DOM update, layout and paint in a live trace at the target font size. Compare the same frames with canvas before changing surfaces: timing just the assignment misses deferred layout and paint.

**Map an image or video.** Wait for `document.fonts.ready`, set the same monospace font on the measurement context as the output and measure `cellWidth = ctx.measureText('M').width`. Use the actual line box height `cellHeight`, not just font size. Rows are `cols × (imageHeight / imageWidth) × (cellWidth / cellHeight)`. A typical ratio is 0.5. Verify a circle remains round and turn off ligatures, wrapping and extra letter spacing.

Order the ramp from empty to ink-dense for light glyphs on black. Try ` .:-=+*#%@` for bold work, ` ░▒▓█` with equal-width glyph support, or a 70-level Paul Bourke-style ramp for photos. To calibrate your own long ramp, rasterize one centred glyph per equal-size cell in the actual font, average alpha coverage, sort ascending and remove near-duplicates. Invert for dark text on light. For a perceptual brightness approximation weight the sRGB bytes; for photometric luminance linearize each component first. Adjust a positive gamma after mapping to 0–1. The example assumes opaque pixels; composite transparency on the intended background before sampling.

```js
function gridRows(width, height, columns, cellWidth, cellHeight) {
  return Math.max(1, Math.round(columns * height / width * cellWidth / cellHeight));
}
function glyphGrid(rgba, columns, ramp, invert=false, gamma=1) {
  const levels = Array.from(ramp);
  const rows = [];
  for (let y = 0; y < rgba.length; y += columns * 4) {
    let line = '';
    for (let i = y; i < y + columns * 4; i += 4) {
      const value = (0.2126*rgba[i] + 0.7152*rgba[i+1] + 0.0722*rgba[i+2]) / 255;
      const tone = Math.min(1, Math.max(0, value)) ** gamma;
      line += levels[Math.round((invert ? 1-tone : tone) * (levels.length-1))];
    }
    rows.push(line);
  }
  return rows.join('\n');
}
```

Use positive integer columns, a nonempty single-cell ramp and a complete grid. Reuse one offscreen canvas with `getContext('2d',{willReadFrequently:true})`; resize its backing store to `cols × rows` only when dimensions change. After image decode or a decoded video frame, fill the background, `ctx.drawImage(source,0,0,cols,rows)`, then read **once** via `ctx.getImageData(0,0,cols,rows).data`. Call `pre.textContent = glyphGrid(data,cols,ramp)`. For colour, clear the output, set `textBaseline='top'` and the measured font, choose `fillStyle` from the same RGB triplet and draw each glyph at `(column*cellWidth,row*cellHeight)`. Scale the display backing store for DPR once, not the sampling grid. Use trusted local/same-origin media; don't bypass a tainted canvas. With video, use `videoWidth/videoHeight`, prefer `requestVideoFrameCallback` when available, and cancel on pause/unmount. For seeking wait for `seeked` plus decoded pixels (handle an unchanged time specially).

**Image CLI.** Work in a fresh directory containing the reviewed image; pass a bare filename, not a nested path, `./` path, link or URL. For a local PNG, JPEG or WebP use trusted FFmpeg/ffprobe and `node "$media/ascii-animation/scripts/img-to-ascii.mjs" input.png --cols 80 --ramp ' .:-=+*#%@'`. The `--cols` range is 1–512; `--invert` switches foreground polarity. Check a known black/white strip and a round target before converting the actual art. Read `runtime/media.md` for the kit path.

**One-file generative field.** Include `<pre></pre>` and the following inline script. Inject time in seconds and seed any randomness. No wall clock in the field function. Under reduce show one frame; on a live preference change stop the old loop before restarting. Provide a pause button for persistent autoplay.

```js
function field(t, cols=84, rows=24) {
  const ramp = ' .:-=+*#%@';
  return Array.from({length:rows}, (_, y) => Array.from({length:cols}, (_, x) => {
    const radius = Math.hypot((x-cols/2)*.5, y-rows/2);
    const tone = .5 + .25*Math.sin(.65*radius-t) + .25*Math.cos(x*.12+t);
    return ramp[Math.round(tone*(ramp.length-1))];
  }).join('')).join('\n');
}
const pre = document.querySelector('pre');
const q = new URLSearchParams(location.search);
const preference = matchMedia('(prefers-reduced-motion: reduce)');
let pending;
function start() {
  cancelAnimationFrame(pending);
  const still = q.has('t') || preference.matches;
  function draw(ms) {
    pre.textContent = field(ms/1000);
    window.__ready = true;
    if (!still) pending = requestAnimationFrame(draw);
  }
  draw(still ? Number(q.get('t'))*1000 : 0);
}
document.fonts.ready.then(() => { preference.addEventListener('change', start); start(); });
```

In a component remove the preference listener, cancel the frame and guard against the fonts promise resolving after unmount. For a smooth live start subtract the first RAF timestamp rather than using page age. Check `?t=0`, `?t=0.5`, `?t=1` and a repeated `?t=0.5` with the same font, viewport and seed. On a reviewed local page use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Look for wrong polarity, vertical stretch, clipping, distracting flashes, identical live frames or missing glyphs.

**Three.js output.** Import `AsciiEffect` from `three/addons/effects/AsciiEffect.js` for the installed Three.js version. Use a lit mesh or a visible unlit test object; render through the effect instead of drawing the WebGL canvas on top. Here `host`, `renderer`, `camera`, `scene` and `mesh` already exist.

```js
const effect = new AsciiEffect(renderer, ' .:oOX#', {resolution:.16, invert:false});
effect.domElement.style.cssText = 'color:white;background:black';
host.append(effect.domElement);
function resize() {
  const w = host.clientWidth, h = host.clientHeight;
  if (!w || !h) return;
  camera.aspect = w/h; camera.updateProjectionMatrix(); effect.setSize(w,h);
}
resize();
function frame(seconds) { mesh.rotation.y = seconds*.4; effect.render(scene,camera); }
```

Observe host resize, confirm polarity on the actual renderer (toggle `invert` if needed), attach optional OrbitControls to `effect.domElement` and call `controls.update()` before rendering if damping is enabled. A frozen shot calls `frame(t)` once. For live use `renderer.setAnimationLoop(ms => frame(ms/1000))`. On teardown stop the loop, disconnect observers, dispose controls, remove the effect node and dispose only owned scene and renderer resources.

**Terminal animation.** Reuse `field(t,cols,rows)` in Node without the browser code. On non-TTY output print one plain frame. On a terminal home the cursor rather than clearing between frames, reserve a column to avoid wrap, and never end the last row with a newline. For truecolour wrap a run with `\x1b[38;2;R;G;Bm` (replace RGB with bounded integers) and `\x1b[0m`. Never emit untrusted control sequences. Start around 12–24 fps and skip writes under backpressure.

```js
const out = process.stdout;
if (!out.isTTY) out.write(field(0) + '\n');
else {
  const start = performance.now();
  const clear = () => out.write('\x1b[2J\x1b[H');
  out.write('\x1b[?25l'); clear();
  out.on('resize', clear);
  const timer = setInterval(() => {
    if (out.writableNeedDrain) return;
    out.write('\x1b[H' + field((performance.now()-start)/1000,
      Math.max(1,(out.columns || 80)-1), out.rows || 24));
  }, 60);
  function stop() {
    clearInterval(timer); out.off('resize', clear);
    out.write('\x1b[0m\x1b[?25h');
  }
  process.once('SIGINT', stop); process.once('SIGTERM', stop);
  process.once('exit', stop);
}
```

Exercise interruption and resize in a real terminal, confirm the cursor is restored and redirect to a file to verify no escape codes. A retro frame rate is not a reduced-motion alternative.
