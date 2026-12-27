<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Animate a canvas film in code

## Draw every frame on a canvas, with no assets

Make one self-contained HTML canvas with inline code, system fonts and **no images**. A film can also have an MP4; an interactive piece needs the working page. Embedded artwork belongs to `craft:generative-illustration`, not a zero-asset claim. Infer audience, language and format from the brief; if unspecified start at 15–20 s, 1920×1080, 30 fps. Ask for a subject only if absent.

### Give a working demo first when requested

For a complete illustrated mechanism with character acting and a timeline, use `runtime/media/javascript-animation/templates/explainer.html`. It is a standalone 20-second film at 30 fps: 0–4 s question, 4–9 s sugar, 9–15 s gas, 15–20 s rise. Open it directly, use Play or scrub the frames. Copy to a fresh output with `cp -n "$media/javascript-animation/templates/explainer.html" film.html` and edit `shots`, `baker`, `cat` and `draw`. Retest every shot boundary, the illustrative time compression and the real final frame 599. Keep the text description synchronized. The recipe below uses a different, shorter starter.

The editable zero-asset demo **is** `runtime/media/javascript-animation/templates/starter.html`. Read `runtime/media.md`, set `$media` to the absolute bundled `runtime/media` directory and inspect the source. In a fresh private directory, with `piece.html` absent:

```sh
cp -n "$media/javascript-animation/templates/starter.html" piece.html
kit="$media/javascript-animation/scripts"
MEGAPACK_TRUST_PAGE=1 node "$kit/asset-audit.mjs" piece.html
MEGAPACK_TRUST_PAGE=1 node "$kit/layout-check.mjs" piece.html --every 0.03333333333333333 --min 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html proof --stills 0,68,119,120,150,179
```

Open `piece.html` locally to play the silent two-shot demo (1920×1080, 6 s, `window.FRAMES=180`, `window.FPS=30`). Append `?render` to stop the preview clock; await `window.ready` if present and call `window.draw(68)`. Inspect the landing, cut and closing caption. A sampled asset scan is not exhaustive: inspect source and interactions for hidden loads, compare repeat seeks, and check all claimed boxes and visible text. Deliver the editable file itself, not just the instructions. Keep its attribution and include `licenses/javascript-animation-skills-MIT.txt` with the delivery. Distinguish this adapted starter from original scene work; report checks actually run, not a finished custom film.

### Choose what the viewer must see

- **Explainer:** question → one mechanism step per scene (3–6 s) → one-line recap. Show what moves what, not labels appearing in sequence. For a bakery, derive the ground from flour paper, the shadows from crust and one accent from the oven; cut into the same dough so pockets expand against a fixed height mark. Don't default to navy, black, glow or a borrowed palette.
- **Source every fact**, including visual comparisons, counts and the recap. Keep a ledger next to the film: shot → exact claim → named source and page, section or timecode actually checked → what it supports. For example, a measured rise needs both readings from the same documented trial, not an invented percentage inferred from the drawing. Mark compressed time and schematic scale. If evidence is missing or conflicts, verify, qualify or remove the claim before rendering. Never invent a citation.
- **Story:** 2–4 s title, 2–5 s shots, a decision, consequence and reaction. Keep one recognizable detail across cuts. Hold the ending. Comedy can cut at 1–3 s but separate reveal from reaction. **Poem:** let a contour carry between two or three images, 5–10 s each. Check the dissolve midpoint for muddy shapes.
- **Loop:** drive motion, light, texture and camera from `2*Math.PI*frame/FRAMES`. Compare 0 with the hypothetical endpoint; encode only 0…FRAMES−1. Play across the seam and reject a pause, jump or velocity change.

### Put the storyboard in the page before drawing

For a custom piece replace the demo settings, caption and world. Set **BPM, SECTIONS, SHOTS and EVENTS** together: beats give seconds `b(n)=n*60/BPM`; sections group bars or stay empty for silence. Place every cut and visible action on a beat or half-beat. Use one row per shot. Example: a 12 s folding story at 90 BPM, half-open beats:

| Beats | Framing and camera | Action and blocking | Hit | Sound | Transition |
|---|---|---|---|---|---|
| 0–3 | Overhead, locked | Title printed on paper at left | 0 | Quiet | Match edge |
| 3–8 | Wide, track right | Page slides right to a brass stop | 7 | Cleared tap or silence | Cut on corner |
| 8–13 | Insert, push in | Corner folds around that stop | 12 | Cleared rustle or silence | Match crease |
| 13–18 | Three-quarter, pull back | Fold stands as a roof; hold | 15 | Quiet | End on roof |

Run one continuous world on global time. `withCamera` changes view, not positions. Carry an object across each cut, preserve screen direction, ground contacts and shadows. Draw back to front, held props last except the gripping thumb. Use secondary motion during long shots, not during deliberate stillness.

Drive the picture from `[seconds,name]` events. For a separate doubling study at the same tempo and 30 fps, an exact beat is 20 frames. Shorten the intervals, never jitter the onsets:

```js
const splitBeats = [4,7,9,10.5,11.5,12];
function splitFrames(fps,bpm) {
  return splitBeats.map(beat => Math.round(beat*60*fps/bpm));
}
const splits = splitFrames(30,90);
const splitEvents = splitBeats.map(beat => [beat*60/90,'split']);
function countAt(frame) {
  return 2 ** splits.filter(f => f <= frame).length;
}
```

Use `splitEvents` as `EVENTS`. At other rates round each absolute event time × FPS once, never accumulate rounded intervals. Keep cue times in seconds. Seek **before, on and after** each onset at frames 80, 140, 180, 210, 230 and 240, then check in reverse. Require one doubling per edge: 79/80 → 1/2, 209/210 → 8/16, 239/240 → 32/64; hold 64 through 359. For action sync set `window.CUES = cueTimes(EVENTS)`; the starter default covers cuts only.

### Build and exercise the page

Expose `window.draw(frame)`, `window.FRAMES`, `window.FPS` and a setup Promise `window.ready` if needed. Recompute from frame zero or a verified checkpoint using fixed steps and `rng(seed)` per object, never `Math.random`, Date or accumulated preview state. Seek forward, back and to the same frame; pixels must match. Claim every text and protected box in `window.LAYOUT` with `claim` under the actual transform. If `placeFree` falls back to an occupied spot, reblock.

**Interactive:** replace the starter's live loop for a manual scrubber. Outside `?render`, after readiness, call `bindFrames(slider, FRAMES, draw)` with a labelled native range input and synchronous draw. Keep the control outside the captured canvas.

```js
function bindFrames(slider, frames, draw) {
  slider.min = 0; slider.max = frames-1; slider.step = 1; slider.value = 0;
  slider.addEventListener('input', () => draw(Number(slider.value)));
  draw(0);
}
```

Test drag, touch, arrows, Home and End. Don't hide actions behind hover. For autoplay provide pause and replay; start on a useful still under reduced motion. Log the fixed preset for any export.

For extra procedures require an enabled exact `playbook_read` of the named ID first; if disabled or unavailable skip it, never bypass via files. Use `craft:javascript-animation-characters` for the pose sheet, `craft:javascript-animation-techniques` for marks and `craft:soundtrack` for requested original sound or authorized local audio; otherwise stay silent. Keep any external mix separate from the zero-asset page. Run `craft:javascript-animation-review` for asset, layout and applicable sync checks, then two rounds of storyboard and director review. Fix and re-render failures. Deliver the requested files, shot rows, sources, technique, controls and actual checks; flag anything unverified.
