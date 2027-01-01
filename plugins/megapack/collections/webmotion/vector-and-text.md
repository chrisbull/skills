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
- **Standalone alternative:** if Flubber is approved, `const at = interpolate(pathA, pathB)` needs no GSAP. For one closed contour use `path.setAttribute('d', at(progress))`. Smaller `maxSegmentLength` improves smoothness at a cost. With Motion, memoize the interpolator, bind `useTransform(progress, p => at(p))` to the path and cancel playback on unmount.

**Hamburger → close:** if the artwork really is two mismatched paths and GSAP is in the project, use MorphSVG above. Check the plugin is available and approved. Without GSAP use Flubber's `interpolate(pathA, pathB)` for compatible single filled silhouettes; don't let it close open strokes or discard extra contours. For three independent bars, use the line transforms instead. Verify the halfway shape, reverse and rapid toggles.

**Motion policy comes before the driver.** Gate loops and large motion behind `prefers-reduced-motion: no-preference`. Under reduce show the **static final state**: an X for open and the bars for closed, with no in-between frame. Update `aria-expanded` and the controlled menu at activation, not at animation completion. If the OS setting changes while running, stop the tween, RAF, or SMIL clock and render the exact current destination. CSS alone can't cancel those clocks. With MorphSVG keep the tween handle, call `tween.kill()` before retargeting and write the destination `d` directly on reduce. Do not keep a hidden looping copy alive.

**Guard against stale frames.** For a single closed contour the following Flubber adapter makes a previous writer inert when a new request arrives for the same path. Still cancel its RAF on teardown. Pass the *currently drawn* `d` as `from` on interruption and an immutable authored path string as `to`. Reinvoke with `reduce=true` to settle immediately, including during an in-flight morph.

```js
function morphPath(from, to, interpolate) {
  const between = interpolate?.(from, to, {maxSegmentLength:4});
  return p => p <= 0 ? from : p >= 1 ? to : between ? between(p) : from;
}
const writers = new WeakMap();
function iconMorph(path, from, to, Flubber, reduce) {
  writers.delete(path);
  if (reduce || !Flubber?.interpolate) {
    path.setAttribute('d', to);
    return () => {};
  }
  const at = morphPath(from, to, Flubber.interpolate);
  function draw(progress) {
    if (writers.get(path) === draw) path.setAttribute('d', at(progress));
  }
  writers.set(path, draw);
  return draw;
}
```

**What a standalone interpolator actually does.** For two single closed, filled silhouettes, **Flubber's `interpolate(pathA, pathB)` is an alternative to MorphSVG and needs no GSAP**. The result is a function of progress, not a tween. Construct it once for the pair, then feed it values from 0 through 1. With an approved Flubber module already exposed as `Flubber`, use `const at = Flubber.interpolate(pathA, pathB); path.setAttribute('d', at(0.5))`. Don't treat three open hamburger strokes as a filled contour. Use the disclosure below for that case.

**Run the same contract without any packages.** The following *separate*, deliberately narrow implementation accepts clockwise, strictly convex polygons in screen coordinates. Use only absolute `M x y L x y … Z` with spaces between every token, 3–32 vertices, matching starting corners and no repeated closing vertex. It subdivides each edge of the first polygon into as many parts as the second has vertices, and vice versa. This gives both rings the same sample count while preserving every original corner. It is not a parser for curves, open strokes, holes, disjoint shapes or arbitrary exports. If correspondence is poor, fix the starting vertices or choose an instant state change.

```js
function interpolatePolygon(pathA, pathB) {
  function points(d) {
    const tokens = d.trim().split(/\s+/);
    if (tokens.pop() !== 'Z' || tokens.length % 3 || tokens.length < 9 || tokens.length > 96) {
      throw Error('Expected a closed polygon with 3–32 corners');
    }
    const ring = [];
    for (let i = 0; i < tokens.length; i += 3) {
      const x = Number(tokens[i+1]), y = Number(tokens[i+2]);
      if (tokens[i] !== (i ? 'L' : 'M') || !Number.isFinite(x) || !Number.isFinite(y)) {
        throw Error('Unsupported polygon command or coordinate');
      }
      ring.push([x,y]);
    }
    // Every other vertex must be strictly on the same side of each directed edge.
    ring.forEach(([x,y], i) => {
      const j = (i+1) % ring.length, [u,v] = ring[j];
      ring.forEach(([a,b], k) => {
        if (k !== i && k !== j && !((u-x)*(b-y) - (v-y)*(a-x) > 0)) {
          throw Error('Expected a clockwise convex polygon');
        }
      });
    });
    return ring;
  }
  function split(ring, count) {
    return ring.flatMap(([x,y], i) => {
      const [u,v] = ring[(i+1) % ring.length];
      return Array.from({length:count}, (_, j) => [x+(u-x)*j/count, y+(v-y)*j/count]);
    });
  }
  const a = points(pathA), b = points(pathB);
  const start = split(a,b.length), end = split(b,a.length);
  return t => {
    if (!Number.isFinite(t)) throw RangeError('Expected finite progress');
    if (t <= 0) return pathA;
    if (t >= 1) return pathB;
    const pairs = start.map(([x,y], i) => {
      const [u,v] = end[i];
      return `${x+(u-x)*t} ${y+(v-y)*t}`;
    });
    return `M ${pairs.join(' L ')} Z`;
  };
}
```

For a scrubbed preview, put the next snippet after `interpolatePolygon` and `iconMorph` above. A manual range is the clock; there is no autoplay. The authored start and end strings survive exactly. Under reduce, swap at halfway rather than tracking a continuous morph. Use the supplied module namespace instead of the local adapter for a compatible installed interpolator. For a production toggle, the current semantic state, not an arbitrary last frame, determines the static destination.

```html
<svg width="96" height="96" viewBox="0 0 24 24" aria-hidden="true">
  <path id="badge" fill="currentColor" d="M 4 4 L 20 12 L 4 20 Z"/>
</svg>
<label>Shape <input id="shape" type="range" min="0" max="100" value="0"></label>
```

```js
function wireBadge(path, input, media, adapter = {interpolate:interpolatePolygon}) {
  const pathA = path.getAttribute('d'), pathB = 'M 4 4 L 20 4 L 20 20 L 4 20 Z';
  const draw = iconMorph(path, pathA, pathB, adapter, false);
  function sync() {
    const t = input.valueAsNumber / 100;
    draw(media.matches ? Number(t >= .5) : t);
  }
  input.addEventListener('input', sync);
  media.addEventListener('change', sync);
  sync();
  return () => {
    input.removeEventListener('input', sync);
    media.removeEventListener('change', sync);
    draw(0);
  };
}
```

Call `const dispose = wireBadge(document.getElementById('badge'), document.getElementById('shape'), matchMedia('(prefers-reduced-motion: reduce)'))` after mounting. Seek 0, 50 and 100, then reverse. A zero-length or missing midpoint is a failure. Call `dispose()` before removing the fixture.

**No dependency: three strokes, one disclosure.** This is a navigation disclosure, not an ARIA application menu. Keep its links available without JS. A button controls the nav; the icon is decorative and the label stays stable. The three horizontal strokes have centres at y = 6, 12 and 18 in a 24-unit viewBox. Move the outer strokes to 12 and rotate about their own centres. Put **only the transition** inside the motion opt-in so a live preference change snaps to the right glyph, not back to a hamburger. Use unique IDs per instance.

```html
<button class="menu-toggle" type="button" hidden aria-controls="routes" aria-expanded="false">
  <svg width="24" height="24" viewBox="0 0 24 24" aria-hidden="true" fill="none"
       stroke="currentColor" stroke-width="2" stroke-linecap="round">
    <path d="M4 6H20"/><path d="M4 12H20"/><path d="M4 18H20"/>
  </svg>
  Routes
</button>
<nav id="routes" aria-label="Routes"><a href="#trails">Trails</a> · <a href="#crossings">Crossings</a></nav>
```

```css
.menu-toggle:not([hidden]) { display:inline-flex; align-items:center; gap:.5rem; min-height:44px; }
.menu-toggle path { transform-box:fill-box; transform-origin:center; transition:none; }
.menu-toggle[aria-expanded=true] path:first-child { transform:translateY(6px) rotate(45deg); }
.menu-toggle[aria-expanded=true] path:nth-child(2) { opacity:0; }
.menu-toggle[aria-expanded=true] path:last-child { transform:translateY(-6px) rotate(-45deg); }
@media (prefers-reduced-motion:no-preference) {
  .menu-toggle path { transition:transform 160ms ease-out, opacity 100ms linear; }
}
```

```js
function wireMenu(button, menu) {
  function open(next) {
    if (!next && menu.contains(document.activeElement)) button.focus();
    button.setAttribute('aria-expanded', String(next));
    menu.hidden = !next;
  }
  const toggle = () => open(menu.hidden);
  function dismiss(event) {
    if (event.key === 'Escape' && !menu.hidden) { event.preventDefault(); open(false); }
  }
  button.hidden = false;
  open(false);
  button.addEventListener('click', toggle);
  button.addEventListener('keydown', dismiss);
  menu.addEventListener('keydown', dismiss);
  return () => {
    button.removeEventListener('click', toggle);
    button.removeEventListener('keydown', dismiss);
    menu.removeEventListener('keydown', dismiss);
    menu.hidden = false;
    button.hidden = true;
  };
}
```

After mounting use `const dispose = wireMenu(document.querySelector('.menu-toggle'), document.getElementById('routes'))`. Call `dispose()` on teardown. Activate with Enter and Space, Tab to the first link, then Escape: focus must return to Routes. Check at both sizes and toggle reduce partway through opening: both diagonals must meet at the centre, with no middle stroke, no scheduled tween and no change to link availability.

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

**For a themed scroll animation, ship a zipped `.lottie` instead of raw `.json` when supported.** Repeated JSON keys and coordinates compress well; a text-heavy export can be 60–80% smaller than uncompressed JSON. Bundle the images and named themes; after load select `setTheme('dark')`, leave `autoplay:false` and scrub the full frame range. Pause offscreen. Use `@lottiefiles/dotlottie-web` with canvas and approved local WASM, or retain JSON for a target that needs `lottie-web`'s SVG layer access.

**Compare actual transfer and first paint.** A 35 KB archive plus a new 100 KB decoder costs more on a cold load than 50 KB of Brotli-compressed JSON with an existing renderer. Recheck with warm caches. Raster-heavy or multi-scene archives may save little. Verify all runtime binaries and assets resolve offline.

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

**Portrait first.** For a 1200×800 photo at 120 columns with 8×16 px cells, use `round(120 × 800/1200 × 8/16) = 40` rows, not 80. Use a long, density-ordered photographic ramp (about 70 levels). A static portrait needs one `pre.textContent` write and no animation loop.

**Choose the surface.** A single monospace `<pre>` with `white-space:pre`, fixed line height and one `textContent` update per frame is a good starting choice up to roughly 120×60 characters at 30 fps. That's 7,200 cells and 33.3 ms for the **whole** frame, not a browser limit. Trace generation, layout and paint on the target device. For larger or coloured grids compare canvas `fillText` and lower resolution or update rate if needed. Hide decorative frames from assistive technology; give meaningful output a stable alternative instead of announcing every frame.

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

**One-file generative field.** Include `<button type="button" id="motion">Pause</button><pre></pre>` and the following inline script. Generate 120×60 at 30 fps by skipping duplicate frame indices, not by redrawing at the display refresh rate. Inject time in seconds and seed any randomness. No wall clock in the field function. Under reduce show one frame; on a live preference change stop the old loop before restarting. Provide a pause button for persistent autoplay.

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
const toggle = document.querySelector('#motion');
let pending, paused = false, elapsed = 0;
function start() {
  cancelAnimationFrame(pending);
  const still = q.has('t') || preference.matches;
  toggle.disabled = still;
  toggle.textContent = still ? 'Static' : paused ? 'Resume' : 'Pause';
  function paint(seconds) {
    pre.textContent = field(seconds, 120, 60);
    window.__ready = true;
  }
  if (still || paused) return paint(q.has('t') ? Number(q.get('t')) || 0 : Math.floor(elapsed * 30 / 1000) / 30);
  let origin, last = -1;
  function draw(ms) {
    origin ??= ms - elapsed;
    elapsed = ms - origin;
    const index = Math.floor(elapsed * 30 / 1000);
    if (index !== last) { paint(index / 30); last = index; }
    pending = requestAnimationFrame(draw);
  }
  pending = requestAnimationFrame(draw);
}
function togglePlayback() { paused = !paused; start(); }
document.fonts.ready.then(() => {
  toggle.addEventListener('click', togglePlayback);
  preference.addEventListener('change', start);
  start();
});
```

In a component remove the click and preference listeners, cancel the frame and guard against the fonts promise resolving after unmount. Check `?t=0`, `?t=0.5`, `?t=1` and a repeated `?t=0.5` with the same font, viewport and seed. On a reviewed local page use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Look for wrong polarity, vertical stretch, clipping, distracting flashes, identical live frames or missing glyphs.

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
