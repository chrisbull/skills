<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Drawing techniques for a canvas film

## Choose a drawing technique and set its parameters

**Separate technique history from this render.** Ink line work has been used across full films, not only still illustrations. That precedent does not verify a new sequence. In the delivery note name the technique and record the actual stroke width, wobble, seed and draw-on timing. Inspect one stroke at onset, halfway and completion; seek backward and compare the same frames to catch accumulating path jitter. Distinguish an inspected film from a proposed treatment.

**Delivery record (required):** “Technique: [name]. Fixed settings: [stroke, fill, shadow and texture]. Driven by: [time variable]. Checked: [stills, short motion test or full sequence].” Include the technique name even when only one image is requested. For a mixed style keep the provenance precise: the source reports flat plus blueprint in one full film, with other uses of that combination in stills. A still establishes the look only. Test the construction line appearing, crossing the silhouette and fading away, then seek backward and verify that it is restored.

Naming the technique in the delivery note is required. Distinguish documented use from your own tests: the source reports full films for ink and illustration, one full film for flat plus blueprint, and stills only for the remaining techniques. This history is not proof of a new export.

Choose one technique per film, or per scene where the look changes, and set its parameters before you draw. Say which technique you used in the delivery note.

### Use the motion blocks

- `drawOn(pts, p)` draws a stroke in, where `p` runs from 0 to 1.
- `label(text, x, y, {p})` types on as paper tape that grows with its text.
- `drawLayer(fn, filter, clip)` composites a CSS filter, for example a before-and-after.
- `ease`, `back` and `prog(t, a, b)` shape the timing of each block.

### Treat techniques as ingredients

Ink and illustration have run in full films; flat plus blueprint has run in one; the rest have run only as stills. Use a technique in a full film only when it is on that list, and say which you used.

- **Ink:** `amp` 1 to 2.5 px; two passes for pen, one for marker; hatch gaps 6 to 12 px at alpha 0.2 to 0.4.
- **Illustration:** `amp` about 1; a darker rim toward the bottom right; outline in a darker tint of the fill, never flat black.
- **Spot colour:** one layer per ink, slightly out of register, grained, then multiplied.
- **Engraving:** one spiral whose line width follows brightness, capped at `R / turns × .95`.
- **Words as shape:** a repeated phrase fills a region or follows a path.
- **Marker:** overlapping strokes in slightly different tints, at alpha about .82.
- **Flat plus blueprint:** a flat shadow with no outline; a dashed construction line fades as the shape arrives.
- **Depth without 3D:** `d = (k/N + t·speed) % 1`; `y = HZ + (H − HZ)·d²`; scale `lerp(.08, 1.6, d²)`.

### Done when

Each film names its technique, its parameters match the list above, and each motion block is driven by a value from the frame's time, not by state.
