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
- This is not a full kit runtime. No conditional plan engine, executable models, special shapes, external assets, host integration or automated contact sheet. For reviewed self-contained HTML use the [slide-fit and interaction checks](../hundredx/USAGE.md#replay-or-check-slides); they cannot verify the PPTX. Separate movie helpers are described below. Unsupported elements can fail validation. Check the actual page in an approved browser (include a narrow viewport, scrolling figures and short slides), or disclose the missing check. Do not install upstream tools to fill gaps.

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
