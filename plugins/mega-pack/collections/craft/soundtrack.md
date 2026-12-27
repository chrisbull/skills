<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Score the sound for picture

## Score the picture so every cut lands on the beat

Work offline with user-supplied audio cleared for this use. Check permission for the output, attribution, duration, channels, speech and available headroom. A response format or file name says nothing about rights. Do not read credentials, contact a service, generate or fetch music, or fill in a missing passage. Without authorized audio, deliver silent picture and a cue plan. Set `$media` to the absolute bundled `runtime/media` directory; read `runtime/media.md` first.

### Import an existing authorized response, if necessary

Skip this step for a normal audio file. For an already saved streaming response (`stream: true`), use **only** the local, header-free SSE body supplied for this edit. Do not paste a request, authorization header, service log or private transcript into a page. `--authorized` acknowledges rights already confirmed, not a way to obtain them.

```sh
node "$media/soundtrack/scripts/import-audio.mjs" take.sse take.mp3 --authorized
ffprobe -v error -protocol_whitelist file -show_entries stream=codec_name,channels,sample_rate,duration -of json take.mp3
```

One compact JSON object per `data:` line, one choice (index 0), with a final `finish_reason: "stop"` followed by `data: [DONE]`. A transport terminator alone cannot prove completion, even if the partial audio decodes. The importer reads `choices[0].delta.audio.data` in file order. For one continuous encoded payload, concatenate the base64 text fragments exactly in order, check that the response completed and decode once. A split after character 7 interrupts a four-character group; individual decoding would corrupt the stream. Do not add padding at event boundaries. Use `--separate` only if the producer encoded each part independently: decode each complete, correctly padded part first, then append its raw bytes in order. Joining encoded parts with interior `=` padding can silently discard later bytes in permissive decoders. Neither mode joins complete recordings. Use `.wav` for a complete RIFF/WAVE payload with known length, `.mp3` for standard Layer III frames; the script doesn't transcode. It rejects mixed IDs, failed responses, incomplete framing, noncanonical data and invalid decodes. It checks frame boundaries and runs a forced audio demuxer through local ffmpeg with pipes only. Limits: 32 MiB capture, 100,000 audio parts, 30 s decode timeout, 32 MiB validation PCM. No overwrite. This cannot prove that a complete valid frame was not omitted or replaced. Compare known length or supplied file hash and audition the joins. If the format or ordering is uncertain, request the complete authorized local file instead.

### Place authorized cues, not extra accents

- Use the real timing of the supplied material. Mark its first useful transient as the origin; for a steady measured BPM, expected beat `n` is `origin+n*60/BPM`. Check early and late against the waveform. If it drifts, use local markers, not a guessed global tempo. Keep cuts, in-shot reveals and intended breaks in seconds. With the canvas starter use `window.CUES = cueTimes(EVENTS)` when every event deserves a check.
- For a fixed grid `templates/groove.js` calls `play(context, hit)` for four beats per bar of each active layer and each separately timed event. For variable cuts `templates/score.js` calls `playBar(context, barInfo)` with whole subdivisions fitted between cuts. Both are under `runtime/media/soundtrack`. They are timing scaffolds, not finished scores. Supply your own callback for authorized buffers; omitting it emits test clicks. Keep action markers separate from the **cuts-only** list used for subdivision. An empty layer array leaves space for an independently timed effect.
- Example for an authorized local effects edit, with a project-provided `Map` of decoded `AudioBuffer`s called `clips`. Prepare buffers in `window.ready` before rendering or enabling preview. Use no callback or embedded clips for zero-asset silent output. The following schedules only named, already supplied effects; adapt the limits to each clip rather than hard-cutting a spoken line.

```js
function play(ac, hit) {
  const buffer = clips.get(hit.name);
  if (!buffer) throw Error('Missing authorized effect');
  const src = ac.createBufferSource(), gain = ac.createGain();
  src.buffer = buffer;
  const length = Math.min(buffer.duration, hit.length), end = hit.start + length;
  gain.gain.setValueAtTime(.3, hit.start);
  gain.gain.setValueAtTime(.3, end - Math.min(.012,length/2));
  gain.gain.linearRampToValueAtTime(0, end);
  src.connect(gain).connect(ac.destination); src.start(hit.start,0,length);
}
window.SCORE = ac => buildGroove(ac,{dur:DUR,bpm:BPM,sections:[],events:EVENTS,play});
```

The canvas renderer schedules `window.SCORE` into an offline stereo WAV and muxes it on full renders (up to five minutes). The starter's live preview starts the callback on click. Do not assume identical loudness: the exporter peak-normalizes. Leave `window.SCORE` undefined for a separate mix.

### Mix without losing the narration or ending

For a verified **40 s** picture and a cleared bed at least that long, use a fresh output. Check stream durations, start times and channel layout first. These examples assume aligned starts; adjust offsets deliberately. Use either command, not both. Use `-shortest` only if both streams actually cover the entire film; omitting it avoids chopping the picture. If a bed ends early, fade it before its own end and pad with silence, never trim narration to fit it.

```sh
# Silent input; copy video and add one faded bed.
ffmpeg -nostdin -n -v error -protocol_whitelist file -i silent.mp4 -protocol_whitelist file -i take.mp3 \
  -filter_complex '[1:a:0]atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st=38.5:d=1.5,volume=0.8[bed]' \
  -map 0:v:0 -map '[bed]' -c:v copy -c:a aac -movflags +faststart final.mp4
# Existing narration is input zero's first audio stream. Start quieter, duck the bed during speech.
ffmpeg -nostdin -n -v error -protocol_whitelist file -i narrated.mp4 -protocol_whitelist file -i take.mp3 \
  -filter_complex '[0:a:0]asplit=2[voice][key];[1:a:0]atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:d=1.2,afade=t=out:st=38.5:d=1.5,volume=0.5[bed];[key]apad=whole_dur=40[keypad];[bed][keypad]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[duck];[voice][duck]amix=inputs=2:duration=longest:normalize=0[mix]' \
  -map 0:v:0 -map '[mix]' -c:v copy -c:a aac -movflags +faststart spoken.mp4
```

Pad only the compressor’s control branch through the picture end: otherwise a short narration can stop the bed early. Replace **both** 40 s settings for another duration. Recompute the fade start as duration minus fade length. These gains are starting points, not clipping protection. Inspect peaks and speech clarity, audition the first and last words, and re-probe the mux for the original picture duration and one intended audio stream. Carry any requested captions or other streams explicitly.

### Audit action coverage before listening for sync

For an authorized mix, make a row for every cut and every visible action, including an impact or reaction inside a shot. Record its picture frame, seconds, matching `EVENTS` name and corresponding `window.CUES` time. Identify the supplied clip or mark intentional silence. Compare the exported cue file with those rows: a passing check on cuts alone says nothing about missing actions. Audition the transitions in the final mux, not just the bed, and note any intentionally silent actions separately rather than claiming that the detector verified them.

At an unexpectedly loud cut, mute the added accent and measure again. Even the ordinary downbeat can push a decaying preceding bar over the +6 dB STARTLE threshold; don't stack a second hit. For a +8 dB cut at 9.5 s, compare 8.5–9.5 s with 9.5–9.8 s and check the preceding four seconds for a break. Prefer a quieter boundary already present in the authorized material, such as an existing dominant-to-tonic resolution, to a volume spike. Recheck the final mix after every change. A gentle scene is not an exception. If no cleared material is available, keep the picture silent.

### Measure the final file and adjust the picture

`node "$media/soundtrack/scripts/sync-check.mjs" final.mp4 --cues-file proof.cues.json` takes a JSON array of seconds. Without it, the detector estimates cuts from image contrast and motion; pans can fool it. Use aligned, constant-frame-rate picture. It analyzes mono energy, not musical intent or integrated loudness. Spoken consonants can be mistaken for hits; compare the isolated bed if necessary.

- **OFF-BEAT:** the nearest prominent onset is more than ±100 ms away by default (`--tol` in ms). Prominence is local, within ±1 s; a sharp drop into near silence can also count. Offset is onset minus cue: +120 ms at 30 fps suggests moving the picture about four frames later. In the starter update the adjacent `SHOTS` boundaries, shared action tracks and cue list together; verify continuity and render again. Do not move a fixed recording.
- **STARTLE:** more than +6 dB over the reference level. The next .3 s is compared with the preceding second, adjusted from recent one-second windows over four seconds to handle breaks. A +8 dB jump into a quiet scene is not fixed by another accent. Remove stacked transients, smooth the edit, ease in layers separately or cut on an existing harmonic resolution instead of boosting a downbeat. A sparse opening followed by full level can itself cause a jump.
- The first second and last .6 s are excluded; check those by ear. No stream is an error; no eligible cues or missing analysis samples is inconclusive (exit 2). Re-run after each fix. Resolve every unintended jump, including all jumps in a gentle bedtime scene. Name and justify an intentional stinger; do not call a flagged run a pass.
