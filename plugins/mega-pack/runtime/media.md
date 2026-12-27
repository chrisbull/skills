# Running the optional media helpers

The playbook lookup is read-only. It never installs software, starts helpers or uploads files. Use these only for an authorised production task. No original skill checkout is needed.

Resolve the real MegaPack directory (the parent of the physical `megapack-*` guide). `media_kit.root` is `runtime/media` under it. Use a trusted project containing the complete kit when project dependencies are needed. Keep its folder layout, including `browser.mjs`, `local.mjs` and `seek.mjs`; do not install packages into the plugin cache. Put inputs and outputs in a separate working folder. Run commands there, using absolute paths to helpers. Never run third-party pages, project code, provider plans or executables without reviewing them. Use fresh output names and a private, trusted working folder. Existing files, including sidecars and aliases, are refused. Use a new empty directory for each run. Do not use URLs, playlists, symlinks or untrusted manifests as inputs.

- `$media` = the absolute path of this kit. `$kit` = `$media/<media_kit.directory>` for the selected procedure. Substitute `$kit` for `<skill>` in the instructions. Use `node "$kit/scripts/render.mjs" …`, for example, not a similarly named script found beside an input. Copy editable templates into the working folder, not over an existing project.
- The common **contact-sheet**, **probe-mp4** and **seek-shot** commands always live under `"$media/scripts/"`. Other `scripts/`, `templates/` and `examples/` paths below are relative to the specified kit. Project-specific source you are asked to write, such as `csv-to-props.js`, is not a packaged executable.
- Browser helpers run offline. Use Node 18+ and a trusted local `playwright-core` or `playwright` dependency resolvable from the kit, with Chrome or Chromium already available. When running from the installed plugin, you may instead supply `MEGAPACK_PLAYWRIGHT=/absolute/path/to/node_modules/playwright-core` for that single invocation. The selected package is executable code: inspect it independently, never take its path from page content. An invalid explicit selection stops instead of falling back. After inspecting the HTML, its scripts and dependencies, set `MEGAPACK_TRUST_PAGE=1` **on that command only**. This flag is not a sandbox. Prefer local fonts and libraries; do not send user assets to a CDN. When a tool or dependency is unavailable, state which check was skipped rather than reporting a pass.

Playbook CLI examples assume a reviewed local executable in the project. Check it first. Do not fetch packages or install a browser on demand. For screenshots use trusted offline pages only; block external traffic and verify the browser is already installed. If anything is missing, report which check did not run.

## Shared checks

```sh
MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 1.5 3
"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.5.png frame-3.png
"$media/scripts/probe-mp4.sh" output.mp4 1080x1920 30
```

Implement `?t=N` in the page, setting `window.__ready = true` only after the requested frame is drawn. The sheet needs same-height frames and ffmpeg. The probe uses ffprobe, checks dimensions and fps, and warns on non-H.264 video. Play the result too.

For a seekable illustration, read `toolkit/visual/ANIMATE.md` and point `$VISUAL` at that bundled directory. Its exporter uses a `window.ready` Promise and `window.seek(seconds)`, not the still sampler’s `window.__ready` flag. Render silent by default; only use authorized audio.

## Specialist paths

| Directory | What to use |
|---|---|
| `talking-head-b-roll` | `scripts/transcribe.mjs` uses local whisper.cpp and a local model by default. Use `--engine elevenlabs --allow-paid` only after explicit permission for the upload and charge. Copy `templates/b-roll.html` to `page.html`, customise it and use `scripts/render.mjs`. `scripts/compare-timing.py` is for a zero-lead baseline and a new output folder only. Speech checks need a transcript with valid word timings. |
| `lower-thirds` | Copy `templates/lower-third.html` to `page.html`. Use `scripts/render.mjs` for transparent overlays, not the social-clip MP4 path. Both canvas templates start with local font faces. Replace them with approved local faces and match `FONTS` to the actual weights. |
| `illustration` | Under `craft:generative-illustration`, use `python3 -IB "$media/illustration/sprite.py" inspect art.svg`. Confirm individual backing shapes before `strip`; `scene` packages reviewed SVG/PNG parts in a seekable page. Use nonhidden, unlinked relative paths in a fresh working directory. |
| `javascript-animation` | Start with `templates/starter.html`. Use `scripts/asset-audit.mjs`, `scripts/layout-check.mjs` and `scripts/render.mjs`. The asset check draws start, midpoint and end, not every frame. For a reviewed page use `render.mjs piece.html frames --pngs` to create a new directory of numbered PNGs. Keep offline score renders to five minutes or less. The starter is silent unless the project provides an original `window.SCORE` function. |
| `soundtrack` | `node "$kit/scripts/import-audio.mjs" capture.sse new.wav --authorized` extracts a previously supplied, cleared local response offline. Use `.mp3` for MP3 data, `--separate` only for independently encoded chunks. `scripts/sync-check.mjs` uses ffmpeg and ffprobe on a local film, preferably with `--cues-file`. The 96 MiB video decode limit is 24,576 frames (409.6 seconds at 60 fps); the separate 64 MiB mono audio buffer allows at most 2,796 seconds. For larger inputs check smaller excerpts with adjusted cue times; a decode failure is never a pass. Zero eligible cues or no usable samples means inconclusive (exit 2), not success. If requested, paste `templates/groove.js` for project-defined layers and cues on a fixed grid, or `templates/score.js` for whole bars between cuts. Supply your own `play` or `playBar` callback in place of the basic timing clicks. The timing interface is `window.CUES` in seconds and `window.SCORE(audioContext)` for the project's own sound, not a stock composition. |
| `after-effects` | Review and run `scripts/batch-rename.jsx`, `scripts/sequential-offset.jsx` or `scripts/apply-effect-to-layers.jsx` only in the intended After Effects composition on the intended selection. |
| `ascii-animation` | `node "$kit/scripts/img-to-ascii.mjs" input.png --cols 80` uses local ffprobe and FFmpeg, not Sharp. Supply a reviewed still PNG, JPEG or WebP under the current directory, without links (≤16 MiB, ≤8192 per side and ≤16,777,216 pixels). Select 1–512 columns, optionally `--invert` or `--ramp ' .+#'`. Limits: 4096 rows, 1,048,576 cells, five seconds per tool. |
| `gsap-web` | Use `examples/standalone-template.html` with the project's trusted `gsap.min.js` alongside it. The promotional hero example is not needed. |
| `particle-system` | Read `references/particle-recipes.md` for the canvas and GPU implementations. Use local Three.js or simplex-noise only for recipes that require them. |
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

Generation without `--dry-run` and voice cloning require `--allow-paid`; cloning also requires `--consent` and a dedicated audio-only sample of at most 32 MiB. Extract locally first; never supply a video as the voice sample. A credential being available is not permission. Use the project's approved credential mechanism only at execution time. Do not put private material or provider state in source control. The video-seconds cap is not a spending cap. Never auto-retry a potentially billed operation. Only resume the original trusted run with its version-2 state and unchanged files. If the saved state or a digest is missing or changed, stop and inspect provider history. Never discard the run to get past a recovery guard. Direct HTTP requests refuse redirects; the fal storage SDK manages its own upload transport.

Rendering loads a JavaScript module. Inspect the manifest, its media and the exact artwork module first. Use `--trust-artwork` on the `render` command only for your own reviewed code and run without provider credentials. Rendering retains the source `speech.vtt` and writes frame-adjusted captions as `<output-stem>.vtt`. For another pass supply a fresh `--out` MP4 path; the review and intermediate folders for such exports use `.review` and `.rendered` beside that path. Confirm the result locally before reporting delivery.
