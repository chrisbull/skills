<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Slide decks and narrated video

## Make a slide deck from a source

**Choose the deliverable.** For a new deck, plan the narrative before writing HTML. If asked only for a plan, return the inventory and storyboard, not a sample deck. For an existing deck, begin with the actual HTML attachment or paste the full document through `</html>`. Preserve every slide, SVG, caption and link. Never hold the HTML for an optional export. If the PPTX exporter is missing and the deck contains raw SVG, keep the drawings in HTML and report the missing export; the local text path would strip them.

1. **Inventory before HTML.** Read the whole source, including tables, notes and exceptions. Assign one ID per item, not per section. Write `ID | source location | decision or fact | reason/constraint | destination slide(s)`. Keep reasons, exceptions and figures attached to the decision they qualify. Identify the question the audience needs to answer. Open with the answer, order decisions by dependency, and close with what the reader can now decide.
2. **Budget by takeaway.** For seven sections with three or four decisions each, expect 21–28 decisions and roughly 18–25 slides. Use the slot table below as a starting point, not a quota. Pair decisions only if they support the very same takeaway; otherwise insert a slide, shift later destinations and update the inventory. Exceed the budget before dropping a decision.
3. **Write the storyboard.** Give each slide its number, source IDs, exact declarative heading, composition and evidence. Write one takeaway as the heading, not a question or topic. Try an opening `statement`, a `split` showing the mechanism, then a left-aligned `standard` slide explaining the constraint. Vary compositions with the argument; never centre three slides in a row. Read just the headings in order and fix missing links.
4. **Test the story without the source.** Hide the inventory and source. From the storyboard alone, reconstruct each decision, its rationale and any exception. Compare that account with the inventory, item by item. Add missing evidence or split crowded slides; remove unsupported claims. Recheck both directions: no source ID without a slide and no factual slide without a source. Repeat on the finished deck. Distinguish a self-check from an independent reader test.

**Only an outline or counts available?** Give the working allocation first, then request the missing source including its notes and diagrams. Counts support a capacity estimate, not fabricated decisions, headings or a claim of complete coverage. With seven sections, use this provisional index. Slide 1 states the conclusion; slide 23 states the consequence. Cite the supporting IDs on both once known.

| Section | First item | Second | Third | Fourth, only if present and supporting the same takeaway |
|---|---|---|---|---|
| A | A1 → 2 | A2 → 3 | A3 → 4 | A4 → 4 |
| B | B1 → 5 | B2 → 6 | B3 → 7 | B4 → 7 |
| C | C1 → 8 | C2 → 9 | C3 → 10 | C4 → 10 |
| D | D1 → 11 | D2 → 12 | D3 → 13 | D4 → 13 |
| E | E1 → 14 | E2 → 15 | E3 → 16 | E4 → 16 |
| F | F1 → 17 | F2 → 18 | F3 → 19 | F4 → 19 |
| G | G1 → 20 | G2 → 21 | G3 → 22 | G4 → 22 |

Replace each slot with the actual decision, location and rationale. If B4 needs a separate takeaway, give it slide 8 and move C1 to 9, through the closing slide to 24. Recalculate after every split. Return one row per **actual** slide, including inserted ones; a range or an empty slot is not a storyboard.

**Example of a grounded narrative.** The source here is the bundled `toolkit/visual/DECK.md`, not a missing architecture document. Each row joins a source item to its actual slide. This is the handoff for a planning request; leave out the build input unless the reader asks for the deck.

| Source item and evidence | Slide | Takeaway heading | Composition |
|---|---|---|---|
| E1: export choice, DECK.md:3 — regular export is text only | 1 | Use native shapes to keep the chart | Statement |
| E2: flow limit, DECK.md:34 — four nodes | 2 | The two chart types have different limits | Split, first bar |
| E3: bar limit, DECK.md:35 — five bars | 2 | The two chart types have different limits | Same chart, second bar |
| E4: edit constraint, DECK.md:37 — changing a number leaves the width unchanged | 3 | Update the source when a value changes | Left-aligned text |

For a requested build, this `slides.json` runs through `start.py deck`. Keep the citations visible. On the second slide the chart compares supported item counts, not measurements of a project.

```json
{"title":"Choosing an editable export","slides":[
  {"layout":"statement","title":"Use native shapes to keep the chart","text":"The regular export keeps only text. DECK.md:3"},
  {"layout":"split","title":"The two chart types have different limits","figure":{"max":5,"bars":[{"label":"Nodes","value":4},{"label":"Bars","value":5}],"caption":"Maximum items per flow or bar chart. DECK.md:34–35"}},
  {"layout":"standard","title":"Update the source when a value changes","text":"Editing the label does not resize the bar. Export again. DECK.md:37"}
]}
```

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

**SVG deck, no compatible PPTX path.** Attach the actual finished HTML unchanged, including its authorized companion assets. If attachments aren't possible, paste that complete approved document. If you have only reviewed passive source and local execution, use the following command in the approved output folder (`VISUAL` is the trusted `toolkit/visual` directory) and return **the complete stdout**, not the command. Never feed a finished render back to the source parser.

```sh
python3 -IB "$VISUAL/render.py" - < slides.src.html
```

Check the delivered block through `</html>` against the input: slide order, each SVG and caption, and every link destination. Follow it with the actual outcome, for example: “Save this as `slides.html` and open it locally. The PPTX exporter is missing; no PPTX was made. HTML is the source for your diagrams, captions and navigation.” If the exporter exists but rejects the drawings, report that rejection instead. If you have neither source nor deck, request the file; the sample above cannot stand in for it.

**Already have the finished deck?** Send that file directly. Where the outgoing attachment can be read back, compare it with the approved original, e.g. `cmp -s slides.html outgoing/slides.html` (0 identical, 1 different, other error). A closing tag alone won't catch a missing caption or SVG. For text only, fence the entire self-contained document with more backticks than any run inside it. If it won't fit or depends on files you can't provide, say what's missing and request a file channel; don't call a partial copy a delivered deck.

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

**Worked example only: exactly two slides, twelve diagram boxes with a ten-box ceiling, and the supplied wording `NINETY-FOUR PERCENT` with a six-character hero limit.** For other briefs derive the groups, values and labels from their own sources; never insert this example’s figures. Twelve separate boxes cannot fit the ten-box limit on the one diagram slide. Keep two slides by grouping, not shrinking: put two source references in each of six boxes on slide 1. Keep a key `reference | exact original label | group | original connections` in the source inventory. Pair related items where the source supports it. If given only a count, use the numbered layout below as a draft, not a reconstruction: the pairs imply no relationship. Request the labels and connections before claiming fidelity. If every box must remain separate, explain the conflict and offer three slides (two six-box diagrams plus the dashboard) instead of silently dropping items.

Slide 2 has **one hero, `94%`**. `NINETY-FOUR PERCENT` has 17 letters but 19 characters including the hyphen and space. Keep that exact string in the source and as supporting text, not a second hero. An unabridged hero and the six-character cap cannot both hold. Don't invent what the percentage measures.

Save the following as `pairs.src.html` and run `python3 -IB "$VISUAL/render.py" pairs.html < pairs.src.html`. Verify six groups, all twelve IDs once, rendered labels at least 18 px, the three-character hero and the verbatim supporting line.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Two-slide layout draft</title></head>
<body><main>
<section class="slide" id="pairs"><h1>Six groups hold twelve items</h1>
<figure><svg width="220" height="156" viewBox="0 0 176 125" role="img" aria-label="Twelve numbered items grouped in consecutive pairs for layout only">
<g fill="none" stroke="currentColor" stroke-width="2">
<rect x="2" y="2" width="82" height="36"></rect><rect x="92" y="2" width="82" height="36"></rect>
<rect x="2" y="44" width="82" height="36"></rect><rect x="92" y="44" width="82" height="36"></rect>
<rect x="2" y="86" width="82" height="36"></rect><rect x="92" y="86" width="82" height="36"></rect></g>
<g text-anchor="middle" fill="currentColor">
<text x="43" y="26">01, 02</text><text x="133" y="26">03, 04</text>
<text x="43" y="68">05, 06</text><text x="133" y="68">07, 08</text>
<text x="43" y="110">09, 10</text><text x="133" y="110">11, 12</text></g>
</svg><figcaption>Draft: each box holds two references. Source labels and connections are pending.</figcaption></figure></section>
<section class="slide statement" id="dashboard"><h2>94%</h2>
<p>Source wording: <q>NINETY-FOUR PERCENT</q></p></section>
</main></body></html>
```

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

**When the requested movie cannot be made:** put the actual approved HTML attachment or its full contents first. Use the existing finished deck unchanged, not an export adaptation. If there is only reviewed passive source, this returns a complete document on stdout for a text-only response:

```sh
python3 -IB "$VISUAL/render.py" - < story.src.html
```

Verify each scene, narration line, caption and link in the returned document. Keep authorized local assets with it. Then give the specific result, for example: “Open `story.html` locally. `visual-explainer-video` is unavailable. This deck has no seek function and no approved narration recording, so no MP4 was made.” Mention only observed blockers. A missing original command alone does not rule out the local paths above. An inaccessible deck requires the actual file; do not claim to have attached it.

For a finished deck, compare the outgoing attachment with the approved original when both are accessible, e.g. `cmp -s story.html outgoing/story.html`. Only exit 0 confirms identical bytes. Check the companion files separately. In text, use a fence longer than any backtick run in the document. If a scene, narration, or required asset won't fit, request a file channel instead of claiming delivery. Written narration is not a voice recording.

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

**Return the scene contract with the film.** Give the actual frame rate, cue rows and clock owner. For the example above these rows are `[start frame, first data-beat, first data-was, second data-beat, burned-in caption]`. An empty token field means remove the attribute. This is a check sheet for `examples/scene.html`, not input to `movie.py`.

```json
{"fps":30,"frames":180,"cues":[
  [0,"1","","","Start with the source."],
  [60,"1 2","","","Render a page from it."],
  [120,"","1 2","1","Keep the original for revisions."],
  [132,"","","1","Keep the original for revisions."]
]}
```

On the local exporter’s frame grid, recover the frame with `Math.round(seconds * 30)` and apply the last row starting at or before it. Compute the outgoing fade from that frame, not a timer. A virtual-clock host can drive CSS animations and timers; here `seek` must set those effects explicitly. Neither clock synchronizes independent media or late loads. Seek from 132 back to 59. The first caption must return without the diagram. If a reveal sticks, clear both attributes on every scene and recompute them on every seek.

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
