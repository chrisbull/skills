# Export a seekable HTML animation to MP4

This is a separate path from the script-free page and slide tools. It **executes JavaScript**. Use only a self-contained local page you have inspected and trust, with original or authorized assets. Offline mode and request blocking are not a sandbox. Do not run arbitrary downloads, point it at a website or set the trust flag globally.

Use existing trusted Node.js 22+, Playwright or Playwright Core, and Chrome or Playwright Chromium. MP4 export additionally requires FFmpeg with `libx264` and ffprobe. No install, server, account or API key is needed. If a dependency is missing, stop and report it. `VISUAL` is this directory; `PLAYWRIGHT` is the absolute directory of the **trusted installed package** ending in `playwright` or `playwright-core`, not a script or a browser executable.

## Inspect a two-scene cut

Review [the six-second example](examples/scene.html) before execution. It has no playback timer. Inspect `window.seek(seconds)` at `0`, `2`, `4.2`, `5.9`, then `0` in a trusted offline preview. At frame 60 sentence two reveals the drawing via `data-beat="1 2"`. Frames 120–131 keep the outgoing `data-was="1 2"` while the next scene enters. After the cut the old tokens are gone; a backward seek restores the exact earlier state. The bottom 112 px carry the current caption. Check the frames around both boundaries and compare the two first frames before adapting the timings.

Preview before encoding. Use `--still INDEX` with the intended total `--frames`, a fresh `.png` destination and **no audio**. The zero-based index must be below the frame count. A preview checks repeated seeks to zero and the selected frame without calling FFmpeg. It can show a static hold; it does not verify the whole timeline or certify a visual review.

```sh
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" "$VISUAL/examples/scene.html" reveal.png \
  --frames 180 --still 60 --playwright "$PLAYWRIGHT"
```

Open each sampled still at actual size. Check every scene, reveal, last caption and cut (here include 0, 59, 60, 119, 120, 126, 132 and 179), using a new filename each time. Fix defects and recheck. Only then encode:

```sh
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" "$VISUAL/examples/scene.html" beats.mp4 \
  --frames 180 --playwright "$PLAYWRIGHT"
```

Expect 180 frames, six seconds, no audio. Verify the actual output; do not assume silence, motion or successful export from the command alone.

## Try a silent three-second loop

Save this as `scene.html` in an approved working directory. The dot travels out and back once, whether capture takes three seconds or thirty.

```html
<!doctype html>
<meta charset="utf-8">
<style>body{margin:0;background:#10283a}svg{display:block;width:100vw;height:100vh}</style>
<svg viewBox="0 0 320 180">
  <path d="M32 90H288" stroke="#7296aa" stroke-width="2"/>
  <circle id="dot" cx="32" cy="90" r="10" fill="#ffd166"/>
</svg>
<script>
  const dot = document.getElementById('dot');
  window.seek = seconds => dot.setAttribute('cx', 160 - 128 * Math.cos(2 * Math.PI * seconds / 3));
</script>
```

```sh
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" scene.html loop.mp4 \
  --frames 90 --size 1280x720 --playwright "$PLAYWRIGHT"
```

- **Clock:** `--frames` is required (2–3600). A 45–120 second narrated deck uses 1350–3600 frames at 30 fps. Frame `i` calls `window.seek(i / 30)`, starting at zero. The end is exclusive: 90 frames cover `[0, 3)` seconds. After the last frame the exporter repeats `seek(0)` and requires the first image to match. That extra check is not encoded. `--size` defaults to `1280x720`; each dimension must be even and 16–1920 pixels.
- **Page:** UTF-8 `.html` or `.htm`, up to 8 MiB. Inline scripts, styles and SVG; use `data:` images and fonts. No linked files, external services or media playback. Define an optional `window.ready` Promise for setup. `seek(timeSeconds)` must draw the entire requested frame and may return a Promise. Wait for any custom drawing or background assets yourself. Use explicit time, not elapsed wall time, randomness or a running animation. Pause Web Animations before setting their `currentTime`.
- **Audio:** silent by default. Only if authorized, append `--audio narration.wav` for a local PCM WAV up to 64 MiB. Before rendering the tool rejects audio longer than the video, even by one sample. Increase `--frames` or choose a shorter recording; narration is never trimmed. Shorter audio is padded with silence and encoded as 48 kHz AAC. Page audio is never captured. Input files must be regular files, not symlinks. Before launching the browser, the tool reads the page into memory and stages the WAV privately so validation and encoding use the same audio.
- **Output:** choose a new `.mp4` in an existing directory that supports hard links. The tool waits for image decoding and fonts, streams PNGs to FFmpeg, then checks the H.264 video, dimensions, rate, duration, audio selection, decoded frame count and variation. When audio is present, its presentation must start at zero and cover exactly 1,600 samples per video frame at 48 kHz, excluding AAC encoder padding. It publishes only after those checks and prints a JSON receipt. No frame folder is required.

A missing seek, page error, blocked resource, timeout or static render is a failure. Fix the source and retry rather than substituting stills. Allow up to 10 seconds per page operation and 10 minutes for capture and encoding. Seeking back to zero catches common drift from a free-running animation, but cannot prove every frame is deterministic: a cycle might return to the same pixels by chance. Check the actual movie at the beginning, middle and end for smooth motion, correct content and timing.
