<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Score the sound for picture

## Score the picture so every cut lands on the beat

Respect intentional silence. For a separate mix **leave `window.SCORE` undefined** so the render adds no second track. Read `runtime/media.md`; `$media` is the absolute bundled `runtime/media` path. Use a private work directory and fresh outputs.

### Choose the source

- **Requested original score:** prefer Sound (`audiogen:generate-audio`) when available and permitted. Brief it from the picture, e.g. “40 s original instrumental, warm and unhurried, 90 BPM, sparse beneath narration, gentle ending.” Don't upload private media or imitate an existing tune. Verify the actual timing; a tempo request is not a beat map.
- **Direct composition:** when Sound is unavailable or the project specifies a direct workflow, use original procedural scoring. For the offline instrumental set `kit="$media/soundtrack"`. If installed, use `python3 -IB "$kit/scripts/bed.py" --seconds 40 --bpm 90 --output bed.wav`; omit `--output bed.wav` to plan without rendering. Match duration to picture. Use the new WAV in place of `take.mp3` below.
- **Existing recording:** edit only authorized local material. Confirm permission to edit, embed and distribute as needed; note credits and source. Never fetch or reconstruct missing music, request keys, replay API calls or substitute an external provider. If no permitted sound is available, deliver silent picture and cue plan.

### Fix the cut, not just the meter

Map every cut and visible action to seconds, frame, intended sound or deliberate rest. Measure the first useful transient and tempo from the actual file. At 80 BPM a beat is .75 s: from an origin of .25 s, beat 12 lands at 9.25 s. Use measured peaks instead if tempo drifts. Move picture to existing sound where the brief allows; never move narration out of sync. If a cut is locked, flag the conflict rather than fabricating an accent.

**Example: a gentle cut at 9.5 s jumps +8 dB.** That's a startle, not a deliberate stinger. Turning the entire mix down won't change the ratio. Remove the extra hit: even a normal downbeat can push the change past +6 dB after a decay. Prefer an existing harmonic resolution in the supplied recording (a dominant resolving to tonic) and land the new shot there, rather than marking it with volume. If absent, use a quieter existing transition or a rest. Don't create missing notes. Compare 8.5–9.5 s with 9.5–9.8 s and listen to the lead-in. Recheck after each fix until it passes.

### Import only if the supplied file is a saved stream

For an already recorded `stream: true` response use its header-free SSE body only, not a request or log. `--authorized` acknowledges previously confirmed rights. Skip import for a normal file.

```sh
node "$media/soundtrack/scripts/import-audio.mjs" take.sse take.mp3 --authorized
ffprobe -v error -protocol_whitelist file -show_entries stream=codec_name,channels,sample_rate,duration -of json take.mp3
```

One JSON object per `data:` line, one choice, one recording. Concatenate ordered `choices[0].delta.audio.data` base64 fragments and decode once: a split may be inside a quartet. Only for documented independent encodings use `--separate` to decode each part and join **bytes** in order. Require `finish_reason: "stop"` then `data: [DONE]`. Reject errors, mixed IDs, invalid encoding, mismatched MP3/WAV type, partial frames or failed decode. The importer validates a capture up to 32 MiB and preserves decoded file bytes, not a transcode. Never join different takes to patch gaps.

### Choose one delivery path

**Existing MP4.** Probe the picture and all streams first. For these examples require a 40 s picture, a cleared bed covering it and aligned starts. Use the first command only for silent input with verified matching output lengths; `-shortest` can otherwise truncate the picture. For authorized narration use the second instead. If the voice is a separate WAV, first align it and mux it with silent picture: `ffmpeg -nostdin -n -v error -protocol_whitelist file -i silent.mp4 -protocol_whitelist file -i narration.wav -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac narrated.mp4`. Check the voice fits the picture and preserve any other required streams explicitly.

```sh
ffmpeg -nostdin -n -v error -protocol_whitelist file -i silent.mp4 -protocol_whitelist file -i take.mp3 \
  -filter_complex '[1:a:0]atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:d=1,afade=t=out:st=38.5:d=1.5,volume=0.8[bed]' \
  -map 0:v:0 -map '[bed]' -c:v copy -c:a aac -shortest -movflags +faststart final.mp4

ffmpeg -nostdin -n -v error -protocol_whitelist file -i narrated.mp4 -protocol_whitelist file -i take.mp3 \
  -filter_complex '[0:a:0]asplit=2[voice][key];[1:a:0]atrim=duration=40,asetpts=PTS-STARTPTS,afade=t=in:d=1.2,afade=t=out:st=38.5:d=1.5,volume=0.5[bed];[key]apad=whole_dur=40[keypad];[bed][keypad]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[duck];[voice][duck]amix=inputs=2:duration=longest:normalize=0[mix]' \
  -map 0:v:0 -map '[mix]' -c:v copy -c:a aac -movflags +faststart spoken.mp4
```

Pad only the compressor control so a short voice doesn't cut off the bed. Gains are starting points. Check peaks, intelligibility, both stream lengths, final frame and audible tail. Reject clipped speech, pumping or a shortened ending.

**Live HTML effects.** Before using canvas tools require a permitted exact `playbook_read({"id":"craft:javascript-animation"})`; if disabled or unavailable skip them, never bypass via files. Under `runtime/media/soundtrack`, `templates/groove.js` schedules fixed four-beat bars and individual events; `templates/score.js` fits subdivisions between cuts only. Supply the project's own callback, not default test clicks. For a `Map` of cleared decoded `AudioBuffer`s:

```js
function playEffect(ac, hit, clips) {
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
```

Decode before `window.ready` resolves. Keep all `[seconds,name]` actions in `EVENTS` for picture and cue coverage. Explicitly select the audible instances. Here only the first and third actions have effects; the second stays silent even if its name repeats. Recheck the selection after edits. Never silently drop a missing selected clip.

```js
const effects = [EVENTS[0], EVENTS[2]];
window.SCORE = ac => buildGroove(ac, {
  dur:DUR, bpm:BPM, sections:[], events:effects,
  play:(a,h)=>playEffect(a,h,clips)
});
```

Embedding audio means the page is no longer zero-asset. Test click or keyboard Start from zero, pause and replay without doubling. The starter's single click doesn't implement all controls. Full export renders a peak-normalized stereo WAV (≤5 min); compare it with live playback.

### Verify the final mux

Use a JSON array of actual cue seconds, not just scene cuts. For the starter set `window.CUES = cueTimes(EVENTS)` and inspect the exported sidecar. Run `node "$media/soundtrack/scripts/sync-check.mjs" final.mp4 --cues-file proof.cues.json` against the actual delivery file.

- **OFF-BEAT:** nearest prominent onset outside ±100 ms by default (`--tol` in ms). The checker also recognizes an abrupt drop into a break. Inspect the picture at the reported offset and retime it, not the supplied recording.
- **STARTLE:** next .3 s more than +6 dB above the preceding second, adjusted for louder recent history across four seconds and breaks. Fix unintended jumps; document any intentional stinger.
- Exit 1 is a warning or error; 2 means inconclusive, including no eligible events or insufficient audio. Listen through the excluded first second and last .6 s. Regenerate timings and rerun after each edit. Deliver the requested mix or page with cue rows, rights notes, measurements and explicit unverified checks.
