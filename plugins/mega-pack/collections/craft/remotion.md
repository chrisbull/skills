<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Build video in code with Remotion

## Build a React composition and render it to video

**Render gate.** Before encoding, render the shipped props at frames 0, `Math.floor(durationInFrames/2)` and `durationInFrames - 1`. Render a middle frame again out of order. If it differs, remove `Math.random()`, `Date.now()` and timers: derive motion from frame, fps and seeded inputs only. Flag more than about one second of identical frames as a stuck render unless a static hold was explicitly requested. After a logo lands, keep the mark itself moving: for example, ease the camera from 100% to 102% across the remaining frames with the entire lockup in view. Moving only the background can mask a frozen logo; check the subject as well as the frame.

Use this for MP4, GIF or WebM made from code: templated or data-driven videos (one composition, many outputs from props), motion graphics that must be versioned and rendered in CI, and output that must carry exact numbers or text. For a lightweight web animation, deliver standalone HTML instead.

### Decide the look first

- **Take ground and colour from the subject.** Choose light or dark for this subject, then one accent from the subject or its brand. Do not default to navy or black with a blue, purple or neon accent and a glow.
- **Fill the frame.** Give the subject a box about 80% of frame width and 60 to 70% of its height; labels sit beside it, small. For code, monospace characters are about 0.6 em wide: `fontSize = 0.8 × frameWidth / (0.6 × longestLineChars)`, capped near 72 px at 1080p (a 40-character line at 1920 wide is 64 px). If a still shows more ground than subject, scale up or move the camera in.
- **No chrome, few words.** No step numbers, corner tags, chapter labels or progress bars; the player shows progress. No `YOUR NAME` or lorem text. About six words on screen per beat, set large.
- **Carry motion across cuts.** An element from one beat becomes the start of the next: it shrinks into a corner, or the camera pushes into it. A landed logo keeps moving; more than about one second of identical frames reads as a stuck render.
- **Limit the palette.** Three or four colours across the whole film, one shape handed to each next shot. Tighter craft, not more particles or glow. Never show the model's or tool's name as author unless asked.

### Animate from the frame

- **Derive every value from `useCurrentFrame()`.** Never use `setState`, `requestAnimationFrame` or timers.
- **Clamp every `interpolate`:** `interpolate(frame, [0, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})`. Input ranges must strictly increase. Unclamped, values run past their range, so opacity goes above 1 or below 0. Use multi-stop ranges for keyframes. For a loop of `period` positive whole frames, sample `frame % period` on a nonnegative timeline and verify the seam from `period - 1` to zero.
- **Pick a spring by feel.** Smooth `{damping: 200}`; gentle bounce `{damping: 12, stiffness: 100, mass: 1}`; snappy UI pop `{damping: 20, stiffness: 200, mass: 0.6}`; heavy `{mass: 3, damping: 40, stiffness: 80}`. Use `from`/`to` to remap, `durationInFrames` to fit a window, `delay` to postpone, and `measureSpring` to size a sequence.
- **Schedule with `Sequence` or `Series`.** `useCurrentFrame()` inside a sequence is relative to its start. For a continuous camera or shared clock, call it at the top of the composition and pass `absoluteFrame` down. A sequence starting at 45 sees local frame 5 at composition frame 50. `useVideoConfig().durationInFrames` is a length, not a clock, and can reflect an enclosing sequence. Use `layout="none"` for inline text. Crossfade Series segments with a negative `offset` and a fade.

### Register and parameterise

- **Register a `<Composition>`** with `id`, `component`, `durationInFrames`, `fps`, `width`, `height`, a zod `schema` and `defaultProps`. Use `zColor()` for colour fields. Read the duration and fps back with `./node_modules/.bin/remotion compositions` to pick the last frame.

For one film per data row, pass **one validated record** as `inputProps`. The batch size determines how many files to write, not how long any one file should play. In this 30 fps example, `schema` validates a nonempty display name, the exact formatted figure as a string, and an `accent` via `zColor()`. Use the actual displayed strings to budget reading time: a one-second entrance, at least two seconds of reading at about 12 characters per second, then a half-second exit. Share `framesFor` with the component so the exit starts at `framesFor(props) - 15`.

```tsx
const framesFor = ({name, figure}: {name: string; figure: string}) => {
  const chars = Array.from(`${name} ${figure}`).length;
  return 30 + Math.max(60, Math.ceil(chars * 30 / 12)) + 15;
};

// Inside the registration component, with validated defaults:
<Composition id="Title" component={Title} fps={30} width={1080} height={1080}
  schema={schema} defaultProps={defaults} durationInFrames={framesFor(defaults)}
  calculateMetadata={({props}) => ({durationInFrames: framesFor(props)})} />
```

A 12-character display gets 105 frames; 36 characters get 135. Check both through `selectComposition` before the batch. Calibrate reading speed for the language, check actual typeset widths, and preserve exact source values, including zeroes. Reject duplicate output IDs and never use a raw display name for a path.

### One approved row through the renderer

Use only an already reviewed, local project and compatible installed packages. Confirm the host's offline browser and encoder are present; don't install or fetch missing tools, remote fonts or data. Validate **before** rendering, e.g. `z.object({name:z.string().trim().min(1), figure:z.string().min(1), accent:zColor()})` with `zColor` from `@remotion/zod-types`. Keep the figure as supplied, not reformatted via a float. Build once with the project's `bundle({entryPoint})`, reuse its `serveUrl`, and pass the local `@remotion/renderer` namespace as `api`. Use a new private, empty output directory as the working directory and reserve unique, non-user-derived IDs before any writes.

```js
async function renderRow(api, serveUrl, inputProps, id, approved) {
  if (!/^[a-z][a-z0-9_-]{0,47}$/.test(id) || typeof id !== 'string') throw Error('Invalid output id');
  const common = {serveUrl, inputProps};
  const composition = await api.selectComposition({...common, id: 'Title'});
  const n = composition.durationInFrames;
  if (!Number.isSafeInteger(n) || n < 1) throw Error('Invalid duration');
  const job = {...common, composition, overwrite: false};
  if (approved !== true) {
    for (const frame of new Set([0, Math.floor(n/2), n-1])) {
      await api.renderStill({...job, frame, imageFormat:'png', output:`${id}-${frame}.png`});
    }
    return;
  }
  await api.renderMedia({...job, codec:'h264', crf:18, outputLocation:`${id}.mp4`});
}
```

First call with `false` for the real shortest, longest and most awkward records. Inspect those stills **and** the beat sheet below. Only after that review call with `true` for the unchanged approved build and inputs. The boolean records the caller's review; it does not perform one. Never reuse an approval after changing the typeface, timing, data or composition. Abort on a rejected render and identify the row, not a partial file as delivered.

### Sync to audio

- Use supplied cue times or measure authorized material offline. Store times as props; for a fixed grid, compute `Math.round((offset + i * 60 / bpm) * fps)` for each marker separately. Compare against `absoluteFrame` for a one-frame trigger. For a sustained pulse derive the envelope from frames since that marker. Do not trigger side effects from a render, and don't use wall-clock audio analysis.
- Place the audio in its own Sequence. Trim source frames using the API in the installed version (`trimBefore`/`trimAfter` or older `startFrom`/`endAt`), not a timeline offset. For a voice starting on frame 45 with one second of unwanted lead at 30 fps, mount the sequence at 45 and trim 30 source frames. Drive a fade from the sequence-local frame to avoid a mismatch between media time and timeline time. Check frame 44, 45 and the last audible frame with the intended picture.
- For two 60-frame shots and a 12-frame dissolve, set the second `Series.Sequence` to `offset={-12}`. It begins at frame 48; total length is 108. With the first layer opaque, interpolate the incoming opacity over local `[0,11]` with both extrapolations clamped. Check frames 47, 48, 59 and 60. For a moving element, add `easing: Easing.out(Easing.cubic)` to the interpolation rather than a CSS animation.

### Render and verify

- **Commands.** Preview: `./node_modules/.bin/remotion studio`. Render: `./node_modules/.bin/remotion render <Comp> out/x.mp4 --props='{...}'`, or `--props=./data/$ID.json` per record. GIF: `--codec=gif --every-nth-frame=2`. WebM: `--codec=vp8`. Quality: `--crf=18`. Speed and scale: `--concurrency=4 --scale=2`.
- **Batch renders.** Bundle once with `@remotion/bundler`. For each record, call `selectComposition({serveUrl, id, inputProps})` (it resolves `calculateMetadata`), then `renderMedia` with `codec: 'h264'` and `crf: 18`. Reuse `serveUrl`. Verify one representative props set first.
- **Shaders and 3D.** Use `ThreeCanvas` from `@remotion/three` at the actual composition width and height. For one turn in three seconds use `rotation={[0, 2*Math.PI*frame/(3*fps), 0]}` on the mesh. Bind a full-screen quad's shader `uTime` to `frame / fps`. Use the root frame if it must continue across a Sequence boundary. Never increment a persistent rotation or uniform in a render loop. Check the same frame twice with a seek between renders. If headless WebGL fails, check the installed renderer's supported backends and compare `--gl=angle` or `--gl=swangle` where available; don't assume either guarantees software support.
- **Check stills before encoding.** Render frame 0, the middle and `durationInFrames − 1` with the props you ship (`./node_modules/.bin/remotion still`). Using the bundled media kit, tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Render a still inside every beat (at least eight across the film), tile them, and look at the whole sheet. Rebuild any beat where a frame would work as a static slide, most of the still is empty ground, the ground is navy or black with an unrequested neon accent, or consecutive stills differ only in text. Encode the MP4 only when the stills pass.
- **Keep it deterministic.** Use `random('dot-' + index)` from `remotion` for stable initial positions; include the frame in the seed only for intentional noise. Avoid wall clocks, timers and network requests. Load approved local font files from `staticFile`, wait for the exact faces and weights and reject failures. Pair `delayRender` with `continueRender` on success and `cancelRender` on error; don't release the gate with a fallback font.
- **Verify the derivative.** From a fresh directory, for a square 30 fps output run `"$media/scripts/probe-mp4.sh" final.mp4 1080x1080 30` after reading `runtime/media.md`. Compare codec, decoded frame count and actual duration against metadata. The probe warns on a non-H.264 codec and checks an approximate rate, not frame-accurate sync. Confirm the delivered file plays at size and the first/last frames match the approved stills. For editable delivery include the entry point, lockfile, local asset rights, schema, real props for the example, reviewed render command and QC sheet.

### Done when

Stills render cleanly at frame 0, the middle and the last frame with no missing asset or font; numbers and text are exact and inside safe areas; the shipped props (not only defaults) render; the zod schema types every prop; the MP4 plays; and the project re-renders with new props or data.
