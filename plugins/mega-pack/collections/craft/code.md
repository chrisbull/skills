<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Animate a canvas film in code

## Draw every frame on a canvas, with no assets

**Check the shot clock in seconds.** Divide the beat count by BPM/60, including the fade. For example, at 90 BPM a 12 s story spans 18 beats. Keep the title readable on [0, 3) beats (2 s), then use [3, 8), [8, 13) and [13, 18) for three 3⅓ s shots. Hold the last pose from beat 16. A fade that hides the title at beat 2½ would cut the read short. Give each interval its own storyboard row.

For an explainer, include a short source ledger inside the delivered file: map each factual claim to the supplied brief or a verified reference, distinguish illustrative timing from measured behaviour, and label unverified assumptions. Never invent citations. For example, if a brief specifies a doubling, animate the stated example rather than claiming every process always doubles. End with a one-line cause and effect recap, not just a comparison. Snap every reveal, including particle births and disappearances, to beats or half-beats. Seed variation in placement, not in those cues. For a story reserve 2–4 seconds for a title, 2–5 seconds for each shot and a final hold; reconcile all of them with the total runtime.

Make a short film as one self-contained HTML file, with every pixel computed and no images, fonts or libraries. A headless browser seeks it frame by frame into an MP4. Built and tested with a strong model; if you cannot see images, say so and mark the visual check not done. If the result looks crude, say a stronger model would likely help.

**Plan the film.** Run straight through with sensible defaults, and mention alternatives at delivery. Ask first only if there is no subject. Pick the form (story, explainer, poem, loop or interactive page), 15 to 20 s and 1920×1080 unless the subject needs more. Write on-screen text in the language of the brief. Charts, 3D and WebGL go to other tools.

- Plan the look and sound from the subject and the audience, with the reasons. A coffee roaster is kraft, roast brown and one ember red. Never reuse an earlier piece's look or sound; borrow techniques, never its characters or story.
- Avoid the generated default: black or navy with a glow, a centred word with a halo, particles, step numbers, timecodes, `YOUR NAME` or lorem text. Neon on black fits only a subject that is literally at night or on a screen.
- Fill the frame. A wordmark spans 60 to 70% of the width (`fontSize ≈ 0.65 × width / (0.55 × letters)`), and a character or object fills about two thirds of the frame height in its key shot.
- Glow is not motion. Something must happen to the subject: it is built, lit, folded, poured or typed.
- Shape by form. Story: 2 to 5 s a shot, and an ending that holds. Explainer: one mechanism step per scene, causes rather than labels, and a source for every fact. Poem: no plot, two or three images that morph. Loop: build motion from `sin(2πt / DUR)`. Interactive page: deliver the HTML and keep `draw(frame)` pure.
- No chrome and no placeholders. If the brief gives no name, end on the idea, not a fake credit. Never put the model's or tool's name on screen as author.
- Hold the whole film to a small fixed palette.

**Storyboard before drawing.**

1. Write the data first: `BPM`, `SECTIONS`, `SHOTS` and `EVENTS`, with the tempo chosen from the mood. Sections escalate for comedy and reveals, stay steady for ambient and lullaby pieces, step for explainers, or verse-and-return for stories.
2. Pace by form: comedy 1 to 3 s a shot; story 2 to 5 s; explainer 3 to 6 s; lullaby or poem 5 to 10 s with long dissolves. A long shot needs something alive in it.
3. Write one row per shot: framing, camera move, action, blocking, the beat it lands on, sound and transition. Land every cut and action on a beat or half beat, logging each action and its sound in `EVENTS`.
4. Vary framing and transitions: hard cut, match cut, push into an object, and a dip only at chapter breaks. Include a push or a pull. Each shot hands its main shape to the next.
5. Use one continuous world: characters and props ride tracks over global time, and each shot is a camera on that world (`withCamera`). Carry an object across each cut, keeping screen direction, props and time of day. Things rest on surfaces; someone at a screen is seen over the shoulder.
6. Make it causal. Each beat follows from the one before, a metaphor is drawn onto its object, and a punchline gets its own shot, then a reaction.

**Build from the starter.** Start from `templates/starter.html`: it is already storyboard-driven, with one world in world coordinates, `withCamera` per shot, and `claim()` for every piece of text and key object. Replace the placeholder palette and demo world. Keep `draw(frame)` a pure function of the frame number, using `rng(seed)` and `hash2()`, never `Math.random` or `Date`.

**Drawing rules**

- Compute every frame from time alone. No `requestAnimationFrame` state, CSS animation or accumulated physics, or the render and the preview disagree.
- Claim space with `claim()`, and place speech bubbles with `placeFree(w, h, [above, right, left, below])`.
- A hand-drawn line boils, it does not jitter. With `LOOK.boil: 4`, the wobble seed changes every 4 frames, about 7.5 times a second.
- Build bodies from ellipses and rounded rectangles; raw few-point polygons read as signs.
- Pick the angle that makes the pose read: a long body with stubby limbs from the side reads as a caterpillar, and the same pose from the front reads as a baby.
- Draw back to front: back hair, body, neck, face, front hair, then held items. Most "something covers the face" bugs are draw order.
- Avoid canvas traps: translate before creating a gradient and create it at (0, 0); multiply line widths by `PX`; write `-(x ** y)`. Monospace fonts silently swap missing glyphs, so use a CJK font stack for non-Latin text and check every glyph in the stills.
- Choose a technique for the film (ink, illustration, spot colour, engraving, marker, flat plus blueprint, or depth without 3D) and set its parameters from the drawing-techniques section.

**Characters.** When a character appears in more than one scene, render it alone first (expressions and poses) and check it against `references/character.md` before the scenes. Give it anchor points (mouth, hands) so props attach. If the user supplies photos of real people, pets or places, build the character from them with the extraction method, keeping the photos local: never upload them or put them in anything published. For a real-person piece, offer at delivery, not before, to use photos of key props or people.

**Self-check, then render.** Fix and re-check until clean. The agent runs these; the user never sees them:

```bash
node scripts/render.mjs piece.html sheet.jpg --sheet 1        # one frame per second
node scripts/render.mjs piece.html shot --stills 90,300,610   # stills at specific moments
node scripts/render.mjs piece.html piece.mp4                  # full render, with the soundtrack if the page has one
node scripts/asset-audit.mjs piece.html                       # proves zero assets: exit 1 if anything is loaded or embedded
node scripts/layout-check.mjs piece.html                      # text colliding with text or a claimed object; must print CLEAN
node ../soundtrack/scripts/sync-check.mjs piece.mp4 --cues-file piece.cues.json   # cuts land on the beat
```

Then two passes by eye:

1. Storyboard conformance: a still at the action beat of every shot, read against its row. Is the actor where the blocking says, doing what the row says?
2. Director pass: the contact sheet at 2 frames per second (`--sheet .5`), scored for pace against the form, framing variety, dead frames, whether every action has its sound, and whether the look fits the audience. Do at least two rounds. Re-render only the changed frames as stills, not the whole film.

**Sound.** Use the soundtrack skill for code-synthesized music (by default, Web Audio in the page, with no key). For AI music instead, offer it at delivery.

**Deliver.** Give the MP4 and the HTML, which plays live in a browser, with a click that starts the sound. For a web page, keep the live preview loop and click-to-play audio. Then, in one or two lines, offer what can change: another look, AI music instead of synthesized, or a different length.

**Done when** the storyboard rows, pacing and drawing rules are met for every scene; each frame is a pure function of time; `asset-audit` finds no assets and `layout-check` prints CLEAN; the director pass is done in at least two rounds; and the MP4 and HTML are delivered with their alternatives offered.