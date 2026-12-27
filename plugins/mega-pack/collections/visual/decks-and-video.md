<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Slide decks and narrated video

## Make a slide deck from a source

**Two separate deliveries.** Use `python3 -IB "$VISUAL/start.py" deck --source slides.src.html < slides.json` in the approved output directory; require success. Provide title and `slides`, each with title and optional text and figure. For bars use `{ "max":10, "bars":[{"label":"A","value":10},{"label":"B","value":5}], "caption":"B is half of A" }`. Preserve labels and a common zero baseline. Render the original source with `python3 -IB "$VISUAL/render.py" slides.html < slides.src.html`. After reviewing it run `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/../hundredx/shots.mjs" slides.html quick --slides 2` for exactly two slides (change the count to match). Inspect every phone and desktop image, including lower edges. Treat nonzero fit excess as a defect, not a successful export.

Deliver usable HTML first: provide the verified file or its complete self-contained source, not a future command or an invented attachment. A missing third-party exporter does **not** rule out PPTX. For requested, supported editable shapes run the bundled `python3 -IB "$VISUAL/deck.py" --figures slides.pptx < slides.src.html`; no third-party slide package is needed. Inspect the slide XML for separate shapes and text, check bar widths against value ratios, then open in the target viewer and edit a label to confirm. Report any unperformed checks. Never substitute screenshots or a text-only export without agreement.

**If the PPTX exporter is missing, include the deck in this reply.** Attach the actual HTML or paste the complete document, not a plan, filename or command. Say which exporter is missing, whether a PPTX was produced and why HTML remains the source: the PowerPoint paths lose navigation, motion, live diagrams, custom fonts and scripts. Preserve each supplied SVG and caption; ask before redrawing. If the actual material is unavailable, request it and provide a labelled, ready-to-save example, never a reconstruction. Save this example as `slides.src.html`, open locally and follow Next. It needs no renderer.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Example: keeping a diagram readable</title></head>
<body><main>
<section class="slide" id="drawing"><h1>A caption keeps the relationship clear</h1>
<figure><svg role="img" aria-label="A circle connected to a square" width="100%" viewBox="0 0 240 56">
<path d="M48 28H192" stroke="currentColor" stroke-width="3"></path>
<circle cx="38" cy="28" r="12" fill="currentColor"></circle><rect x="190" y="16" width="24" height="24" fill="currentColor"></rect>
</svg><figcaption>The line connects the circle and square; it does not specify a direction.</figcaption></figure>
<a href="#review">Next: check the caption</a></section>
<section class="slide" id="review"><h2>Read the caption without the drawing</h2>
<p>Can you tell what is connected and what the line leaves open?</p><a href="#drawing">Back to the drawing</a></section>
</main></body></html>
```

Budget before markup. For a typical seven-section narrative start with 23 slides: one opening, three per section and one conclusion. Map the actual decisions, combining related items only if each remains readable. Aim for 18–25 here. The ten-box ceiling is per slide, not per panel. For twelve nodes split at a meaningful boundary across slides, or group related nodes into at most ten labelled units and preserve the details outside the drawing.

A slide deck turns a source into scenes with one claim each. The picture changes as the reader moves on.

**Tools.** Follow `toolkit/visual/USAGE.md`. The bundled `render.py` converts a supported source to offline HTML and, by default, editable text-only PPTX. For supported diagrams use the separate native export in `toolkit/visual/DECK.md`. The optional `movie.py` assembles reviewed stills. The original package is not needed.

Build from the supplied source. Follow the rules below. Produce one self-contained HTML page. Before delivery check that each slide fits, all source items are covered and delivery checks pass. Unless already constrained by the design, alternate left-aligned content with centred statements; never centre consecutive slides. Use the PPTX section only on request.

**Narrative.**

1. Inventory every source item (sections, rows, decisions, details) and map each to a slide. Add slides rather than drop content; seven sections usually need 18–25 slides.
2. Before any HTML, write one row per slide: number | covered source IDs | takeaway as the actual heading | composition | evidence. A section name alone is not a takeaway. Vary `layout` as in `toolkit/visual/examples/slides.json`: `statement` for centred text, `split` beside a figure, `standard` for the next left-aligned claim. Use only supplied decisions. If the source is missing, give the allocation and request the document rather than inventing headings.
3. Test it: a reader who never saw the source must be able to rebuild every major point.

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

**PPTX (only when asked).** Deliver the HTML deck as the source of truth even when the requested exporter is missing. Neither bundled PowerPoint path preserves animation, navigation, custom fonts, live diagrams or JavaScript. Put the takeaway in a heading or paragraph outside each figure.

- `deck.py --figures` accepts one static 2–4 node linear flow or 1–5 bars per visual slide. A `figcaption` beside that supported chart inside its `figure` becomes editable text. **Raw SVG is rejected**, not converted: neither its internal labels nor its caption become a PowerPoint figure. Check arrows, numbers, proportions and captions against the source.
- For agreed text-only output use `python3 -IB "$VISUAL/render.py" slides.pptx < slides.src.html`. It exports headings, paragraphs, list items, table rows and `pre` from each `section.slide`, excluding SVG, figures and `figcaption`. Preserve essential caption text as a separate paragraph; this does not preserve the drawing.
- If evidence cannot transfer faithfully, keep the actual SVG and captions in the delivered HTML. `toolkit/visual/examples/replay.src.html` shows the complete structure, not substitute content. When no compatible export succeeded, name the missing exporter or unsupported feature and state no PPTX was made. Ask before simplifying. If the deck itself is unavailable, request its source instead of inventing a replacement.

## Make a narrated video from a source

**Missing exporter: deliver the HTML now.** For a finished deck attach the original or paste its complete HTML unchanged, including captions and narration text. For example, if blocked: “Open the attached HTML locally. The `visual-explainer-video` command is missing; no MP4 was made.” Say “attached” only for a real attachment. Never substitute instructions for the page. If the actual deck is inaccessible, ask for it and offer this clearly labelled example instead of claiming to have delivered it. Save as `story.src.html` and open locally; use Next and Back to read the captions. This is a silent storyboard, not timed playback or an MP4.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Example: reviewing a cut</title></head>
<body><main>
<section class="slide" id="last"><h1>Check the end of the first scene</h1>
<p>Caption: Read the last line before the cut.</p><a href="#first">Next: after the cut</a></section>
<section class="slide" id="first"><h2>Check the opening of the next scene</h2>
<p>Caption: The new line should replace the old one.</p><a href="#last">Back to the previous scene</a></section>
</main></body></html>
```

**Choose the actual clock.** The original renderer advances supported CSS animations and timers on its virtual frame clock. Video, audio and late-loaded content do **not** follow it. Resolve asynchronous assets before frame zero; pre-render or exclude independent media. Advancing a clock is not random access: ordinary CSS progresses from its start time, while timer callbacks mutate state as they fire. Seeking backwards does not undo those mutations. A slow capture can also advance wall time between frames. Derive the whole scene from the requested timestamp; for CSS effects pause and set their animation time explicitly. Test A → B → A and compare both A frames.

The bundled `animate.mjs` does **not** advance that clock. It awaits optional `window.ready` at frame zero, calls and awaits `window.seek(frame / 30)` on every frame and waits for image decoding and fonts. Pause animations and set their positions explicitly. A running animation, unchanged film or different pixels on repeating frame zero fails capture. Check reverse seeks and cuts too; no wall-time timer or late arrival should determine a reveal.

For a complete silent example inspect `toolkit/visual/examples/scene.html` and the command in `toolkit/visual/ANIMATE.md`. Frame 60 of 180 reveals the diagram on sentence two, frames 120–131 crossfade with `data-was` on the outgoing scene. Check the adjacent frames and reverse to zero. Only after the inspection below, for two approved stills instead, `printf '%s\n' '[["first.png",90],["second.png",90]]' | python3 -IB "$VISUAL/movie.py" clip.mp4` cuts at frame 90. Verify six seconds at 30 fps and no audio stream with ffprobe.

**Stop before encoding.** Keep an ordered scene manifest with ID, narration line, frame range, evidence source and voice status. First capture stills at the output size with final captions visible. Open each image at native size, read every line and inspect the drawing, edges and caption clearance. For motion include each reveal, both sides of every cut and the last caption frame. Record the inspected frame IDs and any fixes. A directory listing, dimensions or a planned check is not inspection. If even one still is missing, unreadable or unchecked, stop at HTML; fix, recapture and inspect again before encoding. A configured `ELEVENLABS_API_KEY` is not consent and is not an input to these local exporters. Do not read or print it. If voice is requested, use authorized local clips or obtain separate authorization for the specific recording workflow, text, voice rights, uploads and charges. Without it, deliver captions and a silent version, explicitly marked. Report missing recordings, not synthesized results that do not exist.

Make an MP4 only on request. Hand over the existing HTML first, unchanged, with a working playback instruction. If `visual-explainer-video` or another third-party exporter is missing, name it but **use the compatible bundled path** when available. Do not require installation. Both local paths need FFmpeg and ffprobe. `movie.py` assembles approved, matching RGB PNG stills and optional WAV clips; it cannot animate HTML. For a reviewed, seekable active page use `animate.mjs` as below. A passive `render.py` deck has no executable motion. Never substitute stills for requested animation. If no compatible render succeeded, report the actual blocker and no MP4. If no deck was supplied, request it; never invent a path.

Keep the source HTML, script and time of each cut. Write one spoken sentence and a corresponding visible claim per beat, from hook through conclusion. Build the timeline from approved audio lengths, never by guessing a provider’s voice speed.

**Script.**

- One claim per scene, in one to three sentences. Run 45–120 seconds over 6–12 scenes. Open on a hook; close on the one line to remember.
- Sentence N starting is beat N, so the picture changes on every sentence.
- Write for the ear: spell out numbers and symbols; no abbreviations with periods, since sentences split at `.`, `!` and `?`. Every number comes from the source.

**Animated page contract.** Follow `toolkit/visual/ANIMATE.md`. Reviewed self-contained local HTML only, all assets inline. No uploads, live network, user browser profile or external script. The page executes JavaScript; offline is not a security boundary.

- Target 1280 × 720 by default. Lay out at the actual capture size. Expose `window.seek(seconds)` and optionally a `window.ready` promise. The exporter waits for the page, seeks at frame / 30 and captures the rendered pixels. Derive every element’s visibility and position from that time even after a backwards seek. Avoid real-time timers, autonomous animations and embedded media playback.
- Define start times for each scene and sentence. Allow 0.5 s before the first sentence, 0.3 s between sentences and 0.9 s after the last. For silent captions allow 2.5 words per second, minimum 1.5 s. Hold an empty scene for 3 s. Show only the current scene and any outgoing crossfade. Render captions with the picture.
- For each seek, find the last start time ≤ the supplied seconds. Recompute the scene and beat number, then set `data-beat` and any outgoing `data-was` in the page itself. For cumulative reveals, set `scene.dataset.beat` to the space-separated active tokens (e.g. `1 2` on sentence two), so `[data-beat~="2"] .diagram` reveals the diagram and continues to match at `1 2 3`. Clear outgoing attributes when no longer in the crossfade, including on reverse seeks. Assign `outgoing.dataset.was` from the previous scene’s final tokens only while fading. An existing deck relying on `ve:beat` or `ve:leave` must be adapted; the exporter does not emit those events. Rebuild transitions from elapsed time, not past events.

**Look.**

- One register, one accent, hand-drawn SVG, one colour scheme. No frame is ever still: add slow ambient motion (drifting light, a slow grid pan or faint grain).
- For a phone held sideways: body text 24 px or more; labels 15 px or more; headings 48–88 px; diagram nodes 22; edge labels 17; strokes 2 (hot path 3.5). Keep text 64 px from the sides, 48 px from the top, and leave the bottom 112 px for captions.
- Each beat changes one thing and settles within about 1.5 s; draw paths in with `pathLength` and `stroke-dashoffset`, count numbers up, and keep one focal point per beat. Keep diagrams under eight visible boxes.
- For a stepped SVG replay, set the active part from the beat index and completed parts from earlier indices on each seek. Define these styles inline. Do not rely on an external kit.

**Check and render.**

1. Burn in captions before capturing the review stills. Use only approved local voice clips; otherwise keep the export silent. A saved key does not authorize uploads, cloning, generation or charges.
2. Capture each scene at its target size after fonts settle. Open and read every still before encoding. Fix clipped, crowded, empty or misleading frames and repeat. For motion, also seek between holds and across cuts. Any change to text, timing or layout requires another check.
3. For stills, run `python3 -IB "$VISUAL/movie.py" story.mp4 < scenes.json` with the approved scene order, frame counts and optional voice clips. For an approved active page, a three-second silent example is `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" scene.html film.mp4 --frames 90 --playwright "$PLAYWRIGHT"`. Set `PLAYWRIGHT` to the absolute trusted local package directory. Add `--audio voice.wav` for the approved mix only after verifying its length fits. Set the frame count from the script and mix at 30 fps. Check the frame, audio and runtime limits in `ANIMATE.md` before starting; split overlong work into timed segments with a separately verified join, or report the limit. Inspect the first and last scene, every transition, voice alignment and duration.
4. Deliver the HTML beside a verified MP4 in the authorized output directory. Report its path, length and voice status. Do not claim a file or check that did not succeed.

**Voice clips.** Maintain a list of stable line IDs and text so only changed lines need new recordings. For a separately approved recording workflow make one clip per line. Reuse an existing clip only if its line and settings still match. Write new recordings to private temporary files, validate each result and rename only on success, without replacing approved originals. Check words and duration against the script. Match each approved local clip to its line and preserve the original files. For the still assembler use mono 16-bit PCM WAV, one sample rate throughout, and extend short scenes rather than cutting speech.

**Live web app walkthrough.** Record the real app with a Playwright script, not the renderer.

1. Use a trusted local runner and an approved session. Do not extract a profile, export authentication files or request credentials. Rehearse the authorized actions in a disposable environment, noting the start URL and a locator per control. Mask private data.
2. One action and one sentence per step, with a title step first and a closing step.
3. Record at 1280 × 720 with `recordVideo` and an `addInitScript` cursor. Move with `page.mouse.move(x, y, { steps: 25 })` before each click. After each action, wait for the step's clip plus about 0.8 s, and note each step's start.
4. With ffmpeg, place each clip at its start (`adelay`, then `amix`), mux, and trim the blank lead-in. Without approved clips, show each sentence as an on-page caption.

**Done when:** every scene is read in its stills; the MP4 path, length and voice status are reported, or the missing command is named; no key is printed.

### Details to cover

- Start from verified source facts. Preserve grounding, sequence, intent and timing when adapting to a local renderer.
- If live checks or export were unavailable, return the HTML and script and specify exactly what was not run.
