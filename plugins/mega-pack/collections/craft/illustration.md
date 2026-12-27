<!-- Changed from iart-ai/generative-illustration-skills@0663e9c (MIT) -->
# Generative illustration

## Animate generated illustration as separate, meaningful parts

Keep the picture export silent by default. When narration or a score is requested, retain the silent master and deliver a separate checked mix. Deliver a seekable HTML scene with its approved artwork embedded, plus the requested frames or movie. Use original drawings or authorized local art only. No uploading artwork, remote asset generation or credentials. This is not a zero-asset film.

### Storyboard the cause, contact and result

Sketch those three stills first. If a generic sprout or growing tree could replace the action, reject it and find the mechanism. Use one dominant subject, subdued surroundings and editable type. Resolve the action, hold a beat of stillness, **then** reveal the closing line. Use neutral process labels on failed attempts, not the product's features.

- **Compounding:** a tree or sprout implies growth, not doubling. Code the dots and live counter, not a generated image: start at one, show `2^k` dots after split `k`. Shorten intervals; ease pairs apart with `u*u` for clamped progress `u`. At 32 → 64 seek before, on and after the split, then backwards. Check each child starts at its parent, the counter changes once and stays readable through the flood.
- **Blank page:** a cursor waits alone. The first word breaks through at the cursor; rows flood out from that spot. If a bird lifts from the word, fix its foot to the last letter until takeoff. Remove motion that competes with that moment.

### Inspect before cutting out a sprite

Give each independently moving part a separate file, z-order and pivot. A flattened scene has no reliable wing or arm groups. Redraw or isolate the part locally; never guess from adjacent paths. Match perspective, light, palette and line weight. Reject clipped edges, baked-in labels and inconsistent silhouettes.

Read `runtime/media.md`. In a fresh private work directory use nonhidden relative filenames with no traversal, links or special files; outputs must be new. Set `$media` to the absolute bundled `runtime/media` path. Inspect up to eight reviewed static SVGs or transparent PNGs (4 MiB each, PNG ≤4096 px per side); remove private metadata. Unsupported CSS, references, active content or complex paint require clean, locally redrawn geometry or a reviewed still PNG. Don't run an untrusted SVG.

```sh
sprite="$media/illustration/sprite.py"
python3 -IB "$sprite" inspect bird.svg
# Only if shape 0 is the confirmed backing:
python3 -IB "$sprite" strip bird.svg cutout.svg --remove 0
python3 -IB "$sprite" scene scene.html cutout.svg --size 1080x1350 --frames 375
```

**Never strip by bounding box.** A full-width tree canopy is a false positive: deleting the largest shape can cut the crown off the tree. Inspect literal fills instead. White or near-white (all RGB channels ≥242) is a candidate, not proof. For a pale backing, dark bird and white eye glint the helper flags indices 0 and 2. Confirm the backing sits behind the bird; remove only 0. Compare on light, dark and checkerboard grounds. If a halo appears, a feather vanishes or the backing shares a path with the bird, keep the original and separate the shapes locally first.

### Replace the study's motion, then capture

For this portrait use a **1080×1350 canvas**, `window.__T = 12.5` seconds, 30 fps, frames 0…374. Replace `compose(seconds)` and `pivots` in the generated study. Measure the normalized foot pivot `[u,v]` in the sprite, e.g. `[.42,.91]`. From back to front, `place` does save → translate to world contact → rotate → uniformly scale → draw at `(-u*width,-v*height)` → restore. Verify that the foot stays pinned through rotation.

Await `window.ready` (image decode and fonts), check boolean `window.__ready` and the `?t=...` still. `window.draw(f)` seeks `f/30` via the same function as `window.seek(seconds)` and `window.__seek`. Recompute from time; seed grain once, reset and replay simulations at fixed steps. No CSS transitions or `requestAnimationFrame` loop. Reject a failed decode, a changed canvas size or a backward seek that gives different pixels.

**Export checklist:** the exact lookup lists `render.mjs` and `bed.py` only when their respective companion procedures are permitted. Use the commands below after confirming access. Record the frame count, first and last filenames, intended duration, audio sample rate and whether narration remains audible over the bed. If export is blocked, deliver the authorized scene and mark video or audio outstanding. Do not label an unrendered scene a finished movie.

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

- **Original score:** after the soundtrack gate, prefer Sound (`audiogen:generate-audio`) when available and permitted. Describe duration, mood, tempo and space for the voice without sending private media. If unavailable or the project calls for direct composition, use the bundled local procedural route in `craft:soundtrack`, not an external provider. For the portrait, plan a 12.5 s original instrumental with a quiet closing hold. Verify actual duration and accents. Keep silence if requested or if no permitted route exists.
- **Cleared stream capture, not a live request:** if an authorized MP3 was supplied as a header-free `stream: true` SSE body, use `node "$media/soundtrack/scripts/import-audio.mjs" take.sse take.mp3 --authorized`. Concatenate ordered `choices[0].delta.audio.data` base64 fragments and decode once after `stop` and `[DONE]`. Only for independently encoded parts use `--separate` to decode each and append the bytes. Reject mixed or incomplete takes. Do not use credentials or replay a request.
- **Local instrumental and narration example:** for direct scoring when Sound is unavailable or the workflow specifies local synthesis, run `python3 -IB "$media/soundtrack/scripts/bed.py" --seconds 12.5 --bpm 96 --output bed.wav` after the soundtrack lookup. Verify the silent 375-frame picture and a trimmed, authorized voice starting at zero, at most 12.5 s. In the private project with reviewed local files:

```sh
ffmpeg -nostdin -n -v error -protocol_whitelist file -i assembled.mp4 -protocol_whitelist file -i narration.wav -protocol_whitelist file -i bed.wav -filter_complex '[1:a]asplit=2[v][key];[key]apad=whole_dur=12.5[k];[2:a]afade=t=in:d=1.2,afade=t=out:st=11:d=1.5,volume=0.5[b];[b][k]sidechaincompress=threshold=0.04:ratio=5:attack=15:release=250[d];[v][d]amix=inputs=2:duration=longest:normalize=0[m]' -map 0:v:0 -map '[m]' -c:v copy -c:a aac mixed.mp4
```

- **Using a different bed?** The command assumes exactly 12.5 s of bed audio. For a longer take, trim to 12.5 s and reset its start before the fades (`atrim=duration=12.5,asetpts=PTS-STARTPTS`). A fade alone leaves a silent tail; `amix` here keeps the longest input. Reject short takes rather than shortening the picture. Keep the voice, try 0.5 bed gain with a 1.2 s fade-in and 1.5 s fade-out from 11 s, and check sync, diction, peaks and tail.

### Inspect the delivery file

Both capture routes above use the same names: choose one picture route, not both. `assembled.mp4` is the silent master. Check that master before mixing. For a narrated delivery, also check `mixed.mp4`, use it instead of `assembled.mp4` in the contact sheet command, and listen on headphones and a phone. Probe 375 frames and 12.5 s; open **every** sheet from first through last, including the final hold.

```sh
"$media/scripts/probe-mp4.sh" assembled.mp4 1080x1350 30
# For a narrated export only:
"$media/scripts/probe-mp4.sh" mixed.mp4 1080x1350 30
ffmpeg -nostdin -n -v error -protocol_whitelist file -i assembled.mp4 -vf 'select=not(mod(n\,30))+eq(n\,374),scale=270:-2,tile=4x4' -fps_mode passthrough review-%03d.png
```

Check blanks, collisions, glyphs and whether the cause reads without explanation. Play at speed and inspect contact frames full-size. Correct the art, pivot or timing, re-render and repeat before handoff. Include settings, asset credits, audio status and any unverified checks.
