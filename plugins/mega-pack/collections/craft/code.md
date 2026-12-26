<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Animate a canvas film in code

## Draw every frame on a canvas, with no assets

Make a short film as one self-contained HTML file, with every pixel computed and no images, fonts or libraries. A headless browser seeks it frame by frame into an MP4. If you cannot see images, say so and mark the visual check not done. If the result looks crude, say a stronger model would likely help.

### Plan the film

- **Run straight through.** Pick the form (story, explainer, poem, loop or interactive page), 15 to 20 s and 1920×1080. Write on-screen text in the brief's language, and add a second only if asked or clearly needed. Ask only if there is no subject. Charts, 3D and WebGL go to other tools.
- **Derive the look from the subject.** A coffee roaster is kraft, roast brown and one ember red. Never reuse an earlier piece's look or sound; borrow techniques, never its characters or story.
- **Avoid the generated default:** black or navy with a glow, a centred word with a halo, particles, step numbers, timecodes, `YOUR NAME` or lorem text. Neon on black fits only a subject that is literally at night or on a screen.
- **Fill the frame.** A wordmark spans 60 to 70% of frame width: `fontSize ≈ 0.65 × width / (0.55 × letters)`. Glow is not motion: the subject must be built, lit, folded, poured or typed.
- **Shape by form.** Story: 2 to 5 s a shot, a 2 to 4 s title, and an ending that holds. Explainer: one mechanism step per scene, causes rather than labels, a source for every fact, a one-line recap. Poem: no plot; two or three images that morph, with long crossfades. Loop: build motion from `sin(2πt / DUR)`. Interactive page: deliver the HTML and keep `draw(frame)` pure.

### Storyboard before drawing

- **Write the data first:** `BPM`, `SECTIONS`, `SHOTS` and `EVENTS` in the page, with the tempo chosen from the mood. Shape sections as escalation (comedy, reveals), steady (ambient, lullaby), steps (explainers), or verse and return (stories).
- **Pace by form:** comedy 1 to 3 s a shot; story 2 to 5 s; explainer 3 to 6 s; lullaby or poem 5 to 10 s with long dissolves. A long shot needs something alive in it.
- **Land every cut and action on a beat or half beat,** logging each action and its sound in `EVENTS`.
- **Write one row per shot:** framing, camera move, action, blocking, beat, sound and transition. Vary framing and transitions: hard cut, match cut, push into an object, and a dip-to-paper only at chapter breaks. Include a push or a pull.
- **Use one continuous world:** characters and props ride tracks over global time, and each shot is a camera on that world (`withCamera`). Carry an object across each cut, keeping screen direction, props and time of day. Things rest on surfaces; people stand on a floor; someone at a screen is seen over the shoulder.
- **Make it causal.** Each beat follows from the one before. Draw a metaphor onto its object. A punchline gets its own shot, then a reaction.
- **Check the rows.** The still at each action beat must show the actor where the blocking says.

### Drawing rules

- **Make each frame a pure function of time.** No `requestAnimationFrame` state, CSS animation or accumulated physics. Use `rng(seed)` and `hash2()`, never `Math.random` or `Date`.
- **Claim space.** Claim each object with `claim()`, and place speech bubbles with `placeFree(w, h, [above, right, left, below])`.
- **Boil, don't jitter.** `LOOK.boil: 4` changes a hand-drawn wobble every 4 frames, about 7.5 times a second.
- **Draw back to front:** back hair, body, neck, face, front hair, then held items.
- **Avoid canvas traps.** Translate before creating a gradient, and create it at (0, 0). Multiply line widths by `PX` so they hold under zoom. Write `-(x ** y)`. Monospace fonts silently swap missing glyphs, so check stills and use a CJK font stack for non-Latin text.
- **Choose a technique for the film** (ink, illustration, spot colour, engraving, marker, flat plus blueprint, or depth without 3D) and set its parameters from the drawing-techniques section, which also lists the motion blocks that animate it.

### Done when

The storyboard rows, pacing and drawing rules above are met for every scene, each frame is a pure function of time, and the film is ready for the review section.
