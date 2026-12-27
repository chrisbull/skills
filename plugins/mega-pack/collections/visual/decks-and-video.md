<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Slide decks and narrated video

## Make a slide deck from a source

**Choose the deliverable.** For a new deck, plan the narrative before writing HTML. If asked only for a plan, return the inventory and storyboard, not a sample deck. For an existing deck, begin with the actual HTML attachment or paste the full document through `</html>`. Preserve every slide, SVG, caption and link. Never hold the HTML for an optional export. If the PPTX exporter is missing and the deck contains raw SVG, keep the drawings in HTML and report the missing export; the local text path would strip them.

1. **Inventory before HTML.** Read the whole source, including tables, notes and exceptions. Assign one ID per item, not per section. Write `ID | source location | decision or fact | reason/constraint | destination slide(s)`. Keep reasons, exceptions and figures attached to the decision they qualify. Identify the question the audience needs to answer. Open with the answer, order decisions by dependency, and close with what the reader can now decide.
2. **Budget by takeaway.** For seven sections with three or four decisions each, expect 21–28 decisions and roughly 18–25 slides. A starting allocation is slide 1 for the conclusion, slides 2–4 for section A, 5–7 for B, 8–10 for C, 11–13 for D, 14–16 for E, 17–19 for F, 20–22 for G and 23 for the implication. Map A1 → 2, A2 → 3, A3 → 4. Pair A4 with A3 only if it supports the very same takeaway; otherwise insert a slide, shift later destinations and update the inventory. Repeat for each section. Exceed the budget before dropping a decision.
3. **Write the storyboard.** Give each slide its number, source IDs, exact declarative heading, composition and evidence. Write one takeaway as the heading, not a question or topic. Try an opening `statement`, a `split` showing the mechanism, then a left-aligned `standard` slide explaining the constraint. Vary compositions with the argument; never centre three slides in a row. Read just the headings in order and fix missing links.
4. **Test the story without the source.** Hide the inventory and source. From the storyboard alone, reconstruct each decision, its rationale and any exception. Compare that account with the inventory, item by item. Add missing evidence or split crowded slides; remove unsupported claims. Recheck both directions: no source ID without a slide and no factual slide without a source. Repeat on the finished deck. Distinguish a self-check from an independent reader test.

**Only an outline or counts available?** Request the document. Return the known allocation, any mapped items and the specific gaps. Counts support a capacity estimate, not fabricated decisions, headings or a claim of complete coverage.

**Worked source:** a sketch joins a circle and a square with a line and shows no arrowhead. Keep the source inventory separate from the storyboard. Count an ID on every slide that uses it, including captions, labelled edges and exceptions in notes. Here the first caption already makes the point developed on slide 2.

| ID | Source detail and constraint | Slides |
|---|---|---|
| D1 | Sketch, left endpoint: circle | 1 |
| D2 | Sketch, right endpoint: square | 1 |
| D3 | Sketch, line: the endpoints are connected | 1, 2 |
| D4 | Sketch, neither end has an arrowhead: no direction can be inferred | 1, 2 |

| Slide / anchor | Source IDs | Actual heading | Composition | Evidence |
|---|---|---|---|---|
| 1 / drawing | D1, D2, D3, D4 | The circle and square are connected | Diagram with caption | Both ends meet a shape; the line has no arrowhead |
| 2 / review | D3, D4 | The line does not specify a direction | Left-aligned claim and implication | Neither end has an arrowhead |

**No tools or attachments:** for an HTML request, supply one complete saveable block using the supplied material, not ellipses, an outline, a future command or a filename. If the actual deck is inaccessible, ask for it; a reconstruction from supplied content must be labelled as such. Never substitute a demonstration for the user's missing deck. This standalone example corresponds to the worked source above. Save as `slides.src.html` and open locally.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Example: keeping a diagram readable</title></head>
<body><main>
<section class="slide" id="drawing"><h1>The circle and square are connected</h1>
<figure><svg role="img" aria-label="A circle connected to a square" width="100%" viewBox="0 0 240 56">
<path d="M48 28H192" stroke="currentColor" stroke-width="3"></path>
<circle cx="38" cy="28" r="12" fill="currentColor"></circle><rect x="190" y="16" width="24" height="24" fill="currentColor"></rect>
</svg><figcaption>The line connects the circle and square; it does not specify a direction.</figcaption></figure>
<a href="#review">Next: direction</a></section>
<section class="slide" id="review"><h2>The line does not specify a direction</h2>
<p>Neither end has an arrowhead. A connection alone does not show which shape sends data.</p><a href="#drawing">Back to the drawing</a></section>
</main></body></html>
```

**Editable bar example.** For a supplied six in January and three in February, use this section in a passive slide document (start with `<!doctype html><html><head><title>Months</title></head><body>` and end with `</body></html>`). Set `$VISUAL` to the trusted `toolkit/visual` directory.

```html
<section class="slide">
<h2>January recorded twice February’s count</h2>
<figure><ve-bars max="6"><ve-bar value="6">January</ve-bar><ve-bar value="3">February</ve-bar></ve-bars>
<figcaption>Counts supplied for January and February.</figcaption></figure>
</section>
```

Run `python3 -IB "$VISUAL/deck.py" --figures months.pptx < months.src.html` with a new output name. Inspect the slide in the target editor. Select one rectangle and edit one label separately, then undo. These are editable shapes, not a screenshot or a linked spreadsheet. Change the source and re-export to rescale values.

**Build only when requested.** Set `VISUAL` to the trusted `toolkit/visual` directory. In a new approved folder, turn the storyboard into `slides.json`: a deck `title` and ordered `slides` as in `examples/slides.json`. For each slide use its takeaway as `title`, optional `text` and `layout`. A `statement` has no figure; a `split` requires one. Keep the source ID map beside the storyboard, not as extra JSON fields. Preserve visible citations in text or captions, labels and a common zero baseline for bars. Run `python3 -IB "$VISUAL/start.py" deck --source slides.src.html < slides.json`. Check the resulting headings against the storyboard, then run `python3 -IB "$VISUAL/render.py" slides.html < slides.src.html`; use `-` for complete HTML on stdout. Preserve a finished HTML deck as-is; do not feed active HTML to the passive renderer.

For reviewed output run `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/../hundredx/shots.mjs" slides.html quick --slides 2 --playwright "$PLAYWRIGHT"` for exactly two slides. Set `PLAYWRIGHT` to the absolute directory of an approved local package. Substitute the storyboard count (1–32 per run; split longer decks into reviewed batches). Expect one phone and one desktop image per slide. Inspect every heading, caption and lower edge; fix nonzero fit excess and recapture. The ten-box ceiling is per slide, not per panel: split larger diagrams at a meaningful boundary or group related nodes and retain the details.

**Budget.** Each slide is one `100dvh` with no scrolling.

| Type | Holds at most |
|---|---|
| Title or full-bleed | a heading and a subtitle |
| Divider | a number, a heading and a subhead |
| Content | a heading and five bullets of two lines or fewer, or a heading and one figure |
| Split | two panels, each within its own type's limits |
| Diagram | a heading and one SVG figure: ten boxes or fewer, labels 18 px or larger, edges 2 px or thicker |
| Dashboard | a heading and six KPIs; the hero value six characters or fewer |
| Table | a heading and eight rows; continue on the next slide |
| Code | a heading and ten lines |
| Quote | 25 words or fewer, and an attribution |

- One focal point per slide. Body text 18 px or larger, in the sans; the display face for headings only. Prefer a figure to bullets.
- Measure diagram labels in **rendered CSS pixels**, not viewBox units. Prefer reflowing HTML labels outside a scaled illustration (minimum 18px), or use a diagram sized 1:1 without a shrink transform. In a supplied SVG start with node text 24, edge labels 18 and strokes 2.5, but check the final scale in both dimensions. A 24-unit label at 0.6 scale is only 14.4px. For an unskewed 2D label after fonts load, use its `m = label.getScreenCTM()` and `parseFloat(getComputedStyle(label).fontSize) * Math.hypot(m.c, m.d)` in an external browser check. A missing matrix is unverified. Check every label and the 2px minimum visible strokes at the target size, on either side of breakpoints, and in short landscape windows. Split the diagram at a meaningful boundary or reflow it instead of shrinking, clipping or hiding nodes. Never rely on a width-only breakpoint: height can also shrink the viewBox.
- Type in `clamp(px, vw, px)`, not `rem`. At `max-height` 700, 600 and 500 px, reduce padding and hide decoration.
- Editorial register by default; metrics or architecture may use Instrument or Blueprint.
- Scrollable content (`.diagram-shell`, `.table-scroll`, `.code-scroll`, form fields) must sit where the engine can pause slide keys.
- Preserve any supplied template’s engine and delivery checks. Do not require a template or insert active code into passive source.

**Delivery check.** `overflow: hidden` clips silently. With `prefers-reduced-motion: reduce` on, load the deck at its target size and again at about 1280 × 600. Inspect every slide and split or cut any overflow. Use a supplied template’s diagnostics only when present; the passive renderer does not run an in-page fit check.

**Deliver the HTML, then address PPTX only on request.** Attach the actual file or paste the entire document. Check its slide count, drawings, captions and links against the original. A filename, proposed command or offer to export later is not the deck. HTML remains the source: the PowerPoint paths lose animation, navigation, custom fonts, live diagrams and JavaScript.

- **Missing exporter or unsupported deck:** name the missing capability and state which files were actually made. For example, after returning an SVG deck: “The PPTX exporter is unavailable. No PPTX was made. The HTML preserves your diagrams and captions.” `deck.py --figures` rejects raw SVG; the text path drops figures, SVG and captions. Do not install a replacement, silently flatten to screenshots or return a text-only deck. Ask before simplifying the drawings, then check the revised shapes against the originals.
- **Supported figures:** even without a third-party exporter, `python3 -IB "$VISUAL/deck.py" --figures slides.pptx < slides.src.html` makes editable shapes for one linear flow (2–4 nodes) or bars (1–5) per slide, including a sibling `figcaption` inside the figure. Verify XML shape counts, arrows, proportions, values and captions, then edit a label in the target reader. Report unperformed checks.
- **Agreed text-only output:** `python3 -IB "$VISUAL/render.py" slides.pptx < slides.src.html` keeps headings, paragraphs, list items, table rows and `pre`. Keep the takeaway outside each figure.

## Make a narrated video from a source

**A finished deck is not a movie.** If `visual-explainer-video` is missing, return the actual finished HTML first, including captions, narration lines, navigation and authorized assets. Attach the deck or paste the complete document in one block and explain how to open it locally. Then name the missing command and the actual outcome. If no compatible export succeeded, say “No MP4 was made.” Never install the original package, invent a download link or substitute a demonstration. If the file itself is unavailable, request it rather than claiming to have delivered it.

**Choose a compatible local export.** Set `VISUAL` to the trusted `toolkit/visual` directory. Use a fresh approved output folder, local FFmpeg and ffprobe. Check what the source actually provides:

- **Motion or timed reveals:** use `animate.mjs` with a reviewed self-contained page implementing `window.seek(seconds)`, an approved local Playwright installation and Chrome or Chromium. An ordinary slide deck cannot simply be passed in. For a click-driven deck, keep the original and prepare a separate export page. Remove navigation side effects and free-running timers. Use a cumulative table of start frames, select the last start not after frame `f`, reset the scene from source data and draw it at `(f-start)/30` seconds. Check both sides of each cut and seek backwards. If adaptation is unavailable, stop at HTML unless the reader accepts a slide video.
- **Approved stills only:** use `movie.py` with local PNGs. This does not record motion or read deck HTML. Include captions in the images. Neither path generates speech: a narrated export needs approved voice recordings. Identify a missing dependency, seek implementation or audio track precisely and say what input is needed to resume.

**Slide video with narration.** Use the approved host to export each settled slide to a matching opaque 8-bit RGB PNG (same even dimensions); retain captions. Record a clean approved WAV for each scene, or request authorized local recordings. No credential implies permission. Use a common sample rate and mono 16-bit PCM. Listen, measure and retake overlong lines rather than truncating them. For exactly 90 seconds at 30 fps, allocate 2700 frames across eight scenes, e.g. 300, 360, 360, 360, 360, 360, 300, 300. Put one `[png, frames, wav]` row per scene in a JSON array in `scenes.json`. Run `python3 -IB "$VISUAL/movie.py" narrated.mp4 < scenes.json` from that private folder; check every transition, title, caption, voice and pause, then verify durations and streams with ffprobe. Missing voice is not a narrated delivery.

**Two stills, silent.** For a six-second equal split use exactly `[ ["a.png",90], ["b.png",90] ]` (compact form `[["a.png",90],["b.png",90]]`) in `scenes.json` and `python3 -IB "$VISUAL/movie.py" silent.mp4 < scenes.json`. This assembler always uses 30 fps. Require 180 decoded frames, six seconds, no audio, image A at 0 and 89, B at 90 and 179. Use `ffprobe -v error -count_frames -show_entries stream=codec_type,duration,nb_read_frames -of json silent.mp4` and inspect extracted stills, not just the exit code.

**Without tools**, a new story can still be delivered as complete, saveable HTML from the supplied content. Do not invent missing scenes. This independent example shows a script and captions, not recorded speech or timed playback. Save as `story.src.html`; open locally and use Next and Back.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Example: reading a cut</title></head>
<body><main>
<section class="slide" id="before"><h1>The first caption belongs to the outgoing scene</h1>
<p>Narration: Finish reading the first line before changing the picture.</p>
<p>Caption: Finish the first line.</p><a href="#after">Next: after the cut</a></section>
<section class="slide" id="after"><h2>The new caption replaces the old one</h2>
<p>Narration: After the cut, show the new line on its own.</p>
<p>Caption: Start the next line.</p><a href="#before">Back to the previous scene</a></section>
</main></body></html>
```

**Make an MP4 only on request and with a known, compatible path.** Check the HTML on a desktop and a narrow phone; verify the captions and links and distinguish actual inspection from planned checks. For video, also inspect at the exact capture size.

- **New film:** start with the script and evidence, then schedule each beat from approved recordings or the silent timing below. Preserve scene order, line IDs, source, caption, frame range and voice status.
- **Timed HTML:** include the clock model in the scene contract. A deck written for a virtual browser clock can advance CSS animations, Web Animations, timers and animation-frame callbacks with that clock. Embedded video, audio and late-loaded content do **not** follow it. Advancing the clock cannot undo callback mutations on a reverse seek.
- **Local clock:** `animate.mjs` does **not** advance those timers. It awaits optional `window.ready`, then calls `await window.seek(frame / 30)` for each frame. Resolve assets before frame zero. Pause effects and set their positions and captions explicitly from the supplied time. Pre-render or exclude independent media; page audio is not captured. Check A → B → A for identical pixels. A running animation, static film or changed first frame on replay fails export.

**Script.**

- One claim per scene, in one to three sentences. Run 45–120 seconds over 6–12 scenes. Open on a hook; close on the one line to remember.
- Sentence N starting is beat N, so the picture changes on every sentence.
- Write for the ear: spell out numbers and symbols; no abbreviations with periods, since sentences split at `.`, `!` and `?`. Every number comes from the source.

**Animated page contract.** Follow `toolkit/visual/ANIMATE.md`. Reviewed self-contained local HTML only, all assets inline. No uploads, live network, user browser profile or external script. The page executes JavaScript; offline is not a security boundary.

- Target 1280 × 720 by default. Lay out at the actual capture size. Expose `window.seek(seconds)` and optionally a `window.ready` promise. The exporter waits for the page, seeks at frame / 30 and captures the rendered pixels. Derive every element’s visibility and position from that time even after a backwards seek. Avoid real-time timers, autonomous animations and embedded media playback.
- Define start times for each scene and sentence. Allow 0.5 s before the first sentence, 0.3 s between sentences and 0.9 s after the last. For silent captions allow 2.5 words per second, minimum 1.5 s. Hold an empty scene for 3 s. Show only the current scene and any outgoing crossfade. Render captions with the picture.
- For each seek, find the last start time ≤ the supplied seconds. Recompute the scene and beat number, then set `data-beat` and any outgoing `data-was` in the page itself. For cumulative reveals, set `scene.dataset.beat` to the space-separated active tokens (e.g. `1 2` on sentence two), so `[data-beat~="2"] .diagram` reveals the diagram and continues to match at `1 2 3`. Clear outgoing attributes when no longer in the crossfade, including on reverse seeks. Assign `outgoing.dataset.was` from the previous scene’s final tokens only while fading. An existing deck relying on `ve:beat` or `ve:leave` must be adapted; the exporter does not emit those events. Rebuild transitions from elapsed time, not past events.

**Silent reveal example.** In `toolkit/visual/examples/scene.html` the caption changes in the same seek as the picture, not in a separate player. At 1280 × 720 keep all body text at least 24 px; reserve rows 608–719 exclusively for captions. No voice track or key is needed. The example has its own fixed six-second timing; use the script timing above for new scenes.

| Frame at 30 fps | Active scene and caption | Diagram check |
|---|---|---|
| 0–59 | First, `data-beat="1"`, first sentence | Hidden |
| 60–119 | First, `data-beat="1 2"`, second sentence | `[data-beat~="2"]` reveals it |
| 120–131 | Second, `data-beat="1"`, closing sentence | First scene keeps `data-was="1 2"` during its fade |
| 132–179 | Second alone, closing sentence | First hidden, no stale `data-was` |

Seek from 132 back to 59. The first caption must return without the diagram. If a reveal sticks, clear both attributes on every scene and recompute them on every seek.

**Look.**

- One register, one accent, hand-drawn SVG, one colour scheme. Allow a still hold for reading; use motion to show the change, not to disguise a static export.
- For a phone held sideways: body text 24 px or more; labels 15 px or more; headings 48–88 px; diagram nodes 22; edge labels 17; strokes 2 (hot path 3.5). Keep text 64 px from the sides, 48 px from the top, and leave the bottom 112 px for captions.
- Each beat changes one thing and settles within about 1.5 s; draw paths in with `pathLength` and `stroke-dashoffset`, count numbers up, and keep one focal point per beat. Keep diagrams under eight visible boxes.
- For a stepped SVG replay, set the active part from the beat index and completed parts from earlier indices on each seek. Define these styles inline. Do not rely on an external kit.

**Voice decision.** For silence or no authorized recording, burn in captions and omit audio. If narration is required but unavailable, report it and offer a clearly labelled silent preview. Prefer authorized local clips. For separately approved ElevenLabs narration, specify `ELEVENLABS_API_KEY` **by environment variable name only** in the recording workflow; the authorized provider client resolves it, not the assistant, page or local exporter. Never read, print, embed or transmit the key yourself. A configured variable does not authorize voice use, uploads, cloning or charges. Confirm the voice rights, lines, service and cost before any external work.

Keep one clip per line ID. Skip an existing valid clip only when its line and settings match. Write new clips to private temporary files, validate words and duration, then rename on success without overwriting approved originals. For the still assembler use mono PCM16 WAV at one common sample rate. Extend short scenes; never cut speech.

**Inspect before encoding.** On a reviewed trusted page capture the actual frames with final captions. For example, in `toolkit/visual/examples/scene.html`, frame 60 of 180 reveals the diagram, and frames 120–131 carry the outgoing `data-was`. Set `VISUAL` to the trusted toolkit directory and `PLAYWRIGHT` to the approved absolute local package directory. This writes one PNG without starting an encoder:

```sh
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" "$VISUAL/examples/scene.html" reveal.png --frames 180 --still 60 --playwright "$PLAYWRIGHT"
```

Choose fresh names and actual indices from the timing sheet for **every scene**, each reveal, both sides of cuts and the last caption frame. Open each PNG at native size, read every line and check edges, diagram state and caption clearance. Record inspected IDs. A file listing or receipt is not inspection. Stop at HTML if any frame is missing, unreadable or unchecked. Fix, recapture and inspect again after changes.

**Encode only after inspection.** For the reviewed silent example, omit `--audio`. No narration key or voice clip? Keep captions burned into the picture. If narration was requested, a silent preview needs the reader's agreement and is not the final film.

```sh
MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" "$VISUAL/examples/scene.html" beats.mp4 --frames 180 --playwright "$PLAYWRIGHT" &&
ffprobe -v error -count_frames -show_entries stream=codec_type,width,height,r_frame_rate,duration,nb_read_frames -of json beats.mp4
```

Expect one video stream, 1280 × 720, 30 fps, 180 decoded frames, six seconds and **no audio stream**. Step through frames 59/60, 119/120 and 131/132 in the actual MP4. Compare diagram visibility and the burned-in captions with the table, including the final frame. A probe cannot tell whether captions are readable.

For other pages substitute the reviewed HTML, actual frame count and size; add `--audio voice.wav` only for a checked, authorized mix. See `toolkit/visual/ANIMATE.md` for limits. Inspect the endpoints, transitions, duration and voice alignment. Deliver the verified MP4 next to the HTML; give the path, duration and voice status only for a real output.

**Live web app walkthrough.** Record the real app with a Playwright script, not the renderer.

1. Use a trusted local runner and an approved session. Do not extract a profile, export authentication files or request credentials. Rehearse the authorized actions in a disposable environment, noting the start URL and a locator per control. Mask private data.
2. One action and one sentence per step, with a title step first and a closing step.
3. Record at 1280 × 720 with `recordVideo` and an `addInitScript` cursor. Move with `page.mouse.move(x, y, { steps: 25 })` before each click. After each action, wait for the step's clip plus about 0.8 s, and note each step's start.
4. With ffmpeg, place each clip at its start (`adelay`, then `amix`), mux, and trim the blank lead-in. Without approved clips, show each sentence as an on-page caption.

**Done when:** every scene is read in its stills; the MP4 path, length and voice status are reported, or the missing command is named; no key is printed.
