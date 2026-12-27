<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Slide decks and narrated video

## Make a slide deck from a source

**Two separate deliveries.** Use `python3 -IB "$VISUAL/start.py" deck < slides.json > slides.src.html` in a fresh directory with no-clobber; require success. Provide title and `slides`, each with title and optional text and figure. For bars use `{ "max":10, "bars":[{"label":"A","value":10},{"label":"B","value":5}], "caption":"B is half of A" }`. Preserve labels and a common zero baseline. Render the original source with `python3 -IB "$VISUAL/render.py" slides.html < slides.src.html`. After reviewing it run `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/../hundredx/shots.mjs" slides.html quick --slides 2` for exactly two slides (change the count to match). Inspect every phone and desktop image, including lower edges. Treat nonzero fit excess as a defect, not a successful export.

For editable shapes use `python3 -IB "$VISUAL/deck.py" --figures slides.pptx < slides.src.html`. Inspect the slide XML for separate shape and text elements, check bar widths against value ratios, then open in the target viewer and edit a label to confirm. Structural checks alone do not prove reader fit. If no working exporter is installed, deliver the HTML deck, state explicitly that the PPTX exporter is missing, and mark the PPTX unmade. Never substitute flattened screenshots or the text-only exporter without agreement.

Budget before markup. For a typical seven-section narrative start with 23 slides: one opening, three per section and one conclusion. Map the actual decisions, combining related items only if each remains readable. Aim for 18–25 here. The ten-box ceiling is per slide, not per panel. For twelve nodes split at a meaningful boundary across slides, or group related nodes into at most ten labelled units and preserve the details outside the drawing.

A slide deck turns a source into scenes with one claim each. The picture changes as the reader moves on.

**Tools.** Follow `toolkit/visual/USAGE.md`. The bundled `render.py` converts a supported source to offline HTML and, by default, editable text-only PPTX. For supported diagrams use the separate native export in `toolkit/visual/DECK.md`. The optional `movie.py` assembles reviewed stills. The original package is not needed.

Build from the supplied source. Follow the rules below. Produce one self-contained HTML page. Before delivery check that each slide fits, all source items are covered and delivery checks pass. Unless already constrained by the design, alternate left-aligned content with centred statements; never centre consecutive slides. Use the PPTX section only on request.

**Narrative.**

1. Inventory every source item (sections, rows, decisions, details) and map each to a slide. Add slides rather than drop content; seven sections usually need 18–25 slides.
2. Give each slide one takeaway, stated in its heading. Vary the composition (centred, left, right, split, bleed). Never put three centred slides in a row.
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
- Figures: node text 24, edge labels 18, strokes 2.5 (hot 3.5), arrowheads 16 in `userSpaceOnUse`, `max-height: 56dvh`. Below 768 px, keep the SVG at `min-width: 720px` in a scroll wrapper.
- Type in `clamp(px, vw, px)`, not `rem`. At `max-height` 700, 600 and 500 px, reduce padding and hide decoration.
- Editorial register by default; metrics or architecture may use Instrument or Blueprint.
- Scrollable content (`.diagram-shell`, `.table-scroll`, `.code-scroll`, form fields) must sit where the engine can pause slide keys.
- Copy the template's ENGINE, CHROME and DELIVERY CHECK blocks as they are. Restyle only the rest.

**Delivery check.** `overflow: hidden` clips silently. With `prefers-reduced-motion: reduce` on, load the deck at its target size and again at about 1280 × 600. The template outlines failing slides (red for overflow, amber for autoFit) and logs "Slide delivery check failed". Split or cut until it logs "passed".

**PPTX (only when asked; if `--pptx` is in the arguments, strip that flag before you read the source).** Build the HTML first, then export. Tell the user the HTML stays the source: the PPTX has no animation, navigation, custom fonts, live diagrams or JavaScript. When the figures are essential, use `python3 -IB "$VISUAL/deck.py" --figures slides.pptx < slides.src.html` on the passive source, not the rendered document. Use one static 2–4 node linear flow or 1–5 bars per visual slide. These are editable shapes, arrows, numbers and captions, not live charts. Compare the direction of every arrow and each bar with the source. For unsupported evidence split or simplify with permission, or deliver the HTML and explain the limitation; do not silently drop it. The default text-only exporter (`render.py`) reads each `section.slide`'s headings, subtitles, lists, paragraphs, tables and `pre`, and drops SVG, figures and captions. Give each figure slide its claim in a `<p class="slide__body">`. If the exporter is missing, give the actual HTML file or its complete source first; name the missing exporter and report no PPTX. Don’t say a file is attached unless it is. If the deck itself is unavailable, say exactly what source is needed instead of inventing a replacement.

## Make a narrated video from a source

**Choose the actual clock.** CSS animations and timers can follow a renderer’s virtual clock when it explicitly controls both. Embedded video, audio and late-loaded assets do not follow that clock. The native animated-page path instead requires a deterministic seek function: derive each reveal from the requested frame, preload reviewed assets, and verify repeated seeks in both directions. Never depend on elapsed wall time, network arrivals or a timer firing during capture.

For two approved RGB PNGs, `printf '%s\n' '[["first.png",90],["second.png",90]]' | python3 -IB "$VISUAL/movie.py" clip.mp4` makes 180 frames at 30 fps with no voice files. Check decoded frames 0, 89, 90 and 179; verify six seconds, frame count, cut position and absence of an audio stream with ffprobe. For narration identify the credential only as `ELEVENLABS_API_KEY`; never read, print or put it in source. Obtain voice, upload and cost permission separately or use authorized local WAVs. If a required renderer is absent and local alternatives cannot handle the source, hand over the unchanged deck HTML explicitly, state that no MP4 was made and identify the missing capability. Do not install an upstream package as a fallback.

**Export preflight.** Keep an ordered scene manifest with ID, narration line, frame range, evidence source and voice status. Inspect every scene in the stills output at actual size, including its last caption frame, before any MP4 render. Also inspect transitions for motion. A configured `ELEVENLABS_API_KEY` is not consent and is not an input to these local exporters. Do not read or print it. If voice is requested, use authorized local clips or obtain separate authorization for the specific recording workflow, text, voice rights, uploads and charges. Without it, deliver captions and a silent version, explicitly marked. Report missing recordings, not synthesized results that do not exist.

Distinguish the page clock from media playback. Embedded audio, video and late network arrivals do not follow a virtual frame clock; pre-render or exclude them. For a missing renderer return the existing HTML file itself, or its complete source in chat, not instructions to save a future deck. Name the missing tool and report no MP4. Never start a paid request because an environment variable exists.

Choose an export path based on the source, not the file extension. A normal offline `render.py` deck has no executable motion. For a static sequence use `toolkit/visual/movie.py` with approved PNGs and optional WAV clips. For an animated film use the separate `toolkit/visual/animate.mjs` path below. Do not replace requested animation with stills. If a specific exporter such as `visual-explainer-video` is missing, name it and explain what is compatible. Do not install it. If no compatible render ran, return the actual deck, not a placeholder link; if it wasn’t provided, request the file.

Make an MP4 only on request. Keep the source HTML, the script and the time of each cut. When the requested encoder is unavailable but the HTML already exists, hand over that unchanged file by its verified local path or actual attachment now. Include a working playback instruction. Do not withhold it until the movie works or invent a file you cannot access. Write every line first, one spoken sentence and a corresponding visible claim per beat, from hook through conclusion. Use only approved recordings. Build the visual timeline from the actual audio lengths, never by guessing a provider’s voice speed.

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

1. Capture each scene at its target size after fonts settle. Read every still. Fix clipped, crowded, empty or misleading frames and repeat. For motion, also seek between holds and across cuts.
2. Burn captions into the reviewed frames. Use only approved local voice clips; otherwise keep the export silent. A saved key does not authorize uploads, cloning, generation or charges.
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
