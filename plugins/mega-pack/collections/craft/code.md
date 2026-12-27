<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Animate a canvas film in code

## Draw every frame on a canvas, with no assets

Make one self-contained HTML canvas with inline code, system fonts and **no images**. A film can also have an MP4; an interactive piece needs the working page. Embedded artwork belongs to `craft:generative-illustration`, not a zero-asset claim. Infer audience, language and format from the brief; if unspecified start at 15–20 s, 1920×1080, 30 fps. Ask for a subject only if absent.

### Give a working demo first when requested

Read `runtime/media.md` and set `$media` to the absolute bundled `runtime/media` directory. Open `runtime/media/javascript-animation/templates/explainer.html` for the 20 s illustrated demo. Play or scrub it. To adapt, use `cp -n "$media/javascript-animation/templates/explainer.html" film.html` with a fresh destination. Edit `shots`, `baker`, `cat`, `draw` and the text description. Retest each cut, time compression and frame 599.

**Adult workshop adaptation:** flour paper, crust shadows, one warm accent. The shipped file exposes `window.STORYBOARD` before the first draw: `BPM`, `SECTIONS` (empty for silence), `SHOTS`, `EVENTS` and sources. At frame 120 sugar moves into the cells, at 270 gas pockets start expanding, and by 450 the drawn height above the bowl has doubled from 64 to 128 px. Compare against the fixed mark at y=287, then hold through 599. This illustrates relative height, not measured volume. For a measured demonstration use the same timing with the straight-sided vessel below. Time and beat ends are exclusive, frame ends inclusive.

| Seconds | Beats at 120 BPM | Frames at 30 fps | One visible cause per shot |
|---|---|---|---|
| 0–4 | 0–8 | 0–119 | Ask what lifts the dough. Mark the starting level on a straight-sided vessel. |
| 4–9 | 8–18 | 120–269 | Cut in: show sugar particles disappearing as yeast uses them. |
| 9–15 | 18–30 | 270–449 | Follow released CO₂ into trapped pockets; stretch the dough around them. |
| 15–20 | 30–40 | 450–599 | Match back to the fixed mark. Hold the rise. Recap: “Gas trapped in dough makes it rise.” |

Record the onset of each action in `EVENTS`, not just the cuts. For a claimed doubling in volume, verify before and after measurements and cite the trial; otherwise label the drawing schematic. Keep checked sources with the shot data in the single file. Use OpenStax *Biology 2e*, §7.5 (alcohol fermentation) for sugars and CO₂, and McGee’s *On Food and Cooking* (2004), “Cereal Doughs and Batters”, for gas retention. Neither fixes a universal proof time.

**Continuous mechanism example — 15 s, side view.** Use a 120 BPM grid at 30 fps (15 frames per beat). Declare `BPM`, `SECTIONS=[]`, `SHOTS` and the action beats in `EVENTS` before drawing. Drive all positions from the same crank angle, not four independent loops. Looking at the drive side with the front wheel to screen right, the top chain run moves right and the bottom returns left. One full turn of a 40-tooth ring advances 40 chain pitches and turns a driven 20-tooth cog twice. Show positive engagement, not freewheeling.

| Beats / starting frame | Framing and move | Action and blocking | Sound / transition |
|---|---|---|---|
| 0–6 / 0 | Wide, push toward pedal | Foot presses right-hand pedal down; crank rotates clockwise | Silent / match on crank bolt |
| 6–14 / 90 | Medium, locked | Crank turns the front ring; follow one tooth pulling a roller onto its upper rim | Silent / match on roller |
| 14–22 / 210 | Close, pan left along the span | A succession of marked top links travels right against the pan; preserve their phase | Silent / reveal rear mesh |
| 22–30 / 330 | Close on rear hub, ease out | Top links pull the rear cog clockwise. Widen to show the coupled system and recap | Silent / hold at frame 449 |

Keep the full chain engaged throughout; cuts redirect attention, not power. Check the tooth ratio, travel and screen direction one frame either side of each cut.

**Shorter demo:** inspect `runtime/media/javascript-animation/templates/starter.html`. In a fresh private directory with `piece.html` absent:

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

Run one world on global time. `withCamera` changes view, not positions. Carry an object across cuts, preserving screen direction, contacts and shadows. For a 12 s night walk try title 0–2, wide approach 2–5, insert on the lantern 5–8, three-quarter arrival 8–12 with a final hold. Draw **back to front**: sky, distant trees, lit ground and shadows, near scenery behind the actor, far limbs, body, near arm and palm. Draw the held lantern last at the hand anchor; overlap just its handle with the gripping thumb. Compute the pool of light from the same anchor before painting the actor. Keep secondary motion out of deliberate holds.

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
