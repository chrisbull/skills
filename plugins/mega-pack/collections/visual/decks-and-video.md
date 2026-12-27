<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Slide decks and narrated video

## Make a slide deck from a source

A slide deck turns a source into scenes with one claim each. The picture changes as the reader moves on.

**The package.** The video renderer (`visual-explainer-video`) and the PPTX exporter (`visual-explainer-pptx`) come from the visual-explainer package. If it is not installed, deliver the HTML deck, do not claim an MP4 or PPTX was made, and name the missing command. Tell the user to install visual-explainer.

Load and run the visual-explainer skill to build a slide deck from the user's source (`$@`). Follow `references/slides.md` for the slide design rules. Output the deck as one self-contained HTML page. Before delivery, check that each slide fits, that all source items are covered, and that the delivery check passes. When `--pptx` is requested, follow the PPTX section of `slides.md`.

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

**PPTX (only when asked; if `--pptx` is in the arguments, strip that flag before you read the source).** Build the HTML first, then export. Tell the user the HTML stays the source: the PPTX has no animation, navigation, custom fonts, live diagrams or JavaScript. The exporter reads each `section.slide`'s headings, subtitles, lists, paragraphs, tables and `pre`, and drops SVG, figures and captions. Give each figure slide its claim in a `<p class="slide__body">`. If the exporter is missing, deliver the HTML deck and say so.

## Make a narrated video from a source

The renderer (`visual-explainer-video`) comes from the visual-explainer package. If it is missing, claim no MP4; name the missing command and say to install visual-explainer.

Make an MP4 only when the user asks, or for a walkthrough of a live web app. The source is a video deck whose scenes carry their narration. The renderer plays it on a virtual clock and saves every frame.

**Script.**

- One claim per scene, in one to three sentences. Run 45–120 seconds over 6–12 scenes. Open on a hook; close on the one line to remember.
- Sentence N starting is beat N, so the picture changes on every sentence.
- Write for the ear: spell out numbers and symbols; no abbreviations with periods, since sentences split at `.`, `!` and `?`. Every number comes from the source.

**Contract.**

- The renderer opens the deck at 1280 × 720 and records 1920 × 1080; it sets attributes and fires events, and the deck's CSS and JavaScript draw everything.
- The body is 1280 × 720 with `overflow: hidden`. Each `section[data-say]` is hidden until shown. The renderer sets `data-beat="0"`, then `"0 1"`, `"0 1 2"` as sentences start, and `data-was` on the leaving scene. Reveal sentence two with `[data-beat~="2"]`.
- Listen for `ve:beat` (its detail holds the scene and beat) and `ve:leave` (both bubble) to start or stop loops.
- Timing: 0.5 s before the first sentence, 0.3 s between sentences, 0.9 s after the last, plus `data-hold`. A silent sentence lasts its caption's reading time (2.5 words per second, at least 1.5 s). An empty `data-say` lasts 3 s.
- CSS animations, timers, `requestAnimationFrame`, canvas, SVG and three.js run on the renderer's clock. `<video>`, `<audio>` and late-loaded content do not. Load fonts with a `<link>` in the head. The leaving scene fades out via `data-was` (z-index, 0.5 s). Each sentence is a `p.ve-caption`.

**Look.**

- One register, one accent, hand-drawn SVG, one colour scheme. No frame is ever still: add slow ambient motion (drifting light, a slow grid pan or faint grain).
- For a phone held sideways: body text 24 px or more; labels 15 px or more; headings 48–88 px; diagram nodes 22; edge labels 17; strokes 2 (hot path 3.5). Keep text 64 px from the sides, 48 px from the top, and leave the bottom 112 px for captions.
- Each beat changes one thing and settles within about 1.5 s; draw paths in with `pathLength` and `stroke-dashoffset`, count numbers up, and keep one focal point per beat. Keep diagrams under eight visible boxes.
- A replay works as a scene. Copy the stepper CSS block the reference names from the kit CSS, and put the SVG in `.ve-steps`. On `ve:beat`, give `.on` to each `[data-s]` part whose first step is at or below the beat, and `.now` when the beat is above 0 and its step list holds it.

**Check and render.**

1. Run `visual-explainer-video deck.html --stills`. It writes one played PNG per scene. Read every one, fix clipped, crowded or empty scenes, and rerun.
2. Voice: with a speech API key set, make one clip per line (below). With no key, the video is silent with burned-in captions. Never print a key.
3. Render with `visual-explainer-video deck.html [out.mp4] [--voice clips/] [--captions]`.
4. Report the MP4 path, its length, and whether it has voice or is silent.

Write `<name>.html` in the output folder (Pi's prepare output, or `~/.agents/diagrams/`) and keep the MP4 beside it. The renderer needs ffmpeg, playwright-core and Google Chrome (or `npx playwright-core install chromium-headless-shell`). If the command is not on the PATH, run `npx -y -p visual-explainer -p playwright-core visual-explainer-video` with the same arguments, or in a repo checkout `npm install` and `node render.mjs`.

**Voice clips.** `--lines` prints `id<TAB>text` for each sentence. Save each clip as `<clips>/<id>.mp3` (or `.wav`, `.m4a`, `.ogg`, `.flac`, `.aiff`). The id hashes the text, so only changed lines need new clips. Use the chosen provider, else the first with a key set:

- ElevenLabs (`ELEVENLABS_API_KEY`): POST to the text-to-speech endpoint, `xi-api-key` header, `{"text", "model_id": "eleven_multilingual_v2"}`. Reply is MP3.
- Seed Audio via fal (`FAL_KEY`): POST to `https://fal.run/bytedance/seed-audio-1.0`, `Authorization: Key` header, `{"prompt", "voice": "stokie_en"}`. Download the file at `.audio.url`.
- OpenAI (`OPENAI_API_KEY`): bearer auth, model `gpt-4o-mini-tts`, voice `coral`, an `input` field. Reply is MP3.
- xAI (`XAI_API_KEY`): bearer auth, `{"text", "voice_id": "eve", "language": "en"}`. Reply is MP3.

Skip clips that exist. Write each to `<id>.tmp` and rename it only on success (`curl --fail … && mv`), so an error body never becomes a clip. Never print a key.

**Live web app walkthrough.** Record the real app with a Playwright script, not the renderer.

1. Do the task once, note the start URL and a locator per control. For a logged-in app, the user makes a storage state with `npx playwright-core codegen --save-storage=auth.json <url>`. Never ask for credentials.
2. One action and one sentence per step, with a title step first and a closing step.
3. Record at 1280 × 720 with `recordVideo` and an `addInitScript` cursor. Move with `page.mouse.move(x, y, { steps: 25 })` before each click. After each action, wait for the step's clip plus about 0.8 s, and note each step's start.
4. With ffmpeg, place each clip at its start (`adelay`, then `amix`), mux, and trim the blank lead-in. Without a voice key, show each sentence as an on-page caption.

**Done when:** every scene is read in its stills; the MP4 path, length and voice status are reported, or the missing command is named; no key is printed.

### Details to cover

- Load the visual-explainer skill before starting.
- Follow the detailed video reference (./references/video.md) for the workflow.
- Gather the facts from the source first, before writing the video.
- Load the visual-explainer skill and follow its video reference (./references/video.md) as the governing procedure.

