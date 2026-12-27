<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Review and deliver a canvas film

## Self-check and deliver a canvas film

Work in a fresh private directory with the reviewed HTML, never in the installed plugin. Read `runtime/media.md`; set `$media` to the absolute bundled `runtime/media` directory. Use local Node, ffmpeg, ffprobe and a trusted installed Playwright package with Chrome or Chromium. For an explicit package set `MEGAPACK_PLAYWRIGHT` to its absolute `playwright-core` or `playwright` directory. Review code before setting the trust flag: offline mode is not a sandbox.

**Permission gate for additional tools.** Before any canvas audit, layout or render command, obtain a permitted exact read with `playbook_read({"id":"craft:javascript-animation"})`. Before using any audio tools, separately obtain `playbook_read({"id":"craft:soundtrack"})`. Proceed only on a matched result for the exact ID and apply its current restrictions. If disabled, excluded or unavailable, skip that toolchain and report the missing check. Never bypass a restriction by reading the files directly, running their scripts or using an alias. Visual inspection of authorized existing frames can still proceed.

### Technical gate before visual review

Require all three applicable checks — `asset-audit`, `layout-check` and `sync-check` — to pass before reviewing contact sheets for visual approval. Record the results against the same revision. A failed, disabled, skipped or inconclusive required check blocks sign-off, not a reason to call the film clean. For a deliberately silent film, confirm the absence of an audio stream and mark only sync N/A; do not add sound just to satisfy a test. The zero-asset gate applies to code-only films, not declared sprite assemblies.

These examples use the six-second starter (180 frames). Substitute your own names and valid frame indices. Use a new prefix for each revision. Await fonts, decoded images and other startup work in `window.ready`; `window.draw(frame)` may return a Promise. The renderer captures the first canvas, not DOM overlays.

```sh
kit="$media/javascript-animation/scripts"
MEGAPACK_TRUST_PAGE=1 node "$kit/asset-audit.mjs" piece.html
MEGAPACK_TRUST_PAGE=1 node "$kit/layout-check.mjs" piece.html --every 0.03333333333333333 --min 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html proof.mp4
"$media/scripts/probe-mp4.sh" proof.mp4 1920x1080 30
```

- For a zero-asset claim, investigate every flag. `SAMPLE CLEAN` covers static patterns plus requests during the first, middle and last frames, **not proof** about all code paths. Check the source and live controls too. Intentional embedded sprites belong in an illustration review instead.
- Require a clean layout check. Its default step is .1 s; the example requests each frame at 30 fps. The checker uses the supplied screen rectangles and can miss unclaimed text, clipped edges and text entirely inside a keep box. Check fonts, symbols and growing type-on boxes by eye. Add adjacent-frame stills for fast motion.
- For an authorized mix, check the **final mux** with `node "$media/soundtrack/scripts/sync-check.mjs" final.mp4 --cues-file proof.cues.json`. Include action hits and cuts. Resolve every OFF-BEAT and unintended STARTLE. Exit 2 means inconclusive, not clean; inspect skipped times manually. For intentional silence verify there is no audio stream and mark sync not applicable. Don't imply that a separately mixed MP4 gives the HTML audio.

**Audit coverage, not just the exit code.** For an authorized mix, match every visible action and cut to its storyboard row, named `EVENTS` entry for a hit, and time in `window.CUES`. Compare the exported JSON against that list; a cuts-only file misses an in-shot impact. Listen at each frame for the intended supplied effect or explicitly marked silence. An ordinary downbeat can push the jump above +6 dB when the previous bar is decaying. Remove added accents, measure again, and recheck the final mux before approval.

### Two visual passes, at least two rounds

**Measure hero occupancy.** In the key still, divide the visible subject's height by frame height: aim for about two thirds of the frame height (720 px at 1080), or 60–70% of frame width for a wordmark. Measure actual ink after camera transforms, not the source sprite's transparent padding. Reframe a tiny centred subject unless the surrounding space tells a specific part of the story. Verify the crop still preserves the action and text.

```sh
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html sweep.jpg --sheet 1
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html detail --stills 0,68,119,120,135,150,179
MEGAPACK_TRUST_PAGE=1 node "$kit/render.mjs" piece.html direction.jpg --sheet .5
```

1. **Storyboard pass.** Read the one-fps sheet over the whole runtime, then inspect a full-size still at each shot's action and both sides of every cut. Sheets deliberately shift samples away from cues and may repeat a frame. Check the intended actor, camera, action and cause against each row. Can someone read the metaphor in a second without its label? Inspect hand contacts, silhouettes, weight, light direction, floor contrast, hair layering and continuity. Check every glyph and the last line after the action settles. Verify the source for each factual claim.
2. **Director pass.** Read the two-fps view and play the encoded film at delivery size. Match pace to the form. Vary framing, keep the subject prominent, change scale for a reason and leave time to read. For an adult audience, challenge uniform outlines, equal saturated colours, flat front-on staging and always-centred subjects. Look for accidental blanks, lifeless holds, unexplained glows, debug labels and flickering line seeds. For each action hear its intended sound or confirm deliberate silence. Check a loop in motion across the seam.

Fix defects, seek the affected frames again, then repeat both passes and applicable technical checks on a fresh export. Inspect the actual delivery file, not just a preview. Deliver the requested MP4 and/or self-contained HTML, the editable timing rows and a short record of settings, exceptions and unresolved checks. Verify click-to-start audio only when the page actually includes a cleared audio callback. If you cannot inspect images or play the result, say so.
