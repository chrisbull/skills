<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Animate a canvas film in code

## Draw every frame on a canvas, with no assets

Make one self-contained HTML canvas with inline code, system fonts and **no images**. A film can also have an MP4; an interactive piece needs the working page. Embedded artwork belongs to `craft:generative-illustration`, not a zero-asset claim. Infer audience, language and format from the brief; if unspecified start at 15–20 s, 1920×1080, 30 fps. Ask for a subject only if absent.

### Give a working demo first when requested

**Return a complete page, not a plan or a path.** If the brief asks for a file and a plan, supply both. In a text-only handoff put the whole adapted HTML in one fence. This independent example needs no kit. Save as `rise.html`, open offline, play or scrub. For a still, pause on the chosen frame and save the canvas as PNG; `?render` opens without the controls. Replace the shot rows, factual ledger, drawing and accessible description together. Never imply that a schematic is experimental evidence.

The bakery's flour paper, crust and amber glass set the palette. A cutaway lets the viewer follow sugar into yeast and gas into pockets; the same straight-sided jar returns for the comparison. The marked height doubles **in this drawing**, not on a universal schedule. The film is silent. Each hit is `[absolute beat, action ID, intended sound or 'rest']`; the first hit in each row is the cut. All timing and cue seconds exist before the first draw.

```html
<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>What lifts dough?</title>
<style>
body{margin:0 auto;max-width:960px;background:#fff9ee;color:#422c21;font:16px system-ui}
canvas{display:block;width:100%;height:auto} div{display:flex;gap:14px;padding:12px;align-items:center}
button,input{font:inherit;min-height:44px;accent-color:#8c421c}button{min-width:84px}
input{flex:1;min-width:0}:focus-visible{outline:3px solid #1649ad;outline-offset:2px}
</style>
<canvas width="960" height="540" role="img" aria-label="Yeast uses sugar, releasing carbon dioxide. Trapped gas expands the dough to twice the marked height in this schematic."></canvas>
<div><button>Play</button><input type="range" aria-label="Film frame" value="0"></div>
<script>
const FPS=30, BPM=120, SECTIONS=[], seconds=beat=>beat*60/BPM, FRAMES=Math.round(seconds(40)*FPS);
const SHOTS=[
  {beat:0, framing:'wide', camera:'locked', action:'mark starting height', blocking:'jar left',
   hits:[[0,'mark','rest']], transition:'match rim', words:['What lifts','dough?']},
  {beat:8, framing:'insert', camera:'push in', action:'sugar enters yeast', blocking:'cell right',
   hits:[[8,'feed','rest']], transition:'match cell', words:['Yeast uses','sugar.']},
  {beat:18, framing:'medium', camera:'pull back', action:'gas inflates trapped pockets', blocking:'dough right',
   hits:[[18,'expand','rest']], transition:'match height', words:['It releases','carbon','dioxide.']},
  {beat:30, framing:'wide', camera:'locked', action:'compare with mark', blocking:'same jar left',
   hits:[[30,'compare','rest']], transition:'hold', words:['Trapped gas','makes dough','rise.']}
];
const EVENTS=SHOTS.flatMap(s=>s.hits.map(([beat,name])=>[seconds(beat),name]));
const sources={feed:'OpenStax Biology 2e §7.5: fermentation of sugars and CO₂ release',
  expand:'McGee, On Food and Cooking (2004), Cereal Doughs and Batters: gas retention',
  compare:'Illustration only: 110 to 220 drawing units. Time compressed.'};
Object.assign(window,{FPS,FRAMES,STORYBOARD:{BPM,SECTIONS,SHOTS,EVENTS,sources},CUES:EVENTS.map(e=>e[0])});
const ctx=document.querySelector('canvas').getContext('2d',{willReadFrequently:true});
function oval(x,y,w,h,color){
  ctx.fillStyle=color; ctx.beginPath(); ctx.ellipse(x,y,w,h,0,0,2*Math.PI); ctx.fill();
}
function draw(frame){
  const f=Math.max(0,Math.min(FRAMES-1,Math.round(frame)));
  const start=i=>Math.round(seconds(SHOTS[i].beat)*FPS);
  const i=SHOTS.findLastIndex((_,n)=>f>=start(n));
  const p=i===3?1:(f-start(i))/(start(i+1)-start(i));
  const rise=i<2?0:i===2?p:1, height=110*(1+rise);
  const close=i===1||i===2, x=close?660:310, k=i===1?1.2+.2*p:i===2?1.4-.2*p:1;
  const brown='#462e20', paper='#fff9ee';
  ctx.fillStyle=paper; ctx.fillRect(0,0,960,540);
  ctx.fillStyle='#f3dfc1'; ctx.fillRect(0,435,960,105);
  ctx.save(); ctx.translate(x,430); ctx.scale(k,k);
  oval(0,5,190,12,'#cfad81');
  ctx.fillStyle='#f4e4ca'; ctx.fillRect(-162,-268,324,268);
  ctx.fillStyle='#dd9d55'; ctx.fillRect(-156,-height,312,height);
  if(i===1){
    oval(0,-55,44,35,'#976235'); oval(-9,-60,20,15,'#c38746');
    for(const side of [-1,1]){
      const q=1-p; oval(side*125*q,-55+side*25*q,12*q,12*q,paper);
    }
  }
  if(i>=2) for(const [dx,dy,r] of [[-116,.35,21],[-76,.76,28],[-37,.24,19],
      [41,.64,33],[96,.25,24],[122,.8,15],[-125,.62,10]]){
    oval(dx,-dy*height,r*rise,r*rise,paper);
  }
  ctx.strokeStyle=brown; ctx.lineWidth=6; ctx.beginPath(); ctx.moveTo(-162,-268);
  ctx.lineTo(-162,3); ctx.lineTo(162,3); ctx.lineTo(162,-268); ctx.stroke();
  ctx.fillStyle=brown; ctx.fillRect(-174,-272,348,7); ctx.fillRect(-184,-113,56,6);
  ctx.restore();
  const tx=close?46:530;
  window.LAYOUT=[{id:'jar',kind:'keep',x:x-190*k,y:430-272*k,w:380*k,h:289*k}];
  function line(id,text,y,size){
    ctx.font=`bold ${size}px system-ui`; ctx.fillStyle=brown; ctx.fillText(text,tx,y);
    window.LAYOUT.push({id,kind:'text',x:tx-3,y:y-size,w:ctx.measureText(text).width+6,h:size*1.22});
  }
  SHOTS[i].words.forEach((word,j)=>line('line'+j,word,180+j*70,53));
  line('scale','Schematic · sped up',495,34);
}
const button=document.querySelector('button'), slider=document.querySelector('input');
slider.max=FRAMES-1;
let raf, origin;
function show(f){ slider.value=f; draw(f); }
function stop(){ cancelAnimationFrame(raf); raf=0; button.textContent=+slider.value===FRAMES-1?'Replay':'Play'; }
function tick(now){
  const f=Math.min(FRAMES-1,Math.floor((now-origin)*FPS/1000));
  show(f); if(f===FRAMES-1) stop(); else raf=requestAnimationFrame(tick);
}
button.onclick=()=>{
  if(raf) return stop();
  if(+slider.value===FRAMES-1) show(0);
  origin=performance.now()-Number(slider.value)*1000/FPS;
  button.textContent='Pause'; raf=requestAnimationFrame(tick);
};
slider.oninput=()=>{stop(); draw(+slider.value);};
if(new URLSearchParams(location.search).has('render')) button.parentElement.remove();
window.draw=draw; show(0);
</script></html>
```

Check frames 0, 119/120, 269/270, 449/450 and 599. Play forward, seek backward, repeat frame 270 and compare pixels. Expect the jar's centre column at x=310 to grow from 110 to 220 px between the two wide shots, stationary through the last hold. Report the actual check, not this expectation. Before visual approval run asset, layout and applicable sync checks on the delivery revision, then the storyboard and director passes below. Credit the factual sources with their scope, identify original drawing versus adapted material and retain any required licence notices.

### Larger working examples and kit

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
