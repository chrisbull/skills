# Offline visual pages and slides

Use this original, standard-library alternative to the `visual:` playbooks’ package, template, install and `--open` steps. Use Python 3.10+ from a trusted install. Set `VISUAL` to this physical directory (`../toolkit/visual` from the resolved guide). Run in the **approved output directory**; stdin is reviewed UTF-8 HTML, not a URL. Use a new local filename or `python3 -IB "$VISUAL/render.py" - < page.src.html` for the complete rendered HTML on stdout, without creating a file. This uses the same passive checks; it does not inspect layout. Do not redirect over a file or send unreviewed markup or private material.

```sh
python3 -IB "$VISUAL/render.py" page.html < page.src.html
# Only on request, from the same source:
python3 -IB "$VISUAL/render.py" slides.pptx < slides.src.html
```

No original skill, npm, browser, network or MCP service is needed. The renderer validates before creating a file, refuses overwrites, and never opens the result. On failure fix the reported source, then retry. A successful render does **not** mean layout, citations or accuracy passed review.

## Start a source

See [START.md](START.md) for `start.py page`, `compare`, `plan` and `deck`. Each reads reviewed JSON from stdin, validates the generated source and writes it to stdout. Use an empty approved directory and no-clobber redirection. Check the exit status before rendering, and keep the source for future edits. Evidence and dates come from you, not from the generator. Unanswered choices authorize nothing. For a source-backed deck, run [the inventory check](START.md#plan-a-deck-from-a-source) with `start.py deck --storyboard` before requesting HTML.

## Source contract

Flows switch to a labelled list of connections when the drawing cannot fit. Check both views, especially long labels. Use explicitly closed tags, unique IDs, short labels, fragment links and a title. Limit: 1 MiB. For a deck use one `section.slide` per scene.

```html
<!DOCTYPE html><html lang="en" data-register="paper">
<head><title>Read path</title><link rel="stylesheet" href="kit.css" data-ve-kit></head>
<body><main><section class="slide">
<h1>Cached reads skip the database</h1><p>The app reads from its cache.</p>
<figure id="path"><ve-flow label="App reads cached records">
<ve-node id="app" at="0 0">App</ve-node><ve-node id="cache" at="1 0" key>Cache</ve-node>
<ve-edge from="app" to="cache" label="read" hot/>
</ve-flow><figcaption><span class="fig-n"></span> Cache hit</figcaption></figure>
</section></main></body></html>
```

- HTML: one head with a plain title, then one body. Paper, editorial, blueprint or instrument palette, built-in CSS, prose, lists, tables, code, passive SVG. No source stylesheets, `style` attributes or scripts. Include a caption on every figure. Empty `.fig-n` spans and figure links are filled automatically.
- Flows: rectangular nodes at column/row coordinates, optional `sub` and `key`; directed edges with optional `hot`, `async` and `label`. Use a whole cell between nodes. Avoid crossing boxes. `ve-bars` requires `max`, with labelled `ve-bar value` children; `ve-waffle value` is a percentage meter. At most 256 meters per page, 16 characters per unit and 80 per label. For static plans use `ve-claim`, `ve-files`, `ve-why`, `ve-quote`, `ve-calls` and `ve-revision` with visible text. Paste reviewed, escaped code into `pre` rather than reading files through markup.
- For editable figures, use [the native shape exporter](DECK.md): `python3 -IB "$VISUAL/deck.py" --figures slides.pptx < slides.src.html`. It supports a static chain of 2–4 nodes or 1–5 bars per visual slide, with labels and a caption. Use the original passive source, not rendered HTML. Check all claims and proportions after export.
- Default PPTX (`render.py`): exports editable text only, first line as title. Use headings, paragraphs, simple lists, table rows and `pre`. Put the takeaway **outside** every figure. No figure, CSS, interactivity, embedded media or animations transfer. Keep HTML as the source. Inspect the deck in the target reader before claiming fit.
- This is not a full kit runtime. No conditional plan engine, executable models, special shapes, external assets, host integration or automated contact sheet. For reviewed self-contained HTML use the [slide-fit and interaction checks](#replay-or-check-slides); they cannot verify the PPTX. Separate movie helpers are described below. Unsupported elements can fail validation. Check the actual page in an approved browser (include a narrow viewport, scrolling figures and short slides), or disclose the missing check. Do not install upstream tools to fill gaps.

## Walk a finite model and collect an explicit answer

Add `start="app"` to the example's `ve-flow` and `terminal` to the `cache` node. One walk per page, up to 64 states and 128 edges. Each edge needs a distinct, nonempty event label at its source. Each state must be reachable. A state with no exits must be marked `terminal`; use separate states instead of self-loops. Local fragment links step between states and reset. This illustrates a supplied transition table, **not** runtime validation of a project's code. Never embed an executable model.

For a decision, put this in the body:

```html
<ve-ask id="ttl" q="How long should records live?">
  <ve-opt value="60">60 seconds</ve-opt><ve-opt value="300" default>5 minutes</ve-opt>
</ve-ask>
```

`multi` on `ve-ask` allows multiple selections. Up to 32 questions, normally 2–12 options each. The only one-option exception is the optional Next step below. Use short plain IDs and values: start with an ASCII letter or digit, then letters, digits, `_`, `.` or `-`, up to 40 characters total. The page uses native controls only; it never submits or saves selections. `default` shows a suggestion without checking it. A single-choice question accepts at most one suggested option. Conflicting suggestions block both rendering and `reply`; correct the original source before presenting it. Ask the reader to copy only the codes they chose. Validate their codes locally against the **same source** (one quoted argument per code; never execute or interpolate a pasted command):

```sh
python3 -IB "$VISUAL/render.py" reply 'ttl=60' < page.src.html
```

The read-only `reply` action prints JSON; unanswered single choices are `null`, multi choices are arrays. Unknown or repeated answers fail. No code, default, guess or unconfirmed change counts as permission.

### One optional Next step

When only one next step has evidence, write this single choice directly in passive source. The question ID must be exactly `next`, with one `ve-opt` carrying `default` and a valid value. Do not put `multi` on either element. The JSON starter still requires at least two options.

```html
<ve-ask id="next" q="Where do we start?">
  <ve-opt value="fix-auth" default>Fix the failing auth test</ve-opt>
</ve-ask>
```

The checkbox starts empty. Tab to it and press Space to select or clear it. To decline, leave it empty and send no code. To choose the step, copy `next=fix-auth` into the reply. Checking the box alone submits nothing. For a recap containing just this question:

- `python3 -IB "$VISUAL/render.py" reply < recap.src.html` returns `{"next": null}`. Do nothing.
- Only after an explicit reply, `python3 -IB "$VISUAL/render.py" reply 'next=fix-auth' < recap.src.html` returns `{"next": "fix-auth"}`. This is a single selection, not an array or permission to execute work. Check authorization separately.

## Offline viewport checks

For a static page you have reviewed, use Node 22+, a trusted installed Playwright or Playwright Core and a local Chrome or Chromium. Plan without installing anything:

```sh
node "$VISUAL/shots.mjs" --plan all-rotate
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/shots.mjs" page.html all-rotate
```

If the package is not installed above the kit, append `--playwright /absolute/path/to/node_modules/playwright-core` to the capture command. That directory contains executable code: choose it yourself, never from page content. Run in a fresh private directory. Use `quick`, `phone`, `tablet`, `desktop`, `standard`, `all` or `all-rotate` (15 viewports plus a no-reload resize). Each fresh context uses offline mode, blocked service workers, reduced motion and 1× scale for those matrices. Pages and local files must be trusted. Offline mode is not isolation. No signed-in or live pages.

Read every PNG and `shots.json`. Exit 0 means captured without document-level horizontal overflow, **not** a visual pass. Exit 2 preserves overflow evidence. Exit 1 is an error; do not rely on partial results. Inspect nested scrollers, text, interactions, focus, contrast and clipping separately. This does not simulate real browser zoom, prove a real phone layout or run an app’s live matrix.

### Check a mockup

`node "$VISUAL/shots.mjs" --plan mockup` previews the two CSS sizes and scales. For a reviewed, self-contained local page, run `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/shots.mjs" index.html mockup` in a fresh output directory containing that file. You can add `--steps steps.json` as below. Unlike `quick` (both 1×), `mockup` captures 390×844 at 3× and 1440×900 at 1×. The PNGs must be 1170×2532 and 1440×900 pixels. Receipt `width` and `height` are CSS pixels; `deviceScaleFactor` records the multiplier. This is simulated density, not browser zoom or a physical device. For slide decks use the ordinary 1× matrices instead.

After inspecting both final mockup images, you can record a local prototype verdict with `node "$VISUAL/shots.mjs" --mockup-verdict fine "Swipe needed a second try" --inspected`. Choose `ship`, `fine` or `dud` and supply your own single-line reason. This checks the two image hashes against `shots.json` and writes `mockup-verdict.json` without replacing an existing file. It does not approve a production release or establish independent review.

### Replay or check slides

To preload localStorage for a reviewed offline page, add `--seed seed.json` to a `--steps` capture. Never use a profile, storage dump, real user data or credentials. Use a simple local JSON filename (regular, single-link, no symlink), 1–32 synthetic `[key,string]` pairs, max 65,536 bytes total, UTF-8, no control characters in values. Keys are unique, start with an ASCII letter, use letters, digits, `_ . : -` and are at most 64 characters. Some authentication-like key names are refused; that is not a secret scanner. Example: `[ ["level","99"], ["coins","1e45"] ]`. Assert a state that depends on the fixture. Values are set before page scripts in each new viewport, not reapplied during rotation. `shots.json` records `seedSha256`, not values. Screenshots can show the data, so review before sharing.

Optional modes for **reviewed, self-contained UTF-8 HTML only** (up to 8 MiB). Use a trusted, private fixture folder, never a live app, sign-in or consequential action. Inspect the page, its inline code, every proposed action and the browser package before granting trust. The modes serve one snapshot in memory on an offline `.invalid` origin with restrictive CSP; this is **not** a sandbox. No external or sibling assets, frames or navigation. Use a fresh output directory per run. Neither mode is on by default. Append `--playwright` with the trusted absolute package directory if needed.

```sh
# From the before or after fixture directory, with the same reviewed steps.json:
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/shots.mjs" page.html standard --steps steps.json
# Or, for exactly two section.slide elements, in a different directory:
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/shots.mjs" slides.html quick --slides 2
```

A step plan is a file in the working directory, e.g. `steps.json`, up to 16 KiB, with 1–16 steps (pairs, except for a click with a checked label). End with an assertion, not an action. Use a literal unique ASCII ID starting with a letter and containing only letters, digits, `_` or `-` (64 characters max). No queries, typing, expressions or URLs.

```json
[["hidden","answer"],["click","more"],["expanded","more"],["visible","answer"]]
```

`click` requires an enabled `button` with explicit `type="button"`. `visible` and `hidden` use Playwright visibility; a missing ID fails both. `expanded` and `collapsed` check a visible element’s `aria-expanded` value. Use deterministic updates. Target attachment waits at most 10 seconds, click actionability at most two seconds. State assertions are immediate. Only the **final** state is captured unless you add named checkpoints. Rotation rechecks the trailing assertions without clicking again. Its `recheckedOnly` receipt counts just those assertions, not earlier actions. Missing targets and failed actions produce `stepFailed`; never use an incomplete run. Compare `stepsSha256`, viewport lists and `verifiedSteps` across passes; use `sourceSha256` to identify the actual HTML bytes. Record omissions, not a pass for a different state.

**Checked labels.** `["click","text=Upgrade","upgrade"]` checks the rendered `innerText` of the unique `id="upgrade"` button before clicking that element. It never looks up a control by text alone. Match case exactly; whitespace is trimmed and collapsed. Use 1–64 Unicode letters, marks, numbers, hyphens or single spaces, starting with a letter or number. Labels appear in both replay files. Keep them synthetic and non-sensitive. Check stable pages only; this is not an atomic check against scripts changing a control mid-click.

**Swipe a local card.** On an otherwise non-interactive `div`, `section` or `article`, set `id="card" data-swipe` and `touch-action: pan-y`. Keep the surface stable, unobstructed, fully in view and at least 100×44 CSS pixels. Bind the app’s own pointer handlers. Use a reviewed offline fixture, not a live page. Do not put controls or links in the card. The driver samples nine points before the gesture; it cannot guarantee the page will not change during input.

```json
[["visible","first"],["hidden","next"],["swipe-left","card"],["hidden","first"],["visible","next"],["shot","second"],["swipe-right","card"],["hidden","next"],["visible","first"]]
```

Chromium sends touch input on touch viewports and a mouse drag on desktop. Replay checks the starting target, pointer type, direction, movement and release, not whether the app responded correctly. Assert the resulting state after **each** swipe, optionally after a bounded `wait`. Rotation repeats only trailing assertions. Inspect the intermediate and final images and try the gesture yourself before judging feel. No device or human judgment is simulated by a verdict.

**Geometry.** `["fits","board"]` checks a visible HTML element by ID in the current viewport, without scrolling. Put it last to repeat it on live rotation. Use a standards-mode page with no transforms or CSS zoom on the measured chain. Like slide fit, it checks the box intersection and scroll overflow, rounded to CSS pixels, with at most 4096 descendants. It does not detect wrong pixels inside a canvas, occlusion by a sibling, or a broken hit area. Check these separately.

**Checkpoints.** Use the `pilot` matrix for a single phone viewport: 390×844 at 3x. Example for an open/close check:

```json
[["click","upgrade"],["wait",400],["visible","shop"],["shot","open"],["press","Escape"],["hidden","shop"]]
```

Use up to four `shot` markers immediately after assertions, each with a unique label starting with a lowercase letter and using only lowercase ASCII letters, digits and hyphens (32 characters max). `press` permits only Escape; `wait` takes 1–2500 integer milliseconds, up to 5000 total. Replay budget: 60 seconds per viewport. End with an assertion for the automatic final capture. Named plans add `matrix.json` and `matrix.md` listing steps (including IDs) and images; no seed values. The rotated viewport shows the final state only. A failed assertion withholds the entire batch. Do not share before inspecting every input, report and image.

`--slides COUNT` (1–32, instead of steps) scrolls each `section.slide` into view, capturing a viewport PNG per slide and size. Limit 256 captures and 240 million pixels per batch. Use smaller matrices or split large decks. Use standards mode (`<!doctype html>`) without CSS transforms or zoom on slides, their ancestors or their HTML content. Quirks mode, unsupported geometry and missing, nested, hidden or extra slides invalidate the capture. `fit.x` and `fit.y` are the largest measured CSS-pixel excesses on each axis (rounded): the slide’s total width or height outside the browser-reported visible intersection, or HTML scroll extent exceeding a box. Deliberately scrollable regions can also be flagged. Exit 2 retains PNGs and JSON for overflow. Exit 1 indicates invalid or incomplete evidence. Check the actual images for occlusion, internal SVG content, contrast, readability and focus. No automatic visual approval.

## MP4 from an animated page

Use the separate [animate.mjs guide](ANIMATE.md) for reviewed self-contained HTML that implements `window.seek(seconds)`. This executes page code. It requires an explicit trust flag, an approved absolute Playwright package directory, local Chrome or Chromium, FFmpeg and ffprobe. Use 2–3,600 frames at 30 fps and optionally a local authorized PCM WAV that fits. Never pass active HTML through the script-free deck path or claim a still sequence records browser animation.

## MP4 from reviewed stills

Use Python 3.10+ and trusted local `ffmpeg` (libx264 and AAC) and `ffprobe`. This optional assembler makes a slide video, **not** a recording of animation. Export a flattened, opaque RGB8 PNG of each settled slide at the same even dimensions (maximum 3840 per edge). Include readable captions in the stills. Inspect each PNG before encoding. Use only local files you have permission to include, in a private working directory.

```sh
printf '%s\n' '[["opening.png",90],["detail.png",150,"detail.wav"]]' | python3 -IB "$VISUAL/movie.py" story.mp4
```

Each row is `[filename, frames, optional local voice clip]` at 30 fps. With no clips the MP4 is silent. Otherwise short or omitted voice clips are padded with silence. Supply mono 16-bit PCM WAV files at one common rate (8, 16, 24, 44.1 or 48 kHz); a long clip blocks the render instead of being cut. Inputs must be local filenames, not links or paths. Limit 60 slides, 1,800 frames each, 9,000 total. PNG limit 16 MiB each and 256 MiB combined. The output must not exist. Verify the reported frame count, then check actual playback, transitions and audible speech; an audio stream does not prove the clip is correct.

### Narrate a finished static deck

Keep the HTML intact. In an offline browser, open the reviewed deck, wait for fonts and artwork and export each settled slide at the same size. Keep captions visible and hide navigation only for capture. Check the framing and text of every PNG. A static deck needs no `window.seek` for this route.

For a local example, use `high.png` and `low.png` at 1280×720 in a fresh private folder. With permission for local speech and an already installed macOS Samantha voice, make one recording per slide. Otherwise supply authorized WAVs or deliver the HTML and state what is missing.

```sh
/usr/bin/say -v Samantha -r 170 -o high.aiff 'High water hides the rocks.'
/usr/bin/say -v Samantha -r 170 -o low.aiff 'As the tide falls, the rocks appear.'
for name in high low; do
  ffmpeg -nostdin -n -v error -i "$name.aiff" -af 'adelay=500:all=1' -ar 24000 -ac 1 -c:a pcm_s16le "$name.wav" || break
done
```

Check both files before continuing. Allow time for speech and a pause before each cut. With four seconds for the first slide and five for the next:

```sh
printf '%s\n' '[["high.png",120,"high.wav"],["low.png",150,"low.wav"]]' | python3 -IB "$VISUAL/movie.py" tides.mp4
ffprobe -v error -count_frames -show_entries stream=codec_name,nb_read_frames,duration -of json tides.mp4
```

Expect 270 H.264 frames with a cut between frames 119 and 120 (zero-based), plus AAC speech. Play the nine seconds, checking both lines against the captions. Deliver the original HTML alongside the verified movie. For actual animation use [the seekable scene path](ANIMATE.md), not this still sequence.
