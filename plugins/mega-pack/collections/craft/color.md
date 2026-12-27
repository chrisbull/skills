<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Color in motion

## Build, animate and grade a palette, then keep the render true

- **Palette:** return OKLCH and verified hex by role. Tie all new neutrals, including the background, to the primary hue at chroma 0.005–0.02. Keep supplied artwork separate.
- **Web motion:** separate local input feedback from slow decorative movement. Test the gradient midpoint as well as its endpoints.
- **Washed-out video:** check source interpretation, output tags and a re-import before touching the grade. For web check Chrome against a managed reference, not QuickTime alone.

### Build a restrained palette

1. Use one primary, one accent and two or three neutrals, and no extra hues. Get contrast from lightness and chroma.
2. Reason in OKLCH, `oklch(L C H)`. Keep L and C steady for an initial hue comparison. There is no single safe C ceiling: the displayable range changes with lightness, hue and target gamut.
3. Build a 5 to 9 step ramp: vary L, hold H, and ease chroma down at the lightest and darkest steps.
4. Place the accent hue 90 to 180 degrees from the primary. Complementary (about 180) is boldest; analogous (about 30) is calmest.
5. On dark scenes, set the accent to L 0.70 to 0.85 and C 0.12 to 0.18. Maximum chroma vibrates on dark backgrounds.
6. **Match every editable neutral to the primary hue** with chroma 0.005–0.02. Include the background, surfaces, borders and text, not just the light end. Change lightness for separation. With a 190° primary, try ground `oklch(21% 0.015 190)`, surface `oklch(32% 0.012 190)` and text `oklch(96% 0.008 190)`.
7. **Already supplied a background?** Preserve it. For example, `neutral([.25,.08,240],165)` proposes `[.25,.02,165]` without altering the original. Check contrast against the actual plate throughout the motion.

**Teal product intro, 15 seconds.** First distinguish a supplied plate from an editable palette. Choose **one** ground below. Do not layer both, silently retint a locked navy or claim that 264° is a 190° neutral.

| Role | OKLCH and rounded sRGB | Use |
|---|---|---|
| Primary | `oklch(0.62 0.10 190)` (`#209993`) | Product and principal shapes |
| Accent | `oklch(0.80 0.14 80)` (`#edb345`) | Small amber detail, 110° from teal |
| Text | `oklch(0.96 0.008 190)` (`#ecf4f3`) | Slightly teal, not stark white |
| Background, as supplied | `oklch(0.16 0.02 264)` (`#090d16`) | Keep the specified navy unless a change is approved |
| Background, editable alternative | `oklch(0.16 0.015 190)` (`#060f0f`) | Same L; now **both** neutrals share the primary's hue |

Hold the product against the ground, bring in amber for the feature beat and reserve quiet ground for the closing copy. Don't run thin amber edges directly across teal: they separate by only about 1.84:1 in luminance. Leave a dark gap and keep the accent at moderate chroma rather than pushing saturation. Check small text on the actual composite through the transition, not just on the final still.

Starters (OKLCH; primary / accent / background / text):
- Midnight product: `oklch(0.62 0.19 264)` / `oklch(0.78 0.14 50)` / `oklch(0.16 0.02 264)` / `oklch(0.97 0.005 264)`
- Warm editorial: `oklch(0.55 0.12 25)` / `oklch(0.80 0.10 125)` / `oklch(0.96 0.01 25)` / `oklch(0.25 0.015 25)`
- Neon dark: `oklch(0.72 0.18 150)` / `oklch(0.74 0.16 330)` / `oklch(0.14 0.01 150)` / `oklch(0.95 0.01 150)`

### Convert proposed stops to deliverable swatches

Use an existing color-managed converter or this opaque OKLCH → sRGB check. `L` is a fraction, hue in degrees. A `null` means the requested color is outside sRGB: reduce **chroma** at fixed hue and lightness, then compare again. Don't silently clip a supplied brand color. The example palette lists primary, accent, dark ground and light text. Both neutrals inherit **190°**, not the accent hue.

```js
const palette = [
  [0.62, 0.10, 190, '#209993'], [0.80, 0.14, 80, '#edb345'],
  [0.16, 0.015, 190, '#060f0f'], [0.96, 0.008, 190, '#ecf4f3']
];
function contrast(first, second) {
  function luminance(hex) {
    if (!/^#[a-f0-9]{6}$/i.test(hex)) throw new Error('Expected opaque #RRGGBB');
    const [r,g,b] = hex.slice(1).match(/../g).map(pair => {
      const x = parseInt(pair,16) / 255;
      return x <= .04045 ? x / 12.92 : ((x + .055) / 1.055) ** 2.4;
    });
    return .2126*r + .7152*g + .0722*b;
  }
  const a = luminance(first), b = luminance(second);
  return (Math.max(a,b) + .05) / (Math.min(a,b) + .05);
}
function neutral([L,C], primaryHue) {
  return [L, Math.max(.005, Math.min(.02,C)), primaryHue];
}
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
function introTokens(mode = 'locked', source = palette, plate = [.16,.02,264]) {
  if (mode !== 'locked' && mode !== 'editable') throw Error('Choose locked or editable');
  if (!Array.isArray(source) || source.length !== 4) throw RangeError('Expected four palette roles');
  const [primary, accent, ground, text] = source;
  // Validate before neutral() replaces a hue or clamps chroma. A bad swatch is not an approval.
  const selected = {primary, accent, background:mode === 'locked' ? plate : ground, text};
  for (const [role, entry] of Object.entries(selected)) {
    if (!Array.isArray(entry)) throw RangeError('Expected OKLCH components');
    const [L,C,H] = entry;
    if (![L,C,H].every(Number.isFinite) || L < 0 || L > 1 || C < 0 || H < 0 || H > 360)
      throw RangeError('Use numeric OKLCH: L 0–1, C nonnegative, H 0–360 degrees');
    if (!swatch(L,C,H)) throw RangeError(`Original ${role} outside sRGB gamut`);
  }
  const hue = primary[2];
  const gap = Math.abs((accent[2] - hue + 540) % 360 - 180);
  if (gap < 90 || accent[0] < .70 || accent[0] > .85 || accent[1] < .12 || accent[1] > .18)
    throw Error('Check the dark-scene accent');
  const colors = {primary, accent, text:neutral(text,hue),
    background:mode === 'locked' ? plate : neutral(ground,hue)};
  const tokens = {};
  for (const [role, color] of Object.entries(colors)) {
    const oklch = color.slice(0,3), hex = swatch(...oklch);
    if (!hex) throw Error(`${role} outside sRGB gamut`);
    tokens[role] = {oklch, hex};
  }
  if (contrast(tokens.text.hex,tokens.background.hex) < 4.5) throw Error('Low text contrast');
  return tokens;
}
```

**Hand off four roles, not two competing backgrounds.** Run `console.table(introTokens())` for the supplied navy plate. Run `console.table(introTokens('editable'))` only for an approved repaint: background `#060f0f` and text `#ecf4f3` now share 190° at C 0.015 and 0.008. For a variation supply four OKLCH triples in palette order (hues 0–360°). `introTokens('locked', palette, [0.21,0.012,245])` uses a different supplied plate instead of the editable ground. The function checks all four original colors against sRGB **before** tinting editable neutrals, then checks the adjusted colors again. Clamping chroma must not disguise an out-of-gamut input. It recomputes hex and checks the opaque text pair without rewriting the supplied plate. If a swatch is incomplete or out of gamut, resolve it with the owner rather than guessing a component or changing a locked color. Check any opacity changes on rendered frames separately.

For a nine-step ramp try `L = .16 + .1*i` and `C = .01 + .09*sin(π*i/8)` for `i=0…8`. Convert every stop; if one fails reduce C there and smooth its neighbors. For an animation sample `t = i/(N-1)` including both ends. Interpolate L and C linearly and wrap hue using the shortest signed delta, e.g. 350°→10° travels +20°. For a nearly gray endpoint borrow the chromatic endpoint's hue, not an arbitrary red. An intentional rainbow can take the longer route. Check at least the quarter points for out-of-gamut colors and contrast dips before locking the path.

### Give input and background motion separate clocks

- **Muddy midpoint:** mixing `#2b6cff` and `#ffb02e` halfway in encoded sRGB gives roughly `#958e97`, a grayish middle. An OKLCH gradient can retain chroma by following the shorter hue arc instead. Sample the midpoint again; if the arc clips, lower chroma there or insert an in-gamut stop.
- **Hover or focus:** register a typed color with `@property` so it can interpolate. A plain custom property jumps. Use 150–300 ms ease-out (200 ms here) for feedback; allow 400–800 ms for a theme change. The gradient's color space doesn't control the button.
- **Hero wash:** move the gradient over 8–20 seconds per leg, `ease-in-out infinite alternate`. Fast drift looks like a screensaver and competes with the headline. Lengthen each leg or reduce travel. Give viewers a pause control and disable decorative drift for reduced motion.

Pair this fragment with the CSS below. The button fades in **200 ms**; the hero drifts for **12 s each way**, not 12 s for the whole loop. The hero starts paused if the script never runs. The controlled `.wash-demo` pauses the existing animation under reduced motion. Removing the animation would lose both the held position and direction. Pause halfway back, toggle reduced motion on and off, then press Resume: the gradient should continue back from that same point. A plain decorative wash without a control can drop its animation altogether.

```html
<section class="wash wash-demo" aria-label="Color study" data-paused>
  <button type="button" class="action" hidden>Pause background</button>
</section>
<script>
(() => {
  const hero = document.currentScript.previousElementSibling;
  const button = hero.querySelector('button');
  const reduce = matchMedia('(prefers-reduced-motion: reduce)');
  let paused = false;
  function update() {
    hero.toggleAttribute('data-paused', paused || reduce.matches);
    button.disabled = reduce.matches;
    button.textContent = reduce.matches ? 'Motion off' : paused ? 'Resume background' : 'Pause background';
  }
  button.addEventListener('click', () => { paused = !paused; update(); });
  reduce.addEventListener('change', update);
  update();
  button.hidden = false;
})();
</script>
```

```css
@property --ink { syntax: "<color>"; inherits: false; initial-value: #2b6cff; }
.action { color:#000; background-color:var(--ink,#2b6cff);
  padding:.75em 1em; max-width:100%; overflow-wrap:anywhere;
  transition:--ink 200ms ease-out }
.action:is(:hover,:focus-visible) { --ink:#ffb02e }
.action:focus-visible { outline:2px solid currentColor; outline-offset:-4px }
.wash {
  background:#2b6cff;
  background-image:linear-gradient(110deg in oklch shorter hue, #2b6cff, #ffb02e);
  background-size:180% 100%; animation:pan 12s ease-in-out infinite alternate;
}
.wash-demo { min-height:9rem; padding:1rem; display:grid; place-items:end start }
.wash-demo .action:disabled { color:black; opacity:1 }
.wash[data-paused] { animation-play-state:paused }
@keyframes pan { from { background-position:0% 50% } to { background-position:100% 50% } }
@media (prefers-reduced-motion:reduce) { .wash:not(.wash-demo):not([data-paused]) { animation:none }
  .wash-demo { animation-play-state:paused }
  .action { transition:none }
}
```

Without registration, transition `background-color` itself instead of `--ink`. For black text, `contrast('#000000','#2b6cff')` gives 4.69:1. Sample the rendered button at 0, 100 and 200 ms; require at least 4.5:1 for ordinary text and a visible focus ring. Check the reverse change too.

A 12 s **leg** makes a 24 s round trip. Check the scrim and headline at both extremes and halfway. If the gradient bands, overlay fixed fine grain at **3–5% opacity** below the text and compare at delivery bitrate. For a mesh, layer three or four transparent radial gradients over a fixed base. For a conic sweep, match first and last stops: `conic-gradient(from 90deg in oklch, #209993, #edb345, #209993)`.

### Grade for mood, in this order

Reordering changes the result. Apply the same chain to every shot so cuts match.

1. Exposure and white balance.
2. Contrast: set the black and white points.
3. Midtones and saturation.
4. Split-tone: teal shadows (hue about 190) and orange highlights (hue about 40). Keep it under about 0.15 strength, or it reads as a cheap filter.
5. Unify: a final tint or LUT, and a gentle vignette.

On the web, try `brightness(1.02) contrast(1.12) saturate(1.08)` on the picture only, never the text or brand plate. For a shader in linear Rec.709 RGB, compute `Y = dot(rgb, vec3(.2126,.7152,.0722))`. Mask cool shadows with `1.0-smoothstep(.04,.38,Y)` and warm highlights with `smoothstep(.62,.96,Y)`. Blend each tint at low strength, protect neutral references and check for clipping after the output transform. Keep a bypassed comparison; matching a chart or product swatch takes priority over a look.

### Set up the render color

**For web, approve the encode in the destination browser (e.g. Chrome), not QuickTime alone.** Some QuickTime/ColorSync SDR paths behave closer to an effective gamma of ~1.96 than a 2.4 reference, so midtones can look lighter. This depends on tags and display management, not a fixed player gamma. Compare re-imported chips before correcting anything.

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
4. **Re-import matches but viewers disagree:** compare the same local file in the managed editor and destination browser on the same profiled display. Don't assume a missing tag from OS alone or bake a blanket compensation into the master. If the client only has QuickTime, provide a tagged master plus a labeled reference still and comparison instructions. Isolate any approved player-specific derivative from the web master.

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
