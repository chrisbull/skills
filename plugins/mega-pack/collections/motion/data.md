<!-- Changed from iart-ai/data-animation-skills@49b0d47 (MIT) -->
<!-- Changed from iart-ai/ecommerce-video-skills@18bdc66 (MIT) -->
<!-- Changed from iart-ai/explainer-video-skills@9daaea4 (MIT) -->
# Data, infographics and recaps

## Animate numbers as a chart or an infographic

Use this when the subject of a short film is a set of figures: a bar-chart race or ranking over time, an animated line or area reveal, a counter, a composed infographic (three to five stats with icons and connectors, in 30–90 s), or one chart design rendered across many datasets. If the chart is the content, make the chart the film. If the content is an arrangement of stats, compose a designed infographic and place the chart in it as one block.

**Choose a look that suits the data.** Do not default to a dark navy ground with a neon glow, a dashboard of small identical bars under a glowing number, or a chart that stops changing once the bars fill. Pick a ground and one accent from the subject or its brand. Let the chart fill most of the frame, with small labels beside it. The shape of the data decides the chart: a speed-up is a staircase or a curve bending upward, a share is a whole being split, and a race is bars changing places. Choose the shape that shows the point without a label.

**Frame drives every value.** Compute each displayed value from the frame number. Never use wall-clock time or a library's own animation loop, because a rendered frame must come out the same every time. In Remotion, turn off third-party chart animation (`animation: false` in Chart.js, no D3 `.transition()`). D3 scales and shapes (`scaleLinear`, `scaleBand`, `line()`) are fine.

**Map data to pixels in three layers.** A value scale (`scaleLinear` or `scaleBand`) turns data units into pixels. Frame interpolation (`interpolate` or `spring`) turns the frame into eased progress from 0 to 1. A display step rounds the value and formats it with `Intl.NumberFormat`.

**Ease the value, not only the opacity.** Use an ease-out cubic for count-ups and bars growing in, so they settle on a number. Use a spring for rank changes, so an overtaking bar has weight. Do not interpolate a number a viewer reads linearly, except a steady time axis such as a clock or a year counter.

**Format counters exactly.** Round before formatting, so no one sees `1287.4013`. Use `Intl.NumberFormat`, with currency or percent styles where needed. Set `font-variant-numeric: tabular-nums` and a fixed line height, so the digits keep their width as they count.

**Draw the shapes.** Grow bars from the baseline with `scaleY` from 0 to 1, staggered by about 0.06 s. Draw a whole line series in as one stroke: set the dash array and offset to the path length, then ease the offset to 0 over 0.8–1.2 s. Draw connectors with the same offset technique over about 18 frames.

**Run a bar-chart race from interpolated rows.** Real data is sparse, so interpolate between each pair of rows. At each frame, compute every item's interpolated value, sort the items by it to get the rank, and derive each bar's vertical position from that rank, so an overtake glides rather than jumps. Give each item a stable key, and show a moving date or year label.

**Reveal a composed infographic in hierarchy order.** Lay out the still first: every icon, number and label in its final place. Animation only sets when each appears. Reveal in importance order: title first, alone, with a fade and slight rise; then each icon, which pops with a low-damping spring that overshoots; then its key number, counting up with an ease-out over about 30 frames; then its label, which settles without drama; then the connector to the next item, drawn in the gap before that item. Cascade siblings on a stagger of 6–10 frames, with one enter curve. Never count two numbers at once.

**Pace by budget.**

| Beat | Budget |
|---|---|
| Chart intro frame | Hold 1–1.5 s, so the viewer reads the axes and units |
| Each data row in a race | 0.3–0.6 s |
| A highlighted moment (crossover, record, inflection) | Add 0.5–1 s |
| Infographic title | 0.8–1.2 s |
| Infographic item (pop, count, label) | 1.2–2.0 s |
| Final composed hold | 2–3 s, with nothing competing |

Reveal one series or one item at a time, because viewers can track only one moving thing at once.

**Label once and let the labels move.** Show a value label on each bar or point that moves with its value, a time indicator, and the units once. Add a callout only at the moment it matters, such as a crossover or a peak, and let it fade after.

**Batch from one template.** Make the dataset an input prop and hardcode nothing. Keep colours, fonts and layout in one theme object. Parse and validate each CSV or JSON row into typed props before rendering. Render one video per file, and check that the duration is computed from the row count.

**Verify with stills before encoding.** The film carries exact numbers, so a wrong digit is not forgivable, while a one-pixel layout slip is.

1. Render stills with the shipped props: the start, the middle and the last frame (duration in frames minus 1). For an infographic, the final hold must look intentional, not caught mid-cascade.
2. Check fidelity: axis and value labels, years or dates, ranks, icons, connector targets and units are exact, and rounding and tabular figures work. Check artifacts: bars overflowing, labels off-canvas, content outside the safe area, a missing font, or a column mapped to the wrong series.
3. For a batch, verify one representative dataset through stills before rendering all the files.
4. Encode only after the stills are right, and check that the MP4 plays.

**Done means** every value is a function of the frame number; numbers are rounded, formatted and tabular; race bars have stable keys and glide through interpolated ranks; the infographic follows its hierarchy with one number moving at a time and a settled final hold; labels are set once and move with their values; and one template renders every row in the folder.

## Turn a folder of photos or a data row into one recap

Use this for a photo-folder montage with music (memories, a trip, a year in review), or for a personalised recap rendered once per data row (a Wrapped-style year in fitness, reading, spending, gaming or sales). One template renders every item. If there are no per-item photos or data, use another section.

**Let the input drive everything.** Count, order, captions, durations, names, numbers and colours all come from the photos or the row. Nothing is hardcoded. A scene that cannot be filled from an item does not belong. Build for the screenshot: each scene must read in under two seconds and look right frozen, because the frozen frame is what gets shared.

**Give each photo its own motion.** The rule that stops a slideshow looking amateur is that no two slides move the same way.

- Vary the direction, the zoom and the start scale per photo. Seed the choice by the photo's index, so renders repeat exactly. Do not use `Math.random()`.
- Zoom from 1.0 to about 1.12, or back out. Beyond about 1.15 it looks like a crash zoom.
- Pan left, right, up, down or diagonally, by seed. Use a sine in-out ease, and set the transform origin toward the subject.
- Start the scale at 1.05 or more, so a pan never exposes an empty edge. Animate scale and translate together, never width or height.

**Pick one transition.** A crossfade of 0.4–0.6 s is the safe default, and a soft push suits travel. Overlap outgoing and incoming slides, and cut hard only on a beat.

**Pace the slides to the music.** Lock the track first. Detect the beats once, offline, and bake them into props; never analyse audio frame by frame. Hold each photo for a musical unit, usually every second or fourth beat. Without audio analysis, use a fixed BPM grid.

**Handle mixed shapes without stretching.** Use a blurred pad by default: the sharp photo fits inside the frame, over a blurred, scaled copy of itself that fills the bars. Use cover for photos that roughly match the frame, and contain (letterbox) when every pixel matters, such as documents or art. Never stretch.

**Caption and bookend.** Read captions and dates from the filename, EXIF or a sidecar file. Keep them in a fixed lower-third zone, fading in about 0.3 s after the slide settles and out before it leaves. Open with an intro card (title and date range, held 1.5–2 s) and close with an outro card (a closing line or a CTA, held 2–3 s), so the video ends on intent.

**Build the manifest.** Natural-sort the files, read the EXIF capture date, drop duplicates, and derive the timeline from the file list. Compute the total duration from the item count, not by hand.

**Shape the recap as a crescendo.** Use five to seven scenes of about 2.5–4 s each: an intro with the name and year, a big-number reveal that counts up, a top-X list ranked from 1 to 5 and staggered in, a superlative or comparison (such as a top percentile), an optional time or heatmap scene, then an outro share card held still for at least 2 s, with name, handle, logo and one short CTA.

- Sort the stats by emotional payload and play them smallest first. Never open on the hero number, and hold the climax longest.
- Lead with the viewer's name in the first two seconds, write every line in the second person ("You listened to 412 artists"), and reframe generic labels as personal ones. If a frame would read the same for two users, cut it.
- Decide the share frame first, and build toward it.

**Validate one schema.** Define a typed schema for one row and make the whole video a pure function of it. Validate every row before rendering, and let a bad row fail. Use a 9:16 vertical frame at 1080×1920.

**Count from the frame.** Drive each count-up from the frame number, not from state or an interval. Use a spring that settles without overshoot, format with the locale's separators and tabular figures, and stagger top-X items with rank 1 first.

**Keep the key content in the safe zone.** Keep type and key numbers inside the centre 80% of the height, clear of the top 12% and the bottom 18%, where platforms overlay their UI. Use one bold idea per frame, oversized type, and one high-contrast accent, with the per-item accent colour making each share personal.

**Batch the items.** Render each item to its own MP4, passing the item as the input props and naming the file by its ID. For very large sets, fan out across machines and de-duplicate identical prop sets.

**Verify with stills.**

1. For photos, render the intro (about frame 15), a middle slide mid-Ken-Burns (about frame 200) and the outro (about frame 500), with the real manifest. Check that each photo is the right one, loaded, undistorted, with its caption in the zone and no empty edge from a pan.
2. For a recap, render the start, the middle and the last frame for one representative row. Check that every number and name is exact, that the big-number reveal lands on the real value at its settle frame, that the top-X ranks and values match the row, and that the key content sits inside the centre 80%.
3. Encode one representative MP4 and check that it plays before batching the rest.

**Done means** every visible string and photo comes from the input; no two photos move alike, and each motion is seeded by index; one transition is used throughout, with slide changes on beats; mixed shapes are blurred-padded and nothing is stretched; each count-up lands on its exact value; scenes form a crescendo with the biggest stat as the climax; the outro holds still for at least 2 s; and every row passed validation before rendering.
