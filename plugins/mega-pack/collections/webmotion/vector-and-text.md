<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Vector and text motion

## Draw, morph and play vector art

Two sources reach this section: SVG you animate in code, and a designer's After Effects export that a runtime plays (Lottie).

SVG:
1. Choose the driver. Use CSS for one declarative draw or fade. Use SMIL (`<animate>` inside the SVG) for a self-contained icon. Use GSAP for coordinated, scrubbed or scroll-tied motion. Use MorphSVG or Flubber when point counts differ.
2. Draw on a stroke: set `stroke-dasharray` and `stroke-dashoffset` to the path length, then animate the offset to 0. Get the length from `path.getTotalLength()` into a CSS variable. Or set `pathLength="1"` and use `1` for both values, which needs no measurement. Only strokes draw. A filled outline ignores dashoffset, so convert it to a stroke with `fill: none`. If it draws backwards, reverse the path in the editor or flip the sign of the offset.
3. Morph: native interpolation needs both `d` values to have the same number and type of commands. For mismatched shapes, use GSAP MorphSVG (call `convertToPath` first on any circle, rect or line) or Flubber's `interpolate(pathA, pathB)`.
4. Motion along a path: use GSAP MotionPath with `autoRotate: true`, SMIL `<animateMotion>` with `rotate="auto"`, or CSS `offset-path` with `offset-distance` keyframes.
5. Gradients and filters: animate `gradientTransform` for a sheen sweep. Filters such as `feDisplacementMap` are paint-heavy, so use them sparingly.
6. Authoring: keep the `viewBox`, avoid fixed width and height, and inline the SVG in the page so CSS and JS can reach it. In SVGO, disable `cleanupIds` and `removeViewBox`, and any plugin that renames an ID you reference. Disable `mergePaths` and `convertShapeToPath` if you animate sub-paths.

Lottie:
1. Ship `.lottie` files (zipped, often 60 to 80 percent smaller) rather than raw `.json`. Use the `@lottiefiles/dotlottie-web` player. Use `lottie-web` only for legacy JSON or its SVG renderer.
2. Control playback with `play()`, `pause()`, `setSpeed()`, `setMode("forward" | "reverse" | "bounce")`, `setFrame(n)` and `setSegment(start, end)`. Read `totalFrames` after the `load` event. Use `complete` for sequencing.
3. For scroll-driven playback, set `autoplay: false`. On scroll, compute progress through the section (0 to 1) and call `setFrame(progress * (totalFrames - 1))`.
4. Theme at runtime with `setTheme()` on a `.lottie` file that carries its themes, rather than re-exporting per brand. Patching layer colours by hand is brittle.
5. Optimise: lazy-load offscreen players and pause them with `IntersectionObserver`. Use the canvas or WASM renderer when many players share a page. File size follows keyframe and path complexity, not duration, so flatten precomps and avoid large embedded rasters.

Reduced motion, both kinds: do not autoplay a loop. Show a static final state or a play control.

Check: freeze at the first, middle and last frames, and screenshot each. The SVG path must not be clipped by its viewBox, and no stale dashoffset may hide a stroke. The Lottie canvas must be sharp at the device pixel ratio, with the right theme and segment, and no clipping.

Done when each motion plays as designed, stays static under reduced motion, and the Lottie file is in its smallest shipping format.

## Render motion as characters

Build ASCII motion from a brightness ramp. It works in the browser, in a terminal, or over a 3D scene.

1. Choose a ramp ordered from dark to light. Use a short 10-level ramp for generative fields, or the 70-level Paul Bourke ramp for photographs.
2. Compute luminance from sRGB: `lum = (0.2126·r + 0.7152·g + 0.0722·b) / 255`. Invert it (`1 - lum`) for dark text on a light background.
3. Index the ramp with `Math.round(lum * (ramp.length - 1))`.
4. Correct the cell aspect. A monospace cell is about twice as tall as it is wide. Compute `rows = cols * imgAspect * 0.5`, or the image stretches vertically.
5. Pick the renderer. For up to about 120 by 60 characters at 30 fps, put the text in a `<pre>` (`white-space: pre`, monospace, `line-height: 1`) and set `textContent`. For per-character colour or 60 fps, draw each cell with canvas `fillText`.
6. For images and video, draw each frame to a small offscreen canvas and read it with `getImageData`. For a 3D scene, use Three.js `AsciiEffect` and call `effect.render(scene, camera)`, not `renderer.render`.
7. For a terminal, move the cursor home with `\x1b[H` each frame instead of clearing the screen. Hide the cursor with `\x1b[?25l`, throttle output to 12 to 24 fps, and restore the cursor on SIGINT. Use truecolour `\x1b[38;2;R;G;Bm`, and end each colour run with `\x1b[0m`.
8. Make frames reproducible. Drive them from an injected time rather than `Date.now()`, and seed any randomness.

Reduced motion: stop or slow the frame loop and show one static frame. A low frame rate for a retro look is a style choice, not an accessibility fix.

Check: screenshot at three simulated times. The ramp must read dark to light, the motion must change between frames, and there must be no vertical stretch and no inverted colours. Wait for the monospace font to load before measuring, because the font sets the cell size. The console must show no errors.

Done when the piece is legible at its target size, has the correct aspect, and produces the same frame for the same time.
