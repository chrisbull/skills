<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Drawing techniques for a canvas film

## Choose a drawing technique and set its parameters

Pick a material, light source and focal action. Derive the ground and dominant colour from the subject; spend one contrasting accent on the change. A loose pen suits a travel diary; machine parts need clean planes and registration marks, not a wobbling outline on every edge. Make one representative still before committing to motion.

**Required delivery credit, for a still as well as a film:** name the technique in the handoff itself. Give settings, prior evidence with attribution, the checks actually performed on this output and the untested remainder. Do not turn a reference author's report into your own render history. Source for the following usage notes: `iart-ai/javascript-animation-skills@096fc18`, `references/techniques.md` (status table). It also reports one picture-book film and stills only for spot print, engraving, type and gouache.

- **Ink film:** “Hand-drawn ink · two pen passes, 1.6 px wobble, 9 px hatch gap at 0.3 alpha. Prior use: the reference reports two full ink films. This delivery: [inspected frames, size, speed, playback result and gaps].”
- **Blueprint still:** “Flat plus blueprint · unoutlined flat shadow and fading dashed guide. Prior use: one full film (‘fix one line’) is documented; treat other still demonstrations as stills only. This delivery: [inspected frame and size]; motion unverified unless played.”

**For a full ink film, include both facts in the answer:** ink has been used in full films according to the credited reference, and the delivery note must name the technique used. A prior film is not proof that this render works. Use 1–2.5 px wobble, two passes for a pen or one for a marker; hatch at 6–12 px gaps and 0.2–0.4 opacity. Drive each stroke with `drawOn(pts,p)` from `p=0` to `p=1`. Here the reveal follows physical length, even across uneven segments.

### Make a still or seek through the strokes without the kit

Save the complete block as `marks.html`. The left study draws a pen contour by distance, then hatches inside the finished shape. The right study replaces a dashed construction line with two flat planes, **no outline**. Drag the labelled frame control or use the arrow keys. Pause at frame 75 and save the canvas as a PNG for a still. For motion, use the same `draw(frame)` and change the points, colour and start/end beats per stroke. A scrubbed study is not a full-film check.

```html
<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Two ways to draw a fold</title>
<style>
body{max-width:800px;margin:auto;background:#fff9ed;color:#283947;font:16px system-ui}
canvas{display:block;width:100%;height:auto}label{display:flex;align-items:center;gap:14px;padding:12px}
input{flex:1;min-width:0;min-height:44px;accent-color:#285c59}:focus-visible{outline:3px solid #1649ad;outline-offset:2px}
</style>
<canvas width="800" height="320" role="img" aria-label="The same folded sheet in ink with hatching, and solid teal with a shadow."></canvas>
<label>Frame <input type="range" aria-label="Study frame" value="45"><output>45</output></label>
<p id="credit" style="margin:0 12px 16px"></p>
<script>
const INK_CREDIT='Hand-drawn ink: two passes, 1.6 px wobble, 9 px hatching at 0.3 opacity. Right: flat plus blueprint.';
document.querySelector('#credit').textContent=INK_CREDIT;
const ctx=document.querySelector('canvas').getContext('2d',{willReadFrequently:true}), FPS=30, FRAMES=90;
const sheet=[[62,226],[127,77],[318,50],[347,204],[124,272],[62,226]];
const fold=[[62,226],[163,180],[318,50]], ink='#293b46';
function path(pts){
  ctx.beginPath(); ctx.moveTo(...pts[0]); for(const point of pts.slice(1)) ctx.lineTo(...point);
}
function drawOn(pts,p,{amp=1.6,passes=2,seed=31}={}){
  const lengths=pts.slice(1).map(([x,y],i)=>Math.hypot(x-pts[i][0],y-pts[i][1]));
  const budget=lengths.reduce((a,b)=>a+b,0)*Math.min(1,Math.max(p,0));
  if(!budget) return;
  ctx.strokeStyle=ink; ctx.lineJoin=ctx.lineCap='round'; ctx.lineWidth=3;
  for(let pass=0;pass<passes;pass++){
    let left=budget;
    ctx.beginPath(); ctx.moveTo(...pts[0]);
    for(let i=0;i<lengths.length && left>0;i++){
      const len=lengths[i]; if(!len) continue;
      const [x,y]=pts[i], dx=pts[i+1][0]-x, dy=pts[i+1][1]-y;
      const stop=Math.min(left,len);
      for(let d=0;d<stop;d+=3){
        const u=Math.min(d+3,stop)/len;
        const offset=amp*Math.sin(seed+pass*5+i*17+u*len*.16)*Math.sin(Math.PI*u);
        ctx.lineTo(x+u*dx-offset*dy/len,y+u*dy+offset*dx/len);
      }
      left-=len;
    }
    ctx.stroke();
  }
}
function draw(frame){
  const p=Math.max(0,Math.min(1,(frame-15)/60));
  ctx.save(); ctx.fillStyle='#fff9ed'; ctx.fillRect(0,0,800,320);
  drawOn(sheet,p); drawOn(fold,p,{seed:71});
  if(p===1){
    ctx.save(); path(sheet); ctx.clip(); ctx.globalAlpha=.3; ctx.lineWidth=2;
    for(let x=-110;x<360;x+=9){path([[x,0],[x+160,320]]); ctx.stroke();}
    ctx.restore();
  }
  ctx.translate(400,0); ctx.save(); ctx.setLineDash([14,10]); ctx.globalAlpha=1-p;
  ctx.strokeStyle=ink; ctx.lineWidth=5; path(sheet); ctx.stroke(); ctx.restore();
  ctx.globalAlpha=p; ctx.fillStyle='#629b91'; path(sheet); ctx.fill();
  ctx.fillStyle='#477b76'; path(fold); ctx.fill(); ctx.restore();
  window.LAYOUT=[{id:'pen',kind:'keep',x:57,y:45,w:295,h:232},
                 {id:'flat',kind:'keep',x:457,y:45,w:295,h:232}];
}
const slider=document.querySelector('input'); slider.max=FRAMES-1;
slider.oninput=()=>{document.querySelector('output').value=slider.value; draw(+slider.value);};
Object.assign(window,{draw,FPS,FRAMES}); draw(+slider.value);
</script></html>
```

At 30 fps, inspect frames 15, 45 and 75: hidden pen with guide alone, half-length pen with crossfade, then full pen with hatching and only flat colour on the right. Repeat 45 after 75: same ink, no leaked dash or mask. If a final hatch snaps on too hard for the film, reveal its clipped lines in sequence or ramp the alpha over a beat. For a separate stroke set `p = clamp((frame-start)/(end-start))` with a positive interval and clamp to 0…1. The example fixes wobble in local space; never re-roll noise on a seek.

### Build the mark

Before using the starter, require a permitted `playbook_read({"id":"craft:javascript-animation"})`. If disabled or unavailable, skip its tools, never bypass via files. In a working copy replace `world(t)`'s demo, timings and caption. Use stable object seeds and local coordinates.

**Prove the complete stroke, not just the last still.** After that exact read, follow `runtime/media.md` in a fresh private directory with the reviewed `marks.html` above. Set `$media` to the bundled absolute `runtime/media` directory. These commands produce a silent three-second technique comparison, not a client film.

```sh
kit="$media/javascript-animation/scripts"
MEGAPACK_TRUST_PAGE=1 node "$kit/asset-audit.mjs" marks.html
MEGAPACK_TRUST_PAGE=1 node "$kit/layout-check.mjs" marks.html --every 0.03333333333333333 --min 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" marks.html ink.mp4
"$media/scripts/probe-mp4.sh" ink.mp4 800x320 30
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" marks.html ink-check --stills 15,45,74,75,89
```

Decode the MP4 and compare it with those stills. Expect 90 frames at 30 fps: no pen at 15, growing lines at 45, nearly closed at 74, clipped hatch at 75 and a stable hold to 89. Inspect at speed and at phone width for crawl, vanishing lines and the hatch transition. A missing stroke or credit blocks delivery. `INK_CREDIT` appears below the live canvas, **not** in encoded pixels. Include its text in the handoff with the attributed prior-use note, plus `file → decoded frame count → inspected frames and playback → failures or unverified checks`. For a longer job repeat on its actual full export; don't extrapolate from this fixture.

- **Ink:** set `LOOK.wobble=1`, amplitude 1–2.5 px, two passes for pen or one for marker. Resample each stroke at even spacing: `drawOn` advances by point count, not length. With `p=prog(t,.5,2)` feed `drawOn(pts,p,{amp:1.6,passes:2,seed:31})`; at 0.5, 1.25 and 2 s verify hidden, half-drawn and complete. Hatch a closed mass with `hatch(pts,{gap:9,alpha:.3})` (gaps 6–12 px, alpha .2–.4). `LOOK.boil=4` redraws 7.5 times/s at 30 fps; use 0 to stop shimmer.
- **Flat plus blueprint:** fade the dashed construction line as the fill and flat shadow arrive, leaving no outline. In `world(t)` use world-sized dashes for a close-up; the starter's hairline `guide` can disappear at phone size. Freeze this example at 1.25, 1.425 and 1.6 s: check guide alone, crossfade and no residual dashes.

```js
const panel = roundRect(-130,-200,260,160,12);
if (t >= 1) {
  const p = prog(t,1.25,1.6);
  ctx.save(); ctx.globalAlpha = 1-p; ctx.strokeStyle = '#345468';
  ctx.lineWidth = 3; ctx.setLineDash([10,7]);
  tracePath(panel,true); ctx.stroke(); ctx.restore();
  flatMass(panel,'#617d8c',{alpha:p,shade:.18});
}
```

- **Picture book:** `shape(panel,'#6f947d',{shade:true,tex:true,lw:3})` gives a tinted edge and rim. Check cheeks and hands still separate at thumbnail size.
- **Spot print:** paint opaque paper first. Overlap `printPlate(panel,'#258790',{seed:17,shift:3})` with `printPlate(circle(260-220*prog(t,0,2),-120,80),'#ef8558',{seed:33,shift:2})`. Check the darker overlap and stable flecks, not random flashes.
- **Engraving:** `engrave(0,-120,140,(x,y)=>clamp((x-y+100)/480),{turns:34})` varies line weight with local brightness. Reduce turns if the final encode shimmers.
- **Type:** `typeMask(panel,'POST',{size:24,drift:60*p})` clips moving rows; `typeRoute(pts,'POST',{size:18,offset:40*p})` turns glyphs along a path. Check spacing at bends. Keep necessary copy separately legible.
- **Gouache:** `brushFill(panel,'#a75939',{width:28,angle:-.4,seed:9})` lays clipped bristles. Build gradients after the transform, restore masks and composite mode, and keep grain fixed.
- **Depth:** for `N` road marks use `q=((i/N+t*speed)%1)**2`; interpolate y, width and scale together from horizon to foreground. Wrap out of sight. Ease a camera push, not constant travel.

Inspect the start, midpoint and finish, then seek back to the midpoint. Reject changing grain, stray guides, clipped type or a visible wrap. Fix one cause, re-render and check at delivery size and speed. Return the requested still or sequence with settings, inspected times and any untested motion.
