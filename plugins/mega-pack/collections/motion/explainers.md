<!-- Changed from iart-ai/explainer-video-skills@9daaea4 (MIT) -->
<!-- Changed from iart-ai/data-animation-skills@49b0d47 (MIT) -->
# Explainers, sketches and isometric scenes

## Make a narrated explainer video

**Delivery check.** Distinguish a muted player from a film with no narration track. Muted playback of a narrated film still needs the full timed captions. Inspect each rendered cue: one or two lines, ≤42 characters per line including punctuation and spaces, ≥1 second visible. At 30 fps, frames 12–41 inclusive meet the minimum; frames 12–40 do not. For the no-narration variant remove both cues and the caption bar, reclaim its space, and check that no empty background strip survives.

Use this for a 30–90 second narrated product, how-it-works, onboarding or concept video made from a raw idea or feature. Any request for an N-second explainer is a video, even without the word. For a narrated deck, use the deck section. For one web scene with no voiceover, a standalone HTML file is simpler.

**Decide the story before the pipeline.** Write one core idea, a sentence the viewer can repeat. Cut scope until it fits one line, before any pipeline step. Write the voiceover first and time it, because cutting a sentence costs far less than rebuilding a scene. Make the viewer feel the cost before the mechanism.

- Use this arc, one beat per stage: problem (the pain in the viewer's words), stakes (what it costs), solution (the idea as the fix, in one line), how it works (one to three concrete steps), payoff and CTA (the after-state and one next action).
- Open with a hook of about five seconds, and close on one action held still.
- Pick one analogy from the viewer's world and keep it for visuals and voiceover. If it needs explaining, pick another.

**Time the script.** Budget the runtime as: problem about 20%, solution about 15%, how about 45%, payoff about 20%. Speak at about 2.3 words per second (140 wpm), or about 2.0 for slow technical lines. Estimate each scene as words ÷ 2.3 + 0.4 seconds, and give any scene with no narration at least one second. Storyboard each voiceover line to a visual that shows the line being spoken.

**Let the narration own the clock.** Measure every voiceover clip's real duration and set each scene's length to that duration plus a handle of about 0.4 s, computed in the composition's metadata step. Schedule each reveal against the narration, so a bullet lands on its words. Mount each clip's audio inside its own sequence, so voice and picture cannot drift.

**Give it a film's look, not a template's.** Do not default to a dark navy ground with a neon glow, a small diagram in the centre, a caption and a step number in the corner. Choose a ground that suits the subject, and one accent from the subject or brand. Then:

- Make the subject fill the frame: about 80% of the width and 60–70% of the height. Size type from the frame (for monospace code, about 0.6 em per character, capped at 72 px), and scale up any still that is mostly empty ground. Labels sit beside the subject, small.
- Remove chrome: no step numbers, chapter labels, corner tags or progress bars.
- Keep about six words on screen per beat, set large beside the action.
- Use one stage for the whole film: keep the mechanism's object on screen from first frame to last.
- Carry motion across cuts: an element from one beat becomes the start of the next.
- Pace with the cut rhythm: brisk on the problem, slow on how it works, held on the payoff.

**Check it as a whole.** Rebuild any beat that would work as a static slide, is mostly empty ground, or where consecutive stills differ only in their text. Without narration, the picture carries the explanation, with only the key term or number on screen.

**Build each scene as a function of the frame.** Name the key moments once, in frames, in one event table, and drive every move, clock and sound cue from it. Use no CSS transitions, timers or `requestAnimationFrame`. Keep one type scale, one colour grammar (a colour means one thing), one easing curve, and the same enter and exit across scenes.

**Ship a composition.** Build a Remotion composition with a zod schema and defaultProps. Deliver the MP4 plus the project, so it can be re-rendered. Optionally render a README GIF with `remotion render --codec=gif`.

**Reveal builds quietly.** Fade labels in with a 12–24 px rise over 0.25–0.5 s, staggered 0.15–0.4 s apart. Keep titles and logos static; avoid fly-ins, bounces and typewriter effects, which compete with the voice.

**Caption for muted viewers.** With narration, drive captions from the same timing array as the scene cuts, and write them as an SRT or VTT cue list with timecodes. Keep them to two lines of at most 42 characters, on screen for at least 1.0 s. Check each cue against its neighbour: `start + 1.0 <= end < nextSpokenStart`. If this cannot fit, recut the line or adjust the read and recheck rather than overlapping or flashing text. Without narration, omit the cues and the entire caption bar.

**Keep text legible.** Body text at least 28–32 px at 1080p, titles 56–80 px, contrast at least 4.5:1, and all content inside the centre 90%. Split a scene rather than shrink its type. Keep colours, fonts and spacing in one theme object.

**Verify**

1. Render a still inside every beat, at least eight across the film, and tile them into a contact sheet (use `"$media/scripts/contact-sheet.sh"` for the sheet and `"$media/scripts/probe-mp4.sh"` for the encode). Look at the sheet as a whole.
2. Render the shipped props at frame 0, inside each scene's settled hold, and at the last frame (duration in frames minus 1).
3. At each frame, check that the narration and captions match the visual, and that text is exact, inside the safe area and not clipped.
4. Encode the MP4 with the narration baked in, only after the stills are right, and check that it plays with sound.

**Done means** one message runs through every scene; the voiceover is timed and each scene's length derives from it; each clip's audio is in its own sequence; type, colour and easing hold across scenes; captions are two readable lines (or absent); the end card has one CTA; and nothing renders from timers, `Date.now()` or `Math.random()`.

## Make a narrated deck video

Use this for a narrated deck (a pitch, webinar, course or bullet outline) rebuilt as motion graphics that advance automatically with the voiceover. Rebuild the deck rather than recording a slideshow: the deck is the script, and the video is a new artifact. For a narrated explainer built from a raw idea, use the explainer section.

**Keep one throughline.** State it in one sentence. Each slide makes one claim, and its title is that claim, phrased as a statement rather than a label. Two ideas mean two slides. Cut or appendix any slide that does not advance the throughline.

**Follow the pitch order.** For a pitch, follow the acts in order: problem, insight, solution, proof, ask. Never reveal the solution before the problem has landed. Open with a hook of about five seconds, and close on one CTA slide held still.

**Workflow.**

1. Outline to script: one slide, one idea, and its exact narration line.
2. Record or generate narration, one audio file per slide.
3. Measure each clip and set slide durations.
4. Build slide components with staggered reveals.
5. Sequence the slides with transitions, adding a title card and section dividers.
6. Mount each slide's audio inside its own sequence.
7. Run a legibility and brand pass, then render.

**Let the narration own the clock.** Measure each slide's voiceover and set the slide's length to that duration plus a handle of about 0.4 s. Compute the lengths in `calculateMetadata`, not by hand:

```ts
import { getAudioDurationInSeconds } from "@remotion/media-utils";

const HANDLE = 0.4; // breathing room after the voice ends
// in calculateMetadata, per slide:
const sec = await getAudioDurationInSeconds(slide.audioUrl);
slide.durationInFrames = Math.ceil((sec + HANDLE) * fps);
```

Schedule each slide's reveals against that duration, so bullets land on their words. Mount each slide's audio inside its own sequence, so voice and picture cannot drift.

**Reveal bullets on their words.** Fade each bullet in with a 12–24 px rise over 0.25–0.5 s, staggered 0.15–0.4 s apart, driven by `useCurrentFrame()`. Keep titles, logos and backgrounds static, and avoid fly-ins, spins, bounces and typewriter effects, which compete with the voice.

```tsx
const Bullet: React.FC<{ index: number; children: React.ReactNode }> = ({ index, children }) => {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const STAGGER = 8; // frames between bullets (about 0.27 s at 30 fps)
  const p = spring({ frame: frame - index * STAGGER, fps, config: { damping: 200 }, durationInFrames: 12 });
  return (
    <li style={{ opacity: p, transform: `translateY(${interpolate(p, [0, 1], [18, 0])}px)` }}>
      {children}
    </li>
  );
};
```

**Transition and divide.** Sequence the slides with `<TransitionSeries>` (from `@remotion/transitions`), each slide a `TransitionSeries.Sequence` with its narration-derived length. Use quiet fades between slides for "and also", and reserve a bigger push for section dividers, which mark a new act. A transition borrows frames from both neighbours, so add its length back into the budget when a narration must play in full.

```tsx
<TransitionSeries>
  {slides.map((s, i) => (
    <React.Fragment key={s.id}>
      <TransitionSeries.Sequence durationInFrames={s.durationInFrames}>
        <Slide {...s} />
      </TransitionSeries.Sequence>
      {i < slides.length - 1 && (
        <TransitionSeries.Transition timing={linearTiming({ durationInFrames: 15 })} presentation={fade()} />
      )}
    </React.Fragment>
  ))}
</TransitionSeries>
```

A divider is its own short beat: a large section word or number, its title, a hold of 1.5–2 s, and a clearer transition either side.

**Keep text legible in one theme.** Use video sizes: body at least 28–32 px at 1080p, titles 56–80 px, contrast at least 4.5:1, and all content inside the centre 90%. Split a slide rather than shrink its type. Keep colours, fonts, logo and spacing in one theme object:

```ts
export const theme = {
  bg: "#0B0B12", fg: "#F5F5F7", accent: "#6C5CE7",
  font: "Inter, system-ui, sans-serif", titlePx: 72, bodyPx: 30, maxWidthPct: 90,
} as const;
```

**Build as a function of the frame.** Register the deck as a Composition with a zod `schema` and `defaultProps`. Name the key moments once, in frames, in one event table, and drive every move from it. Use no CSS transitions, timers, `requestAnimationFrame`, `Date.now()` or `Math.random()`.

**Verify**

1. Render stills with the shipped props (not only `defaultProps`): one inside each slide's settled hold, not on a transition frame, and the last frame (duration in frames minus 1). Use `./node_modules/.bin/remotion compositions` to read the duration and fps.

```bash
./node_modules/.bin/remotion still Deck out/f-mid.png --frame=240 --props='{"slides":[...]}'
./node_modules/.bin/remotion still Deck out/f-end.png --frame=899 --props='{"slides":[...]}'
```

2. Tile the stills into one sheet with `"$media/scripts/contact-sheet.sh"` from the bundled kit. Check at each frame that the slide text is exact, the narration line matches the visual, and nothing is clipped or outside the centre 90%.
3. For a batch of decks, verify one representative deck via stills before rendering every variant.
4. Encode only after the stills are right: `./node_modules/.bin/remotion render Deck out/deck.mp4 --props=...`, then assert the encode with `"$media/scripts/probe-mp4.sh"` and check that it plays with sound. For a README demo, `./node_modules/.bin/remotion render Deck out/demo.gif --codec=gif`.

**Before you finish**

- Each slide's length derives from its narration, and the throughline runs through every slide.
- Bullets reveal on their words; the pitch acts run in order.
- The type, colour and easing system holds across slides.
- The shipped props render correctly, and the MP4 plays with narration.
- Nothing renders from timers, `Date.now()` or `Math.random()`.

## Animate a diagram or chart in one HTML file

Use this for an architecture, flow or sequence diagram that builds one step at a time, for an animated chart (bars grow, lines draw on, numbers count up), and for data flowing along a connector. The deliverable is one standalone HTML file that opens in a browser, with no build step. For a narrated export with baked voiceover, port the same animation into a frame-driven composition and verify it with stills, as the narrated explainer section describes.

**Reveal in order: nodes, then edges, then labels.** Keep colour meanings fixed. Hold each step 0.5–1.5 s for reading or narration. Over 0.3 s bring the active element to full opacity and fade the other visible elements to about 0.35. Never expose future steps.

On a single GSAP timeline stagger inline SVG groups by about 0.35 s. Fade nodes in from scale 0.8 to 1 with `transform-origin: center`, `transform-box: fill-box` and `back.out(1.5)`. Once both endpoints are visible, draw each connector: set `pathLength="1"`, dash array and offset to 1; tween `stroke-dashoffset` to 0 over 0.4–0.7 s with an ease-in-out. Stagger labels last.

**Show flow.** On a separate unnormalised path, loop the dash offset linearly by the pattern sum (e.g. 0 to −16 for `8 8`). Use CSS `offset-path` and animate `offset-distance` from 0 to 100% for a travelling dot without JS. Turn both loops off under reduced motion.

**Animate charts.**

- Ease bars out from `scaleY(0)` to `scaleY(1)` at the baseline (`transform-origin: bottom`), staggering starts by about 0.06 s.
- Measure an unnormalised series path with `path.getTotalLength()`. Set its dash array and offset to that length. After layout transition `stroke-dashoffset` to 0 over 0.8–1.2 s with `ease-in-out`.
- For a standalone counter, use `requestAnimationFrame` to sample elapsed time. Clamp `t = elapsed / duration` to [0, 1], interpolate by `1 - (1 - t) ** 3` (easeOutCubic) and format via `Intl.NumberFormat` at the data's precision. End on the exact target. In a larger piece sample the same function from the master playhead.
- Pace the chart to its data: dwell on the long step, then speed up as the steps shorten.

**Pick the build tool by job.**

- Inline SVG with GSAP or CSS: bespoke diagrams, with full control on the web.
- Framer Motion: React reveals with `variants` and `staggerChildren`, paired with Visx or Recharts.
- D3: data-bound charts, with transitions for grow and draw and a tween for the count-up.
- Mermaid or Excalidraw: author the structure fast, render it to SVG, then animate the SVG.
- Video instead of web: build a frame-driven Remotion composition and verify the reveal and final values with `./node_modules/.bin/remotion still Diagram out/check.png --frame=30`, varying the frame.

**Build the file.** Inline the SVG and one driver script; inline reviewed local builds of any required libraries; do not fetch remote code. Use one master timeline. For `?t=N` (including zero), freeze at N seconds with `tl.pause(); tl.seek(N)`. For SVG SMIL use `svg.pauseAnimations(); svg.setCurrentTime(N)`. For CSS keyframes stagger with delays and pause/seek the equivalent JS timeline, including any loops. After fonts and the selected frame are ready, set `window.__ready = true` and log the duration in seconds (`console.log(tl.duration())` for GSAP). Under `prefers-reduced-motion: reduce`, show the finished diagram without loops.

**Verify**

1. Open the file at `?t=0`, at half the duration and at the end (read the duration from the console).
2. Capture the frozen start, midpoint and end. Read `runtime/media.md`; use reviewed local libraries and fonts, never a CDN or a tool download. Inspect the page and scripts first. In a fresh output folder run the offline Playwright helper `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" diagram.html 0 1.5 3` (adjust the times to the duration). It waits for `window.__ready = true` and fonts. Compare the headless screenshots with `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.5.png frame-3.png`, substituting your actual filenames. If local tooling is absent, report the skipped check.
3. Check that the reveal appears in order with each step present at its frame, that every connector lands on the right nodes, and that count-ups show the exact values.
4. Check for console errors, missing local assets, a flash before fonts load, clipped labels and off-canvas nodes. Play through joins and loop seams to catch stutters.
5. Check that reduced motion shows the finished diagram without looping motion.

**Done means** the file opens with no console errors and no missing assets; nodes reveal, then edges, then labels, with the active element highlighted and the rest dimmed; each step holds for its narration; flowing connectors and charts follow the rules above; the timeline is seekable; and reduced motion shows the finished piece.

## Draw a whiteboard scribe in one HTML file

Use this for a VideoScribe-style scribe piece, where a hand draws art and handwriting onto a board while narration explains; for a logo or sketch drawn live; and for handwriting that writes itself in. The deliverable is one standalone HTML file that opens in a browser, with no build step. For a narrated export with baked voiceover, port the same draw-on into a Remotion composition, driving `strokeDashoffset` and the hand transform from `useCurrentFrame()` and `fps`, and verify it with stills as the explainer section describes.

**Draw a stroke.** Animate `stroke-dashoffset` from the path's full length to 0, so the stroke appears from start to end. Set `pathLength="1"` on each path, so one progress value from 0 to 1 draws any path. Use `linear` or a very gentle ease, because `ease-in-out` makes the marker lurch on long strokes. GSAP's DrawSVGPlugin does the same draw-on, and MotionPathPlugin moves the hand along a path, as alternatives to a hand-written loop.

**Keep the marker hand on the tip.** At each frame, sample the path at the progress that drives the dash (`getPointAtLength(len × k)`), and place the hand so its nib, not its corner, lands on that point. Measure the nib offset once and reuse it. Use one hand asset for the whole piece. Mirror it with `scaleX(-1)` only for a left hand. Give it a faint shadow, and drop the shadow during holds when the hand is off the board.

**Stagger and hop.** Within one multi-stroke drawing, stagger the strokes and hop the hand to each new stroke's start. Lift the hand between separate elements (fade out, then jump), so it never slides across blank board or idles over a finished one.

**Author the art for drawing.**

- Use single, open strokes in the order a hand would draw them, kept in document order and animated in that order. Filled compound shapes have no stroke to animate, so convert fills to centre-line strokes. For colour regions, draw the outline first, then grow the fill behind it.
- Break a line only where a real pen would lift, and keep long continuous lines.
- For handwriting, use a stroke font, convert the glyphs to paths and draw them in reading order. Or mask the word and sweep a reveal left to right, with the hand riding the mask edge.
- Lay out a storyboard first: one beat per drawing, in the order of the script.

**Sequence in narration order.** One drawing is one beat of the voiceover. Draw one element at a time, because one hand can follow only one tip. Set each drawing's total draw time to the length of the line it illustrates (about 2.3 words per second) plus a short hold, so a label finishes drawing as its word is spoken. Slow the hand for emphasis lines and speed the minor connective strokes. Hold 0.4–1.0 s after each element lands.

**Clear the board.** Between sections, use one consistent grammar: a `clip-path` wipe in a fixed direction (left to right), a reverse draw-on with the hand following backward, or a cross-fade into the next group's draw-on.

**Build the file.** Put the inline SVG, the hand asset (inline or as a data URI) and one inline driver script in one file. Run everything on one master timeline, so `strokeDashoffset` and the hand position share one progress value. Add a seek harness: `?t=N` pauses and seeks to N seconds, and sets a ready flag for the headless browser. Under reduced motion, show the completed board with every stroke drawn and the hand hidden.

**Verify**

1. Open the file at `?t=0`, at half the duration and at the end (read `tl.duration()` from the console). Include at least one time in the middle of a stroke, where the hand-on-tip illusion is proven or broken.
2. Capture the frozen start, midpoint and end. Read `runtime/media.md`; use reviewed local libraries and fonts, never a CDN or a tool download. Inspect the page and scripts first. In a fresh output folder run the offline Playwright helper `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scribe.html 0 1.5 3` (adjust the times to the duration). It waits for `window.__ready = true` and fonts. Compare the headless screenshots with `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.5.png frame-3.png`, substituting your actual filenames. If local tooling is absent, report the skipped check.
3. Inspect each still: the nib sits on the leading tip, the path stops at the tip, every stroke is complete at the end, draw order is right, fills follow their outlines, and nothing is clipped, floating or out of order.
4. Adjust the nib offset, stroke order and durations, then re-screenshot until each frozen frame looks like a hand mid-draw.

**Done means** every stroke is one open path in draw order, and nothing pops in fully formed; the nib stays on the tip; the hand lifts between elements and never idles over the board; elements draw in narration order, one at a time; the timeline is seekable; and reduced motion shows the completed board.

## Build an isometric scene that assembles bottom-up

Use this for a 2.5D isometric scene in an explainer, product UI or "how it works" infographic: stacked layers or floors, a tower of layers that builds from the bottom, extruded blocks, an exploded-view diagram, or a static isometric illustration that needs gentle life. The deliverable is one standalone HTML file with no build step. Use a bundler only if one file cannot carry it.

**Get the projection right first, and never mix conventions.**

- True isometric: the three axes are 120° apart, and the ground axes sit at ±30° from horizontal on screen. Use this for CSS or Three.js.
- 2:1 dimetric (pixel-art style): tiles are 2 units wide for every 1 tall, so the axes sit at about 26.57°. Use this for tile or sprite scenes.

Use CSS 3D for a few blocks or text-bearing layers, inline SVG polygons for many small blocks, and 2:1 tiles for game maps. Give the CSS scene and plane `transform-style: preserve-3d`. For a 2:1 plane use `rotateX(60deg) rotateZ(45deg)`; its projected slope is cos(60°) = 0.5. For true ±30° use `rotateX(54.7356deg) rotateZ(45deg)` instead. Lift children with `translateZ`. For 2:1 tiles placed by code, map column and row to screen with `x = (col − row) × TILE/2` and `y = (col + row) × TILE/4`.

**Keep perspective off.** Iso is a parallel projection, so distant objects must not shrink. Even a small perspective reads as a tilted card. Never fake height by scaling; lift along Z instead.

**Shade every block from one fixed light.** Top face lightest, left face mid-tone, right face darkest. This is the single most important trick for believable depth. In SVG, draw the top rhombus and the two side parallelograms and fill them light, mid and dark.

**Build the structure.**

- Stacked floors: set `--z` per layer (e.g. `0px`, `40px`, `80px`) and apply `translateZ(var(--z))`. Stagger the reveal bottom-up by physical height, not DOM order.
- Exploded view: add `layerIndex × --gap` to each seated Z height. Tween the shared `--gap` to zero to assemble; reverse to pull the stack apart.
- Floor grid: draw two sets of parallel lines in flat SVG, place it on the plane and reveal the lines with `stroke-dashoffset`.

**Motion rules**

- Layer reveal: fade in and lift from below, back-out ease, stagger about 0.12 s.
- Explode or assemble: power-3 in-out over 0.7–1 s.
- Camera drift: loop a tiny back-and-forth move of a few degrees or pixels over 6–12 s with `sine.inOut`. Large moves expose the flat plane.
- Parallax: ease pointer or scroll displacement with `power2.out`, multiplying by each layer's relative depth so the base barely moves.
- Hover lift: add `translateZ(12px)` and a soft shadow over 0.25 s with `power2.out`.
- Keep the light direction fixed for the whole scene.

**Three.js for true 3D.** Use it when blocks must occlude correctly, cast shadows or rotate. Use an `OrthographicCamera` (a perspective camera is not iso). With equal camera position components (for example 10, 10, 10), the view is the classic 30° iso angle.

**Deliver a seekable scene.** For video, use a frame-driven Remotion composition instead and check representative frames with `./node_modules/.bin/remotion still Stack out/mid.png --frame=45`. For web, keep markup, styles and one driver script in the HTML. Drive everything from one GSAP timeline or one Three.js progress value. Log the build duration. For `?t=N`, including zero, suspend interaction and drift, pause and seek the timeline to N seconds (Three.js: clamp N / duration and render once). Set `window.__ready = true` after drawing. Without a time parameter, play normally. For reduced motion show the assembled scene without loops or parallax.

**Verify the projection, not just the animation.** Check for console errors and failed local assets. Freeze the start, midpoint and end. Read `runtime/media.md`; use reviewed local libraries and fonts, never a CDN or a tool download. Inspect the page and scripts first. In a fresh output folder run the offline Playwright helper `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" iso.html 0 1.5 3` (adjust the times to the duration). It waits for `window.__ready = true` and fonts. Compare the headless screenshots with `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.5.png frame-3.png`, substituting your actual filenames. If local tooling is absent, report the skipped check.

1. Axes: ground lines run at the intended angle (±30° true iso, or about 26.57° for 2:1); verticals stay vertical; nothing shrinks like perspective.
2. Depth: layers stack in the right Z order; blocks occlude correctly; per-face shading reads as volume; no z-fighting (flickering coincident faces) and no back block punching through a front one.
3. Build: at mid-frame the stack is partway assembled in physical order; at the end every layer sits exactly in place, with no tween left in motion.
4. Artifacts: clipped or skewed text on faces, off-canvas blocks, text before fonts load, jagged grid seams.
5. Fix projection, shading or Z-order faults and recapture the same `?t` values until the scene reads as solid throughout.

**Done means** the axes are correct; every block is shaded consistently; depth and Z order are right with no flicker; the build seats every layer exactly; the camera drift is small and slow; and with reduced motion enabled the final assembled scene shows with no looping drift.
