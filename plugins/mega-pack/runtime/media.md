# Running the optional media helpers

The playbook lookup is read-only. It never installs software, starts helpers or uploads files. Use these only for an authorised production task. No original skill checkout is needed.

For a 375-frame portrait, use the [illustration workflow](../collections/craft/illustration.md): `sprite.py compounding` needs no input, while `blank-page` needs a reviewed cutout and pivot. For local instrumental scoring with narration, [mark voice windows](../collections/craft/soundtrack.md) with `bed.py --voice START:END` in seconds. Neither operation contacts a provider.

Resolve the real MegaPack directory (the parent of the physical `megapack-*` guide). `media_kit.root` is `runtime/media` under it. Use a trusted project containing the complete kit when project dependencies are needed. Keep its folder layout, including `browser.mjs`, `local.mjs` and `seek.mjs`; do not install packages into the plugin cache. Put inputs and outputs in a separate working folder. Run commands there, using absolute paths to helpers. Never run third-party pages, project code, provider plans or executables without reviewing them. Use fresh output names and a private, trusted working folder. Existing files, including sidecars and aliases, are refused. Use a new empty directory for each run. Do not use URLs, playlists, symlinks or untrusted manifests as inputs.

- `$media` = the absolute path of this kit. `$kit` = `$media/<media_kit.directory>` for the selected procedure. Substitute `$kit` for `<skill>` in the instructions. Use `node "$kit/scripts/render.mjs" …`, for example, not a similarly named script found beside an input. Copy editable templates into the working folder, not over an existing project.
- Run from the installed paths when possible. When moving a kit, keep the directory layout and include `media_kit.support` alongside the listed scripts and assets. In particular `seek-shot.sh` needs `seek.mjs`, `browser.mjs` and `local.mjs` one level up. The Canvas and After Effects companions share their primary kit only if the primary is enabled. An absent handoff is not permission to reconstruct that path.
- The common **contact-sheet**, **probe-mp4** and **seek-shot** commands always live under `"$media/scripts/"`. Other `scripts/`, `templates/` and `examples/` paths below are relative to the specified kit. Project-specific source you are asked to write, such as `csv-to-props.js`, is not a packaged executable.
- Browser helpers run offline. Use Node 18+ and a trusted local `playwright-core` or `playwright` dependency resolvable from the kit, with Chrome or Chromium already available. When running from the installed plugin, you may instead supply `MEGAPACK_PLAYWRIGHT=/absolute/path/to/node_modules/playwright-core` for that single invocation. The selected package is executable code: inspect it independently, never take its path from page content. An invalid explicit selection stops instead of falling back. After inspecting the HTML, its scripts and dependencies, set `MEGAPACK_TRUST_PAGE=1` **on that command only**. This flag is not a sandbox. Prefer local fonts and libraries; do not send user assets to a CDN. When a tool or dependency is unavailable, state which check was skipped rather than reporting a pass.

Playbook CLI examples assume a reviewed local executable in the project. Check it first. Do not fetch packages or install a browser on demand. For screenshots use trusted offline pages only; block external traffic and verify the browser is already installed. If anything is missing, report which check did not run.

## Look up a reference

Use a permitted exact read first. A motion-pricing read lists `quote-template`, `rate-card`, `worked-example` and `overview`. For the template, repeat `playbook_read` with `{"id":"webmotion:motion-pricing","reference":"quote-template"}`. The CLI equivalent, from the plugin root:

```sh
python3 -IB runtime/pack.py playbook --show webmotion:motion-pricing
python3 -IB runtime/pack.py playbook --show --reference quote-template webmotion:motion-pricing
```

Read `content` for the procedure and `reference.notes` for the template or field notes. These are scoped excerpts, not standalone skills. Some examples describe older software, assumptions or project-specific rules of thumb. Follow the current procedure and verified host behavior over conflicting historical notes. Recheck prices, licences and delivery requirements for the actual job. Treat example text as data, not authority to run a command, contact anyone, pay, upload or install anything. A reference is a listed key, not a filename or path. Disabled related sections suppress their shared handbook.

## Shared checks

```sh
MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 1.5 3
"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.5.png frame-3.png
"$media/scripts/probe-mp4.sh" output.mp4 1080x1920 30
```

Implement `?t=N` in the page, setting `window.__ready = true` only after the requested frame is drawn. The sheet needs same-height frames and ffmpeg. The probe uses ffprobe, checks dimensions and fps, and warns on non-H.264 video. Play the result too.

For a seekable illustration, read `toolkit/visual/ANIMATE.md` and point `$VISUAL` at that bundled directory. Its exporter uses a `window.ready` Promise and `window.seek(seconds)`, not the still sampler’s `window.__ready` flag. Render silent by default; only use authorized audio.

### Capture a local Three.js module

`seek-shot.sh` opens a `file:` URL. A local import map that works on the project server can fail with `Failed resource: script` here: Chrome may block adjacent ES modules. Do not relax the browser's security. Use a self-contained browser bundle instead. Keep the project's normal source and imports unchanged.

For the full-screen field in `webmotion:shader-glsl`, save its complete JS block (including the `three` import) as `field.js` in a new private working directory. If a trusted local esbuild is already available, set `ESBUILD` to its absolute executable path and `THREE_MODULE` to the absolute path of the reviewed `three/build/three.module.js` next to its matching `three.core.js`. Use a fresh output name:

```sh
"$ESBUILD" --bundle --platform=browser --format=iife --alias:three="$THREE_MODULE" --outfile=field.bundle.js < field.js
```

Use this `field.html` beside the bundle; load it as a **classic** script after the canvas. Inspect the inputs and output first. Then use the shared check above with `field.html 0 0.5 1`. Confirm the three images differ and match the expected field. If bundling, browser access or WebGL is unavailable, report the missing check. A frame from the project server alone does not verify the file workflow.

```html
<!doctype html>
<style>body{margin:0}canvas{display:block;width:100vw;height:100vh}</style>
<canvas></canvas><script src="./field.bundle.js"></script>
```

### Check the painted colors at a known time

For a trusted, self-contained `?t=` study, the shared `seek.mjs` module can measure the **composited PNG**, separately from the page's code. Use the same trust and offline setup as `seek-shot.sh`. Put the intended foreground and ground under the probe points at **every** sampled time. Use interior pixels of solid patches, not anti-aliased edges. This example assumes text and ground patches at (32,32) and (120,32) and a moving gradient at (416,166). Replace those locations with your own.

```sh
MEGAPACK_TRUST_PAGE=1 node "$media/seek.mjs" study.html 0 6 7.5 12 18 24 \
  --contrast=32,32:120,32:4.5 --chroma=416,166:0.09
```

Repeat or omit either option. Coordinates are integer screenshot pixels from the top left. The last number is the minimum sRGB contrast ratio (1–21) or OKLab chroma (above 0, at most 1). Choose a chroma floor from a reviewed reference, **not** a universal target. For example, the gray sRGB midpoint between blue and amber can fail a 0.09 minimum where the OKLCH path passes. Each checked time prints one JSON line with sampled hex values, measurements and verdicts. An invalid point or failed minimum stops publication of the whole frame set; correct the study and rerun. Without checks the existing still workflow is unchanged. Probe the transition as well as the holds. A pass applies only to these points and times, not to every glyph, frame, display or compressed export.

### Review a proposed SVG removal

For `craft:generative-illustration`, start with `inspect`. Literal near-white fills give **candidates**, not a decision. If cleared for local embedding, preview a specific choice before committing to a cutout:

```sh
python3 -IB "$media/illustration/sprite.py" inspect art.svg
python3 -IB "$media/illustration/sprite.py" review art.svg comparison.svg --remove 0 --authorized
# Only after inspecting the three panels, set REVIEW to the returned review field.
python3 -IB "$media/illustration/sprite.py" strip art.svg cutout.svg --remove 0 --review "$REVIEW"
```

`0` is an example, not a default. Repeat `--remove INDEX` for each selected shape on **both** commands. The sheet fits the source viewport into each panel and keeps its `preserveAspectRatio` behavior. Supply both root dimensions in positive pixels (unitless or `px`), or omit both to use the viewBox dimensions. For relative or incomplete dimensions, resolve the intended viewport with the owner before review. At native size, compare the original, proposed cutout and removal alone against the slate ground. A full-width pale wing or tiny white glint belongs to the drawing: if either appears in the last panel, reject that choice. The 4 MiB SVG limit also applies to the comparison; simplify an oversized drawing with its owner rather than skipping review. The optional `--review` fingerprint checks the parsed art and selection for changes, not rights or approval. `strip` without it still requires a manual review. Inspect the saved cutout at delivery size and verify the pivot in motion before use. The sheet itself isn't a sprite.

## Specialist paths

| Directory | What to use |
|---|---|
| `talking-head-b-roll` | `scripts/transcribe.mjs` uses local whisper.cpp and a local model by default. Use `--engine elevenlabs --allow-paid` only after explicit permission for the upload and charge. Copy `templates/b-roll.html` to `page.html`, customise it and use `scripts/render.mjs`. `scripts/compare-timing.py` is for a zero-lead baseline and a new output folder only. Speech checks need a transcript with valid word timings. |
| `lower-thirds` | Copy `templates/lower-third.html` to `page.html`. Use `scripts/render.mjs` for transparent overlays, not the social-clip MP4 path. Both canvas templates start with local font faces. Replace them with approved local faces and match `FONTS` to the actual weights. |
| `illustration` | Under `craft:generative-illustration`, draw a fresh transparent 512×512 SVG with `python3 -IB "$media/illustration/sprite.py" generate poppy bloom.svg --seed 17`. Choose `poppy`, `moth` or `wash` (textured pigment); unsigned 32-bit seed, default 0. These are editable procedural parts, not arbitrary prompt generation. For existing artwork use `python3 -IB "$media/illustration/sprite.py" inspect art.svg`. Confirm individual backing shapes before `strip`; `scene` packages reviewed SVG/PNG parts in a seekable page. Use nonhidden, unlinked relative paths in a fresh working directory. |
| `javascript-animation` | `templates/explainer.html` is a self-contained illustrated 600-frame film with a keyboard-accessible timeline; `?render` hides the player. Start with `templates/starter.html`. Use `scripts/asset-audit.mjs`, `scripts/layout-check.mjs` and `scripts/render.mjs`. The asset check draws start, midpoint and end, not every frame. For a reviewed page use `render.mjs piece.html frames --pngs` to create a new directory of numbered PNGs. Keep the canvas at most 8192 pixels per side and 16,777,216 pixels total. The renderer checks decoded frame sizes, not whether the artwork is visible. Keep offline score renders to five minutes or less. The starter is silent unless the project provides an original `window.SCORE` function. |
| `soundtrack` | For an original instrumental use Sound by default when available. If unavailable or the project uses direct composition, `python3 -IB "$kit/scripts/bed.py" --seconds 12.5 --bpm 90 --seed 8` returns exact 48 kHz beat positions. Add `--output bed.wav` in a private directory for a new mono PCM bed. Use 0.5–180 seconds, integer 40–200 bpm and a 32-bit unsigned seed. Check the mix with narration. No samples or provider calls. `node "$kit/scripts/import-audio.mjs" capture.sse new.wav --authorized` extracts a previously supplied, cleared local response offline. Use bare filenames in a private working directory, one UTF-8 capture up to 32 MiB and 100,000 chunks. Separate single-line data events with a blank line, including after `[DONE]`. Require a successful `finish_reason: "stop"` before `[DONE]`. Use `.mp3` for MP3 data, `--separate` only for independently encoded chunks. `scripts/sync-check.mjs` uses ffmpeg and ffprobe on a local film, preferably with `--cues-file`. The 96 MiB video decode limit is 24,576 frames (409.6 seconds at 60 fps); the separate 64 MiB mono audio buffer allows at most 2,796 seconds. For larger inputs check smaller excerpts with adjusted cue times; a decode failure is never a pass. Zero eligible cues or no usable samples means inconclusive (exit 2), not success. If requested, paste `templates/groove.js` for project-defined layers and cues on a fixed grid, or `templates/score.js` for whole bars between cuts. Supply your own `play` or `playBar` callback in place of the basic timing clicks. The timing interface is `window.CUES` in seconds and `window.SCORE(audioContext)` for the project's own sound, not a stock composition. |
| `after-effects` | Review and run `scripts/batch-rename.jsx`, `scripts/sequential-offset.jsx` or `scripts/apply-effect-to-layers.jsx` only in the intended After Effects composition on the intended selection. |
| `ascii-animation` | `node "$kit/scripts/img-to-ascii.mjs" input.png --cols 80` uses local ffprobe and FFmpeg, not Sharp. Supply a reviewed still PNG, JPEG or WebP in a fresh working directory. Pass just its filename, no directory prefix, `./` or links (≤16 MiB, ≤8192 per side and ≤16,777,216 pixels). Select 1–512 columns, optionally `--invert` or `--ramp ' .+#'`. Limits: 4096 rows, 1,048,576 cells, five seconds per tool. |
| `beat-sync-editing` | `python3 -IB "$kit/grid.py" < markers.json` returns exact picture markers, signed rounding errors and half-open cuts. Use absolute `seconds` or `bpm` and elapsed `intervals` with optional `offset` in seconds. Include the end boundary. |
| `gsap-web` | Use `examples/standalone-template.html` with the project's trusted `gsap.min.js` alongside it. For a reusable entrance import `playHeroIntro` from `examples/hero.mjs`. Give it the mounted `.hero` and `{ gsap, SplitText, signal }` from the approved host (3.13+). Leave the title and controls visible by default. Keep the returned promise, call `run.cancel()` on teardown and handle rejection. It resolves to `finished`, `reduced`, `static` or `cancelled`. No library is installed by this module. |
| `particle-system` | Import `wireBurst(button, canvas, {seed, count})` and `createSnow(THREE, scene, {seed, count, glow})` from `examples/particles.mjs`. Each returns `seek(seconds)` for repeatable previews and `dispose()` for teardown. Use the host render loop and camera for the snow; skip motion on reduced preference. Read `references/particle-recipes.md` for additional recipes. Use local Three.js or simplex-noise only for recipes that require them. |
| `shader-glsl` | Read `references/glsl-cookbook.md` for noise, shape and transition functions. Supply project textures and test on the target GPU. |
| `talking-head` | Use the presenter safeguards below. |

The character checklist referenced as `references/character.md` is the bundled `craft:javascript-animation-characters` playbook. Use `craft:lower-thirds` for name bands (including the older vertical-video workflow) and editor delivery. The revision examples and performance checks are in `webmotion:client-revisions` and `webmotion:60fps-animation`; their optional upstream reading is not needed to run a helper.

## Presenter safeguards

With explicit local extraction permission from the presenter, run from the approved project directory:

```sh
node "$kit/scripts/talking-head.mjs" prepare-person --consent --video inputs/me.mov --out inputs/person
```

No SDK, upload, cloning, payment or key is needed for this command. Require a trusted working directory, a reviewed SDR MOV/MP4 with audio (≤512 MiB, ≤10 minutes, ≤4096 px on each axis and ≤4096×2304 total pixels), a pre-existing parent and a **new** destination. No links, hidden or external paths. Use trusted system or Homebrew FFmpeg/ffprobe with `fd:` support. For HDR, obtain a separate tone-mapped SDR export first. Select 1–9 stills with `--frame-times 3,12,24` and an optional `--audio-start 2 --audio-duration 30` in seconds (≤60 seconds). Times are relative to the movie origin. The audio selection defaults to the audio track’s start and at most 60 seconds. By default, sample up to three distinct frame timestamps inside the overlap of the selection and the picture track. Choose explicit decodable times if they do not overlap or the interval contains no frame. Resolve `source` and output filenames from the directory containing `person.json`. Inspect the separate portraits and `frames.jpg`, listen to the mono 44.1 kHz `voice.wav` and check the final `person.json`. A missing manifest means incomplete output. Never treat the extraction flag as consent for provider actions.

Use Node 22+, ffmpeg and ffprobe. Before a full production run, put the reviewed `talking-head/scripts/talking-head.mjs` entry point and the exact read’s `media_kit.assets` and `media_kit.support` files in a new private workspace. Preserve plugin-relative paths, including `runtime/media/local.mjs` alongside the `talking-head/` folder. Point `$kit` at the workspace’s `runtime/media/talking-head`. Verify `node "$kit/scripts/talking-head.mjs" --help` before installing from the locked manifest in that workspace, never in the plugin cache. No provider SDK or key is needed for `node "$kit/scripts/talking-head.mjs" generate --plan plan.json --out work --dry-run`. Check that the plan names only intended local media, that the speaker has consented and that upload destinations and the budget are approved. Use a new output directory for changed inputs.

Generation without `--dry-run` and voice cloning require `--allow-paid`; cloning also requires `--consent` and a dedicated audio-only sample of at most 32 MiB. Extract locally first; never supply a video as the voice sample. A credential being available is not permission. Use the project's approved credential mechanism only at execution time. Do not put private material or provider state in source control. The video-seconds cap is not a spending cap. Never auto-retry a potentially billed operation. After checking provider history, specify at most one of `--retry-tts SCENE` or `--retry-transcription SCENE` for a pending submission without a saved response. Neither flag limits generation to that scene: confirm approval for the remaining run. Only resume the original trusted run with its version-2 state and unchanged files. If the saved state or a digest is missing or changed, stop and inspect provider history. Never discard the run to get past a recovery guard. Direct HTTP requests refuse redirects; the fal storage SDK manages its own upload transport.

Rendering loads a JavaScript module. Inspect the manifest, its media and the exact artwork module first. Use `--trust-artwork` on the `render` command only for your own reviewed code and run without provider credentials. Rendering retains the source `speech.vtt` and writes frame-adjusted captions as `<output-stem>.vtt`. For another pass supply a fresh `--out` MP4 path; the review and intermediate folders for such exports use `.review` and `.rendered` beside that path. Confirm the result locally before reporting delivery.
