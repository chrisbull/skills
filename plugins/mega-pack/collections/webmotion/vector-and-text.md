<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Vector and text motion

## Draw, morph and move SVG

**Motion budget.** Gate large movements and continuous loops behind `prefers-reduced-motion: no-preference`. When explaining the reduced view, specify both limits: disable continuous loops and large travel. For an icon change, swap directly to the final path on each state change; update the accessible expanded state too. If the preference changes while playing, cancel the running timeline and restore the appropriate state.

For unequal command counts use MorphSVG in an existing GSAP project, or use `interpolate(pathA, pathB)` from standalone Flubber. Flubber returns a path function for a progress value and needs no GSAP. With reduced motion, set the final icon state immediately.

Use this for SVG you animate in code: a draw-on, an erase, a morph, motion along a path, or a scroll-tied vector. Route here when the request names an SVG icon, a stroke draw-on, a path morph or an SVG scroll animation. A designer's After Effects export goes to the Lottie section.

**Choose the driver**

| Need | Driver |
|---|---|
| One declarative draw or fade | CSS |
| A self-contained icon inside the file | SMIL (`<animate>`, `<animateMotion>`) |
| Coordinated, scrubbed or scroll-tied motion | GSAP |
| Shapes with different point counts | MorphSVG or Flubber |
| Motion along a path | GSAP MotionPath, SMIL `animateMotion`, or CSS `offset-path` |

SMIL does not run in IE or old Edge, and it is the wrong choice for scroll-synced work, where GSAP scrubbing is steadier.

**Draw on, and erase**

1. Set `stroke-dasharray` and `stroke-dashoffset` to the path length, then animate the offset to 0. Get the length from `path.getTotalLength()` into a CSS variable, or set `pathLength="1"` and use 1 for both values to skip measuring.
2. To erase, animate the offset back to the length.
3. Only strokes draw. A filled outline ignores dashoffset, so convert it to a stroke with `fill: none`. If it draws backwards, reverse the path in the editor or flip the sign of the offset.
4. Stagger several paths with `animation-delay`:

```css
.draw path { stroke-dasharray: var(--len); stroke-dashoffset: var(--len);
  animation: draw 1.2s ease-out forwards; animation-delay: calc(var(--i) * 80ms); }
@keyframes draw { to { stroke-dashoffset: 0; } }
```

Set `--len` from script with `path.style.setProperty('--len', path.getTotalLength())`, and set `--i` on each path inline.

**Morph**

Native morphing requires a matching command structure: both `d` values need the same number and type of commands. Hand-author the icon toggle so both shapes share identical commands, then animate `d` with CSS `path()` or Web Animations:

```js
icon.animate([{ d: 'path("M4 12 L12 4 L20 12")' }, { d: 'path("M4 12 L12 12 L20 12")' }],
  { duration: 300, fill: 'forwards', easing: 'ease-in-out' });
``` For mismatched shapes, use GSAP MorphSVG (run `convertToPath` first on any circle, rect or line) or Flubber's `interpolate(pathA, pathB)`. A morph that jerks at its start or end shows as a seam, so ease both ends.

**Move along a path, and gradients**

Use GSAP MotionPath with `autoRotate` and `align`, SMIL `<animateMotion>` with `rotate="auto"`, or CSS `offset-path` with `offset-distance` keyframes:

```js
gsap.to(dot, { motionPath: { path: '#route', align: '#route', autoRotate: true }, duration: 3 });
```

For a sheen sweep, animate `gradientTransform` in SMIL: `<animateTransform attributeName="gradientTransform" type="translate" from="-1 0" to="1 0" dur="2s" repeatCount="indefinite"/>`. Filter animation (`feDisplacementMap`, `feGaussianBlur`, `feColorMatrix`) is paint-heavy, so use it sparingly.

**Authoring**

Keep the `viewBox`, avoid fixed width and height, and inline the SVG so CSS and JS can reach it. Run SVGO with the animation-safe overrides, which keep the `viewBox` and stop any plugin from renaming an ID you reference:

```js
// svgo.config.js
export default { plugins: [{ name: 'preset-default', params: { overrides: {
  cleanupIds: false, removeViewBox: false, mergePaths: false, convertShapeToPath: false } } }] };
```

**Lottie playback, when the piece is a Lottie** (the full runtime is in the Lottie section):

- Control playback with `play()`, `pause()`, `setSpeed()`, `setMode()`, `setFrame()` and `setSegment()`.
- Read `totalFrames` after the `load` event, and use `complete` to sequence one clip after another.
- Lazy-load offscreen players and pause them with `IntersectionObserver`.
- For many players on one page, use the canvas or WASM renderer.
- File size: flatten precomps and avoid large rasters, because size follows keyframes and path complexity.
- Check that the player is sharp at the device pixel ratio, with the right theme and segment.

**Deliver one HTML file**

Inline the SVG with one animation driver. The file needs no build step. The seek harness freezes each driver at time N:

- SMIL: `svg.setCurrentTime(t)`.
- CSS: `animation-delay: -t s` with `animation-play-state: paused`.
- GSAP: `tl.pause(t)`.
- Web Animations: `anim.currentTime = t`.

**Verify the frames**

Screenshot the start, the middle and the end with a headless browser, for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=600 "file://$PWD/icon.html?t=0.6" frame-mid.png`. Check the fidelity against the brief, then check these artifacts:

- The path is clipped by the `viewBox`.
- A stale dashoffset hides a stroke.
- A flash of unstyled content before the styles load.
- A jerk at the morph seam.
- Console errors.

For a reviewed local scene that sets `window.__ready` after drawing, use the bundled helpers: `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" icon.html 0 0.6 1.2` freezes the `?t=N` harness and screenshots each moment, and `"$media/scripts/contact-sheet.sh" sheet.png frame-*.png` tiles them for one-glance review.

**Done when** each motion plays as designed; the same `?t=N` gives the same frame; the console is clean; the easing is intentional; and the smallest format ships.

**Reduced motion:** show the final state, and do not run the draw-on.

## Play Lottie and After Effects exports

Lottie is a designer's After Effects animation shipped as JSON or a zipped `.lottie`, and played by a runtime on web, iOS, Android and React Native. Route here when the request names a Lottie, a `.lottie` or `.json` animation, Bodymovin, an After Effects export, a scroll-driven or interactive Lottie, or runtime theming.

**Format and player.** Ship `.lottie` files: they are zipped, often 60 to 80 percent smaller, and can bundle images and themes. For new work, use `@lottiefiles/dotlottie-web` (canvas and WASM). Use `lottie-web` only for legacy JSON or its SVG renderer. In React, use `@lottiefiles/dotlottie-react`.

```js
import { DotLottie } from "@lottiefiles/dotlottie-web";
const dl = new DotLottie({ canvas, src: "/hero.lottie", loop: true, autoplay: true,
  renderConfig: { autoResize: true } });
```

```jsx
const [dl, setDl] = useState(null);
<DotLottieReact src="/icon.lottie" dotLottieRefCallback={setDl} />;
// dl?.play(); dl?.pause(); dl?.setSpeed(2);
```

**Playback control.** Use `play()`, `pause()`, `stop()`, `setSpeed(n)`, `setMode("forward" | "reverse" | "bounce" | "reverse-bounce")`, `setFrame(n)` and `setSegment(start, end)`. Read `totalFrames` after the `load` event. Use `complete` for non-looping playback that has finished, and `frame` for per-frame updates. For a state machine, such as a button that plays its "checked" segment, listen for `complete`, then call `setSegment` on the idle loop.

**Scroll-driven and interactive.** Set `autoplay: false`. On scroll, compute the progress through the section (0 to 1) and call `setFrame(progress * (totalFrames - 1))`. For hover, click and cursor modes without custom wiring, use `@lottiefiles/lottie-interactivity`, which maps `scroll`, `hover`, `click`, `play` and `cursor` to frame ranges declaratively.

**Theming.** A `.lottie` can embed named themes. Switch them with `setTheme("dark")`, so you never re-export to recolour. Patching `c.k` colour arrays in the JSON by hand is brittle, because it depends on the layer structure.

**Mobile parity.** The same file plays everywhere, and segments and progress match the web API. On iOS, use `lottie-ios` with `play(fromFrame:toFrame:)` and `currentProgress`. On Android, use `lottie-android` or Compose `LottieAnimation` with `setMinAndMaxFrame` and `progress`. In React Native, use `lottie-react-native`, with `<LottieView progress={anim} />` driven by `Animated`.

**Strokes and drawing.** A Lottie stroke that draws on follows the SVG rules: only strokes draw, a filled shape ignores dashoffset, and a stale offset can hide a stroke. Check each one in the stills.

**After Effects export checklist (Bodymovin).** Open Window → Extensions → Bodymovin, select the comp, set the destination, enable Glyphs and Hidden only if needed, and export images or base64 assets. Render `data.json`. Lottie supports shape layers, solids, transforms, masks, track mattes, parenting, basic gradients, trim paths and simple repeaters. Bake or avoid blend modes, most native effects, layer blurs, 3D layers and cameras, and time remapping. Test expressions on the target runtime, because lottie-web, lottie-ios and lottie-android differ.

**Optimise.** Ship `.lottie` over `.json`. Lazy-load offscreen players and pause them with `IntersectionObserver`. Use the canvas or WASM renderer for many players at once, and the SVG renderer for one crisp icon. Keep the comp small: fewer layers and keyframes, no large embedded rasters, and flattened precomps. File size follows keyframe and path complexity, not duration.

**Deliver one HTML file.** The file loads the dotLottie runtime from a CDN, with one `<canvas>`, `autoplay: false`, and the `.lottie` (a relative file or a data URL). No build step is needed. The seek harness holds a frame for a still: `dl.setFrame(t)` (in lottie-web, `anim.goToAndStop(N, true)`). Read `totalFrames` from the console for the last frame.

**Verify the frames.** Screenshot the first, the middle and the last frame (`?t=0`, `?t=<total/2>`, `?t=<total-1>`), for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=600 "file://$PWD/lottie.html?t=42" frame-mid.png`. Check the fidelity (theme and segment) and these artifacts: a blurry canvas from a missing `autoResize` or device-pixel-ratio setting, a clipped composition, a flash of unstyled content before the file loads, and jank. Check the console for errors, and confirm the CDN runtime and the file both load.

**Done when** the motion plays as designed, is sharp at the device pixel ratio, shows the right theme and segment, has no clipping or console errors, and ships in its smallest format.

**Reduced motion:** do not autoplay a loop. Show a static final frame or offer a play control.

## Render motion as characters

Set a performance budget before choosing a surface. Up to roughly 120 columns by 60 rows at 30 fps, start with one monospace `pre` and one `textContent` update per frame. Measure frame time on the target device before increasing resolution.

Build ASCII motion from a brightness ramp. It works in the browser, in a terminal, or over a 3D scene. Route here when the request names ASCII art, text art, a character field, an ASCII render of a photo or 3D scene, or a terminal animation. The deliverable is one HTML file with no build step.

**Build the ramp**

1. Choose a ramp ordered from dark to light. Use a short 10-level ramp for generative fields, or the 70-level Paul Bourke ramp for photographs.
2. Compute luminance from sRGB: `lum = (0.2126·r + 0.7152·g + 0.0722·b) / 255`. Invert it (`1 - lum`) for dark text on a light background.
3. Index the ramp with `Math.round(lum * (ramp.length - 1))`.
4. Correct the cell aspect. A monospace cell is about twice as tall as it is wide, so compute `rows = cols * imgAspect * 0.5`, or the image stretches vertically.

**Pick the renderer**

- Up to about 120 by 60 characters at 30 fps: put the text in a `<pre>` (`white-space: pre`, monospace, `line-height: 1`) and set `textContent`.
- Per-character colour, or 60 fps: draw each cell with canvas `fillText`.
- Images and video: draw each frame to a small offscreen canvas and read it with `getImageData`.
- A 3D scene: use Three.js `AsciiEffect` and call `effect.render(scene, camera)`, not `renderer.render`:

```js
import { AsciiEffect } from "three/addons/effects/AsciiEffect.js";
const effect = new AsciiEffect(renderer, " .:-=+*#%@", { invert: true });
effect.setSize(innerWidth, innerHeight);
effect.render(scene, camera);
```

**A generative field, in one file.** This sine field fills a `<pre>`. It needs no build step and is reproducible for any time:

```js
const RAMP = " .:-=+*#%@";
function field(t, cols = 100, rows = 40) {
  let out = "";
  for (let y = 0; y < rows; y++) {
    for (let x = 0; x < cols; x++) {
      const v = Math.sin(x * 0.12 + t) + Math.sin(y * 0.2 - t * 0.7) + Math.sin((x + y) * 0.08 + t * 0.5);
      const lum = (v + 3) / 6;                                    // 0..1
      out += RAMP[Math.min(RAMP.length - 1, Math.round(lum * (RAMP.length - 1)))];
    }
    out += "\n";
  }
  return out;
}
```

**Freeze and seek.** `?t=N` renders one frame at time N with no animation loop, then sets `window.__ready = true`. Without `t`, run the live loop with `requestAnimationFrame`:

```js
const pre = document.querySelector("pre");
const t = new URLSearchParams(location.search).get("t");
if (t !== null) { pre.textContent = field(parseFloat(t)); window.__ready = true; }
else (function live(now) { pre.textContent = field(now / 1000); requestAnimationFrame(live); })(0);
```

**Image to ASCII from the command line.** With reviewed local `sharp` available to the script, `node "$media/ascii-animation/scripts/img-to-ascii.mjs" input.png --cols 80` converts an image to text. `--cols` sets the character width, `--invert` gives dark text on a light background, and `--ramp` sets the characters, dark to light.

**Terminal output.** Move the cursor home with `\x1b[H` each frame instead of clearing the screen. Hide the cursor with `\x1b[?25l`, throttle output to 12 to 24 fps, and restore the cursor on SIGINT. Use truecolour `\x1b[38;2;R;G;Bm`, and end each colour run with `\x1b[0m`.

**Make frames reproducible.** Drive frames from an injected time rather than `Date.now()`, and seed any randomness. For a reviewed page with a `?t=N` harness, wait for `window.__ready = true` after drawing. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1` with the actual file and times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`.

**Verify the frames.** Screenshot three simulated times with a headless browser, for example `./node_modules/.bin/playwright screenshot --wait-for-timeout=600 "file://$PWD/ascii.html?t=3" frame-mid.png`. Before measuring, wait for the monospace font, for example with `await document.fonts.ready`, because the font sets the cell size. Check that the ramp reads dark to light, that the motion changes between frames, that there is no vertical stretch and no inverted colour, and that the console shows no errors and the CDN scripts load.

| Need | Approach |
|---|---|
| Generative field | Sine field in a `<pre>` |
| Photo | Offscreen canvas, `getImageData`, 70-level ramp |
| 3D scene | `AsciiEffect` with `effect.render` |
| Terminal | Cursor home `\x1b[H`, truecolour, restore the cursor |
| Retro look | A low frame rate is a style choice, not an accessibility fix |

**Done when** the piece is legible at its target size, has the correct aspect and the right ramp direction, produces the same frame for the same time, and logs no errors.

**Reduced motion:** stop or slow the frame loop and show one static frame.
