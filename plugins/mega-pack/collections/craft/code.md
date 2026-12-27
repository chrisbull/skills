<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Animate a canvas film in code

## Draw every frame on a canvas, with no assets

Use an original 2D drawing for a story, demonstration, motion poem, title or loop. The output is one editable HTML file with an inline script and no image files, downloaded fonts or library dependencies. Add an MP4 if requested. If the brief instead needs transparent image layers, use `craft:generative-illustration`; a self-contained file with embedded images is not a zero-asset film.

### Pick the form and the evidence

If there is a subject, choose a sensible first cut from the audience, language and destination. Otherwise ask what the film is about. Start with 15–20 s at 1920×1080, 30 fps when there is no delivery spec. Give a reason for the palette, material, marks and motion. Borrow a reference's technique, not its cast, compositions or narrative. Make the contrast do useful work: for a paper-folding demonstration reserve the brightest ink for the moving crease and show its reverse face after each fold. A sparkle over an unchanged object doesn't explain a fold.

- **Story:** budget 2–4 s of readable title, then 2–5 s per shot. Show the choice, the consequence, then the reaction. Carry one distinctive detail through every angle. Keep captions short, in the brief's language. Let the ending hold after motion stops.
- **Explainer:** open with a question. Show one mechanism step per scene (about 3–6 s), with a persistent reference mark or counter that changes because of the previous step. End with a one-line cause-and-effect recap. Keep a source ledger with the film for every factual claim; distinguish an illustrative assumption from a measured value. A label alone is not a mechanism.
- **Poem:** let two or three related images exchange a contour, texture or colour over 5–10 s each. Allow time for dissolves; check that midpoints don't become muddy. **Comedy:** compress setup shots to 1–3 s but give a reveal and its reaction separate space.
- **Loop:** use phase `2*Math.PI*frame/FRAMES` for all periodic motion, including texture, shadows and camera. Evaluate the hypothetical frame `FRAMES` against frame 0, but encode only `0…FRAMES-1`. The seam should be one normal motion step, not a duplicate endpoint. Check the three frames on either side.
- **Interactive:** deliver the page. Keep input separate from drawing: hover, tap and keyboard choose a frame or preset; always render the selected state from scratch. Provide pause/replay and a reduced-motion still for autoplaying pages. Document the preset used for any movie.

### Block the entire film before drawing

Use `$media` for the absolute bundled `runtime/media` directory. Read `runtime/media.md`. Start a new working file from `$media/javascript-animation/templates/starter.html`, not inside the plugin. Replace the demo colours, words and world. In the page define `BPM`, `SECTIONS`, `SHOTS` and `EVENTS` first. Tempo is a timing ruler, not an instruction to make music. Choose sections that suit the form: return to an earlier image, advance in steps, accelerate towards a reveal, or sustain a single slowly changing texture.

Write half-open shot intervals. At 90 BPM, 18 beats give 12 s: `[0,3)` for a two-second title and `[3,8)`, `[8,13)`, `[13,18)` for the action, with a hold from beat 16. Count fades against the total and don't hide the title during its read interval. Give every shot a row like this; include the rows with the source so changes can refer to them.

| Beats | Framing and camera | Action, blocking and landing | Sound intention | Transition |
|---|---|---|---|---|
| 3–8 | Wide, track right | Sheet slides along the table to a stop against the guide at beat 7 | Silent | Match on the corner |
| 8–13 | Close, push in | Same corner rotates about the guide; crease closes on beat 12 | Supplied paper sound if cleared, otherwise silent | Cut on the newly exposed face |

Convert beats with `b(n) = n * 60 / BPM`. Place cuts and named action hits on beats or half-beats. Keep `[seconds, actionName]` in `EVENTS`, and derive movement from those same times. For the cut and in-shot sync sidecar set `window.CUES = cueTimes(EVENTS)`; `cueTimes()` alone includes only the cuts. Derive the still index by rounding seconds times FPS and clamping to the last frame. Keep authored times in seconds, not rounded frame indices.

For a story or explainer keep all props, light and character tracks in one world on global time. Let `withCamera` select framing; use local time only for a shot-specific reveal. Watch the direction of travel, shadows and contact points at each cut. Change scale or push through a detail rather than dropping to a blank frame between every scene. For a title reel, a shape or rhythm can link different worlds. Let the key subject occupy roughly two thirds of the frame height or a wordmark 60–70% of its width; fit with `measureText` and inspect the actual lettering. Keep debug counters, placeholder names and invented credits out of the picture.

### Test the onsets, not just the final pose

A 12 s doubling study at 90 BPM and 30 fps has 360 frames. One beat is 20 frames, a half-beat is 10. On beats 4, 7, 9, 10½, 11½ and 12, each dot splits exactly once. Drive the counter, drawing and event list from the same integer schedule. This is a separate study, not an extra track on the paper-fold example.

```js
const splits = [4, 7, 9, 10.5, 11.5, 12].map(beat => beat * 20);
const splitEvents = splits.map(f => [f / 30, 'split']);
function countAt(frame) {
  return 2 ** splits.filter(f => f <= frame).length;
}
```

At frames 79/80 expect 1/2 dots, at 209/210 expect 8/16, at 239/240 expect 32/64. Hold 64 through frame 359. Inspect the frame before, at and after each onset in both seek directions. Apply the same rule to every cut, birth, disappearance and visible action: derive its onset from an integer half-beat index. At other rates round the **absolute** grid time to a frame once; never add rounded durations. Seed variations in position, scale or orientation only. Random offsets, even seeded ones, must not move an onset off its declared beat. To stagger a crowd, assign explicit finite batches to successive half-beats and verify the last fits before the hold.

### Build, check and deliver

1. Recompute `draw(frame)` completely from the requested index. Use `rng(seed)` or `hash2()` at stable object indices; never carry random state, physics or wall time between seeks. A live clock may request frames but must not animate their contents. `LOOK.boil:4` changes ink 7.5 times per second at 30 fps. For simulation, reset and replay fixed steps or restore a verified checkpoint.
2. Use `craft:javascript-animation-techniques` for runnable print, engraving, lettering, brush, ink and perspective recipes. Keep camera-scaled stroke widths legible (`PX`). Create gradients in the coordinate system where they are drawn. Check actual glyphs, including symbols and CJK fallback; don't assume a monospace face covers them.
3. For recurring figures use `craft:javascript-animation-characters`: check the pose sheet, then draw back to front (rear hair, body, neck, face, front hair, held items). Attach props to moving anchors. Never upload, embed or publish source photos.
4. Claim key silhouettes and each text box in the current transform. For a moving label try `placeFree(w,h,[above,right,left,below])` in screen coordinates, then `claim` the result. Its fallback can still overlap; change the blocking or timing if all candidates fail.
5. Render silent by default. For authorized supplied sound use `craft:soundtrack`; don't add a second bed. Run `craft:javascript-animation-review`: static/live asset scan, layout, export and applicable audio checks, then storyboard and director passes in at least two rounds. Deliver only requested formats, name the technique and settings, state what was inspected, and disclose any missing checks. Never claim visual quality from a successful process exit.
