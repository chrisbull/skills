<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Polishing the look

## Polish passes

### One pass

Done when the pass is committed and tagged `100x/polish-1`, logged with counts, and the last `100x shots` run is at 0 broken. `polish.dudPasses` applies after a needs-work verdict. Read `100x config get polish.passes` and `100x config get polish.judge` to decide whether the multi-pass branch applies. When `polish.passes` is above 1 or `polish.judge` is on, also follow "Several passes", and read `references/polish-full.md`, which has each pass's theme and how it is judged.

1. **Shoot the before.** `100x shots <url> --label pass-1-before --matrix standard`, with `--steps` for the key screens. Open `contact-sheet.png`. Use another label for the after shots, or they overwrite it.
2. **Decide.** Write the list in `.100x/STATE.md`: `Broken things` first, then structure, then what a stranger sees in the first minute.
3. **Implement.** Replace, do not only remove. Removal alone leaves a plain page, so each cut needs something stronger in its place.
4. **Shoot again.** `100x shots <url> --label pass-1 --matrix standard`, same `--steps`. Open both sheets side by side. If the page got plainer, put the character back.
5. **Log:** `100x log polish "pass 1. <what changed>" "<why>" "shots broken 3 to 0, weak 11 to 4, from 100x shots before and after" keep`.
6. **Commit and tag** `100x/polish-1`, then `100x run set polishPasses 1`.
7. **Boundary.** Run `100x handoff check <used tokens the app reports>`. Never estimate; pass no argument if the app reports none. On HANDOFF, follow `100x ref handoff` and end the turn.

No judge looks at this pass, so the review in stage 6 sees the result. In a solo run the pass ends with the written challenge of `100x ref solo` (see "Solo challenges in files").

### What to fix

- **Structure:** hierarchy, layout, spacing and type. One spacing scale, at most five type sizes, one source each for color, radius and shadow. One clear primary action per screen. Works at 1440, 768 and 390 wide.
- **First minute:** real assets, not placeholders. Every main-screen state designed: hover, focus, disabled, loading, empty, error. The moment in `project.md` answers every tap or click.
- **Copy:** lint `.100x/shots/<label>/texts.txt` with `100x text lint <file> --profile ui`, fix what it flags in source, and shoot again.

Log what you saw and did not fix: `100x run push nextAsks "<ask>"`.

### Real art

Placeholders are unfinished. If the `boneworks` skill is available, use it for sprites, tiles, textures, palettes, UI kits, effects and sound. Otherwise draw in one style (flat, pixel or line): SVG on a 24 or 32 unit grid, CSS shapes and gradients, or a seeded procedural canvas, from a palette chosen first. Never use emoji for icons or art, never ship a gray box, and check every asset at 1x and 3x. Blur and stretch are findings.

### When there is no screen

For a CLI, API or library, polish the first run: command names, flags, defaults, output shape, errors that name the fix, help with examples, and a demo command. Write before-and-after output in `.100x/loops/pass-1/notes.md`, since `polishPasses` claims only passes on disk. The hero is the real output: a script writes the demo's output into `demo.html`, then `100x shots demo.html --label final` shoots it. Never type output by hand.

### Several passes

For `polish.passes` above 1 or `polish.judge` on (grind and overnight runs). Each pass is "One pass" with N for 1, plus the changes here. Set the count with `100x config set polish.passes N --local`. Done when every pass is committed and tagged `100x/polish-N`, every pass is logged, the last shots run is at 0 broken, and each judged pass is answered. Stop at the configured count, even if more could be done. After a HANDOFF, start no more passes this session.

- **2 passes:** structure, then craft and the moment together. **3 passes:** structure, craft, then the moment.
- **Structure:** as above, plus phone-friendly navigation.
- **Craft:** real assets; one icon family and one stroke weight; tints and shades of the palette, not new hues; motion 150 to 300 ms with one easing, on state changes that matter; every state designed; copy linted (source files only if plain prose).
- **Moment:** choreograph the first ten seconds (what appears, in what order, how it moves); transitions between key states; physical feedback on every tap or click; for games, juice (particles, screen response, number pops, satisfying completion); sound as files or synthesized, off until the user turns it on, never played while testing. Then bring every main screen up to the best one. Polishing only the hero is the usual trap.
- **No screen:** structure is command names, flags and output shape; craft is clean output that degrades without a terminal, errors that name the fix, and help with examples; the moment is a demo command and a README that opens with it.

### The judge of a pass

With `polish.judge` on, after the commit and before the boundary. Self-grading does not count, except in a solo run, where the challenge in "Solo challenges in files" judges.

1. **Judge.** Write `.100x/loops/pass-N/ask.md`: theme, moment, the Rules, Scope and Do not lines from `.100x/project.md`, run command and address, main flow, before and after sheets (`.100x/shots/pass-N-before/contact-sheet.png`, `.100x/shots/pass-N/contact-sheet.png`), and changes. It must let the judge run the app and see single screenshots, not only counts. Run `100x review-call --loop pass-N`. With no judge chosen, take the `none` bullet of step 5 in "Judge the build in rounds and triage the findings" and log it. The judge is another model with 20 minutes, asked to be brutal. Wait as "Plans and agent apps" says, then read `.100x/loops/pass-N/judge.md`.
2. **Answer.** Fix every blocker and major now. Write `.100x/loops/pass-N/answers.md`: one line per finding, with the fixing commit or why it stays, and evidence. `Drifting: yes` starts the next pass with that fix. A judge that cannot see images gives a failed visual judgment: start the backup and log it. In a solo run there is no backup: a chat that cannot see images ends the file `Better: no` and does not claim the pass was looked at. `Better: no` means the pass made things worse: fix it before the next pass and say so in `answers.md`. `100x finish` only warns, so nothing else stops a worse pass.

### Art, screens and stops

- **Art.** Use the boneworks skill for art if it is available. Otherwise draw one style on a fixed grid, with the palette chosen first. Check assets at 1x and 3x; treat blur or stretch as findings.
- **No screen.** Write the before and after to `.100x/loops/pass-1/notes.md`.
- **Pass count.** Set it with `100x config set polish.passes N --local`, and stop at the configured count.
- **Handoffs.** Once a `HANDOFF` has happened in the session, stop starting new passes.
- **Solo runs.** With no judge looking at a pass, run the solo written challenge from `100x ref solo` (see "Solo challenges in files") for that pass.
