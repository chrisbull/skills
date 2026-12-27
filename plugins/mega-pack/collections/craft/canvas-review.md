<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Review and deliver a canvas film

## Self-check and deliver a canvas film

Deliver **the final MP4 and working self-contained HTML** when both are requested. Open each independently. For live sound show a still until click or keyboard Start; resume the audio context in that gesture and start picture and approved score together at zero. If blocked, keep Start available and explain why. Mixing the MP4 does not add sound to the HTML; a silent page cannot pass a live-sound brief.

### Ship the live player as well as the encoded movie

For a sound brief **hand over both `piece.html` and `piece.mp4`**. The recipient opens the HTML offline and clicks **Start** or focuses the button and presses Enter/Space. Sound must play there, not just in the MP4. Open the final movie separately and verify its audio track. Record both results. A plan, contact sheet, mute player or intermediate WAV is not this pair.

Save this independent 20 s test as `piece.html`. The slider scrapes into three stops; short synthetic friction and contact noise are generated locally, not a song or a sample. A single cue table drives the drawing and both audio paths. The export hook receives an offline audio context from the renderer. The live player calls the same function only after a gesture, using the audio clock for pictures. On denial the still and retry button must remain available. Substitute the actual shot design and authorized sound decisions together.

```html
<!doctype html>
<html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Three stops</title>
<style>
body{max-width:640px;margin:auto;background:#fff7e4;color:#302937;font:16px system-ui}
canvas{display:block;width:100%;height:auto}footer{display:flex;align-items:center;gap:14px;padding:12px}
button{min-width:96px;min-height:44px;font:inherit}:focus-visible{outline:3px solid #1649ad;outline-offset:2px}
</style>
<canvas width="640" height="360" role="img" aria-label="An orange carriage slides along a rail, stopping in the middle, at the right and back at the left."></canvas>
<footer><button aria-describedby="mode">Start</button><div role="status" id="mode"><span></span></div></footer>
<script>
const SOUND=true; // false only for a deliberately silent pair
const FPS=30, FRAMES=600, duration=FRAMES/FPS, BPM=120;
const ctx=document.querySelector('canvas').getContext('2d',{willReadFrequently:true});
const button=document.querySelector('button'), statusText=document.querySelector('span');
const stops=[0,4,9,15], positions=[130,320,510,130];
const SHOTS=stops.map((time,i)=>({beat:time*BPM/60,framing:i===1?'insert':'wide',camera:'locked',
  action:['At the left','Middle stop','Right stop','Back to the left'][i],blocking:positions[i],
  transition:i===3?'hold':'cut on contact',hits:[[time*BPM/60,'stop-'+i,SOUND && i?'scrape and tap':'rest']]}));
const EVENTS=SHOTS.map(s=>[s.beat*60/BPM,s.hits[0][1]]);
Object.assign(window,{FPS,FRAMES,CUES:EVENTS.map(e=>e[0]),STORYBOARD:{BPM,SECTIONS:[],SHOTS,EVENTS}});
function draw(frame){
  const f=Math.max(0,Math.min(FRAMES-1,Math.round(frame))), t=f/FPS;
  const i=stops.findLastIndex(s=>t>=s), shot=SHOTS[i], k=i===1?1.3:1;
  const progress=i===3?0:Math.max(0,1-(stops[i+1]-t)/.8);
  const x=positions[i]+((positions[i+1]??positions[i])-positions[i])*progress;
  ctx.fillStyle='#fff7e4'; ctx.fillRect(0,0,640,360);
  ctx.fillStyle='#302937'; ctx.font='bold 36px system-ui';ctx.textAlign='center';ctx.fillText(shot.action,320,70);
  ctx.save();ctx.translate(320,212);ctx.scale(k,k);ctx.translate(-320,0);
  ctx.fillStyle='#99b4ae';ctx.fillRect(80,-16,480,32);
  for(const stop of positions.slice(0,3)){
    ctx.fillStyle='#302937';ctx.fillRect(stop-4,24,8,29);ctx.fillRect(stop-4,-53,8,29);
  }
  ctx.fillStyle='#bf4820';ctx.beginPath();ctx.roundRect(x-34,-42,68,84,12);ctx.fill();
  ctx.fillStyle='#fff7e4';ctx.fillRect(x-4,-24,8,48);ctx.restore();
  ctx.canvas.dataset.frame=f;
  window.LAYOUT=[{id:'caption',kind:'text',x:80,y:25,w:480,h:60},
    {id:'rail',kind:'keep',x:320-240*k,y:212-53*k,w:480*k,h:106*k}];
}
function foley(ac,when=0,offset=0){
  const rate=ac.sampleRate, buffer=ac.createBuffer(1,Math.ceil(duration*rate),rate);
  const data=buffer.getChannelData(0); let seed=73;
  for(const [time] of EVENTS.slice(1)){
    const contact=Math.round(time*rate);
    for(let j=-Math.round(.8*rate);j<.08*rate;j++){
      const s=j/rate, gain=s<0?.09*(1+s/.8):.34*Math.exp(-85*s);
      seed=(Math.imul(seed,1664525)+1013904223)>>>0;
      data[contact+j]=(seed/2147483648-1)*gain;
    }
  }
  const node=ac.createBufferSource(); node.buffer=buffer; node.connect(ac.destination);
  node.start(when,offset); return node;
}
if(SOUND) window.SCORE=foley;
let ac,voice,raf,origin,position=0,playing=false,busy=false;
const now=()=>SOUND?ac.currentTime:performance.now()/1000;
const playhead=()=>Math.min(duration,Math.max(position,now()-origin));
function stop(){
  // Audio can advance while a paint callback is delayed. Resume from what actually played.
  if(playing) position=playhead();
  playing=false; cancelAnimationFrame(raf);
  if(voice){voice.stop();voice.disconnect();voice=null;}
  draw(Math.floor(position*FPS));
  button.textContent=position>=duration?'Replay':'Resume';
}
function tick(){
  position=playhead();
  draw(Math.floor(position*FPS));
  if(position>=duration) stop(); else raf=requestAnimationFrame(tick);
}
button.onclick=async()=>{
  if(busy) return;
  if(playing){stop();return;}
  busy=true; let timeout;
  try{
    if(SOUND){
      ac??=new AudioContext();
      await Promise.race([ac.resume(),new Promise((_,reject)=>{timeout=setTimeout(reject,2000);})]);
      if(ac.state!=='running') throw Error('Audio unavailable');
    }
    if(position>=duration) position=0;
    const when=now()+.08; origin=when-position;
    if(SOUND) voice=window.SCORE(ac,when,position);
    statusText.textContent=SOUND?'Sound on · scrape and tap':'Silent version';
    playing=true; button.textContent='Pause'; tick();
  }catch{
    stop(); button.textContent='Start'; statusText.textContent='Playback blocked. Allow sound and retry.';
  }finally{clearTimeout(timeout);busy=false;}
};
statusText.textContent=SOUND?'Start with sound':'Silent version';
if(new URLSearchParams(location.search).has('render')) button.parentElement.remove();
window.draw=draw;draw(0);
</script></html>
```

**Intentional silence is a separate brief.** Set `SOUND=false` before rendering that version, use a fresh directory and deliver its own HTML and MP4. The button must identify silent playback, no audio context should start, every hit should say `rest` and `window.SCORE` must be absent, not a function returning zeroes. Verify no audio stream in the MP4. Only then record sync N/A. Never silently switch a blocked sound version to this mode.

### Gate the same revision

Require `asset-audit`, `layout-check` and `sync-check` to pass where applicable **before reviewing contact sheets for visual approval**. A missing, skipped, failed or inconclusive required check blocks approval. Verify intentional silence has no audio stream and mark sync N/A. Declare and inspect any embedded sprites or audio separately: they invalidate a zero-asset claim.

First obtain a permitted exact `playbook_read({"id":"craft:javascript-animation"})` for canvas tools and `playbook_read({"id":"craft:soundtrack"})` for audio tools. If disabled, excluded or unavailable, skip the affected tools and report the gap; never bypass via files or aliases. Follow `runtime/media.md` in a fresh private directory. Set `$media` to the absolute bundled `runtime/media` path. Use trusted installed Playwright and Chrome; review the page before trusting it. Offline mode is not a sandbox.

```sh
kit="$media/javascript-animation/scripts"
MEGAPACK_TRUST_PAGE=1 node "$kit/asset-audit.mjs" piece.html
MEGAPACK_TRUST_PAGE=1 node "$kit/layout-check.mjs" piece.html --every 0.03333333333333333 --min 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html piece.mp4
"$media/scripts/probe-mp4.sh" piece.mp4 640x360 30
ffprobe -v error -protocol_whitelist file -count_frames -show_entries stream=codec_type,codec_name,nb_read_frames,duration -of json piece.mp4
# Choose the approved mode in advance, never infer it from a missing stream.
mode=sound  # use silent for the explicitly silent version
tracks=$(ffprobe -v error -protocol_whitelist file -select_streams a -show_entries stream=index -of csv=p=0 piece.mp4) || exit 1
case "$mode" in
  sound) test -n "$tracks" || exit 1
    node "$media/soundtrack/scripts/sync-check.mjs" piece.mp4 --cues-file piece.cues.json ;;
  silent) test -z "$tracks" || exit 1 ;;
  *) exit 1 ;;
esac
```

- Stop on errors. `SAMPLE CLEAN` is static and sampled evidence, not proof. Check source, live controls and network behavior. Ensure setup and fonts resolve, capture uses the intended first canvas and strings are drawn there, not just on DOM overlays.
- At 30 fps this requests every frame. Claim every label and protected object in screen space. Inspect clipping, containment, missing glyphs and type-on boxes yourself; absent claims cannot collide. Compare decoded frame count, dimensions, rate and duration with the plan. Probe the actual final mux too.
- For authorized mixes, trace **every visible action and cut** from shot row to `EVENTS` and `window.CUES = cueTimes(EVENTS)`; hear its intended sound, noting explicit rests. Verify the exported times in seconds. Here expect `[0,4,9,15]`, 600 H.264 frames in 20 s and, for sound, AAC. Check the opening rest yourself; the automatic gate excludes that first second. Confirm scrapes begin 0.8 s before the contacts and compare the taps at frames 120, 270 and 450 with the decoded MP4 and live replay. The renderer normalizes the exported peak, so compare timing and perceived level separately, not identical waveform amplitude. Resolve OFF-BEAT and unintended STARTLE; an ordinary downbeat may already exceed +6 dB. Recheck after each edit and listen through excluded edges. Exit 2 is inconclusive.

### Run both passes in at least two rounds

For the 20 s example at 30 fps check 600 decoded frames, then use `--sheet 1` for 20 storyboard samples and `--sheet .5` for 40 director samples. The sheet sampler starts half a step in and moves samples near a cue to about 0.45 s after it. Two cells can therefore show the same frame. Inspect the time stamps; a filled sheet does not prove the cut itself. Also request `--stills` for frame 0, each cut and action with its neighbours, and frame 599. Use fresh names per revision.

```sh
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html sweep.jpg --sheet 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html detail --stills 0,119,120,121,269,270,271,449,450,451,599
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html direction.jpg --sheet .5
```

1. **Storyboard, 1 fps:** open the whole sheet and full-size details. Match shot order, camera, action, legible copy and factual sources. Reject blanks, overlaps, drifting grips, floating feet and broken screen direction. Example: if the handle jumps on a cut, compare the adjacent stills and anchor it to the moving wrist, not the camera.
2. **Director, 2 fps:** inspect the whole sheet and play the delivery file at speed. The subject should fill most of the still: aim for two thirds of frame height in visible ink, or 60–70% width for a wordmark. For adults reject habitual outlines on every shape, equally saturated colours, flat front-on staging and constant centring. Drop redundant outlines, reserve saturation for the change and vary framing from an off-centre wide view to an angled insert. Check pacing, holds and seams. For every action, play its matching sound against the contact frame or confirm a deliberate rest. A missing cue is not a rest.

### Match the picture and sound, not just the labels

**For an adult film, require both varied framing and a sound decision for every action.** In a sound brief pair each action with its intended audible cue, then listen at the actual contact, not merely the nearest cut. Don't substitute silence for missing sound. Record an intentional rest only where the brief or approved cue sheet calls for one. Redraw a centred front view as an off-axis wide setup, cut to an insert on contact, then widen on the consequence. Keep the object's direction and grip. Change the view or scale, not just its label. Measure visible subject ink against the frame, not an invisible bounding box. Use shadow planes instead of outlining every edge; mute supporting colours and spend the accent on the change.

Use a row per shot: `beat`, `framing`, `camera`, `action`, `blocking`, `transition`, and `hits` containing `[absolute beat, unique action name, sound ID or 'rest']` for the cut and all subsequent actions. `EVENTS` is the corresponding ordered `[seconds,name]` list. For **each** opened output log observations independently, in order. Example: `{name:'lift', framing:'insert', frame:105, heard:'tap', soundFrame:105}`. For an audible check listen and locate the transient in the decoded audio, converting seconds to the nearest frame. For a confirmed rest use `heard:'rest', soundFrame:null`. Missing observations fail; never fill them from the plan. Keep sound IDs descriptive, not track files.

```js
function checkDirection(board,cues,fps,seen){
  const {BPM,SHOTS,EVENTS}=board;
  if(![fps,BPM].every(n=>Number.isFinite(n) && n>0)) throw Error('invalid FPS or BPM');
  const label=s=>typeof s==='string' && s.trim().length>0;
  const secondsTolerance=1e-6;
  function chronological(values,field,tolerance=0){
    let latest=0;
    for(const n of values){
      if(!Number.isFinite(n) || n<0 || latest-n>tolerance) throw Error('invalid or out-of-order '+field);
      latest=Math.max(latest,n); // Rounding at a simultaneous hit must not accumulate into drift.
    }
  }
  chronological(SHOTS.map(s=>s.beat),'shot beat');
  const hits=SHOTS.flatMap(shot=>{
    if(!shot.hits.length || shot.hits[0][0]!==shot.beat) throw Error('missing cut');
    return shot.hits.map(([beat,name,sound])=>({beat,time:beat*60/BPM,name,sound,framing:shot.framing}));
  });
  if(!hits.length || hits.length!==seen.length || hits.length!==EVENTS.length) throw Error('action count');
  chronological(hits.map(h=>h.beat),'action beat');
  chronological(EVENTS.map(e=>e[0]),'event time',secondsTolerance);
  chronological(cues,'cue time',secondsTolerance);
  if(new Set(hits.map(h=>h.name)).size!==hits.length) throw Error('duplicate action name');
  const times=[...new Set(hits.map(h=>h.time))];
  if(times.length!==cues.length || times.some((t,i)=>Math.abs(t-cues[i])>secondsTolerance))
    throw Error('missing or displaced cue');
  const frames=new Set();
  hits.forEach(({time,name,sound,framing},i)=>{
    const row=seen[i], contact=Math.round(time*fps);
    if(![name,EVENTS[i][1],row.name].every(label)) throw Error('missing action name');
    if(Math.abs(EVENTS[i][0]-time)>secondsTolerance || EVENTS[i][1]!==name || row.name!==name ||
       !Number.isSafeInteger(contact) || row.frame!==contact) throw Error('picture contact: '+name);
    if(!label(framing) || row.framing!==framing) throw Error('framing: '+name);
    frames.add(row.framing);
    if(!label(sound) || row.heard!==sound || row.soundFrame!==(sound==='rest'?null:contact))
      throw Error('sound: '+name);
  });
  if(SHOTS.length>1 && frames.size<2) throw Error('no framing variety');
}
```

For straight on-beat cuts, call `checkDirection(window.STORYBOARD, window.CUES, window.FPS, observations)` on the reviewed revision. A lead, lag or designed sound bridge needs a documented offset and a separate timing check, not a rubber stamp. This comparison cannot see cuts, detect extra unlogged actions or hear audio. Review actual images and listen; it does not replace the gates.

Fix defects, re-export, rerun the gates and inspect changed moments plus both complete passes again. Check narrow and wide live views, keyboard, pause, replay without double audio and reduced motion. The starter's one-shot click alone is not a full player. Return requested files, editable shot rows, technique, settings and controls. Include source and licence credits for adapted material, a per-revision log of checks, contact frames, observed shot changes and sound matches, failures, fixes and remaining exceptions. If you cannot see or hear the result, say what remains unverified.
