<!-- Changed from iart-ai/generative-illustration-skills@0663e9c (MIT) -->
# Generative illustration

## Animate generated illustration as separate, meaningful parts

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
- Generation needs one OpenRouter key (`OPENROUTER_API_KEY`) for the vector, image and music models. Optional: a Replicate key for cheaper Recraft, or a Google AI Studio key for Lyria direct. Rendering needs no key. If the user brings their own assets or music, skip generation.
- Cost: Recraft via Replicate (`recraft-ai/recraft-v4.1-svg`) is about $0.04 an image; via OpenRouter (`recraft/recraft-v4.1-vector`) about $0.08.
- Recraft writes `<path …></path>` (not self-closing) on a `viewBox 0 0 2048 2048`, with `transform="translate(x,y)"` and absolute coordinates. It draws the white background as path #0 with `fill="rgb(255,255,255)"`.
- **Strip the background by fill, not by bounding box.** Parse each path's fill (`#rgb`, `#rrggbb` or `rgb()`). Drop a path only when all three channels are 242 or higher. Keep the rest, the opening `<svg>` tag, and the closing `</svg>`. A bounding-box test ("spans the whole canvas") once deleted a tree's canopy, so do not use it.

### Drive the frames from time, and animate sprites

Every visible value must be a pure function of time `t`. Never use a `requestAnimationFrame` loop or a CSS transition; they desync from the frame grabber and flicker.

1. Expose `window.__T` (total seconds), `window.__seek(t)` (draws the frame at t) and `window.__ready()` (true once all images decode). On load, draw the frame named by `?t=`, default 0.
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

1. Generate a custom track with Lyria 3 (`google/lyria-3-clip-preview` on OpenRouter). It is AI-generated, so it is royalty-free. Audio needs `stream: true`: read `delta.audio.data` from each streamed chunk, concatenate them, and base64-decode the result to an MP3.
2. Mix in ffmpeg: trim the track to the video length, fade in over 1.2 s and out over 1.5 s, and set the volume to about 0.5 to 0.55 so it sits under any narration.
3. Capture with Playwright: one browser, viewport at the piece's exact size, device scale 1. Clear the `frames` folder. Open the page at `?t=0`, wait up to 9 s for `__ready`, then for each frame `f` seek to `f/30` and save `frames/f0000.png`, `f0001.png` and so on.
4. Assemble with even dimensions and `yuv420p`; odd sizes fail in libx264: `ffmpeg -y -framerate 30 -i frames/f%04d.png -c:v libx264 -pix_fmt yuv420p -crf 18 -movflags +faststart out.mp4`.
5. Build a contact sheet that samples frames across the whole timeline, not just the first seconds. Read it yourself: any blank frames? Overlapping rows? Does the concept read? Fix and re-render. Do not skip this check.

Done means the piece renders at the right size and duration, the contact sheet passes, and the music sits under the video.
