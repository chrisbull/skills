<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Polishing the look

## Polish passes

**Reproduce the same state.** In separate fresh `pass-1-before` and `pass-1` folders, run `MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" page.html standard --steps steps.json` only after reviewing both self-contained fixtures and the steps. Require matching `stepsSha256`, labels, sizes and final assertions; record both source digests. For live flows use the same authorized host actions twice instead. View every capture at native size. Create `answers.md` with one line per finding: ID, fixing commit or reason it stays, before/after evidence. Check that every weak finding is decided, broken after is zero and the changed state is actually better. A finish warning is not a gate: roll back only your own failed change or repeat this pass. Record one actual decision via `receipts.py decision polish CHOICE ALTERNATE WHY CHANGE 'measured. evidence' keep --screens 1 BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER`. Never count rows as passes.

### One pass

Done when there is evidence for the final revision, before and after counts and zero broken screens. Record the requested polish pass count and review policy in the brief. For multiple passes see `hundredx:100x-ref-polish-full`.

1. **Shoot the before.** Plan `node "$HX/shots.mjs" --plan standard`. Capture each approved self-contained state with `MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" page.html standard --playwright /absolute/path/to/playwright-core` in a fresh directory. Label the set `pass-N-before`. For a live app use the approved driver at the same sizes. Record the exact steps. Inspect every image.
2. **Decide.** Write the list in `.100x/STATE.md`: `Broken things` first, then structure, then what a stranger sees in the first minute.
3. **Implement.** Replace, do not only remove. Removal alone leaves a plain page, so each cut needs something stronger in its place.
4. **Shoot again.** Use the same standard matrix and the identical interactions and states, labelled `pass-N`. Compare images side by side. If the page got plainer put the character back.
5. **Log:** `run.py log NOTE` with the pass, reason, and actual broken and weak counts before and after.
6. **Save the revision** according to project policy. Keep the count of passes with their evidence.
7. **Boundary.** Use `control.py handoff check COMMIT polish ROWS [USED]` with observed counts only. When pending, follow `hundredx:100x-ref-handoff` and stop.

For an ordinary unjudged pass the stage 6 review sees the result. For solo, write the challenges from `hundredx:100x-ref-solo` yourself.

### What to fix

- **Structure:** hierarchy, layout, spacing and type. One spacing scale, at most five type sizes, one source each for color, radius and shadow. One clear primary action per screen. Works at 1440, 768 and 390 wide.
- **First minute:** real assets, not placeholders. Every main-screen state designed: hover, focus, disabled, loading, empty, error. The moment in `project.md` answers every tap or click.
- **Copy:** inspect the actual visible text in every state; use the approved project linter if present. The local capture does not extract copy. Fix the source and shoot again.

Use `run.py log NOTE` to record remaining ideas as next asks, not new scope.

### Real art

Placeholders are unfinished. Draw original sprites, tiles and icons in one style (flat, pixel or line): SVG on a 24 or 32 unit grid, CSS shapes and gradients, or a seeded procedural canvas, with a palette chosen first. Never use emoji as artwork. Check every asset at 1x and 3x for blur or stretch.

### When there is no screen

For a CLI, API or library, polish first use: names, flags, defaults, output shape, errors naming the fix, help with examples and a demo. Keep actual before and after output in the private pass notes. For a visual record display the approved, escaped output in a self-contained local page, then use `shots.mjs`. Never invent output.

### Several passes

For several passes or a judged pass, record count and criteria in the brief before work. Apply “One pass” with N as the pass number. Keep evidence per tested commit and use `100x/polish-N` only as a fresh tag where authorized. Require all decisions and zero broken on the final matrix. Stop at the agreed count. On a pending handoff, stop immediately.

- **2 passes:** structure, then craft and the moment together. **3 passes:** structure, craft, then the moment.
- **Structure:** as above, plus phone-friendly navigation.
- **Craft:** real assets; one icon family and one stroke weight; tints and shades of the palette, not new hues; motion 150 to 300 ms with one easing, on state changes that matter; every state designed; copy linted (source files only if plain prose).
- **Moment:** choreograph the first ten seconds (what appears, in what order, how it moves); transitions between key states; physical feedback on every tap or click; for games, juice (particles, screen response, number pops, satisfying completion); sound as files or synthesized, off until the user turns it on, never played while testing. Then bring every main screen up to the best one. Polishing only the hero is the usual trap.
- **No screen:** structure is command names, flags and output shape; craft is clean output that degrades without a terminal, errors that name the fix, and help with examples; the moment is a demo command and a README that opens with it.

### The judge of a pass

With `polish.judge` on, after the commit and before the boundary. Self-grading does not count, except in a solo run, where the challenge in "Solo challenges in files" judges.

1. **Judge.** Write `loops/pass-N/ask.md` with theme, moment, rules, scope, exclusions, start command and address, main flow, links to individual before and after images and changes. Check the clock, authorized host and reviewer availability. Allow 20 minutes unless the agreed bound is shorter. Never claim a missing judge. Read the full reviewer output in `judge.md`, not just a notification.
2. **Answer.** Resolve all blockers and majors now. Write `loops/pass-N/answers.md` with exactly one line per finding: `ID | decision | fixing commit or reason it stays | before → after evidence`. Count unique IDs against the judge file before the next pass; a missing or duplicate ID is unresolved. Complete the recheck. `Drifting: yes` requires correction at the start of the next pass. If a judge cannot see the images, mark the visual review incomplete. Use a backup only with authorization, never for solo. `Better: no` requires a correction before counting the pass. Record that too.

### Art, screens and stops

- **Art.** Draw one consistent style on a fixed grid, with the palette chosen first. Check assets at 1x and 3x; treat blur or stretch as findings.
- **No screen.** Write the before and after to `loops/pass-N/notes.md`.
- **Pass count.** Stop at the count recorded in the brief.
- **Handoffs.** Once a `HANDOFF` has happened in the session, stop starting new passes.
- **Solo runs.** Keep one written challenge per pass and explicitly label self-review.
