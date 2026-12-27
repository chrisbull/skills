<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Color in motion

## Build, animate and grade a palette, then keep the render true

**Audit every neutral, including the background.** In the proposed palette use the primary hue and chroma 0.005–0.02 for the canvas, surface, border and light or dark text. For a teal primary at 190°, use `oklch(21% 0.015 190)` for the background, `oklch(32% 0.012 190)` for a surface and `oklch(96% 0.008 190)` for text. Vary lightness for hierarchy; don't introduce a separate navy or pure gray by habit. Only an explicitly locked asset or mandated background is exempt. List that constraint separately and keep newly authored neutrals tied to the primary. Verify the weakest contrast through the entire composited motion, not just at the stops.

**Give ambient and interactive changes separate clocks.** Drift the hero gradient over 8–20 seconds per leg with `ease-in-out infinite alternate`. Fast drift looks like a screensaver: if the moving color edge pulls attention away from the headline, shorten the travel and lengthen the leg, or hold a still. Avoid rapid full-palette cycling. Keep button transitions local and brief (150–300 ms), not a miniature version of the hero loop. For a muddy blue-to-orange midpoint, inspect interpolated samples and compare the chosen OKLCH hue path with an explicit chromatic middle stop. Fix gamut clipping before delivery, and freeze decorative drift for reduced motion.

Use this for a palette, gradient, color transition, grade, or a render whose color looks wrong. Deliver exact OKLCH and hex values, gradient CSS and transition timings.

### Build a restrained palette

1. Use one primary, one accent and two or three neutrals, and no extra hues. Get contrast from lightness and chroma.
2. Reason in OKLCH, `oklch(L C H)`. Keep L and C steady for an initial hue comparison. There is no single safe C ceiling: the displayable range changes with lightness, hue and target gamut.
3. Build a 5 to 9 step ramp: vary L, hold H, and ease chroma down at the lightest and darkest steps.
4. Place the accent hue 90 to 180 degrees from the primary. Complementary (about 180) is boldest; analogous (about 30) is calmest.
5. On dark scenes, set the accent to L 0.70 to 0.85 and C 0.12 to 0.18. Maximum chroma vibrates on dark backgrounds.
6. Tint the neutrals with chroma 0.005 to 0.02 in the primary's hue, so the frame reads as one palette.

Starters (OKLCH; primary / accent / background / text):
- Midnight product: `oklch(0.62 0.19 264)` / `oklch(0.78 0.17 50)` / `oklch(0.16 0.02 264)` / `oklch(0.97 0.005 264)`
- Warm editorial: `oklch(0.55 0.12 25)` / `oklch(0.80 0.10 125)` / `oklch(0.96 0.01 25)` / `oklch(0.25 0.015 25)`
- Neon dark: `oklch(0.72 0.18 150)` / `oklch(0.74 0.16 330)` / `oklch(0.14 0.01 150)` / `oklch(0.95 0.01 150)`

### Convert proposed stops to deliverable swatches

Use an existing color-managed converter or this opaque OKLCH → sRGB check. `L` is a fraction, hue in degrees. A `null` means the requested color is outside sRGB: reduce **chroma** at fixed hue and lightness, then compare again. Don't silently clip a supplied brand color. The example palette lists primary, accent, dark ground and light text. Both neutrals inherit **190°**, not the accent hue.

```js
const palette = [
  [0.62, 0.10, 190, '#209993'], [0.80, 0.14, 80, '#edb345'],
  [0.21, 0.015, 190, '#101b1a'], [0.96, 0.008, 190, '#ecf4f3']
];
function swatch(L,C,h) {
  const a = C*Math.cos(h*Math.PI/180), b = C*Math.sin(h*Math.PI/180);
  const l = (L + .3963377774*a + .2158037573*b)**3;
  const m = (L - .1055613458*a - .0638541728*b)**3;
  const s = (L - .0894841775*a - 1.291485548*b)**3;
  const linear = [4.0767416621*l - 3.3077115913*m + .2309699292*s,
                 -1.2684380046*l + 2.6097574011*m - .3413193965*s,
                 -.0041960863*l - .7034186147*m + 1.707614701*s];
  if (linear.some(v => !Number.isFinite(v) || v < -1e-5 || v > 1.00001)) return null;
  return '#' + linear.map(v => {
    const c = v <= .0031308 ? 12.92*v : 1.055*v**(1/2.4) - .055;
    return Math.round(255*Math.min(1,Math.max(0,c))).toString(16).padStart(2,'0');
  }).join('');
}
```

For a nine-step ramp try `L = .16 + .1*i` and `C = .01 + .09*sin(π*i/8)` for `i=0…8`. Convert every stop; if one fails reduce C there and smooth its neighbors. For an animation sample `t = i/(N-1)` including both ends. Interpolate L and C linearly and wrap hue using the shortest signed delta, e.g. 350°→10° travels +20°. For a nearly gray endpoint borrow the chromatic endpoint's hue, not an arbitrary red. An intentional rainbow can take the longer route. Check at least the quarter points for out-of-gamut colors and contrast dips before locking the path.

### Make gradients that read as premium

- Two stops: `linear-gradient(in oklch, #2b6cff, #ffb02e)`. Pick the hue arc with `shorter hue` (direct) or `longer hue` (rainbow sweep).
- Mesh: stack three or four radial gradients in OKLCH with alpha over a dark base.
- Conic: `conic-gradient(from 90deg in oklch, #209993, #edb345, #209993)`. Match both seam colors.
- Grain: a noise overlay at 3 to 5% opacity (SVG `feTurbulence` or a tiled PNG) kills banding.
- Drift slowly: 8 to 20 seconds, `ease-in-out alternate`. Fast drift looks like a screensaver.

### Interpolate in OKLCH or Lab, never raw sRGB

- sRGB passes through gray or muddy midpoints: blue to yellow goes gray, blue to red goes muddy purple.
- CSS color change: register the property, `@property --c { syntax: "<color>"; initial-value: #2b6cff; inherits: false; }`, then `transition: --c 200ms cubic-bezier(0.16,1,0.3,1)`. An unregistered custom property jumps instead of fading.
- Per-frame colors: use a perceptual library (culori `interpolate([a, b], "oklch")`, d3 `interpolateLab`). Use RGB only for near-identical colors.
- Timing: state changes 150 to 300 ms; theme or full-screen washes 400 to 800 ms; enter with ease-out `cubic-bezier(0.16, 1, 0.3, 1)`; `linear` only for continuous loops.

### Grade for mood, in this order

Reordering changes the result. Apply the same chain to every shot so cuts match.

1. Exposure and white balance.
2. Contrast: set the black and white points.
3. Midtones and saturation.
4. Split-tone: teal shadows (hue about 190) and orange highlights (hue about 40). Keep it under about 0.15 strength, or it reads as a cheap filter.
5. Unify: a final tint or LUT, and a gentle vignette.

On the web, try `brightness(1.02) contrast(1.12) saturate(1.08)` on the picture only, never the text or brand plate. For a shader in linear Rec.709 RGB, compute `Y = dot(rgb, vec3(.2126,.7152,.0722))`. Mask cool shadows with `1.0-smoothstep(.04,.38,Y)` and warm highlights with `smoothstep(.62,.96,Y)`. Blend each tint at low strength, protect neutral references and check for clipping after the output transform. Keep a bypassed comparison; matching a chart or product swatch takes priority over a look.

For an offline web sample, use independent clocks without assigning two animations to the same property:

```css
@property --ink { syntax: "<color>"; inherits: false; initial-value: #209993; }
.action { color:#071110; background-color:#209993; background-color:var(--ink,#209993);
  transition:--ink 220ms cubic-bezier(.16,1,.3,1) }
.action:is(:hover,:focus-visible) { --ink:#edb345 }
.action:focus-visible { outline:2px solid currentColor; outline-offset:-4px }
.wash {
  background:#101b1a;
  background-image:linear-gradient(110deg in oklch shorter hue, #209993, #edb345);
  background-size:180% 100%; animation:pan 12s ease-in-out infinite alternate;
}
@keyframes pan { from { background-position:0% 50% } to { background-position:100% 50% } }
@media (prefers-reduced-motion:reduce) { .wash { animation:none } .action { transition:none } }
```

Treat the wash as a swatch until the scrim and actual copy pass contrast. One **leg** takes 12 s, a complete round trip 24 s; the button should not inherit that clock. Use a plain background-color fallback for hosts without registered properties.

### Set up the render color

In After Effects, open File > Project Settings > Color.
- In a conventional managed project, choose Rec.709 Gamma 2.4 for an SDR video reference or sRGB for web graphics. `None` disables the normal working-space conversions; inspect source interpretation before changing an existing grade. If the project already uses OCIO, follow its input, working, display and output transforms instead of applying a second conversion.
- Depth: start at 16 bpc for grades and gradients. Use 32 bpc float for HDR or SDR work that needs highlight headroom. Check effect support. Enable display color management on a profiled monitor and distinguish the viewer transform from a baked output transform.
- Linearize Working Space: decide at project start for comps with glows, blurs or additive blends; switching late changes every feather and blend.

Export, by target:
- Editing master: ProRes 422 HQ or 4444, tagged Rec.709.
- Web or social: H.264 MP4, tagged Rec.709. Check it in Chrome.
- Transparency: tagged PNG for web stills or ProRes 4444 with alpha for editorial. Match the intended straight/premultiplied interpretation on re-import.
- HDR: agree peak level, primaries, transfer (PQ or HLG), bit depth and metadata before encoding a compatible master or 10-bit HEVC. Validate on an HDR display. An SDR preview is not proof of HDR delivery.

For standard SDR video in Render Queue open Output Module > Color Management and set the output profile to Rec.709 Gamma 2.4; don't leave Preserve RGB on when a conversion is needed. Inspect the resulting tags even with AME Match Source. Rec.709 and sRGB share primaries, but their transfer and reference viewing conditions differ; the video transfer tag alone is not a display gamma instruction.

### Distinguish a changed file from a changed view

1. Place large black, near-black, mid-gray (8-bit RGB 128), near-white, white and colored chips in the test comp, outside effects. Sample their centers in the Info panel. A code value of 128 is **not** 50% linear luminance. Export the intended format, re-import with the declared input profile, align the frames and sample in the same working space. In a same-profile SDR round trip investigate differences over 2–3 code values on the flat gray. That's a diagnostic threshold, not proof of a gamma error or a guarantee for lossy, transformed or HDR material.
2. Check local file metadata: `ffprobe -v error -protocol_whitelist file -select_streams v:0 -show_entries stream=color_transfer,color_primaries,color_space,color_range -of default=nk=0 export.mp4`. For conventional limited-range SDR Rec.709 Y′CbCr expect `bt709` for primaries, transfer and matrix, `tv` for range. `pc` denotes full range. Check both bitstream and container if players disagree. Missing tags require source confirmation, not guesses. Re-export with the correct transform and tags; merely relabeling cannot fix altered samples.
3. **Endpoints wrong:** limited 8-bit luma 16–235 interpreted as full 0–255 lifts black and dulls white. Full interpreted as limited crushes shadows and clips highlights. Confirm with scopes before and after decoding; perform the level conversion once, not again at display. If endpoints match but midtones differ, trace input interpretation, working space, LUT, linear blending and output transfer. A hue shift can indicate an incorrect matrix or primaries. If only the final gradient bands, compare project precision, output depth, compression and dither before changing the palette.
4. **Re-import matches but viewers disagree:** compare the same local file in the managed editor and destination browser on the same profiled display. QuickTime/ColorSync can interpret certain SDR tags differently from a gamma-2.4 reference; the often cited ~1.96 is not a universal player constant. Don't assume a missing tag from OS alone or bake a blanket compensation into the master. If the client only has QuickTime, provide a tagged master plus a labeled reference still and comparison instructions. Isolate any approved player-specific derivative from the web master.

### Check each frame

1. For a standalone HTML test, inline the CSS and reviewed local assets. Read `t` in seconds from the query string. For a present, finite, nonnegative time (including zero), wait for `document.fonts.ready`, pause each animation on the wash using `getAnimations()` and set `currentTime` to `t * 1000`. Mark `window.__ready = true` only after that pose draws. For the 12 s alternate example test `?t=0`, 6, 12, 18 and 24; 12 is the opposite edge, **not** the seam. Test the button's resting, focus, hover and intermediate colors separately. Following `runtime/media.md`, use a fresh folder and a reviewed offline page: `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" color.html 0 6 12 18 24`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-6.png frame-12.png frame-18.png frame-24.png`.
2. Check each frame against the palette and the brief. Look for banding, muddy or gray midpoints, and lightness that jumps.
3. If a frame fails, adjust chroma or lightness in OKLCH, or add grain. Re-capture the same time and repeat until every frame is clean.
4. Under `prefers-reduced-motion`, stop the drift on a static frame that stays readable.
5. Use one color driver, one keyframe set or one `@property` transition. Do not stack them.

### Done when

- The palette has one primary, one accent and two or three neutrals, with OKLCH and hex values.
- Every interpolation runs in OKLCH or Lab, and every frozen frame is clean.
- For video report the target tags versus the observed tags, measured chip differences, reference display and actual destination checks. For a web-only palette report sampled contrast and gamut checks instead.
