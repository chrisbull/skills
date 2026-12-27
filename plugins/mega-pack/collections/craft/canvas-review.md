<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Review and deliver a canvas film

## Self-check and deliver a canvas film

Deliver **the final MP4 and working self-contained HTML** when both are requested. Open each independently. For live sound show a still until click or keyboard Start; resume the audio context in that gesture and start picture and approved score together at zero. If blocked, keep Start available and explain why. Mixing the MP4 does not add sound to the HTML; a silent page cannot pass a live-sound brief.

### Gate the same revision

Require `asset-audit`, `layout-check` and `sync-check` to pass where applicable **before reviewing contact sheets for visual approval**. A missing, skipped, failed or inconclusive required check blocks approval. Verify intentional silence has no audio stream and mark sync N/A. Declare and inspect any embedded sprites or audio separately: they invalidate a zero-asset claim.

First obtain a permitted exact `playbook_read({"id":"craft:javascript-animation"})` for canvas tools and `playbook_read({"id":"craft:soundtrack"})` for audio tools. If disabled, excluded or unavailable, skip the affected tools and report the gap; never bypass via files or aliases. Follow `runtime/media.md` in a fresh private directory. Set `$media` to the absolute bundled `runtime/media` path. Use trusted installed Playwright and Chrome; review the page before trusting it. Offline mode is not a sandbox.

```sh
kit="$media/javascript-animation/scripts"
MEGAPACK_TRUST_PAGE=1 node "$kit/asset-audit.mjs" piece.html
MEGAPACK_TRUST_PAGE=1 node "$kit/layout-check.mjs" piece.html --every 0.03333333333333333 --min 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html proof.mp4
"$media/scripts/probe-mp4.sh" proof.mp4 1920x1080 30
```

- Stop on errors. `SAMPLE CLEAN` is static and sampled evidence, not proof. Check source, live controls and network behavior. Ensure setup and fonts resolve, capture uses the intended first canvas and strings are drawn there, not just on DOM overlays.
- At 30 fps this requests every frame. Claim every label and protected object in screen space. Inspect clipping, containment, missing glyphs and type-on boxes yourself; absent claims cannot collide. Compare decoded frame count, dimensions, rate and duration with the plan. Probe the actual final mux too.
- For authorized mixes, trace **every visible action and cut** from shot row to `EVENTS` and `window.CUES = cueTimes(EVENTS)`; hear its intended sound, noting explicit rests. Verify the exported times in seconds. Run `node "$media/soundtrack/scripts/sync-check.mjs" final.mp4 --cues-file proof.cues.json`. Resolve OFF-BEAT and unintended STARTLE; an ordinary downbeat may already exceed +6 dB. Recheck after each edit and listen through excluded edges. Exit 2 is inconclusive.

### Run both passes in at least two rounds

The commands use the six-second starter's indices. For 20 s at 30 fps check 600 decoded frames, then use `--sheet 1` for 20 storyboard samples and `--sheet .5` for 40 director samples. Sheets start half a step in and may skip over cues. Also request `--stills` for frame 0, each cut and action with its neighbours, and frame 599. Use fresh names per revision.

```sh
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html sweep.jpg --sheet 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html detail --stills 0,67,68,69,119,120,135,150,179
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
