<!-- Changed from iart-ai/talking-head-skills@eac1f6b (MIT) -->
<!-- Changed from iart-ai/b-roll-skills@bcd5674 (MIT) -->
# Talking heads and b-roll

## Make a presenter film from a script and photos

Use this to generate a presenter film from a script, with the user's photos and voice (or one self-recorded video that gives both): an AI avatar, personal explainer or scripted clips. Use only supplied photos, voice and script. Respect a request for a full performance. For an existing recording, use the recording section.

**Tools.** Local preparation needs Node 22+ and a trusted ffmpeg and ffprobe with file-descriptor support. No keys, package install or network for this step. The separate full pipeline also uses pnpm and, only for paid operations, the relevant provider credentials. For local checks `<skill>` can be the installed `runtime/media/talking-head` directory. For the full pipeline, start a new private workspace. Preserve both `runtime/media/talking-head/` (entry point, support modules, manifest, lockfile and template) and its sibling `runtime/media/local.mjs` at those exact relative paths. Copy only the reviewed files from the installed plugin; a copy of the kit directory alone cannot load. Point `<skill>` at that workspace’s `runtime/media/talking-head`, not the plugin cache. Check `--help` there before installing dependencies. Ask only for missing identity assets or outstanding permission, not for a voice already authorised. Confirm permission to upload and incur costs before using `--allow-paid`. For an approved paid generation only, inject `FAL_KEY` (or `FAL_API_KEY`) and `ELEVENLABS_API_KEY` into the command’s shell environment through the approved secret manager. Never print the values or place them in a command argument, a plan or an output file. Keep them out of the separate shell used for local checks or artwork rendering.

| Step | Run | Needs | If missing |
|---|---|---|---|
| 1. Check tools | `node <skill>/scripts/talking-head.mjs --help`. For the full pipeline, install `pnpm --dir <skill> install --frozen-lockfile` in the trusted project copy. Skip installation for local preparation and dry-run. | Node 22+, pnpm for packages | Check the local toolchain first. |
| 2. Extract from video (optional) | `node <skill>/scripts/talking-head.mjs prepare-person --consent --video inputs/me.mov --out inputs/person` | ffmpeg, ffprobe; no keys | Install ffmpeg. |
| 3. Clone voice (optional) | `node <skill>/scripts/talking-head.mjs clone-voice --name 'My voice' --sample inputs/voice.wav --out voice.json --consent --allow-paid` | ElevenLabs key; cloning-capable plan | Set the key, or put an authorised `voice_id` in the plan. |
| 4. Write `plan.json` | Use the plan fields below | None | Fix any reported path. |
| 5. Dry run | `node <skill>/scripts/talking-head.mjs generate --plan plan.json --out runs/intro --dry-run` | Node; no provider calls | Fix the reported input. |
| 6. Generate (paid) | `node <skill>/scripts/talking-head.mjs generate --plan plan.json --out runs/intro --max-video-seconds 30 --allow-paid` | Both keys; network; charges | Set the key, then rerun. |
| 7. Render | `node <skill>/scripts/talking-head.mjs render --manifest runs/intro/film.json --trust-artwork` | ffmpeg, ffprobe; repeatable | Install ffmpeg. |

**Self-recorded video.** Get the speaker’s explicit permission to extract their portrait and voice locally before using `--consent`. This does not authorize a clone, upload, generation or charges. Use a reviewed SDR MOV or MP4 with sound and a fresh, non-existing output folder under an existing trusted parent. Never replace an original recording. For HDR, the plugin refuses the original. Create a new private working directory with its own `inputs` folder. Leave the original in place and export a separate tone-mapped SDR copy with audio into that new folder as `inputs/me.mov`. Confirm the conversion, face colour and sound before running Step 2 from the **new** working directory. Use the absolute bundled script path and a fresh `--out inputs/person`. Never relabel HDR metadata as SDR. If a prerequisite is missing, stop and say what is missing. Aim for 30–60 seconds of one speaker: a well-lit face, open eyes, clean speech. Export HDR footage as SDR first; a video with no audio track is rejected. Step 2 writes `frames.jpg`, `voice.wav` and `person.json`, with up to three candidate portraits by default. Timestamps use the movie timeline. Choose a segment with real video frames overlapping the audio selection; a timestamp after the last decodable frame may still be inside the container duration. Do not pretend a missing frame was extracted. Keep the clearest, discard blinking or blurred frames, and listen to `voice.wav`. For chosen times, add `--frame-times 3,12,24 --audio-start 2 --audio-duration 30` and use a fresh folder.

**Voice.** Use only a voice the speaker has authorised, and do not ask again once it is. An existing authorised voice ID skips step 3. Otherwise use a clean audio-only sample up to 32 MiB. For the recording path, substitute `--sample inputs/person/voice.wav` only after review and separate permission for cloning and upload. Step 3 saves the ID and verification requirement in `voice.json`. Complete any ElevenLabs verification before synthesis. The same name, sample and output reuse the saved voice; if the response was lost, find the voice in ElevenLabs and use its ID instead of cloning again.

**Plan fields.** `language`; `voice_id`; `images` (1–9 JPG, PNG or WebP, relative to the plan; put the clearest first as it sets room and clothing; never alter the face or invent studio portraits unless requested); `aspect_ratio` (`16:9`, `9:16` or `1:1`); `resolution` (`480P` or `768P`, never upgraded); `scenes` (unique `id` starting with a lowercase letter, then lowercase letters, digits or hyphens, 40 characters total at most; `kind` `talking` or `motion`, `text`, `heading`, optional `points`). Motion scenes narrate over a full-frame graphic. Use one 2–11 second line per talking scene; split longer lines at a sentence or clause boundary. Reference audio must be 2–15 seconds, padded with silence if shorter; speech over 12.7 seconds is rejected, never cut.

**Example plan for a local dry-run.** Replace the placeholders with your authorised ID, reviewed portrait paths relative to `plan.json` and approved copy. Only `text` is spoken; `heading` and up to four `points` are for artwork. Use plain text and reserve `film` for the finished output.

```json
{
  "language": "English", "voice_id": "APPROVED_VOICE_ID",
  "images": ["inputs/person/portrait-01.jpg"], "aspect_ratio": "16:9", "resolution": "480P",
  "scenes": [
    {"id": "intro", "kind": "talking", "heading": "A small experiment", "text": "Here is how we tested the idea."},
    {"id": "steps", "kind": "motion", "heading": "Method", "text": "We compared two drafts and kept the clearer one.", "points": ["Compare drafts", "Choose one"]}
  ]
}
```

**Script.** Given a topic, write the script first. Use one to three short on-camera lines (the hook, a personal observation, the close), and explain steps and comparisons with motion. Use only supplied facts and figures, no invented statistics, and captions only when requested.

**Generate and resume.** Start with a short sample unless the budget covers the film; never retry a paid request silently. Step 5 reads local inputs only; it cannot verify provider acceptance or predict a bill. Step 6 buys the speech first. `--max-video-seconds` caps the sum of requested H3 seconds, not dollars or voice and transcription charges; read current rates first. If measured speech puts the plan over that cap, no H3 shot is submitted. The saved speech is reusable: raise the cap only if authorised and resume the same run. `--wait-seconds` (default 1200) stops local waiting only; it does not cancel a queued job. Repeat step 6 with the same folder to resume. A changed plan or photo needs a fresh folder, not a reset of the existing state.

**Lost responses.** Use recovery, never deleting state and paying again. If an H3 submission timed out unsaved, find the request in the fal dashboard, run `node <skill>/scripts/talking-head.mjs recover --out runs/intro --scene intro --request-id REQUEST_ID`, then repeat step 6. For lost synthesis or transcription responses, check provider history and confirm permission for a possible repeat charge. Add just one flag to step 6 in the original folder: `--retry-tts intro` for synthesis or `--retry-transcription intro` for the returned clip. Neither creates a new run or overwrites a saved response. If the response was saved but the timings are invalid, inspect the retained response; do not delete files to force a retry. Read a failed H3 request's error in fal rather than regenerating. After a forced stop, if `.lock` remains, confirm the old process has stopped, remove only `.lock` (or `.render.lock`), then resume.

**Speech and lip sync.** H3 uses the ElevenLabs take as a voice reference and makes its own audio, not a frame-exact lip-sync renderer. Keep H3 audio on speaking shots and narration only over motion scenes; never dub the whole film or narrate over a speaking shot. Read `runs/intro/verification.json`: differences can be model additions, omissions or transcription errors, and it does not certify voice similarity or lip sync. Review each difference against the clip before deciding whether a replacement is needed; never order one automatically.

**Artwork.** Edit the `visuals.mjs` copy that step 6 places in the output folder. Its `draw(ctx, scene, time, { width, height, fps })` runs per frame on Canvas 2D, and `scene.words` holds measured timings. Use legible light surfaces and show the idea itself instead of a decorative dashboard. Give each speaker frame a designed element (keyword, diagram, lower third or frame), keep overlays off the face, and check early, middle and late frames. Graphics may lead their anchor by about six frames, but a withheld answer lands on its word. Use measured returned-video timings, never the original TTS, and never shift audio. Keep `draw` deterministic: no network assets, random values or wall-clock animation. Call `registerFont(path, family)` once for a local font if needed, and check text at output size.

**Render and deliver.** Inspect the manifest, media and artwork module first; `--trust-artwork` executes local code, so remove provider credentials and use only reviewed artwork. Step 7 renders locally, keeping each source scene’s sound. H3 resolution describes the source shot. The assembled film is 30 fps at 1280×720 (16:9), 720×1280 (9:16) or 960×960 (1:1). Inspect `render-report.json` and three composited frames per scene in `review/`, then play `film.mp4` with sound to check joins and lip sync; if you cannot, say so. Deliver the MP4, editable `visuals.mjs` and plan, plus any unreviewed transcript differences. For requested captions use `film.vtt`, adjusted to the frame-rounded cuts. Keep `speech.vtt` as the original timing record.

For another pass add `--out runs/intro/revision.mp4` to step 7, optionally with `--artwork` pointing to a reviewed alternative. Use a fresh output stem; the matching `revision.vtt`, `revision.review/`, `revision.rendered/` and `revision.report.json` stay beside it. No new provider calls are needed. Keep `runs/`, `inputs/`, `.env` and `voice.json` out of git; deleting local files does not delete provider voices or uploads.

**Done means** only authorised assets are used, each talking line is measured from audio, nothing sits on the face, and the film is reviewed and played (or its limits stated).

## Add b-roll graphics over a talking-head recording

Use this when someone has a recording of themselves talking to camera (a talking head, a lesson, an ad read, a podcast clip) whose words and delivery are final, and the film should be more engaging. The recording is never cut, moved or scaled. Graphics go in a transparent layer over it, or cover it in full-frame scenes. For a new presenter film generated from a script, use the presenter section.

**Transcribe and read first.** Leave the original picture uncropped and sound untouched. Work through in one pass, using the recording and sensible defaults instead of asking about routine choices. Work beside the recording and set `$kit` to the bundled `runtime/media/talking-head-b-roll` directory. Read `runtime/media.md` before running any helpers. After reviewing the page and its dependencies, prefix browser commands with `MEGAPACK_TRUST_PAGE=1` for offline rendering. Use Node 18+, `playwright-core`, Chrome and ffmpeg. Run `node "$kit/scripts/transcribe.mjs" talk.mp4` with local whisper.cpp or, only with explicit permission to upload and pay, add `--engine elevenlabs --allow-paid` for the ElevenLabs fallback. Without the kit, obtain the same outputs locally: word-timed `transcript.json`, video dimensions, fps and duration. Read it all. Sentence gaps follow real pauses but individual words can be off by tenths of a second. Omit suspect figures and flag them at handoff.

**Split at sentence or clause ends.** Give each line one treatment, a one-sentence reason and a description of any graphic:

- A, speaker: the video alone. Use it for the opening, a personal opinion or story, an emotional beat, the call to action and the close.
- B, overlay: the video stays visible under a transparent layer, such as a keyword, a counting number, an icon, an arrow, a logo or a list building item by item. Keep it toward the edges or the top and bottom thirds, off the face, one idea at a time.
- C, cover: an opaque full-frame motion scene hides the speaker while the voice carries on. Use it for numbers and comparisons, a process, how something works, a product or interface, or anything with three or more parts. The motion explains the line.

**Set the rhythm.** Open and close on A. Keep no stretch of A longer than about 8 s. Run each C for about 3–8 s, returning to the speaker between covers. Change treatment at line boundaries, clearing the overlay as the line ends. Prefer fewer, clearer changes.

**Time each element, not the whole layer.** Record each element's spoken word, timestamp, timing and reason.

| Timing | Use for | Rule |
|---|---|---|
| Lead by about six frames | Context the eye can prepare: axes, cards, objects, process structure | Show it on the advanced structure clock |
| Sync to the word | New key facts: amounts, percentages, ranks, final values | Show it when the audio reaches the word |
| Wait for the reveal | Punchlines, negations, withheld answers, conclusions | Gate it at the word that reveals it |

Use `s.now = s.audioNow + VISUAL_LEAD_FRAMES / FPS` for structure, with six lead frames by default or zero for exact sync. Gate facts and surprises on `s.audioNow >= wordStart`: the axes can arrive early, but the label and bar must **settle** at 30% when “30%” is spoken. Preparation must not give the answer away. Never offset transcript times, audio, captions or the finished layer. Listen around every anchor; if the advanced exit hides a reveal or shortens its hold, replan that scene and its neighbour without changing film length.

**Build the page.** Copy `$kit/templates/b-roll.html` to `page.html`, or create a transparent canvas over the untouched recording. Set `VIDEO`, `W`, `H`, `FPS` and `DURATION` from transcription. Set `FACE` in frame fractions around the head, including hair and a margin. Run `node "$kit/scripts/render.mjs" page.html face --stills 2s,20s --face` with representative times and adjust until the head stays inside the box.

Use original word times for `from` and `to`. Let adjacent scenes meet exactly to prevent flicker; gaps show A. Write a custom canvas `draw(t, s)` for each B or C, using `t`, `s.in` and `s.out` for advanced scene motion, not for gating facts:

```js
const SCENES = [
  { from: 4.2, to: 9.8, kind: "cover", draw(t, s) { drawAxes(s.now); if (s.audioNow >= wordStart) drawResult(); } },
  { from: 12.0, to: 15.5, kind: "overlay", draw(t, s) { /* keyword and icon in the top third */ } },
];
```

**Design for the argument.** Show a few spoken words or facts from the transcript or user materials. Never invent claims, quotes or figures; burn in full captions only if asked. Start light; go dark only for a user or brand requirement or an inherently dark subject such as a night sky. Preload each family and weight using local font faces (including approved, locally available Google Fonts) and register every face in `FONTS`. Check for fallbacks. Draw deterministically from frame time without network calls during drawing, randomness or wall-clock animation.

**Check before render.** Run `node "$kit/scripts/render.mjs" page.html --check` when available. Require these checks to pass even without the helper:

1. Cover coverage: each cover hides the speaker fully once it is in.
2. Face clearance: no overlay enters the face box.
3. Anchor placement: each speech anchor falls between words, though a graphic may lead it.
4. Scene bounds and text overlap: nothing is drawn outside its scene, and no text runs off the frame or onto other text.

Warn about text within about 3% of the frame edge, where players crop. Check every transcript line has a speaker, overlay or cover assignment and one sentence explaining why. If the transcript is missing, mark the sheet incomplete; never invent the remaining lines. Warn about rhythm: more than about 8 s of speaker only, a cover shorter than 3 s or longer than 8 s, covers back to back, or a film that does not open and close on the speaker. A warning may stand only with a stated reason. Review a one-frame-per-second composite contact sheet for flow and full-size stills of **every** scene for meaning, spacing and readability. Fix and repeat until clean. With `node "$kit/scripts/render.mjs" page.html` as the command prefix, append `film.jpg --sheet 1` for the sheet or `shot --stills 12s,20s` for stills, adjusting times per scene.

**Compare the sync.** Review individual anchors with sound. Reserve `scripts/compare-timing.py` for whole-layer shift experiments starting from a zero-lead alpha render only. Never feed it an already advanced or selectively timed layer; it cannot test per-element timing.

**Render and review.** Append `film.mp4` to the same prefix to composite locally with the original audio, then `b-roll.mov` or `b-roll.webm` in a separate run for alpha alone. Inspect every scene and play the film with sound to check joins and lip sync. If you cannot, say so.

**Deliver.** Give the MP4 with the original sound, the page or visuals file so the film can be scrubbed, and the plan as a table: time, what is said, treatment and what is on screen. For Premiere Pro, DaVinci Resolve or Final Cut, also give the b-roll alone with alpha, as ProRes 4444 (about 5 MB per second at 1080p), placed on the track above the recording from zero. A VP9 WebM with alpha suits browsers and OBS. Say what you chose that the user did not ask for.

**Done means** the recording is never cut, moved or scaled, and keeps its sound; every overlay sits off the face; each cover hides the speaker completely and lasts 3–8 s; each synchronised fact lands on its word; the timing check passes; the composited frames are reviewed; and the film has been played with sound, or the limitation is stated.