<!-- Changed from iart-ai/generative-illustration-skills@0663e9c (MIT) -->
# Generative illustration

## Animate generated illustration as separate, meaningful parts

Keep the picture export silent by default. When narration or a score is requested, retain the silent master and deliver a separate checked mix. Leave `window.SCORE` undefined for that route; don't score the same scene twice. Deliver a seekable HTML scene plus the requested frames or movie. Embed only original drawings or local art cleared for editing, embedding and distribution. A key isn't approval. No uploads, remote asset generation or credentials.

### Storyboard the cause, contact and result

Name the verb before choosing an image. Sketch two mechanisms in three stills each. Hide the headline: can a viewer name the change and point to what caused it? Keep the one that reads without the headline. Use one dominant subject, subdued surroundings and editable type. Resolve the action, hold a beat of stillness, **then** reveal the closing line.

- **Compounding:** choose a split, not a tree or sprout. Growth alone doesn't show doubling. Generate no art for the count: code the dots and live counter from the same integer `k`, starting with one, then `2^k` dots after split `k`. Shorten the intervals; use ease-in `u*u` for clamped split progress `u`. Bisect each cell horizontally then vertically to give each child its own destination. Reserve clear space for the widest number as the field floods.
- **Blank page:** choose writing, not a sprout or a bird arriving with a finished poem. At 0–2 s a cursor waits alone. At 2 s the first word breaks through at that cursor; rows flood out from the same origin through 9 s. If a bird lifts from the word, pin its foot to the last letter until takeoff. Settle the last row, hold still from 9 to 10 s, then reveal and hold the closing line through 12.5 s. Remove any flourish that obscures the first word.

### Build a portrait locally

Read `runtime/media.md`. Set `$media` to the absolute bundled `runtime/media` path. Work in a fresh private directory with nonhidden relative filenames, no traversal, links or special files; outputs must be new. **Choose one route** to make `scene.html`. Both portraits are silent, self-contained and seekable. They need no service, API key or installed artwork pack.

**Doubling dots:** no art input. The script draws every circle and the live counter, not an image of a number.

```sh
python3 -IB "$media/illustration/sprite.py" compounding scene.html
```

Review frames 192, 193, 201 and 213, then 192 again. At 193 both children still share each parent's position, but the count changes once from 32 to 64. At 201 they have moved less than halfway apart. By 213 there are 64 distinct centers. By frame 270 there must be 1,024 dots, the last rust-colored, with none covering the counter. Skip sprite preparation for this route.

### Inspect before cutting out a sprite

Give each independently moving part a separate file, z-order and pivot. A flattened picture has no reliable wing or arm groups. Inspect up to eight reviewed static SVGs or transparent PNGs for a general study (4 MiB each, PNG ≤4096 px per side). Remove private metadata. Redraw unsupported CSS, references, active content or complex paint as static local geometry. Don't run an untrusted SVG.

**Need a part rather than a whole picture?** Generate a transparent SVG locally from hand-authored geometry. Pick only a motif that serves the action: `poppy` for a bloom, `moth` for a cutout or `wash` for a textured ink layer. Use an integer seed from 0 to 4294967295 and record it. These are three fixed designs, not a hosted prompt-to-image service. Don't substitute a moth for an approved bird.

```sh
python3 -IB "$media/illustration/sprite.py" generate poppy bloom.svg --seed 17
python3 -IB "$media/illustration/sprite.py" generate moth winged.svg --seed 17
python3 -IB "$media/illustration/sprite.py" generate wash ink.svg --seed 17
```

**Blank page with a supplied bird:** confirm permission to edit and embed this bird. Work from the operator's reviewed static SVG, never overwrite the original. `inspect` lists near-white fill candidates in drawing order. Verify their identities before running `strip`.

```sh
sprite="$media/illustration/sprite.py"
python3 -IB "$sprite" inspect bird.svg
# Only if shape 0 is the confirmed backing:
python3 -IB "$sprite" strip bird.svg cutout.svg --remove 0
# Only after checking the cutout and measuring its foot; substitute the actual pivot:
python3 -IB "$sprite" blank-page scene.html cutout.svg --authorized --pivot 0.58 0.90
```

**Never strip by bounding box.** A full-width tree canopy is a false positive: deleting the largest shape can cut the crown off the tree. Inspect literal fills instead. White or near-white (all RGB channels ≥242) is a candidate, not proof. For a pale backing, dark bird and white eye glint the helper flags indices 0 and 2. Confirm the backing sits behind the bird; remove only 0. Compare on light, dark and checkerboard grounds. If a halo appears, a feather vanishes or the backing shares a path with the bird, keep the original and separate the shapes locally first.

If a near-white canopy is **also** present, the candidate list may instead be 0 (backing), 1 (canopy) and 3 (glint). Keep 1 and 3. Check actual pixels, not just the remaining path count. `blank-page` embeds one reviewed SVG cutout with a viewBox aspect ratio between 1:4 and 4:1. `--authorized` acknowledges existing permission, never grants it. The browser rejects a nearly empty or opaque sprite at readiness; transparency alone doesn't prove that the right shape was removed.

Measure the foot relative to the cutout's viewBox: `u = (footX − minX) / width`, `v = (footY − minY) / height`. Each lies in [0,1]. `place` does save → translate to world contact → rotate → uniformly scale → draw at `(-u*width,-v*height)` → restore. Check frames 110 and 130: the foot stays on the last letter of “Begin” while the angle changes. The bird lifts from frame 138; the first word stays in place as ten lines fill the page.

**Other artwork:** `python3 -IB "$sprite" scene study.html cutout.svg --size 1080x1350 --frames 375` makes a registration study, not either finished portrait. Replace its `compose(seconds)` and `pivots` to choreograph independent parts. Match perspective, light, palette and line weight.

### Seek and capture

Both portraits use a **1080×1350 canvas**, `window.__T = 12.5` seconds, 30 fps, frames 0…374. Click or press Space on the focused canvas to play or pause. Arrows step one frame, Shift+arrow steps one second, Home/End seek to the limits. Check that frames 270–299 hold still, the closing line appears **after** the pause and the last frame holds the complete line. For automatic capture use the seek API, not the playback clock.

Await `window.ready` (image decode and fonts), check boolean `window.__ready` and the `?t=...` still. `window.draw(f)` seeks `f/30` via the same function as `window.seek(seconds)` and `window.__seek`. Recompute from time; seed grain once, reset and replay simulations at fixed steps. No CSS transitions or `requestAnimationFrame` loop. Reject a failed decode, a changed canvas size or a backward seek that gives different pixels.

**Export checklist:** the exact lookup lists `render.mjs`, `import-audio.mjs` and `bed.py` only when their respective companion procedures are permitted. Record the frame count, first and last filenames, intended duration, audio sample rate and whether narration remains audible over the bed. If export is blocked, deliver the authorized scene and mark video or audio outstanding. Do not label an unrendered scene a finished movie.

**Additional tools:** first require a permitted exact `playbook_read({"id":"craft:javascript-animation"})` for numbered export and `playbook_read({"id":"craft:soundtrack"})` for audio import, mixing or sync. If disabled, excluded or unavailable, skip the affected path, never bypass via scripts, files or aliases. Review the page before trusting it; offline execution isn't a sandbox. `$PLAYWRIGHT` is an absolute trusted installed package directory.

```sh
MEGAPACK_TRUST_PAGE=1 MEGAPACK_PLAYWRIGHT="$PLAYWRIGHT" node "$media/javascript-animation/scripts/render.mjs" scene.html frames --pngs
ffmpeg -nostdin -n -v error -framerate 30 -start_number 0 -protocol_whitelist file -i frames/%06d.png -frames:v 375 -c:v libx264 -crf 18 -pix_fmt yuv420p -movflags +faststart assembled.mp4
```

Require a fresh directory, contiguous `000000.png`…`000374.png` and even dimensions. Alternatively, for a direct silent viewport capture read `toolkit/visual/ANIMATE.md`, set `$VISUAL` to that directory and use `MEGAPACK_TRUST_PAGE=1 node "$VISUAL/animate.mjs" scene.html assembled.mp4 --frames 375 --size 1080x1350 --playwright "$PLAYWRIGHT"`. This streams PNGs to H.264 at CRF 16, not an image sequence.

### Check the whole piece

For **every** frame, compare full RGBA data with a ground-only render at the same time. Call `checkFrame(f,pixels,ground,boxes,canvas.width)` with the real backing width (1080 here), not CSS width. Supply final canvas-pixel boxes `[x,y,w,h]` for elements that must not intersect. Exclude intentional contacts. A stray pixel can fool a blank check, so test the expected hero region too.

```js
function checkFrame(f, pixels, ground, boxes, width) {
  if (!Number.isInteger(width) || width <= 0) throw Error('Pass the actual canvas width');
  const height = pixels.length/(4*width);
  if (!pixels.length || pixels.length !== ground.length || !Number.isInteger(height)) throw Error('Invalid pixels');
  if (!pixels.some((v,i) => Math.abs(v-ground[i]) > 8)) throw Error(`Blank frame ${f}`);
  for (const [i, [x,y,w,h]] of boxes.entries()) {
    if (![x,y,w,h].every(Number.isFinite) || w <= 0 || h <= 0) throw Error(`Invalid box ${f}`);
    if (x<0 || y<0 || x+w>width || y+h>height) throw Error(`Clipped at frame ${f}`);
    for (const [u,v,a,b] of boxes.slice(i+1))
      if (x<u+a && u<x+w && y<v+b && v<y+h) throw Error(`Overlap at frame ${f}`);
  }
}
```

### Add sound only when wanted

- **Requested original:** after the soundtrack gate, default to Sound (`audiogen:generate-audio`) when available and permitted. Brief it without uploading media: “Original 12.5 s instrumental, 96 BPM, light texture beneath narration, build gently to 9 s, rest at 9–10 s, quiet finish.” Listen and measure; requested timing is not evidence. If no permitted route exists, retain silence and hand off the brief.
- **Existing provider export only:** accept an operator's explicitly authorized, header-free `stream: true` SSE body, never a key, request log or live URL. After the soundtrack checks, run `node "$media/soundtrack/scripts/import-audio.mjs" take.sse take.mp3 --authorized`. Use one complete local capture ≤32 MiB: one JSON `data:` line per blank-line-terminated event, one take and one choice. Concatenate ordered `choices[0].delta.audio.data` base64 fragments and decode once after `finish_reason: "stop"` and `data: [DONE]`. Only for documented independent encodings use `--separate` to decode each and append the bytes. Check format, chunk and byte counts, then probe and listen through the end. Missing terminator, mixed IDs, bad base64 or failed decode: stop for a clean export, never replay the request. Skip extraction for an already cleared MP3.
- **Direct scoring instead:** when Sound is unavailable or the workflow specifies local synthesis, use `python3 -IB "$media/soundtrack/scripts/bed.py" --seconds 12.5 --bpm 96 --output bed.wav` after the soundtrack lookup. Use this instead of the imported bed, never on top of it.

**Narrated portrait:** use the silent 375-frame master, a cleared voice trimmed to start at zero and run at most 12.5 s, and exactly one bed. Probe the actual take, for example `ffprobe -v error -protocol_whitelist file -show_entries stream=codec_name,start_time,duration,sample_rate -of json take.mp3`. Require coverage of the entire picture. For a longer cleared take, substitute its actual filename in the first command below. Skip it if you already have an exact 12.5 s `bed.wav`. Use the second command once.

```sh
ffmpeg -nostdin -n -v error -protocol_whitelist file -i take.mp3 -af 'atrim=duration=12.5,asetpts=PTS-STARTPTS' -ar 48000 -c:a pcm_s16le bed.wav
ffmpeg -nostdin -n -v error -protocol_whitelist file -i assembled.mp4 -protocol_whitelist file -i narration.wav -protocol_whitelist file -i bed.wav -filter_complex '[1:a]asplit=2[v][key];[key]apad=whole_dur=12.5[k];[2:a]afade=t=in:d=1.2,afade=t=out:st=11:d=1.5,volume=0.5[b];[b][k]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[d];[v][d]amix=inputs=2:duration=longest:normalize=0[m]' -map 0:v:0 -map '[m]' -c:v copy -c:a aac mixed.mp4
```

- **Using a different bed?** The command assumes exactly 12.5 s of bed audio. For a longer take, trim to 12.5 s and reset its start before the fades (`atrim=duration=12.5,asetpts=PTS-STARTPTS`). A fade alone leaves a silent tail; `amix` here keeps the longest input. Reject short takes rather than shortening the picture. Keep the voice, try 0.5 bed gain with a 1.2 s fade-in and 1.5 s fade-out from 11 s, and check sync, diction, peaks and tail.

### Inspect the delivery file

Check the silent master first. Repeat the frame count and full-duration contact sheet on `mixed.mp4` for narrated delivery, using fresh sheet names. Require 375 decoded picture frames, a 12.5 s timeline, zero audio streams on the master and exactly one on the mix. Check both streams' starts and ends, allowing for codec padding, not missing speech.

```sh
"$media/scripts/probe-mp4.sh" assembled.mp4 1080x1350 30
ffprobe -v error -protocol_whitelist file -count_frames -show_entries stream=codec_type,start_time,duration,nb_read_frames,sample_rate -of json assembled.mp4
# For a narrated export only:
"$media/scripts/probe-mp4.sh" mixed.mp4 1080x1350 30
ffmpeg -nostdin -n -v error -protocol_whitelist file -i assembled.mp4 -vf 'select=not(mod(n\,30))+eq(n\,374),scale=270:-2,tile=4x4' -fps_mode passthrough review-%03d.png
```

Open **every** sheet: for this cut expect 14 samples (frames 0, 30, …, 360 and 374). Read for blank frames, overlaps, clipped glyphs and whether the cause reads without explanation. Samples can miss a one-frame flash: retain the per-frame checks and step through each contact full-size. Watch the whole delivery at speed and listen on headphones and a phone through the final fade. Correct the art, pivot, timing or mix, re-render and repeat. Include settings, asset credits, audio status and unverified checks.
