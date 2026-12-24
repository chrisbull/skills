# Edit bench

## Frame-accurate overlays

State whether intervals include the end frame. At a constant 24 fps, `[2 s, 6 s)` covers frames 48 through 143, or 96 frames. Inspect 47, 48, a fully visible hold, 143 and 144. For fractional rates use the actual rational timebase and declare the rounding rule. Variable-rate footage needs timestamp alignment, not frame count multiplied by an assumed rate.

A 6% inset on a 1080 × 1920 canvas is 64.8 px horizontally and 115.2 px vertically; round inward to 65 and 116. Include shadows, animated overshoot and descenders. Reserve additional space for actual app controls and captions.

## Delivery check

When the soundtrack must stay unchanged, compare the decoded track against the source for duration, channel order and sync on both sides of the edit; listen across each cut. Compare samples for a lossless pass, not compressed file bytes. For an overlay, inspect transparency on dark and light backgrounds and verify clean frames before and after. A colored fringe can indicate a mismatch in how alpha was interpreted. For a composite, compare dialogue timing at start and end, inspect line wraps, play muted and check for clipped speech. Reopen the exported file to confirm duration, stream count, dimensions, orientation and expected audio, not just the editor preview.

## Match treatment to the spoken beat

Classify a line as an orientation cue, a claim that needs evidence or a transition. For orientation, keep the speaker and add a short label. For evidence, cut to permitted footage or a faithful graphic using supplied figures. For a transition, use a restrained bridge or leave the shot alone. Time the reveal to the word it explains. For a map, label place and units; for a chart, verify endpoints and denominator at the hold frame. Decorative motion that changes perceived magnitude is a failed check.

Local comparison points (names only, not dependencies): lower-thirds, talking-head-b-roll, operations.
