<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Build video in code with Remotion

## Build a React composition and render it to video

**Render gate.** Before encoding, render the shipped props at frames 0, `Math.floor(durationInFrames/2)` and `durationInFrames - 1`. Render a middle frame again out of order. If it differs, remove `Math.random()`, `Date.now()` and timers: derive motion from frame, fps and seeded inputs only. Flag more than about one second of identical frames as a stuck render unless a static hold was explicitly requested. Check that a landed logo still breathes, e.g. through a barely moving paper texture rather than an unstable wordmark.

Use this for MP4, GIF or WebM made from code: templated or data-driven videos (one composition, many outputs from props), motion graphics that must be versioned and rendered in CI, and output that must carry exact numbers or text. For a lightweight web animation, deliver standalone HTML instead.

### Decide the look first

- **Take ground and colour from the subject.** Choose light or dark for this subject, then one accent from the subject or its brand. Do not default to navy or black with a blue, purple or neon accent and a glow.
- **Fill the frame.** Give the subject a box about 80% of frame width and 60 to 70% of its height; labels sit beside it, small. For code, monospace characters are about 0.6 em wide: `fontSize = 0.8 × frameWidth / (0.6 × longestLineChars)`, capped near 72 px at 1080p (a 40-character line at 1920 wide is 64 px). If a still shows more ground than subject, scale up or move the camera in.
- **No chrome, few words.** No step numbers, corner tags, chapter labels or progress bars; the player shows progress. No `YOUR NAME` or lorem text. About six words on screen per beat, set large.
- **Carry motion across cuts.** An element from one beat becomes the start of the next: it shrinks into a corner, or the camera pushes into it. A landed logo keeps moving; more than about one second of identical frames reads as a stuck render.
- **Limit the palette.** Three or four colours across the whole film, one shape handed to each next shot. Tighter craft, not more particles or glow. Never show the model's or tool's name as author unless asked.

### Animate from the frame

- **Derive every value from `useCurrentFrame()`.** Never use `setState`, `requestAnimationFrame` or timers.
- **Clamp every `interpolate`:** `interpolate(frame, [0, 30], [0, 1], {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'})`. Input ranges must strictly increase. Unclamped, values run past their range, so opacity goes above 1 or below 0. Use multi-stop ranges for keyframes and `extrapolate: 'wrap'` for loops.
- **Pick a spring by feel.** Smooth `{damping: 200}`; gentle bounce `{damping: 12, stiffness: 100, mass: 1}`; snappy UI pop `{damping: 20, stiffness: 200, mass: 0.6}`; heavy `{mass: 3, damping: 40, stiffness: 80}`. Use `from`/`to` to remap, `durationInFrames` to fit a window, `delay` to postpone, and `measureSpring` to size a sequence.
- **Schedule with `Sequence` or `Series`.** Inside a sequence, `useCurrentFrame()` starts at 0; use `useVideoConfig().durationInFrames` for absolute timing. Use `layout="none"` for inline text. Crossfade Series segments with a negative `offset` and a fade.

### Register and parameterise

- **Register a `<Composition>`** with `id`, `component`, `durationInFrames`, `fps`, `width`, `height`, a zod `schema` and `defaultProps`. Use `zColor()` for colour fields. Read the duration and fps back with `./node_modules/.bin/remotion compositions` to pick the last frame.

```tsx
<Composition id="Title" component={Title} durationInFrames={150} fps={30} width={1920} height={1080}
  schema={schema} defaultProps={defaults} />
```
- **Derive duration from data** with `calculateMetadata`, for example `durationInFrames: 30 + rows.length * 20`. Never hand-compute it.

### Sync to audio

- **Detect beats offline, never at render time.** Use `guess(audioBuffer)` from `web-audio-beat-detector`: `period = 60 / bpm`, beats at `offset + i × period`. Store the beat times as props.
- **Trim and fade with `<Audio>`:** `startFrom` and `endAt` trim the clip, and a `volume` callback fades it. Audio trimming and fading never touch the picture.

```tsx
<Audio src={staticFile("voice.mp3")} startFrom={30} endAt={300}
  volume={(f) => interpolate(f, [0, 15], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" })} />
```

### Render and verify

- **Commands.** Preview: `./node_modules/.bin/remotion studio`. Render: `./node_modules/.bin/remotion render <Comp> out/x.mp4 --props='{...}'`, or `--props=./data/$ID.json` per record. GIF: `--codec=gif --every-nth-frame=2`. WebM: `--codec=vp8`. Quality: `--crf=18`. Speed and scale: `--concurrency=4 --scale=2`.
- **Batch renders.** Bundle once with `@remotion/bundler`. For each record, call `selectComposition({serveUrl, id, inputProps})` (it resolves `calculateMetadata`), then `renderMedia` with `codec: 'h264'` and `crf: 18`. Reuse `serveUrl`. Verify one representative props set first.
- **Shaders and 3D.** Use `ThreeCanvas` from `@remotion/three`, and drive meshes from the frame. Set a shader's `uTime` to `frame / fps`. On a headless server without a GPU, add `--gl=angle` or `swangle`.
- **Check stills before encoding.** Render frame 0, the middle and `durationInFrames − 1` with the props you ship (`./node_modules/.bin/remotion still`). Using the bundled media kit, tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Render a still inside every beat (at least eight across the film), tile them, and look at the whole sheet. Rebuild any beat where a frame would work as a static slide, most of the still is empty ground, the ground is navy or black with an unrequested neon accent, or consecutive stills differ only in text. Encode the MP4 only when the stills pass.
- **Keep it deterministic.** Use `random('seed' + frame)` from `remotion`, never `Math.random`. Avoid `Date.now()`, `performance.now()` and real timers. Wrap asset loads in `delayRender`/`continueRender`, and load fonts with `staticFile` or `@remotion/google-fonts`, or fonts pop in mid-render.

### Done when

Stills render cleanly at frame 0, the middle and the last frame with no missing asset or font; numbers and text are exact and inside safe areas; the shipped props (not only defaults) render; the zod schema types every prop; the MP4 plays; and the project re-renders with new props or data.
