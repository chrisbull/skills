<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Direct motion for a whole piece

## Set one motion language before anything moves

Write the three mood adjectives beside the one chosen tone cell. Explain how all three support that choice and contradict at least one rejected style. State the personality and duration range. Set one base unit and require every duration to be a multiple of it. In review mark the one peak: a second equal peak cancels the first instead of reinforcing it.

Direction is the judgment you make before anyone animates a frame: the few rules every shot obeys. Good direction is mostly subtraction. Decide what does not move. When a piece feels busy, cheap or inconsistent, the cause is a missing decision, not weak craft.

### 1. Write the brief

Answer each row in one line. If a row cannot be answered, the piece is not ready to direct.

- PIECE, AUDIENCE (what they already know), ONE MESSAGE, PLATFORM (sets aspect, sound, duration), DURATION (shorter means fewer ideas, not faster ones).
- MOOD: exactly three adjectives. They settle later calls. "Confident, precise, warm" rules out bouncy overshoot and cold linear snaps.
- BRAND CUES, CONSTRAINTS (must include, must avoid, legal supers, localization), REFERENCE (one to three links, one line each on what to borrow).
- Output: a one-line creative intent.

### 2. Place the piece on one tone cell

Choose one cell and commit. Mixing cells is the most common cause of inconsistent motion.

| Cell | Feel | Personality | Duration | Easing | Overshoot |
|---|---|---|---|---|---|
| Calm + soft | Luxury, wellness, editorial: slow, long eases, generous holds | Premium | 350–600 ms | cubic-bezier(0.4, 0, 0.2, 1) | 0% |
| Calm + sharp | Premium tech, fintech: deliberate, clean, unhurried | Corporate | 200–400 ms | cubic-bezier(0.2, 0, 0, 1) | 0–3% |
| Kinetic + soft | Playful, lifestyle, kids: springy, loose | Playful | 150–300 ms | cubic-bezier(0.34, 1.56, 0.64, 1) | 10–20% |
| Kinetic + sharp | Sports, hype, gaming: fast cuts, hard snaps | Energetic | 100–250 ms | ease-out-expo | 15–30% |

Apply one personality to the whole project; it fills the easing, base-unit and intensity rows. Default to Corporate for UI and product, Playful for illustration and lifestyle.

### 3. Fill the motion-language spec

Choose one row as a starting point. The timing column gives typical **move lengths**, not necessarily the smallest unit. Convert to the delivery frame rate, choose a common whole-frame unit that divides the final moves and offsets, and record the adjusted values. If the closest preset lists two transitions, commit to one. Treat neutral data as a restrained variant of calm + sharp, not a fifth competing mood.

| Cell | Easing | Typical move | Transition | Stagger | Intensity | Hold |
|---|---|---|---|---|---|---|
| Calm + soft | cubic-bezier(0.4, 0, 0.2, 1) | 0.6 s (micro 0.3, hero 1.2) | Slow crossfade, gentle scale; no hard cuts | 120 ms | Travel ≤ 16 px; scale 0.98→1.0; no overshoot | ≥ 0.6 s |
| Calm + sharp | cubic-bezier(0.22, 1, 0.36, 1); exits cubic-bezier(0.4, 0, 1, 1) | 0.4 s | Match-cut and crossfade only | 60 ms cascade | Travel ≤ 24 px; scale 0.96→1.0; overshoot ≤ 2% | ≥ 0.3 s |
| Kinetic + sharp | cubic-bezier(0.16, 1, 0.3, 1) | 0.25 s (micro 0.12) | Hard cuts on beats; speed-ramp into drops | 40 ms | Big travel; scale 1.18→1.0 overshoot on impact | ≥ 0.2 s |
| Kinetic + soft | Spring or cubic-bezier(0.34, 1.56, 0.64, 1) | 0.4 s, loose | Bouncy pushes; squash-and-stretch wipes | 80 ms, irregular | Generous bounce; follow-through | ≥ 0.3 s |
| Neutral data story | cubic-bezier(0.25, 0.1, 0.25, 1) | 0.5 s; count-ups 0.8–1.2 s | Cross-dissolve between data states; never wipe a chart | 80 ms per series or bar | Number eases to value; axes static; caption waits for the count; no overshoot | ≥ 0.5 s per datapoint |

Then apply these rules:

- Use at most two eases: one "in" for exits, one "out" for entrances and landings. A third must justify itself.
- Make every duration a multiple of the base unit. Use one transition family between shots.
- Never ship the default `ease`. Use `linear` only for continuous loops such as rotation, marquees and ambient drift.
- Match curves to jobs: decelerate (0, 0, 0.2, 1) for entrances; accelerate (0.4, 0, 1, 1) for exits; standard (0.4, 0, 0.2, 1) for on-screen moves; emphasized decel (0.22, 1, 0.36, 1) for hero reveals; hard-out (0.16, 1, 0.3, 1) for kinetic work; overshoot (0.34, 1.56, 0.64, 1) only for friendly or kinetic-soft pieces.

### 4. Rank what moves

Rank every element as Hero (primary), Support (secondary) or Texture (ambient). Animate down the list, and stop early.

- Hero: the one thing the shot is about. Boldest, slowest, most-eased move; lands on the beat.
- Support: helps the hero land. Smaller and faster; eases out of the way; never competes.
- Texture: grain, background, ambient drift. Subliminal only: slow loops, low contrast, no hard cuts.
- Give each frame exactly one hero. If two elements compete for the eye, demote one to support. If you cannot, the direction has failed.

### 5. Run the restraint pass

For each element, ask whether its motion carries meaning. If not, hold it still and write it on the static list.

- Do not animate the whole frame at once. Stagger it, or hold one anchor.
- Do not stack transitions: no wipe, spin and fade together.
- Do not loop-animate text the viewer is still reading.
- Add no overshoot to serious or financial content; it reads as toy-like.
- Allow one "wow" moment per piece. A second cancels the first.

### 6. Map pacing before timing moves

- Sketch energy across the whole timeline first. A typical 30-second arc: low-energy open, build, one peak, settled end-card hold.
- Vary on purpose: tension (faster, tighter cuts), then release (a hold). A hold after a fast run makes the next move land harder.
- Cut density is a dial: up for tension, down for gravity.
- When scored, land key moments on audio beats. Silence and stillness are pacing tools.

### 7. Write intent per shot, not keyframes

For each shot, write intent, not values: PURPOSE (what the viewer should feel or learn); HERO (its entry and landing); SUPPORT (how it yields); TEXTURE; TRANSITION (locked family only); BEAT (the audio mark, if scored); NOTE (any break from the spec, and why).

**Worked cue sheet, silent read test.** At 30 fps take a calm-sharp shot from 6.0 to 9.6 s, `[180,288)`. A 0.4 s move is 12 frames; use a two-frame scheduling unit for this shot. The hero card scales 0.96→1 over two moves, landing at frame 204 (6.8 s). To hit a fixed cue at 6.4 s instead, start the move at 5.6 s or shorten it to one move. Never claim both times. Fade three supporting labels for 12 frames each, starting at 204, 206 and 208. The last finishes at 220. Keep the grid and axes still. Match-cut out; no bounce on financial data. Inspect frames 180, 204, 220 and 287 without sound: can the viewer name the change and still read the last label?

**Alternative for a neutral data story**, not a second style in the same shot: choose a 0.1 s unit at 30 fps. Hold the scale fixed, decelerate a count for 1.0 s (within 0.8–1.2 s), lock to the exact supplied string at frame 30, then fade the caption over frames 30–38. Hold both through frame 56 before a cross-dissolve. Never wipe the chart or let eased values pass the supplied figure. Mark the exact-value frame and the reading hold on the shot note.

### 8. Translate brand words into motion

Map only the two or three strongest brand words. Honoring every adjective produces mush.

| Brand word | Easing and timing | Intensity | Avoid |
|---|---|---|---|
| Premium, luxury | Long soft decel; generous holds | Minimal travel; no overshoot | Bounce, fast cuts, spins |
| Trustworthy, precise | Clean symmetric decel; base-unit multiples | Small, controlled | Wobble, irregular stagger |
| Energetic, bold | Hard-out, snappy; syncopated | Big scale; overshoot on beats | Slow fades, dead air |
| Friendly, human | Slight spring; loose | Soft bounce, follow-through | Robotic linear, perfect symmetry |
| Innovative, techy | Decel with subtle anticipation | Crisp, geometric; tight layered staggers | Skeuomorphic squash, grunge |

### 9. Check before sign-off

Audit every shot against the spec. Any "no" is a direction defect, so fix it before you polish.

- [ ] Brief complete; one tone cell and one personality; brand cues honored; nothing animated that the brand would not.
- [ ] Each spec row holds one choice; at most two primary eases; no stray `linear` or default `ease`.
- [ ] Durations are base-unit multiples; stagger identical across grouped reveals; one transition family.
- [ ] One hero per frame; no two moves stacked without rest; static list written.
- [ ] Numbers ease to value, hold at least 0.5 s, and do not overshoot.
- [ ] Pacing map drawn; key moments on beats if scored; exactly one "wow" moment.

Done when every shot passes this list and the spec table, static list and shot notes are written down for whoever animates.
