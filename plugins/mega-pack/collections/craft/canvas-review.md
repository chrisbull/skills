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

Fix defects, re-export, rerun the gates and inspect changed moments plus both complete passes again. Check narrow and wide live views, keyboard, pause, replay without double audio and reduced motion. The starter's one-shot click alone is not a full player. Return requested files, editable shot rows, technique, settings, controls and checked exceptions. If you cannot see or hear the result, say what remains unverified.
