<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Must-not-break check

## Must-not-break check and its kinds

Run in Stage 5 of every normal build, or when the owner asks to test the one thing hard. Done when `.100x/must-not-break/` holds a check shown to fail, then pass, its `<kind>.txt` output, and the `mustNotBreak` record in `run.json`.

### Step 1. Name the one thing

Write one sentence under `## Must not break` in `.100x/project.md`: "If X is wrong, the owner stops using it." Pick one kind, two at most:

- `screen-sizes`: apps you touch, games, canvas.
- `numbers`: money, scores, tax, units, contracts.
- `properties`: workflows, permissions, parsers; see "Properties: prove the logic".
- `game-economy`: idle, incremental games.
- `fresh-data`: fetched or saved data.
- `assets`: art, sound or models.
- `text`: lots of words, docs.
- `main-flow`: nothing else fits.

### Steps 2 to 5

- **Write** the check from the kind's template, against the real functions, in the project's test folder or `.100x/must-not-break/`. Templates prove nothing until replaced. Move screen-code rules into input-only functions first.
- **Save** with `| tee .100x/must-not-break/<kind>.txt`. Failing runs go to `<kind>-red.txt`; `100x finish` refuses a pass with a `FAIL` line. `screen-sizes` uses its `all-rotate` shots run; typed words do not count.
- **Break it** on a throwaway copy of `git archive HEAD` (copy any `.100x/` check in by hand): plant one real defect, check it fails naming it, undo. Still green: it does not test the project; log it. Add a test: bad input must exit 1.
- **Fix** the app, not the check. Never loosen a limit, drop a case or widen a range. Keep numbers before/after.
- **Record** with `100x log must-not-break "<kind>. <result in numbers>" "<why>" "<command and counts>"` and `100x run push mustNotBreak '{"kind":"screen-sizes","status":"pass","summary":"0 broken of 212 elements"}'`, two checks max. Status `pass`, `fail` (exact failure) or `skipped` (reason). Counts need totals.

### screen-sizes

Run `100x shots <url> --label must-not-break --matrix all-rotate --resize-test`, with `--steps` per state. Fix:

- No viewport meta (`width=device-width, initial-scale=1`): 980 px layout, `zoomedOut`.
- Pixel sizes: prefer `min()`, `clamp()`, container units, `aspect-ratio`.
- `100vh`: use `100dvh` or `100svh`.
- Notches: `viewport-fit=cover`, `env(safe-area-inset-*)` on fixed bars and edge controls.
- Canvas: backing store = CSS size times ratio; redraw on resize and rotation; scale pointers likewise.
- Fixed-ratio games: one scale factor letterboxes the scene.
- Phone text under 12 px; tap targets under 44 px.
- Headers or footers that eat an 844x390 phone.
- Big numbers (1.234e45, long currency): compact notation; test the longest value.
- Layout computed at load breaks on rotation; `--resize-test` catches it.

Done: 0 broken, weak lines decided, `contact-sheet.png` viewed.

### numbers

1. Money as integer minor units or decimal. Floats are the first finding.
2. Math in input-only functions: no screen, clock or network.
3. Always true: splits keep every cent; rounding twice equals rounding once; larger inputs never total less; fees never exceed the amount; currency round trips stay within one unit.
4. Known answers from a trusted source (law, vendor document, spec, hand calculation).
5. Test zero, one unit, the largest safe integer, negatives, NaN, Infinity and leap days.
6. Compare two sources computing one number (integers, BigInt).

Done: every rule holds for 2000 random cases; known answers match.

### game-economy

- Rules as functions of state and seconds, shared with the simulator.
- Real numbers. For a prestige loop, `PRESTIGE=1` or the game's rules.
- Greedy play for `HOURS`. Fail on NaN or Infinity, a slow first purchase, a first-hour buy over five minutes, a stall past `STALL_MINUTES`, or offline progress unlike the same play time. `runs` goes red under three minutes.
- Milestones: a curve with a rising gap, not a cliff or flatline.
- Late save at 1e15, 1e60, 1e300 through `100x shots` (phone matrix); open every sheet. Check prestige flows and loads with missing or broken fields.

Done: simulator checks pass; no late-game finding is broken.

### fresh-data

Per source, run `node assets/fresh-data-check.mjs <url> --field updated_at --max-age-hours 24 --array items`.

Try empty, failing, slow, offline and hours-old states; each needs a clear screen, never an endless spinner. Check last-updated times, time zones and each source's limits.

Done: fresh data passes; old data fails, naming field and age; all states are in `100x shots`.

### assets

1. `node assets/asset-check.mjs <assets folder>` catches empty or corrupt files, over-budget files, duplicate bytes under two names, wrong-size frames, too-small images.
2. View each asset at its used size: `100x shots`, then `contact-sheet.png`. Grid for off-screen art.
3. Judge the set: one style, palette, light, detail, loudness. The odd one out is the finding.
4. Read the edges: halos, seams, clipped borders, blurry upscales, off-pivot sprites, clicking loops.
5. Write down the license of anything not made here.

Done: script passes, every asset was seen in use, and the set looks hand-made; the judge looks with its own eyes.

### text

- `100x shots <app> --label words` saves shown strings to `.100x/shots/words/texts.txt`. Reach every state with `--steps` first.
- `100x text lint <that file> --profile ui`. For docs, articles, messages, marketing or narrative, use that word as the profile. Lint source files only if plain prose.
- Read as a stranger: vague labels, padded sentences, generic empty states, blaming errors are findings. Check numbers and names against their data.

Done: lint passes at the chosen level; a stranger read finds nothing vague.

### main-flow

Write the flow as `100x shots --steps`, a `shot` per stage, at `--matrix standard`. Add the unhappy path once: invalid input, mid-flow refresh, back button.

Done: flow finishes at phone and desktop sizes, with no console error or failed step.

### Depth

- `test.budget` decides: `after-polish` (default) runs once; `quick-only` skips it (record `skipped`, say why); `full` adds a `main-flow` check.
- Sound stays off; `--sound` is the owner's choice.
- A check that flips between pass and fail is a finding: fix it or remove it and say which.
- Cannot test here? Say what is missing, mark `skipped`, and name the nearest check run.
