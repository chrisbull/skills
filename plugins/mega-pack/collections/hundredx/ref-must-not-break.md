<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Must-not-break check

## Must-not-break check

Run in Stage 5 of every normal build, or when the owner asks to test the one thing hard. Done when `.100x/must-not-break/` holds a check shown to fail, then pass, its `<kind>.txt` output, and the `mustNotBreak` record in `run.json`.

### Step 1. Name the one thing

Write one sentence under `## Must not break` in `.100x/project.md`: "If X is wrong, the owner stops using it." Pick one kind, two at most, and read its detail with `100x ref kinds <kind>` (or `kinds.md`, `properties.md`, `shots.md`) before running the check:

- `screen-sizes`: apps you touch, games, canvas.
- `numbers`: money, scores, tax, units, contracts.
- `properties`: workflows, permissions, state machines, parsers.
- `game-economy`: idle, incremental games.
- `fresh-data`: fetched or saved data.
- `assets`: art, sound or models.
- `text`: lots of words, docs.
- `main-flow`: nothing else fits.

Each kind's check and done criterion:

| Kind | Use for | Check | Done when |
| --- | --- | --- | --- |
| `screen-sizes` | apps you touch, games, canvas | `100x shots <url> --label must-not-break --matrix all-rotate --resize-test`, with `--steps` for each important state; read `contact-sheet.png` | 0 broken elements; every weak line fixed or explained |
| `numbers` | money, scores, tax, units, contracts | `assets/money-checks.test.mjs` with the project's real functions | a hand-worked planted case fails; a clean case passes |
| `properties` | workflows, permissions, state machines, parsers | the six properties in plain sentences; `100x verify mutate <id>` on copies; `100x verify status` | each property fails on a seeded defect; each row states its level (exhaustive, bounded, sampled) |
| `game-economy` | idle and incremental games | `assets/economy-simulator.mjs`, rules shared with the simulator; a late save via `--init-script`; the time between buys rises | the numbers match the rules |
| `fresh-data` | fetched or saved data | `node assets/fresh-data-check.mjs <url> --field updated_at --max-age-hours 24 --array items`; empty, error and offline screens | fails on old data, naming the field and the age |
| `assets` | art, sound or models | `node assets/asset-check.mjs <assets folder>`; every asset in use | no empty, corrupt, over-budget or duplicate files; no asset looks like a different maker's |
| `text` | lots of words, docs | `100x text lint texts.txt`; `100x shots <app> --label words` saves the strings; read them as a stranger | no lint findings |
| `main-flow` | nothing else fits | `100x shots --steps` at phone and desktop sizes, one `shot` per stage; the unhappy path (invalid input, refresh mid-flow, back button) | the flow runs start to end, console clean |

A check that flips between pass and fail is a finding: fix it, or remove the check and say which.

`test.budget` sets how much runs: `after-polish` by default; `quick-only` skips the check with a `skipped` record; `full` adds `main-flow`. Keep sound off in `100x shots` unless the owner chooses `--sound`.

### Steps 2 to 5

- **Write** the check against the real functions, in the project's test folder or `.100x/must-not-break/`. Start from the kind's template in `assets/` (`money-checks.test.mjs`, `economy-simulator.mjs`, `seed-localstorage.js`, `fresh-data-check.mjs`, `asset-check.mjs`, `property-checker.mjs`). Templates prove nothing until replaced. Move screen-code rules into input-only functions first.
- **Save** with `| tee .100x/must-not-break/<kind>.txt`. Failing runs go to `<kind>-red.txt`; `100x finish` refuses a pass with a `FAIL` line. `screen-sizes` uses its `all-rotate` shots run; typed words do not count.
- **Break it** on a throwaway copy of `git archive HEAD` (copy any `.100x/` check in by hand). Plant one real defect, check it fails naming it, then undo. Still green means it does not test the project: log it. Add a test that bad input exits 1. For `properties`, plant defects with `100x verify mutate <id>` in copies and read the survivors.
- **Fix** the app, not the check. Never loosen a limit, drop a case or widen a range. Keep numbers before and after.
- **Record** with `100x log must-not-break "<kind>. <result in numbers>" "<why>" "<command and counts>"` and `100x run push mustNotBreak '{"kind":"screen-sizes","status":"pass","summary":"0 broken of 212 elements"}'`, two checks at most. Status is `pass`, `fail` (exact failure) or `skipped` (reason). Counts need totals.

## Must-not-break kinds

### screen-sizes

Run `100x shots <url> --label must-not-break --matrix all-rotate --resize-test`, with `--steps` for each important state. Fix:

- No viewport meta (`width=device-width, initial-scale=1`): 980 px layout, `zoomedOut`.
- Fixed pixel sizes: prefer `min()`, `clamp()`, container units, `aspect-ratio`.
- `100vh`: use `100dvh` or `100svh`.
- Notches: `viewport-fit=cover` and `env(safe-area-inset-*)` on fixed bars and edge controls.
- Canvas: backing store = CSS size times device pixel ratio; redraw on resize and rotation; scale pointers the same way.
- Fixed-ratio games: one scale factor letterboxes the whole scene.
- Phone text under 12 px; tap targets under 44 px.
- Headers or footers that eat a landscape phone (844x390).
- Big numbers (1.234e45, long currency): compact notation; test the longest value.
- Layout computed at load breaks on rotation; `--resize-test` catches it.

Show it can fail: remove the viewport meta, or fix one width in pixels, and watch the finding appear. Done: 0 broken, every weak line decided, `contact-sheet.png` viewed.

### numbers

Start from `assets/money-checks.test.mjs`, with the project's real functions in place of its examples.

1. Money as integer minor units or a decimal type. Floats are the first finding.
2. Math in input-only functions: no screen, clock or network.
3. Always true: splits keep every cent; rounding twice equals rounding once; larger inputs never total less; fees never exceed the amount; currency round trips stay within one unit.
4. Known answers from a trusted source (law, vendor document, spec, hand calculation), each naming its source.
5. Test the ends: zero, one unit, the largest safe integer, negatives, NaN, Infinity and leap days.
6. Compare two sources that compute one number, such as plain integers and BigInt.

Done: every rule holds for 2000 random cases and every known answer matches. Show it can fail: change one rounding call and watch it print a failing input.

### properties

For workflows, permissions, state machines, parsers, protocols and money flows. Write the six properties (state, transitions, preconditions, postconditions, invariants, liveness under named assumptions) in plain sentences, using the repo's names. [properties.md](properties.md) has the table and the procedure.

1. Pull the well-defined part into functions that only use their inputs.
2. Start from `assets/property-checker.mjs`. Replace its implementation block with imports of the project's functions, and its model block with the properties. It visits every reachable state and prints `pass` or `FAIL` for each invariant, each step's guard and postcondition, deadlock, coverage and liveness line, with the shortest steps to a failure.
3. Try zero, a negative, a fraction and a value past each limit. Say how a refusal fails. Pin every field a step changes.
4. Record each property with `100x verify add` and `100x verify run`. Keep `verify/ledger.tsv` with a level on every row: `exhaustive`, `bounded` or `sampled`.
5. Run `100x verify mutate <id>`. It plants single-edit defects in copies, so the project is untouched, and keeps the first one caught as `verify/red/<id>.txt`. Read every survivor it lists.

Done: every property holds at its ledger level; `100x verify status` shows no stale, broken or unproven row; the output says whether the search was exhaustive. `FAIL guard:pay` means the code and the spec disagree on when a step is allowed. `FAIL live:...` gives the steps into a state the run never leaves.

### game-economy

- Rules as functions of game state and seconds, shared with the simulator, so the numbers cannot drift apart.
- Use real numbers. For a prestige or reset loop, run `PRESTIGE=1` or play the loop with the game's own rules.
- Greedy play for `HOURS`. Fail on NaN or Infinity, a slow first purchase, a first-hour buy waiting over five minutes, a stall past `STALL_MINUTES`, or offline progress unlike the same play time. The `runs` check goes red under three minutes.
- Read the milestone table: a curve with a rising gap, not a cliff or a flat line.
- Seed a late save with `assets/seed-localstorage.js`, then `100x shots` on the phone matrix at 1e15, 1e60 and 1e300. Open every sheet, since hand-formatted counts break first. Check prestige flows and loads with missing or broken fields.
- Show it can fail: run with `TAPS=0` (dead start) or a growth rate of 2 (stall).

Done: simulator checks pass; no late-game finding is broken.

### fresh-data

Per source, run `node assets/fresh-data-check.mjs <url> --field updated_at --max-age-hours 24 --array items`. Show it can fail by pointing it at a test file with old data: it must fail, naming the field and the age.

Try empty, failing, slow, offline and hours-old states. Each needs a clear screen, never an endless spinner, and every state goes in `100x shots`. Check that the page shows when its data was last updated, that time zones are right, and what happens at each source's limits.

Done: fresh data passes; old data fails naming the field and age; every state is on screen.

### assets

1. `node assets/asset-check.mjs <assets folder>` catches empty or corrupt files, over-budget files, duplicate bytes under two names, wrong-size frames and too-small images.
2. View each asset at its used size: `100x shots` the screen that uses it, then open `contact-sheet.png`. Render a grid for art that is off-screen.
3. Judge the set, not each piece, with your own eyes: one style, palette, light direction, detail and loudness. The odd one out is the finding.
4. Read the edges: halos, seams, clipped borders, blurry upscales, sprites off their pivot, clicking loops.
5. Record the license of every asset not made here.

Done: script passes, every asset was seen in use, and the set looks hand-made.

### text

- `100x shots <app> --label words` saves shown strings to `.100x/shots/words/texts.txt`. Reach every state with `--steps` first.
- `100x text lint <that file> --profile ui`. Use `docs`, `article`, `message`, `marketing` or `narrative` for those forms; lint source files only if they are plain prose.
- Read every shown string once as a stranger. Vague labels, padded sentences, generic empty states and errors that blame the user are findings. Check numbers and names against their data.

Done: lint passes at the chosen level and a stranger read finds nothing vague.

### main-flow

Write the flow as `100x shots --steps`, a `shot` per stage, at `--matrix standard`. Add the unhappy path once: invalid input, a refresh mid-flow, the back button.

Done: the flow finishes at phone and desktop sizes, with no console error and no failed step.

### Depth

- `test.budget` decides: `after-polish` (default) runs this stage once; `quick-only` skips it (record `skipped` and say why); `full` adds a `main-flow` check to the kind you picked.
- Sound stays off. `--sound` is the owner's choice only.
- A check that flips between pass and fail is a finding: fix it, or remove it and say which.
- Cannot test here? Say what is missing, mark it `skipped`, and name the nearest check you did run.
