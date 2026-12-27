<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Color in motion

## Build, animate and grade a palette, then keep the render true

**Separate immutable art from palette tokens.** Label a supplied brand plate `fixed`, not `neutral-1`. For example, keep a navy plate at its specified hue while deriving *both* ink and surface from a teal primary: `oklch(0.21 0.015 190)` and `oklch(0.96 0.008 190)`. Check actual composited contrast over the brightest and darkest frame, not just the two swatches. Preview a slow full cycle, compare it to a static frame, and disable drift for reduced motion. A fast loop reads as a screensaver and competes with the product. A quick feedback transition on a button is a separate clock.

Separate a fixed backdrop from your neutral ramp. For each new neutral keep the hue of the primary (not the backdrop), and lower chroma to 0.005–0.02. For a control that changes colour, register the actual colour token with `@property --fill { syntax: "<color>"; inherits: false; initial-value: #234; }`. Apply `background: var(--fill); transition: --fill 200ms ease` on the button and change `--fill` on focus and hover. Keep hero drift slow; fast drift looks like a screensaver.

Use this for a palette, gradient, color transition, grade, or a render whose color looks wrong. Deliver exact OKLCH and hex values, gradient CSS and transition timings.

### Build a restrained palette

1. Use one primary, one accent and two or three neutrals, and no extra hues. Get contrast from lightness and chroma.
2. Reason in OKLCH, `oklch(L C H)`, where C tops out near 0.37. Hold L and C steady while you change H, so hues carry equal visual weight.
3. Build a 5 to 9 step ramp: vary L, hold H, and ease chroma down at the lightest and darkest steps.
4. Place the accent hue 90 to 180 degrees from the primary. Complementary (about 180) is boldest; analogous (about 30) is calmest.
5. On dark scenes, set the accent to L 0.70 to 0.85 and C 0.12 to 0.18. Maximum chroma vibrates on dark backgrounds.
6. Tint the neutrals with chroma 0.005 to 0.02 in the primary's hue, so the frame reads as one palette.

Starters (OKLCH; primary / accent / background / text):
- Midnight product: `oklch(0.62 0.19 264)` / `oklch(0.78 0.17 50)` / `oklch(0.16 0.02 264)` / `oklch(0.97 0.005 264)`
- Warm editorial: `oklch(0.55 0.12 25)` / `oklch(0.80 0.10 90)` / `oklch(0.96 0.01 60)` / `oklch(0.25 0.03 25)`
- Neon dark: `oklch(0.72 0.20 150)` / `oklch(0.68 0.24 330)` / `oklch(0.14 0.03 280)` / `oklch(0.95 0.02 150)`

### Make gradients that read as premium

- Two stops: `linear-gradient(in oklch, #2b6cff, #ffb02e)`. Pick the hue arc with `shorter hue` (direct) or `longer hue` (rainbow sweep).
- Mesh: stack three or four radial gradients in OKLCH with alpha over a dark base.
- Conic: `conic-gradient(in oklch from 90deg, ...)`.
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

On the web, chain CSS filters: `brightness(1.02) contrast(1.12) saturate(1.08)`.

### Set up the render color

In After Effects, open File > Project Settings > Color.
- Working space: Rec.709 Gamma 2.4 for SDR video; sRGB for UI and stills. Never "None": it turns color management off and the viewer lies.
- Depth: 16 bpc for grades and gradients. Use 32 bpc float only for HDR.
- Linearize Working Space: decide at project start for comps with glows, blurs or additive blends; switching late changes every feather and blend.

Export, by target:
- Editing master: ProRes 422 HQ or 4444, tagged Rec.709.
- Web or social: H.264 MP4, tagged Rec.709. Check it in Chrome.
- Transparency: PNG (sRGB), or ProRes 4444 with alpha converted to PNG.
- HDR: ProRes 4444 or HEVC 10-bit Rec.2020 PQ/HLG, from a 32 bpc float project.

In the Render Queue, open Output Module > Color Management and set the profile to Rec.709 Gamma 2.4; do not leave "Preserve RGB" on when the color shifts. Media Encoder's "Match Source" can drop the tag, so check it.

Rec.709 and sRGB share primaries but not transfer: sRGB is about 2.2, Rec.709 display is 2.4. Use the wrong one and midtones shift.

### Diagnose the symptom

- Washed out or brighter than the comp: untagged or wrongly tagged file, so the player applies its own gamma. Tag Rec.709 on export.
- Fine in QuickTime, dark and contrasty in Chrome: QuickTime applies roughly 1.96 gamma. Never grade or approve in QuickTime. Use Chrome, Premiere or Resolve.
- Fine on macOS, wrong on Windows, or the reverse: no color tag. Embed Rec.709 or sRGB.
- Banding in gradients: 8-bit project. Set 16 bpc.
- Milky blacks: full-range data read as limited. Crushed blacks: the reverse. Keep range consistent and tag `color_range`.

### Verify with numbers, not eyes

1. Place a solid filled with 50% gray (RGB 128) in the comp. Read it in the Info panel with Use Display Color Management on.
2. Render with the export settings. Re-import the file and sample the same patch.
3. More than 2 to 3 levels off 128 means a gamma shift in the chain; 128 rising to 150 or more is washed out.
4. Check the tag:
   `ffprobe -v error -select_streams v:0 -show_entries stream=color_transfer,color_primaries,color_space,color_range -of default=nk=0 export.mp4`
   For SDR web, expect bt709 for primaries, transfer and space, and tv range.
5. If the tag is missing (`unknown`), re-export it tagged, or stamp it without re-encoding: `ffmpeg -i export.mp4 -c copy -color_primaries bt709 -color_trc bt709 -colorspace bt709 export_tagged.mp4`. This fixes the tags, not pixels already baked wrong.

If the client only has QuickTime, deliver correctly tagged ProRes. If a shift remains, make a separate file labelled "QuickTime-only; do not use for web", and never let it become the web master.

### Check each frame

1. Freeze the animation at the start, middle and end of one loop: pin it to a frame time (for example `?t=8`), then screenshot each frame.
2. Check each frame against the palette and the brief. Look for banding, muddy or gray midpoints, and lightness that jumps.
3. If a frame fails, adjust chroma or lightness in OKLCH, or add grain. Re-capture the same time and repeat until every frame is clean.
4. Under `prefers-reduced-motion`, stop the drift on a static frame that stays readable.
5. Use one color driver, one keyframe set or one `@property` transition. Do not stack them.

### Done when

- The palette has one primary, one accent and two or three neutrals, with OKLCH and hex values.
- Every interpolation runs in OKLCH or Lab, and every frozen frame is clean.
- The export is tagged bt709, ffprobe confirms it, and the gray patch sits within 2 to 3 levels of 128.
- Chrome, Premiere or Resolve shows the approved look, not QuickTime.
