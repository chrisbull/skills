<!-- Changed from iart-ai/data-animation-skills@49b0d47 (MIT) -->
<!-- Changed from iart-ai/ecommerce-video-skills@18bdc66 (MIT) -->
<!-- Changed from iart-ai/explainer-video-skills@9daaea4 (MIT) -->
# Data, infographics and recaps

## Animate a chart or bar race from data

Use this when the subject of a short film is a set of figures: a bar-chart race or ranking over time, an animated line or area reveal, a staircase of growth, or one chart design rendered across many datasets. If the chart is the content, make the chart the film. For three to five stats with icons, use the infographic section.

**Choose a look that suits the data.** Avoid a dark navy ground with a neon glow and a dashboard of small identical bars. The shape of the data decides the chart: a speed-up is a staircase or a curve bending up, a share is a whole being split, and a race is bars changing places.

**Fill the frame.** Give the chart a box of about 80% of the frame width and 60–70% of its height, scaled to that box, with labels beside it, small. Size type by arithmetic: for monospace code, about 0.6 em per character of the longest line, capped at 72 px. Remove chrome: no step numbers, corner tags, chapter labels or progress bars, because the player already shows progress. Keep about six words on screen per beat.

**Carry motion across cuts.** What has arrived keeps working while the next element enters, and an element from one beat becomes the start of the next: it shrinks to a corner, the camera pushes into it, or it turns into the next shape. Never fade to a new layout.

**Frame drives every value.** Compute each displayed value from the frame number, with no wall-clock time or library animation loop. In Remotion, turn off third-party chart animation (`animation: false` in Chart.js, no D3 `.transition()`), keeping D3 scales and shapes. Map data to pixels in three layers: a value scale, an `interpolate` or `spring` for eased progress from 0 to 1, and a display step that rounds and formats.

**Ease the value.** Use `easeOutCubic` for count-ups and bars growing in, and a spring for rank changes, so an overtaking bar has weight. Do not interpolate a read number linearly, except a steady clock or year counter.

**Format counters exactly.** Round before formatting, so no one sees `1287.4013`. Use `Intl.NumberFormat` with currency or percent styles where needed, plus `font-variant-numeric: tabular-nums` and a fixed line height, so digits keep their width as they count.

**Draw the shapes.** Grow bars from the baseline with `scaleY` from 0 to 1, staggered by about 0.06 s. Draw a line series as one stroke: set the dash array and offset to the path length, then ease the offset to 0 over 0.8–1.2 s. Draw connectors with the same offset technique over about 18 frames.

**Staircase and headline numbers.** For a "hit 1 billion" style growth film, make the chart a staircase that fills the frame: each step is one more unit, and its width is the time it took, so the widths carry the story. For one headline number, make the number the hero type and draw the things it counts beside it (people, cars, dollars stacking), not a ring gauge.

**Run a bar-chart race from interpolated rows.** Interpolate between each pair of data rows, because real data is sparse. At each frame, compute every item's value, sort by it to get the rank, and derive each bar's vertical position from that rank, so an overtake glides rather than jumps. Give each item a stable key, and show a moving year or date label. When the lead changes, keep the camera on the leader's edge.

**Pace by the data.** Hold the chart intro for 1–1.5 s so viewers read the axes. Give each race row 0.3–0.6 s, and add 0.5–1 s at a crossover, record or inflection, naming it as it happens. Dwell on a long step and speed up as steps shorten. Reserve a separate 2–3 s static finish after the last counter settles. At 30 fps, a 36-frame intro and 75-frame closing hold leave the rest for the race.

**Label once and let the labels move.** Create each label once under its stable series ID. Update position and value in place; don’t append a second label at each point or rank change. Show a value label that moves with its bar or point, a time indicator, and the units once. Add a callout only at a crossover or a peak, then let it fade.

**Batch from one template.** Make the dataset an input prop and hardcode nothing. Parse and validate each CSV or JSON row into typed props. Register the chart as a `<Composition>` with a zod `schema` and `defaultProps`, and compute the duration from the row count in `calculateMetadata`, not by hand. Render one file per dataset with a shell loop, for example `./node_modules/.bin/remotion render Race out/<name>.mp4 --props=<name>.json`.

**Verify with stills before encoding.** The film carries exact numbers, so a wrong digit is not forgivable.

1. Read the frame count and fps with `./node_modules/.bin/remotion compositions`. Render a still inside every beat, at least eight across the film, with the shipped props, and tile them with `"$media/scripts/contact-sheet.sh"` from the bundled kit. Look at the sheet as a whole, and rebuild any beat that would work as a static slide.
2. Check that axis labels, years, ranks and units are exact, and that bars and labels stay inside the frame.
3. For a batch, verify one representative dataset through stills before rendering every file: a height-scale or column-mapping bug caught once beats finding it in fifty MP4s.
4. Encode only after the stills are right, assert the dimensions and fps with `"$media/scripts/probe-mp4.sh"` if present, and check that the MP4 plays. For a README demo, add `--codec=gif`.

**Done means** every value is a function of the frame number; numbers are rounded, formatted and tabular; race bars have stable keys and glide through interpolated ranks; labels are set once and move with their values; the duration comes from the row count; and one template renders every row.

## Compose an animated infographic

Use this for a composed infographic in 30–90 seconds: three to five supporting stats, each with an icon, a key number and a label, joined by connectors. Scope it tightly to one central insight. More than five competing elements and the cascade reads as chaos. For a chart that is the content, use the chart section.

**Lay out the still first.** Place every icon, number and label in its final position, and check the balance, before adding any keyframes. The animation then controls only timing, so a reveal can never shift the layout.

**Reveal in hierarchy order, not layout order.** Show the title first, alone, with a fade and slight rise over 0.8–1.2 s. Then reveal each item in turn:

- Its icon pops with a low-damping spring that overshoots. A linear scale reads as mechanical.
- Its key number counts up with an ease-out over about 30 frames. Round the value first, then format it with tabular figures, so the digits do not jitter.
- Its label settles without drama.

Use one spring for all sibling entrances, with starts at `base + [0, 8, 16, 24]` frames for icon, number, label and connector (6–10 frame spacing). Count-up is a separate value track. For a longer requested runtime, pace the step starts to the narration and show how each step works between reveals. Work backwards from the last 2–3 s hold; if the material runs short, propose a shorter cut rather than padding the tail. Only one number moves at a time, and never count two at once. For a pictogram that shows a share (such as 7 of 10 figures), fill the units with a mask that clips the partial unit, rather than scaling it.

```tsx
const local = frame - index * STAGGER; // STAGGER = 6–10 frames
const pop = spring({ frame: local, fps, config: { damping: 10, stiffness: 180, mass: 0.5 } });
```

**Draw connectors into the gap.** Draw each connector between the two items it joins, in the gap after the source appears and before the target. Read the length with `path.getTotalLength()`, set `strokeDasharray` to that length, and drive `strokeDashoffset` from the length to 0 over about 0.4–0.6 s. Start it eight frames after the label using the same entrance spring, clamped to [0,1], even if the following item starts much later. The line leads the eye into the next reveal, and it turns a grid of cards into a process.

**Budget time per element, not per second.** A viewer can track only one moving thing at a time. Give each item 1.2–2.0 s for its pop, count and label, each connector 0.4–0.6 s within that item’s reveal, the title 0.8–1.2 s, and hold the final composition 2–3 s with nothing competing.

**Make the duration data-driven.** For N items, the duration is N × the per-item budget, plus the title and the final hold. Compute it in `calculateMetadata`, not by hand.

**Build it as a Remotion composition.** Register the scene with `<Composition>`, a zod `schema` and `defaultProps`, and drive every icon pop, counter and connector from `useCurrentFrame()`. Use no timers, `Date.now()` or `Math.random()`, so frames are deterministic in CI. Deliver the MP4 plus the project, so the user can re-render with new stats or icons. For inline SVG, use the same beat table: compute progress from a supplied frame and reveal each icon by changing its opacity, without timers or network imports.

**Verify with stills before encoding.** The infographic carries key numbers, so a wrong stat is not forgivable.

1. Render the start, a mid-cascade frame and the last frame with the shipped props, not only `defaultProps`:

```bash
./node_modules/.bin/remotion still Infographic out/f-start.png --frame=15 --props=./infographic.json
./node_modules/.bin/remotion still Infographic out/f-mid.png --frame=90 --props=./infographic.json
./node_modules/.bin/remotion still Infographic out/f-end.png --frame=N --props=./infographic.json   # N = durationInFrames - 1
```

The final hold must look intentional, not caught mid-cascade. Read the frame count with `./node_modules/.bin/remotion compositions`.

2. Check that every stat, icon and connector target is exact, that text stays inside the safe area, and that no icon is off-canvas.
3. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh" sheet.png f-start.png f-mid.png f-end.png`, then assert the encode with `"$media/scripts/probe-mp4.sh" out.mp4 1920x1080 30`.
4. For a batch, validate one representative props set through stills before rendering the data-driven variants. Encode only after the stills are right, with `./node_modules/.bin/remotion render Infographic out/infographic.mp4 --props=./infographic.json`, and check that the MP4 plays. For a README demo, add `--codec=gif`.

**Done means** one central insight with 3–5 data points; the still is complete before any keyframe; the reveal follows title, icon, number, label, then connector; one number moves at a time; connectors land in the gaps; the duration derives from the item count; the final hold is settled; and nothing renders from timers, `Date.now()` or `Math.random()`.

## Cut a photo montage to music

Use this for a photo-folder montage with music: memories, a trip, a year in review. One template renders every photo. For a personalised recap built from a data row, use the recap section.

**Let the folder drive everything.** Count, order, captions, durations and colours come from the photos. Nothing is hardcoded. Build for the screenshot: each slide must read in under two seconds and look right frozen, because the frozen frame is what gets shared.

**Give each photo its own motion.** No two slides should move the same way.

- Use the photo’s zero-based index `i` directly as the seed: direction = `[left, up, right, down][i % 4]`, start scale = `1.06 + (i % 3) * 0.01`, zoom delta = `0.04 + (i % 5) * 0.005`. No random values, even from a seeded generator. Clamp the pan to the actual scaled overscan at every frame so the crop never exposes an empty edge.
- Zoom from 1.0 to about 1.12, or back out. Beyond about 1.15 it looks like a crash zoom.
- Pan left, right, up, down or diagonally by seed. Use a sine in-out ease, and set the transform origin toward the subject.
- Start the scale at 1.05 or more, so a pan never exposes an empty edge. Animate scale and translate together, never width or height.

**Drive all motion from the frame clock.** Every position, zoom and opacity is a pure function of `useCurrentFrame()`. Use no CSS transitions, timers, `Date.now()` or `Math.random()`.

**Pick one transition.** A crossfade of 0.4–0.6 s is the safe default, and a soft push suits travel. Overlap outgoing and incoming slides, and cut hard only on a beat.

**Pace the slides to the music.** Lock the track first. Detect the beats once offline (for example with librosa) and bake the beat times into props; never analyse audio frame by frame. Convert each beat time to a frame number, and assign slide boundaries so each photo holds for a musical unit, every second or fourth beat. Check the arithmetic first: at 120 BPM these are 1 s and 2 s. If the runtime exceeds the available photos × 2 s, reserve the difference for titles, chapter cards and credits or request more material. Do not silently stretch individual slides. Choose the cadence that leaves about 2–4 s per photo and never under 1.5 s; at 120 BPM use four beats. Without audio analysis, use a fixed BPM grid.

**Handle mixed shapes without stretching.** Use a blurred pad by default: the sharp photo fits inside the frame over a blurred, scaled copy of itself. Use cover for photos that roughly match the frame, and contain (letterbox) when every pixel matters, such as documents or art. Never stretch.

**Caption and bookend.** Read captions and dates from the filename, EXIF or a sidecar file. Keep them in a fixed lower-third zone, fading in about 0.3 s after the slide settles and out before it leaves. Open with an intro card (title and date range, held 1.5–2 s) and close with an outro card (a closing line, held 2–3 s), so the video ends on intent.

**Keep one theme.** Colours, fonts, the transition and the slide duration live in one theme object, so only the photos change between videos.

**Build the manifest.** Natural-sort the files, read the EXIF capture date, drop duplicates, and derive the timeline from the file list. Compute the total duration from the photo count in `calculateMetadata`, not by hand.

**Build a data-driven Remotion composition.** Register it with `<Composition>`, a zod `schema` and `defaultProps`. Load each photo with `staticFile()`, gated by `delayRender` and `continueRender`, so no slide renders blank:

```tsx
const [handle] = useState(() => delayRender("Loading photo"));
<Img src={staticFile(photo.src)} onLoad={() => continueRender(handle)} onError={() => continueRender(handle)} />
```

Without React, the FFmpeg `zoompan` filter gives the same per-photo Ken Burns move.

**Keep the key content in the safe zone.** Frame each shot so it reads as a shareable screenshot, with key content inside the safe zone for the target aspect ratio: 16:9, 9:16 or 1:1. Keep captions clear of the top 12% and the bottom 18%, where platforms overlay their UI.

**Batch the folders.** Render one MP4 per folder with the folder's manifest as props, and check the first one through stills before the rest.

**Verify with stills.** Render the intro (about frame 15), a middle slide mid-Ken-Burns (about frame 200) and the outro (about frame 500) with the real manifest and the shipped props. Check that each photo is the right one, loaded and undistorted, with its caption in the zone and no empty edge from a pan. Read the frame count with `./node_modules/.bin/remotion compositions`, and tile the stills with `"$media/scripts/contact-sheet.sh"` from the bundled kit. Then encode one representative MP4 with `./node_modules/.bin/remotion render Montage out/montage.mp4 --props=montage.json`, check that it plays, and add `--codec=gif` for a README demo.

**Done means** every visible string and photo comes from the input; neighbouring photos move differently, and each motion is seeded by index; one transition is used throughout, with slide changes on beats; mixed shapes are blurred-padded and nothing is stretched; every hold lands on a beat; the theme holds every colour, font and duration; and the outro holds for at least 2 s.

## Turn a data row into a recap

**Read the finished copy aloud as a letter.** Start with the viewer’s supplied name (a placeholder until confirmed). Write every line, including chart labels and the share card, directly to that viewer in second person: “You spent …”, “Your favourite …”. Keep pronouns out of the numeric tween: animate only the value, then hold the exact formatted final number. Use a private test row, not someone’s real listening history, in public examples.

Use this for a personalised recap rendered once per data row, such as a Wrapped-style year in fitness, reading, spending, gaming or sales. One template renders every row. Without a data table or per-record stats, choose a different workflow instead of inventing personal details.

**Let the row drive everything.** Names, numbers, rankings and colours all come from the row. Nothing is hardcoded, and a scene that cannot be filled from the row does not belong. Each scene must read in under two seconds and look right frozen, because the frozen frame is what gets shared.

**Validate one schema.** Describe a row with Zod `z.object` (unique safe ID, name, handle, year, palette, stats with units, ranked entries and share copy). Derive the TypeScript type with `z.infer`. Register `Wrapped` as a 1080×1920 (9:16) Remotion `<Composition>` with this `schema` and valid `defaultProps`. The film is a pure function of the row and frame: swap only props between renders. Validate the entire table and reject bad rows or duplicate IDs before encoding. If length varies, sum the selected scene frames minus transition overlaps in `calculateMetadata` and return `durationInFrames`.

**Shape the recap as a crescendo.** Use five to seven scenes of about 2.5–4 s each: an intro with the name and year, a big-number reveal that counts up, a top-five list ranked from 1 to 5 and staggered in, a superlative or comparison such as a top percentile, an optional time or heatmap scene, then an outro share card held still for at least 2 s, with name, handle, logo and one short CTA.

- Sort the stats by emotional payload and play them smallest first. Never open on the hero number, and hold the climax longest.
- Lead with the viewer's name in the first two seconds, write every line in the second person ("You listened to 412 artists"), and reframe generic labels as personal ones. If a frame would read the same for two users, cut it.
- Design the share card first: repeat the hero stat or personal superlative above the name, handle, logo and CTA. Build toward that poster.

**Count from the frame.** Derive all motion from `useCurrentFrame()`, never timers, `setState`, `setInterval`, `Date.now()` or `Math.random()`. Ease the counter with a damped `spring`, clamp to the exact target at settle, and use `toLocaleString()` with `tabular-nums` so digit widths stay steady. Give each ranked item its own spring with `delay: (rank - 1) * 6` frames, first place first.

**Keep one bold idea per frame.** Use oversized type with a high-contrast per-user accent against a flat colour or gradient. Keep type and key numbers inside the centre 80% of the height, clear of the top 12% and the bottom 18%, where platforms overlay their UI.

**Prove one real row before scaling.**

1. Run `./node_modules/.bin/remotion compositions --props=row.json` to get `durationInFrames` and fps. Identify the counter's settle frame from the scene start and spring length. Run `./node_modules/.bin/remotion still Wrapped out/start.png --props=row.json --frame=0`; repeat for the middle, settle, ranked list and last frame (`durationInFrames - 1`) with separate filenames.
2. Tile equal-height stills in timeline order with the bundled `"$media/scripts/contact-sheet.sh" sheet.png out/*.png` (use zero-padded file names and an otherwise empty output folder). Check fonts, safe zones, all names and numbers, the exact settled value and every rank, label and value against this row.
3. Encode `./node_modules/.bin/remotion render Wrapped out/sample.mp4 --props=row.json`. Play it and check H.264, size and fps using `"$media/scripts/probe-mp4.sh" out/sample.mp4 1080x1920 30` (substitute actual fps) or `ffprobe`. Fix and repeat before batching.

**Batch the rows.** In `render-all.ts`, call `bundle` once for the entry point. For each validated row set `inputProps` to the row, then call `selectComposition({serveUrl, id: 'Wrapped', inputProps})` and pass that composition, URL and the same props to `renderMedia` with `codec: 'h264'` and `outputLocation` set to `out/wrapped-<id>.mp4`. Run `./node_modules/.bin/tsx render-all.ts`. For thousands of jobs, deduplicate identical render props and fan out to workers or Lambda, preserving a file per ID. Deliver the MP4s and project. Optional README GIF: `./node_modules/.bin/remotion render Wrapped out/demo.gif --codec=gif --props=row.json` with a cleared example row.

**Done means** every visible string and number comes from the row; the schema validates before render; the scenes form a crescendo with the biggest stat as the climax; each count-up lands on its exact value; the outro holds still for at least 2 s; and every row passes validation.
