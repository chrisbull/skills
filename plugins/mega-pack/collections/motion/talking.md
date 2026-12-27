<!-- Changed from iart-ai/talking-head-skills@eac1f6b (MIT) -->
<!-- Changed from iart-ai/b-roll-skills@bcd5674 (MIT) -->
# Talking heads and b-roll

## Make a presenter film from a script and photos

Use this to generate a presenter film from a script, with the user's photos and voice (or one self-recorded video that gives both): an AI avatar, personal explainer or scripted clips. Use only supplied photos, voice and script. Respect a request for a full performance. For an existing recording, use the recording section.

**Tools.** You need Node 22+, pnpm, ffmpeg with ffprobe, a fal key and an ElevenLabs key. `<skill>` is the folder holding `scripts/talking-head.mjs`. Set `FAL_KEY` (or `FAL_API_KEY`) and `ELEVENLABS_API_KEY` from your secrets manager, never in a plan or output file.

| Step | Run | Needs | If missing |
|---|---|---|---|
| 1. Install | `pnpm --dir <skill> install --frozen-lockfile`, then `node <skill>/scripts/talking-head.mjs --help` | Node 22+, pnpm | Install Node 22+ and run `corepack enable`. |
| 2. Extract from video (optional) | `node <skill>/scripts/talking-head.mjs prepare-person --video inputs/me.mov --out inputs/person` | ffmpeg, ffprobe; no keys | Install ffmpeg. |
| 3. Clone voice (optional) | `node <skill>/scripts/talking-head.mjs clone-voice --name 'My voice' --sample inputs/voice.wav --out voice.json --consent` | ElevenLabs key; cloning-capable plan | Set the key, or put an authorised `voice_id` in the plan. |
| 4. Write `plan.json` | Use the plan fields below | None | Fix any reported path. |
| 5. Dry run | `node <skill>/scripts/talking-head.mjs generate --plan plan.json --out runs/intro --dry-run` | Node; no provider calls | Fix the reported input. |
| 6. Generate (paid) | `node <skill>/scripts/talking-head.mjs generate --plan plan.json --out runs/intro --max-video-seconds 30` | Both keys; network; charges | Set the key, then rerun. |
| 7. Render | `node <skill>/scripts/talking-head.mjs render --manifest runs/intro/film.json` | ffmpeg, ffprobe; repeatable | Install ffmpeg. |

**Self-recorded video.** Aim for 30–60 seconds of one speaker: a well-lit face, open eyes, clean speech. Export HDR footage as SDR first; a video with no audio track is rejected. Step 2 writes `frames.jpg`, `voice.wav` and `person.json`, with three candidate portraits. Keep the clearest, discard blinking or blurred frames, and listen to `voice.wav`. For chosen times, add `--frame-times 3,12,24 --audio-start 2 --audio-duration 30` and use a fresh folder.

**Voice.** Use only a voice the speaker has authorised, and do not ask again once it is. Finish ElevenLabs verification first. Repeating step 3 with the same sample and output returns the saved voice; a clone whose response was lost is found in ElevenLabs and its ID reused.

**Plan fields.** `language`; `voice_id`; `images` (1–9 JPG, PNG or WebP, relative to the plan; the first sets room and clothing); `aspect_ratio` (`16:9`, `9:16` or `1:1`); `resolution` (`480P` or `768P`, never upgraded); `scenes` (`kind` `talking` or `motion`, `text`, `heading`, optional `points`). Motion scenes narrate over a full-frame graphic. Talking lines run about 2–11 seconds. Reference audio must be 2–15 seconds, padded with silence if shorter; speech over 12.7 seconds is rejected, never cut.

**Script.** Use one to three short on-camera lines (the hook, a personal observation, the close), and explain steps and comparisons with motion. Use only supplied facts and figures, no invented statistics, and captions only when requested.

**Generate and resume.** Start with a short sample unless the budget covers the film; never retry a paid request silently. `--max-video-seconds` caps video seconds, not dollars or voice and transcription charges; read current rates first. Repeating step 6 resumes saved requests. A changed plan or photo is rejected, and a changed script or image needs a new folder. `--wait-seconds` (default 1200) stops local waiting only.

**Lost responses.** Use recovery, never deleting state and paying again. If an H3 submission timed out unsaved, find the request in the fal dashboard, run `node <skill>/scripts/talking-head.mjs recover --out runs/intro --scene intro --request-id REQUEST_ID`, then repeat step 6. For a lost voice or transcription response, check provider history, then add `--retry-tts intro` or `--retry-transcription intro` to step 6; it may charge again and never overwrites a finished result. Read a failed H3 request's error in fal rather than regenerating. After a forced stop, if `.lock` remains, confirm the old process has stopped, remove only `.lock` (or `.render.lock`), then resume.

**Speech and lip sync.** H3 uses the ElevenLabs take as a voice reference and makes its own audio, not a frame-exact lip-sync renderer. Keep H3 audio on speaking shots and narration only over motion scenes; never dub the whole film or narrate over a speaking shot. Read `runs/intro/verification.json`: differences can be model additions, omissions or transcription errors, and it does not certify voice similarity or lip sync.

**Artwork.** Edit the `visuals.mjs` copy that step 6 places in the output folder. Its `draw(ctx, scene, time, { width, height, fps })` runs per frame on Canvas 2D, and `scene.words` holds measured timings. Give each speaker frame a designed element (keyword, diagram, lower third or frame), keep overlays off the face, and check early, middle and late frames. Graphics may lead their anchor by about six frames, but a withheld answer lands on its word. Use measured returned-video timings, never the original TTS, and never shift audio. Keep `draw` deterministic: no network assets, random values or wall-clock animation. Call `registerFont(path, family)` once for a local font if needed, and check text at output size.

**Render and deliver.** Step 7 renders locally, keeping each source scene's sound. Inspect the three frames per scene in `review/`, then play `film.mp4` with sound to check joins and lip sync; if you cannot, say so. Deliver `film.mp4`, the editable `visuals.mjs` and plan, `speech.vtt` if requested, and any unreviewed transcript differences. Keep `runs/`, `inputs/`, `.env` and `voice.json` out of git; deleting local files does not delete provider voices or uploads.

**Done means** only authorised assets are used, each talking line is measured from audio, nothing sits on the face, and the film is reviewed and played (or its limits stated).

## Add b-roll graphics over a talking-head recording

Use this when someone has a recording of themselves talking to camera (a talking head, a lesson, an ad read, a podcast clip) whose words and delivery are final, and the film should be more engaging. The recording is never cut, moved or scaled. Graphics go in a transparent layer over it, or cover it in full-frame scenes. For a new presenter film generated from a script, use the presenter section.

**Transcribe and read first.** Get word timings from a local speech model or a transcription service, and read the whole transcript before deciding. Gaps between sentences mark where the speaker stops; times within a sentence are accurate to a few tenths of a second. A figure that does not add up stays off screen, and you say so when you deliver.

**Give each line one treatment,** with a one-sentence reason:

- A, speaker: the video alone. Use it for the opening, a personal opinion or story, an emotional beat, the call to action and the close.
- B, overlay: the video stays visible under a transparent layer, such as a keyword, a counting number, an icon, an arrow, a logo or a list building item by item. Keep it toward the edges or the top and bottom thirds, off the face, one idea at a time.
- C, cover: an opaque full-frame motion scene hides the speaker while the voice carries on. Use it for numbers and comparisons, a process, how something works, a product or interface, or anything with three or more parts. The motion explains the line.

**Set the rhythm.** Open and close on A. Keep no stretch of A longer than about 8 s. Run each C for about 3–8 s, returning to the speaker between covers. Prefer fewer, clearer changes.

**Time each element, not the whole layer.** Record each element's spoken word, timestamp, timing and reason.

| Timing | Use for | Rule |
|---|---|---|
| Lead by about six frames | Context the eye can prepare: axes, cards, objects, process structure | Show it on the advanced structure clock |
| Sync to the word | New key facts: amounts, percentages, ranks, final values | Show it when the audio reaches the word |
| Wait for the reveal | Punchlines, negations, withheld answers, conclusions | Gate it at the word that reveals it |

For "revenue grew 30%", bring in the chart structure early, then land the final value on the word "30%". Synchronised means readable or settled, not merely started. Keep scene boundaries and word anchors in the transcript's original seconds; move only the displayed clock. Use zero lead when the request asks for exact sync, and never shift the audio to suit the graphics.

**Build the scenes from the transcript.** Set each scene's `from` and `to` from the word timings, and handle adjacent scenes so the speaker does not flicker between them. Give each scene a kind (`overlay` or `cover`) and a `draw(t, s)` function that draws it at transcript time `t`:

```js
const SCENES = [
  { from: 4.2, to: 9.8, kind: "cover", draw(t, s) { /* draw the chart structure, then the final value at t */ } },
  { from: 12.0, to: 15.5, kind: "overlay", draw(t, s) { /* keyword and icon in the top third */ } },
];
```

Define a FACE box around the speaker's head, with margin, and verify it with face stills before drawing anything. Set the page's VIDEO, width, height, FPS and DURATION from the transcription output, and list every font the drawing uses (with its Google Fonts link) in one FONTS list.

**Design over the face.** Keep every overlay off the face, and check early, middle and late composited frames. Follow the argument, not every noun. Use only words the speaker says, or numbers and names from the transcript or the user's materials. Prefer a light, legible surface unless the brief says otherwise. Draw deterministically: derive everything from the frame time, with no network assets, random values or wall-clock animation. Check text at the real output size.

**Check before render.** Run the timing check, `render.mjs --check` in the upstream template if present, which validates:

1. Cover coverage: each cover hides the speaker fully once it is in.
2. Face clearance: no overlay enters the face box.
3. Anchor placement: each speech anchor falls between words, though a graphic may lead it.
4. Scene bounds and text overlap: nothing is drawn outside its scene, and no text runs off the frame or onto other text.

Warn about text within about 3% of the frame edge, where players crop. Warn about rhythm: a long stretch of speaker only, a cover shorter than 3 s or longer than 8 s, covers back to back, or a film that does not open and close on the speaker. A warning may stand only with a stated reason. Review a contact sheet of the film, one frame per second over the recording, for flow, and stills of each scene for legibility and spacing. A check cannot tell whether a graphic says what its line says, so judge that by eye.

**Compare the sync.** For a request for exact sync, render a zero-lead baseline and compare it with the lead version (the upstream `compare-timing.py` does this, if present) before accepting the lead.

**Required tooling.** Node, `playwright-core`, ffmpeg, Chrome, and either whisper.cpp or an ElevenLabs key for the transcript. Check that each is present before the render starts.

**Render and review.** Render locally; no provider calls are needed, and the render can be repeated. Keep the original sound of each source scene. Inspect every composited scene, then play the MP4 with sound to check joins and lip sync. Stills and transcripts cannot prove those, so if you cannot listen or watch, say so.

**Deliver.** Give the MP4 with the original sound, the page or visuals file so the film can be scrubbed, and the plan as a table: time, what is said, treatment and what is on screen. For Premiere Pro, DaVinci Resolve or Final Cut, also give the b-roll alone with alpha, as ProRes 4444 (about 5 MB per second at 1080p), placed on the track above the recording from zero. A VP9 WebM with alpha suits browsers and OBS. Say what you chose that the user did not ask for.

**Done means** the recording is never cut, moved or scaled, and keeps its sound; every overlay sits off the face; each cover hides the speaker completely and lasts 3–8 s; each synchronised fact lands on its word; the timing check passes; the composited frames are reviewed; and the film has been played with sound, or the limitation is stated.