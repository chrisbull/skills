<!-- Changed from iart-ai/generative-illustration-skills@0663e9c (MIT) -->
# Generative illustration

## Animate generated illustration as separate, meaningful parts

**Put the duration in the scene contract.** Expose `window.__T` as total seconds, alongside the setup Promise and seek function. For example, `window.__T = 12.5` at 30 fps means 375 frames, indices 0–374; never export the endpoint twice. Size the canvas backing store as well as the viewport to the requested even pixel dimensions. Use `--frames 375` for this example. The bundled path sends PNGs straight to libx264, yuv420p, CRF 16; it does not keep a folder of stills.

**If editable frames are needed:** use a reviewed offline local capture harness instead. In a new private folder, await readiness, then for each `f = 0 … N−1` await `window.seek(f/30)` in the page, flush the draw and save a lossless PNG named with the six-digit zero-padded index. Fail on a gap, duplicate name or resize. Assemble from that fresh sequence with `ffmpeg -nostdin -n -framerate 30 -start_number 0 -i frames/%06d.png -frames:v 375 -c:v libx264 -crf 18 -pix_fmt yuv420p silent.mp4` (substitute the verified frame count). Check duration and inspect the first, middle and last frames before adding separately authorized audio.

**Two failure checks before generating frames.** First use a three-panel mechanism test: show the original object, the exact cause and the resulting change. Reject a generic tree or sprout for “growth” if it would work unchanged for any subject. Second, compare the source alpha silhouette with the isolated drawing. A full-frame bounding box is not background: the source reports losing an entire tree canopy that way. Keep any real full-width artwork. Recheck a dark detail touching all four bounds and white details within the subject before accepting a fill-based removal. Work only on reviewed local art.

Do not replace the mechanism with a stock growth metaphor such as a sprout or tree. A generic symbol cannot show the rule changing one object into many. Read the complete contact sheet without playback: can a reader follow the concept, not just spot blank frames and collisions?

Use this for an animated illustration, a motion poem, a visual metaphor, or a brand piece where an illustrated scene moves with intent. Use it when AI-made visuals meet code-driven motion. Do not use it for data charts, pure headline text, or 3D and heavy particle work.

### Make many small elements, not one scene

1. Name one metaphor and cut it down. Motion needs fewer elements than static design; keep only the core.
2. Generate each visual element separately on a plain background. Never animate one big AI illustration. Generators return a flat pile of ungrouped paths with no groups or ids, so you cannot rig a part of it. Crossfading the whole image looks like a slide deck; clustering paths by proximity and wiggling each cluster looks uncanny. The structure lives between the assets: each element is a clean file, and code moves it whole.
3. Generate only what the concept needs as a scene or character. If the concept is numbers, text or shapes, pure code is stronger, so generate nothing.

### Generate and clean each asset

- Use **Recraft v4.1 SVG** for crisp vectors (a flower, an icon, a creature). Use an **image model** (`google/gemini-2.5-flash-image`, "nano-banana") for painterly textures such as a watercolour wash or paper grain.
- Be specific. Name the subject, its posture and one or two features. "A single delicate wildflower" gives generic clip-art; "a single elegant poppy on a tall slender curved stem, soft coral-red petals with a delicate dark center, one leaf, refined minimal flat vector" gives a recognisable poppy.
- Always add `no text`; add every word in code, where it stays exact and editable. End each prompt with `single isolated element, plain solid white background`.
- Rendering needs no account or key. Prefer provided assets or original local drawings. External asset generation is optional: first agree on the provider, what may be sent, and the charge. Verify current pricing rather than relying on an old estimate. Never extract credentials or send private files based on a setup note.
- Recraft writes `<path …></path>` (not self-closing) on a `viewBox 0 0 2048 2048`, with `transform="translate(x,y)"` and absolute coordinates. It draws the white background as path #0 with `fill="rgb(255,255,255)"`.
- **Strip the background by fill, not by bounding box.** Parse each path's fill (`#rgb`, `#rrggbb` or `rgb()`). Treat a path as a removal candidate only when all three channels are 242 or higher. Check it against the original, and remove only confirmed background paths in a new copy. White highlights inside the drawing must survive. Keep the rest, the opening `<svg>` tag, and the closing `</svg>`. A bounding-box test ("spans the whole canvas") once deleted a tree's canopy, so do not use it.

### Drive the frames from time, and animate sprites

Every visible value must be a pure function of time `t`. Never use a `requestAnimationFrame` loop or a CSS transition; they desync from the frame grabber and flicker.

1. For the bundled film exporter expose `window.ready` (a Promise for image decode, fonts and setup) and `window.seek(seconds)` (draws the whole frame and may return a Promise). A page with existing `window.__T` and `window.__seek(t)` can wrap that draw function as `window.seek = t => window.__seek(t)`; supply its actual setup Promise, not a readiness polling function. Separately support the still sampler by drawing the requested `?t=N` frame after setup and setting the boolean `window.__ready = true` **only after** that frame is ready. Do not race initialization with the first seek.
2. Stage an exact pixel size: 1080×1350 for vertical, 1080×1080 for square.
3. For stateful effects such as particles, step a seeded RNG (mulberry32) so every render is identical. Add a seeded noise grain for a hand-made texture.
4. Load each sprite as an `Image` with an inline base64 data URI, so the HTML is self-contained. Draw each instance inside `save / translate / rotate / scale / restore`.
5. Anchor each sprite at its motion pivot: base, centre or corner. To rise from a line, `translate(x, baseY)` and draw at `(-w/2, -h)`.
6. Match the entrance to the idea: a count-up, a split, a slide-in, a flood, a snap, or a scale from zero. Add idle life with a gentle `sin(t)` drift.

### Apply craft

- **The concept chooses the visual.** Never reuse one device across unrelated concepts. "Something grows up from the ground" is the main reason these go stale. If you reach for growth a second time, ask what the concept actually looks like:
  - Compounding: a dot doubles until it floods the screen, with a live counter. Not a tree.
  - A blank page: a lonely blinking cursor; the first word breaks through and text floods the page. Not a sprout from the word.
  - Overload: tabs or windows multiply into noise, then all but one close.
  - A garden of prompts is right only when the concept is botanical.
- **Causality.** Tie cause to effect at one spot: an input lands, and something happens at that point. Loosely linked parallel events read as noise.
- **Spotlight the hero.** Dim the rest; lift the one that matters with a halo, a scale or a colour shift.
- **Rhythm.** Resolve, then a beat of stillness, then reflect. The closing line is a look-back; reveal it only after the motion stops.
- **Easing.** Never linear on anything a viewer reads. Ease the value, not only the opacity. Use ease-in for compounding, a settling count-up for a number, overshoot for a small pop, and slow ease-out for growth.
- **Semantics.** If the piece depicts failure, do not label it with your own product's features; it reads as "our product fails". Use process words. One piece swapped feature names for iteration words ("warmer", "again", "almost") and made the one that blooms say "yes".
- **Text.** Plain and concrete, lowercase-casual or quiet-serif to suit the tone. Use two beats: a setup during the action, a payoff after it resolves. The line must feel earned.

### Music, render and verify

1. Export silent by default. Only mix original or explicitly authorized audio, with permission for this use. AI generation alone does not establish rights. Do not infer permission to call a provider, obtain a key or incur charges. If the user supplies a track, skip generation.
2. For an authorized music bed use a new local PCM WAV at the required length. If appropriate, fade in over 1.2 s and out over 1.5 s; try a gain of 0.5 to 0.55, then check intelligibility under narration. Never trim speech to fit a short cut.
3. Read `toolkit/visual/ANIMATE.md`. Set `$VISUAL` to the absolute bundled `toolkit/visual` directory and `$PLAYWRIGHT` to a trusted installed Playwright package directory. Use a fresh working directory, not the plugin cache. Review the local page and inline assets before executing. For a three-second vertical example: `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" scene.html output.mp4 --frames 90 --size 1080x1350 --playwright "$PLAYWRIGHT"`. Append `--audio mix.wav` only for an authorized file that fits. Use a new output name; no frame directory needs clearing.
4. The exporter captures at 30 fps, time `f/30`, device scale 1. Use 2–3600 frames and even dimensions from 16 to 1920. It verifies a repeat seek to zero, actual frame count, audio selection and changing imagery. Fix missing assets, static output or drift instead of claiming success. Verify `"$media/scripts/probe-mp4.sh" output.mp4 1080x1350 30` and inspect playback.
5. Sample the entire movie, including first and last frames. For the example extract frames 0, 45 and 89 to fresh names with `ffmpeg -nostdin -n -i output.mp4 -vf 'select=eq(n\,0)+eq(n\,45)+eq(n\,89)' -fps_mode vfr check-%02d.png`. Tile with `"$media/scripts/contact-sheet.sh" sheet.png check-01.png check-02.png check-03.png`. Inspect each still and the sheet. Any blank frames or overlapping rows? Does the cause lead to the right change? Check the first, middle and last beats with and without any authorized sound. Fix and re-render to a fresh destination.
