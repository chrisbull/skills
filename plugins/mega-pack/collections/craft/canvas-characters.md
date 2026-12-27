<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Characters and forms for a canvas film

## Design characters and forms that hold across scenes

**Private reference to public character.** No images in hand means no claim to have adapted a particular family. Use invented characters for the draft. Offer a photo pass only at delivery for a real-person piece with the user present. If references are offered, first confirm permission to inspect locally. Separately confirm permission for a recognizable likeness to appear in the intended public work; if absent, keep features fictional. Do not upload the originals, even for analysis.

Keep a private, offline reference log, not a photo album. Reconcile the row count to the authorized inputs. One row per authorized image: local ID → permitted use → visible cue → sampled colour → familiar object → drawing parameter → exaggerated silhouette → recognition check. Do not include paths, image bytes or identifiers in the delivered work. For example, turn an observed round rim into an oversized pair of arcs; a small tabby patch can become a bold wedge. Without observations, use only the invented draft. Compare views. **Exaggerate three to five signatures; simplify the rest.** For example, a bun becomes overlapping ovals, glasses become rim arcs, an apron keeps its sampled fill and a cat's marking becomes a clipped patch. These are examples, not observations. Near-real faces can look uncanny to family; check recognition from the silhouette and room details instead.

Run a separate local release review. Inspect the pose sheet, HTML and network log for photo links, embedded bytes, names and metadata. Check each visible detail against the reference log and obtain approval of the stylized result for its actual audience. Missing approval means use the fictional draft or withhold the page. Deliver the page, not the photos or private mapping.

**Deliver a complete working page even when the only safe draft is fictional.** In a text handoff give the whole adapted HTML, not a kit path, private reference log or promise to draw later. Say exactly what was and wasn't used. If six authorized images are eventually available, reconcile all six rows locally; do not invent six observations. Take actual palette samples and a familiar object from permitted material only. The invented scene below makes no claim of likeness. It needs no photos, fonts, imports or companion files.

### A stand-alone picture-book scene

Save this as `tea.html`. Open **Poses** before staging. Compare the same raised cup at the same height, with head tilt and expression held fixed. Only the view changes. Check the brim over the eyes, bun beyond it, curved hair tips on the neck and cup clear of the chin. Front shows the smile, three-quarter separates wrist and face, profile directs the gaze toward the cat. Choose three-quarter for the lift, then return to **Film** and watch the turn. If two features merge at thumbnail size, change the angle or move the grip. Keep the bun, swept brim, teal apron and red cup across cuts.

```html
<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Tea for one?</title>
<style>
body{margin:auto;max-width:900px;background:#fff4da;font:16px system-ui}
canvas{display:block;width:100%;height:auto}div{display:flex;align-items:center;gap:12px;padding:12px}
button,input{font:inherit;min-height:44px}button{min-width:72px}input{min-width:0;flex:1;accent-color:#205b58}
:focus-visible{outline:3px solid #1649ad;outline-offset:2px}
</style>
<canvas width="900" height="450" role="img" aria-label="An invented cook lifts a red cup and turns to a curious cat in a sunny kitchen."></canvas>
<div><button id="play">Play</button><button id="sheet">Poses</button><input type="range" aria-label="Story frame" value="0"></div>
<script>
const ctx=document.querySelector('canvas').getContext('2d',{willReadFrequently:true});
const ink='#353933', skin='#efa96e', red='#c84129', teal='#256c62';
function oval(x,y,w,h,color,angle=0){
  ctx.fillStyle=color; ctx.beginPath(); ctx.ellipse(x,y,w,h,angle,0,Math.PI*2); ctx.fill();
}
function curve(x,y,u,v,a,b,width,color){
  ctx.beginPath(); ctx.moveTo(x,y); ctx.quadraticCurveTo(u,v,a,b);
  ctx.lineCap='round'; ctx.lineWidth=width; ctx.strokeStyle=color; ctx.stroke();
}
const poses=[{view:0,reach:0,tilt:0,smile:9},{view:.55,reach:1,tilt:-.12,smile:3},
             {view:1,reach:.35,tilt:.12,smile:14}];
function cook(x,y,k,{view,reach,tilt,smile}){
  ctx.save(); ctx.translate(x,y); ctx.scale(k,k);
  oval(-70,-226,38,33,ink);                            // bun beyond brim
  oval(0,-66,90-16*view,86,teal); oval(0,-138,25,39,skin);
  ctx.save(); ctx.translate(0,-193); ctx.rotate(tilt);
  oval(-10,0,70,67,ink); oval(view*12,4,55,58,skin);
  for(const [a,b] of [[-60,44],[-46,28],[-32,10]]){   // curved locks taper to different tips
    ctx.beginPath(); ctx.moveTo(a,-40); ctx.quadraticCurveTo(a-12,2,a+3,b);
    ctx.quadraticCurveTo(a,2,a+28,-42); ctx.fillStyle=ink; ctx.fill();
  }
  oval(0,-59,57,40,'#d39b42'); oval(8,-38,94,12,'#efbf54',-.09);
  const nose=5+59*view;
  if(view<1) oval(27+25*view,-2,5,7,ink);
  oval(-13+51*view,-2,5,7,ink); oval(nose,9,10,7,'#da8156');
  curve(nose-17,25,nose-9,25+smile,nose+1,24,4,ink);
  ctx.restore();
  const palm=[95+12*view,-52-63*reach];
  curve(52,-96,62,-44,...palm,31,teal);
  ctx.translate(...palm);                              // palm → handle → cup → thumb
  oval(0,0,19,15,skin); curve(22,-9,-12,-8,22,12,8,red);
  ctx.beginPath(); ctx.roundRect(16,-19,52,47,10); ctx.fillStyle=red; ctx.fill();
  oval(42,-17,25,6,ink); oval(7,-5,13,7,skin,-.4);
  ctx.restore();
}
function cat(x,y,look){
  ctx.save(); ctx.translate(x,y); ctx.rotate(-.18*look);
  oval(0,34,60,62,ink); oval(-38,-35,18,41,ink,-.45); oval(38,-35,18,41,ink,.45);
  oval(0,0,61,53,ink);
  for(const dx of [-22,22]){oval(dx,-4,11,14,'#ffda6e'); oval(dx-5,-5-4*look,4,8,ink);}
  oval(0,12,6,4,skin); ctx.restore();
}
const FPS=30, BPM=120, SECTIONS=[], seconds=beat=>beat*60/BPM, FRAMES=seconds(12)*FPS;
const SHOTS=[
  {beat:0, framing:'wide', camera:'locked', blocking:'cook left, cat right', action:'face front',
   hits:[[0,'greet','rest']], transition:'cut on grip'},
  {beat:4, framing:'medium', camera:'locked', blocking:'wrist beside chin', action:'lift cup in three-quarter view',
   hits:[[4,'lift','rest'],[7,'settle','rest']], transition:'match cup'},
  {beat:8, framing:'wide', camera:'locked', blocking:'turn to cat', action:'lower cup, cat looks up',
   hits:[[8,'turn','rest'],[11,'hold','rest']], transition:'hold'}
];
const EVENTS=SHOTS.flatMap(s=>s.hits.map(([beat,name])=>[seconds(beat),name]));
Object.assign(window,{STORYBOARD:{BPM,SECTIONS,SHOTS,EVENTS},CUES:EVENTS.map(e=>e[0])});
function draw(frame){
  const f=Math.max(0,Math.min(FRAMES-1,Math.round(frame)));
  const beat=f*BPM/(60*FPS), i=SHOTS.findLastIndex(s=>beat>=s.beat);
  const p=Math.min(1,(beat-SHOTS[i].beat)/3), pose=poses[i];
  ctx.fillStyle='#fff4da'; ctx.fillRect(0,0,900,450);
  ctx.fillStyle='#f4d696'; ctx.fillRect(0,0,900,65);
  ctx.fillStyle='#c5dfcf'; ctx.fillRect(492,88,286,203);
  ctx.fillStyle='#fff4da'; ctx.fillRect(628,88,14,203); ctx.fillRect(492,180,286,14);
  cook(i===1?327:270,368,i===1?1.17:1,{...pose,reach:i===1?p:i===2?1-.65*p:0});
  cat(668,304,i===2?p:0);
  ctx.fillStyle='#bd774b'; ctx.fillRect(0,372,900,78);
  window.LAYOUT=[{id:'cook and cup',kind:'keep',x:150,y:20,w:390,h:352},
                 {id:'cat',kind:'keep',x:580,y:213,w:176,h:159}];
}
function sheet(){
  ctx.save();
  ctx.fillStyle='#fff4da'; ctx.fillRect(0,0,900,450);
  // Compare the same raised cup, expression and tilt from all three views.
  const held={reach:1,tilt:0,smile:6};
  ctx.fillStyle=ink; ctx.font='600 34px system-ui'; ctx.textAlign='center';
  poses.forEach(({view},i)=>{
    cook(120+300*i,354,.93,{...held,view});
    ctx.fillText(['Front','Three-quarter','Profile'][i],150+300*i,423);
  });
  ctx.restore();
}
const play=document.querySelector('#play'), toggle=document.querySelector('#sheet'), slider=document.querySelector('input');
const description=ctx.canvas.getAttribute('aria-label');
slider.max=FRAMES-1;
let timer;
function stop(){cancelAnimationFrame(timer); timer=0; play.textContent=+slider.value===FRAMES-1?'Replay':'Play';}
play.onclick=()=>{
  if(timer) return stop();
  if(+slider.value===FRAMES-1) slider.value=0;
  const origin=performance.now()-slider.value*1000/FPS;
  play.textContent='Pause';
  function tick(now){
    slider.value=Math.floor((now-origin)*FPS/1000); draw(+slider.value);
    if(+slider.value===FRAMES-1) stop(); else timer=requestAnimationFrame(tick);
  }
  timer=requestAnimationFrame(tick);
};
slider.oninput=()=>{stop(); draw(+slider.value);};
if(toggle) toggle.onclick=()=>{
  stop(); play.disabled=slider.disabled=!slider.disabled;
  toggle.textContent=slider.disabled?'Film':'Poses';
  ctx.canvas.setAttribute('aria-label',slider.disabled?'Front, three-quarter and profile cup poses.':description);
  if(slider.disabled) sheet(); else draw(+slider.value);
};
Object.assign(window,{FPS,FRAMES,draw}); draw(0);
</script></html>
```

The silent six-second version cuts at 0, 60 and 120, holding the last pose from 165 through 179. Inspect both sides of each cut, seek backward, then check the grip again. **Film** restores the same frame; save a still from the canvas while paused. For a story-only page remove the `#sheet` button and `function sheet()`; keep the `poses` data used by the film. The optional binding is guarded. Reopen that version, play, seek to 179 and back to 0, and confirm `window.draw` also works under `?render`. Deliver the editable HTML, the requested still, original/adapted credits, grip and pose checks, and any unverified permissions. Publishing is separate.

For a returning character, make **one actor function and one isolated contact sheet of every pose and expression** before building scenes. A background extra can be drawn in place.

### Project a carrying pose before making the three scenes

**First deliverable: the isolated actor sheet, not a scene preview.** Enumerate every pose and expression actually used. Here the three keys are watchful/front, delighted/three-quarter and blinking/profile. Render **one still with all three** via `--stills 0`, open it and fix it before staging. A browser's **Poses** button alone doesn't set the CLI's frame zero. This separate `lantern.html` makes the sheet the actual export until you remove the temporary shot.

Choose a view for what it reveals, not by habit. A front view of tummy time separates the planted forearms and shows the lifted head; in profile the near arm can hide the far one, but you can judge chin clearance above the floor. For the cook use three quarters to show the cup grip, hair against the neck and both eyes. **Test the same pose from two directions:** project lateral position `x` and forward depth `z` to `x cos(angle) + z sin(angle)`. At equal depth the distance between two paws at ±30 is 60 px from the front, about 42 at 45°, and zero from the side. A side drawing needs a depth offset or a different view, not just narrower eyes. Put the far limb behind the body; keep the carrying paw and lamp in front.

```html
<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Lantern bearer</title>
<style>
body{margin:auto;max-width:900px;background:#fff7e8;font:16px system-ui;color:#30273a}
canvas{display:block;width:100%;height:auto}input{width:90%;min-height:44px;margin:12px 5%;accent-color:#5e3861}
:focus-visible{outline:3px solid #1649ad;outline-offset:2px}
</style>
<canvas width="900" height="360" role="img" aria-label="A hedgehog carries a lantern through three clearings."></canvas>
<input hidden type="range" min="0" max="179" value="0" aria-label="Story frame">
<script>
const ctx=document.querySelector('canvas').getContext('2d',{willReadFrequently:true});
const poses=[{angle:0,eyes:6,mouth:1,rotation:0,reach:0},
  {angle:Math.PI/4,eyes:7,mouth:8,rotation:-.17,reach:14},
  {angle:Math.PI/2,eyes:1,mouth:3,rotation:.12,reach:6}];
function project(x,z,angle){return x*Math.cos(angle)+z*Math.sin(angle);}
function oval(x,y,w,h,c){ctx.fillStyle=c;ctx.beginPath();ctx.ellipse(x,y,w,h,0,0,2*Math.PI);ctx.fill();}
function hedgehog(x,y,{angle,eyes,mouth,rotation,reach}){
  const dark='#412d40', fur='#d08a61', skin='#ffe1a7';
  const side=Math.sin(angle), paw=[project(77,96+reach,angle),-3-reach];
  ctx.save(); ctx.translate(x,y); ctx.rotate(rotation);
  const far=project(-91,-24,angle); // reaches past the quills, then disappears behind the profile
  ctx.strokeStyle=fur; ctx.lineCap='round'; ctx.lineWidth=16; ctx.beginPath();
  ctx.moveTo(-24,20); ctx.quadraticCurveTo(-44,39,far,28); ctx.stroke();
  oval(far,28,16,12,skin); oval(far+6,20,8,6,fur);
  ctx.beginPath(); ctx.moveTo(0,0);
  for(let i=0;i<=28;i++){
    const a=2.25+i*.15, r=i%2?81+5*Math.sin(i):60;
    ctx.lineTo(r*Math.cos(a),r*Math.sin(a)-4);
  }
  ctx.fillStyle=dark;ctx.fill();
  oval(0,0,61,63,dark); oval(17*side,-13,48,49,fur);
  oval(43*side,-13,29,21,skin); oval(67*side,-15,9,7,dark);
  for(const dx of [-22,22]) if(dx<0 || side<1) oval(project(dx,36,angle),-38,5,eyes,dark);
  ctx.strokeStyle=dark; ctx.lineWidth=4; ctx.beginPath(); ctx.moveTo(45*side-9,-3);
  ctx.quadraticCurveTo(45*side,-3+mouth,45*side+9,-3); ctx.stroke();
  for(const dx of [-27,27]) oval(project(dx,15,angle),60,18,11,dark);
  ctx.strokeStyle=fur; ctx.lineCap='round'; ctx.lineWidth=17; ctx.beginPath();
  ctx.moveTo(17,25); ctx.quadraticCurveTo(61,38,...paw); ctx.stroke();
  const grip=ctx.getTransform().transformPoint({x:paw[0],y:paw[1]});
  ctx.translate(...paw); ctx.rotate(-rotation); // lamp hangs vertically even when the actor leans
  oval(0,0,15,10,skin); ctx.strokeStyle=dark; ctx.lineWidth=5;
  ctx.beginPath();ctx.arc(0,16,16,Math.PI,2*Math.PI);ctx.stroke();
  ctx.fillStyle=dark;ctx.fillRect(-21,15,42,43);ctx.fillStyle='#f8b52f';ctx.fillRect(-15,21,30,31);
  oval(-4,1,8,5,fur); ctx.restore(); return grip;
}
function story(frame){
  const i=Math.floor(frame/60), x=160+i*230+(frame%60)*2;
  ctx.fillStyle=['#edced0','#cfbecf','#aac3c8'][i];ctx.fillRect(0,0,900,360);
  ctx.fillStyle='#788979';ctx.fillRect(0,257,900,103);
  window.GRIP=hedgehog(x,190,poses[i]);
  window.LAYOUT=[{id:'actor and lamp',kind:'keep',x:x-110,y:90,w:i===1?280:255,h:190}];
}
Object.assign(window,{draw:story,FRAMES:180,FPS:30});
// BEGIN POSE SHOT
window.FRAMES=1;
ctx.canvas.setAttribute('aria-label','Three lantern poses: front, three-quarter and side.');
window.draw=()=>{
  ctx.fillStyle='#fff7e8';ctx.fillRect(0,0,900,360);
  window.LAYOUT=poses.map((pose,i)=>{
    const x=130+300*i;
    hedgehog(x,190,pose);
    return {id:'pose '+i,kind:'keep',x:x-110,y:90,w:i===1?280:255,h:190};
  });
};
// END POSE SHOT
const slider=document.querySelector('input');
slider.hidden=window.FRAMES===1 || new URLSearchParams(location.search).has('render');
slider.oninput=()=>window.draw(+slider.value); window.draw(0);
</script></html>
```

Before using the CLI require an enabled `playbook_read({"id":"craft:javascript-animation"})`. If unavailable or excluded, skip its tools and say the export is unverified; never bypass it. Follow `runtime/media.md`, set `$media` to the absolute bundled `runtime/media` directory and work on reviewed local files in a private directory. Use fresh output names each time.

```sh
kit="$media/javascript-animation/scripts"
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" lantern.html poses --stills 0
```

Open `poses-0000.jpg`. Count three different silhouettes and expressions, three grips and three hanging lamps, with no scenery. Compare the near and far paws. Move the actor or change the reach: the bright pane must stay directly under `window.GRIP` in the story. If it slips, attach the handle at the transformed paw before adjusting the camera. After approval **delete the entire temporary block from BEGIN POSE SHOT through END POSE SHOT**. Leave `poses` and the single `hedgehog` function. Reopen and scrub the three scenes; the exported range must now be 0–179. Check both sides of the cuts with `MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" lantern.html cuts --stills 0,59,60,119,120,179`. Frame 0 must now show one actor in the first clearing, not the sheet. Deliver the reviewed still, editable story and actual checks.

### Find what makes this character recognizable

Start from the brief. Do not solicit photos up front. Only at delivery, for a real-person piece with the user present, offer an optional local photo pass for people or significant props.

For references already supplied, confirm consent from the subject or appropriate guardian for this use before opening. If unclear, work from a fictional description instead. Photos stay local: never upload, embed or publish them, even in HTML. Omit private names, paths and metadata. Permission to inspect is not permission to publish a likeness.

Pick **three to five signature features**, exaggerate those and simplify everything else. For example, if the references show a high bun, swept hat brim, striped cuff and habitual wrist tilt, keep those four even in silhouette or close-up. Sample actual room colours and reproduce a familiar object such as the chipped enamel pot. Prefer stylization: near-real facial matching can feel uncanny to someone who knows the person.

### Prove the pose and the grip

1. Compare front, profile and three-quarter silhouettes at thumbnail size; choose the view that carries the pose. For tummy time a side profile can merge arms and body; a front view shows the raised head and both planted forearms. For a cup, try three quarters: keep the handle outside the torso, brim above the eyes and bun visible beyond the rear brim. If the cup reads as part of the face, lower the wrist or turn the pose before adding detail.
2. Paint back to front: rear hair, body, neck, face, front locks, held object and gripping thumb. Seat each head on a neck or shoulders. Sweep curved, tapering hair locks of uneven lengths in a shared direction, not a row of identical spikes. Make a mitt from a rounded rectangle or ellipse, then a smaller rotated ellipse for the thumb. Layer palm → handle → thumb; no angular polygon hands.
3. Keep eyes, mouth, facing, rotation and reach as options on one function. Expose a named local hand or paw anchor; attach the prop there, not at fixed screen coordinates.

### Make a runnable pose study

First get a permitted exact `playbook_read({"id":"craft:javascript-animation"})`. If disabled, excluded or unavailable, skip that toolchain; don't open files to bypass it. Use its bundled zero-asset `runtime/media/javascript-animation/templates/starter.html` as a **new** `actor.html` in a private workspace. This editable, self-contained canvas already plays locally; `?render` stops the clock for `window.draw(frame)` (0…179, `window.FRAMES=180`, `window.FPS=30`). No images or private references belong in the file.

Add these functions above `world(t)` in the starter. Insert `if (t===0) return poseSheet();` first inside `world` for a temporary frame-zero shot. Here one local transform moves the courier, wrist and package:

```js
function courier(x,y,{tilt=0,face=1,reach=0,blink=false}={}) {
  const palm = [48+18*reach,-46-20*reach];
  ctx.save(); ctx.translate(x,y); ctx.rotate(tilt); ctx.scale(face,1);
  fill(circle(0,-42,36,43),'#52726d');
  fill(circle(0,-91,33,30),'#edb882');
  fill(circle(14,-95,3,blink?1:4),'#243b44');
  ink(line(15,-52,...palm),{w:16,col:'#52726d',passes:1});
  ctx.save(); ctx.translate(...palm);
  fill(circle(0,0,13,10),'#edb882');
  ink(line(4,-10,4,23),{w:5,col:'#263945'});
  fill(roundRect(-11,20,30,22,5),'#c7512e');
  fill(circle(4,-3,8,5),'#edb882');
  claim('parcel','keep',-11,-10,30,52);
  ctx.restore();
  claim('courier','keep',-36,-121,72,122);
  ctx.restore();
}
function poseSheet() {
  courier(-235,-65);
  courier(-25,-65,{blink:true,reach:.5});
  courier(225,-65,{face:-1,reach:1,tilt:.12});
}
```

For a hanging object, transform the grip point but counter-rotate the body so it hangs down. At release start its world track exactly at the last grip position.

### Inspect before staging

Extend the grid to actual story poses, including release. Follow `runtime/media.md` for reviewed pages. Render `MEGAPACK_TRUST_PAGE=1 node "$media/javascript-animation/scripts/render.mjs" actor.html poses --stills 0` with `$media` the absolute bundled `runtime/media` path.

Open the still at delivery size. Check silhouettes, weight, gaze, hands, prop contact and continuity when mirrored. Redraw failing cells and inspect again. For a stand-alone pose demo replace the live preview block with `window.draw(0)` so the grid stays visible. Deliver that editable HTML, the still and source credit. For a film delete the temporary shot, stage the actor in place of the demo world, restore timing and check both sides of each cut. Include the actor, anchor names and tested states; disclose missing checks.
