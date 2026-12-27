<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Must-not-break check

## Must-not-break check

**Evidence before status.** Use the private run’s `hx stage must-not-break EVIDENCE NEXT RISKS` only at the matching boundary with all required proof. For a decision use `hx log must-not-break CHOICE WHY 'measured. observed result' RESULT --alternate ALT --change CHANGE` once. Record pass, fail or skipped and why separately from the decision outcome. A skipped check is a gap, not a pass. Never write a legacy state array too.

Set `HX` to the trusted absolute `toolkit/hundredx` directory and define `hx() { python3 -IB "$HX/100x.py" "$@"; }` for these examples. Substitute real observations; never run a launcher from PATH.

**Close the evidence loop.** Before editing, check `run.py cover PATH` and register missing rules via `hundredx:100x-ref-properties`. After each edit record `run.py changed PATH`. Review stale rules with `run.py sync ID REVIEW`, then execute the actual check. Neither coverage nor a review note proves a pass. For each rule preserve the first failure, repair, repeat the same check and record `run.py verify RULE fail|pass EVIDENCE PASSED TOTAL` with actual counts. For example, two failures in twenty means `fail` and `18 20`. Omit counts for qualitative evidence. Use `run.py verify RULE skipped REASON` for an unavailable check. This blocks advancement and needs fresh red/green evidence. Record the exact remaining risk. Compare `run.py status` with the affected files and real results before `run.py stage must-not-break EVIDENCE`. No green summary with uncovered files, stale or unbound checks.

At stage 5, or on request, choose the one failure that would make the owner stop using the product. Retain evidence of a seeded failure, a passing recheck and the real output. Use `toolkit/hundredx/USAGE.md`; no original controller is required. In a legacy report the equivalent fields are `.100x/must-not-break/` and `run.json` → `mustNotBreak`.

### Step 1. Name the one thing

Write one sentence in the brief: “If X is wrong, the owner stops using it.” Pick one kind, two at most, and read `hundredx:100x-ref-kinds` before running it. For numbers, binary floats for money are the first finding. Use integer minor units or decimal money. Move rounding out of screen code into a pure input-only function before writing the check.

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
| `screen-sizes` | interactive apps, games and canvas | use `shots.mjs` all-rotate on each reviewed offline state, plus authorized host interaction tests for a live app | 0 broken elements; every weak line fixed or explained |
| `numbers` | money, scores, tax, units, contracts | project tests importing the actual pure functions | a hand-worked planted case fails; a clean case passes |
| `properties` | workflows, permissions, state machines, parsers | six plain statements; `check.py model` on exported transitions, `local_checks.py mutate` on reviewed fixtures | planted defects detected; report exhaustive, bounded or sampled |
| `game-economy` | idle and incremental games | drive the actual rules with a deterministic clock and a synthetic late save | gaps rise gradually, no stalls or numeric errors |
| `fresh-data` | fetched or saved data | `check.py fresh --array items --field updated_at --max-age-hours 24 < snapshot.json`, plus empty/error/offline screens | old data fails with field and age |
| `assets` | art, sound or models | `runtime/studio.py assets` on supported images and fonts, project decoders for integrity and unsupported formats, inspect every asset in use | no empty, corrupt, over-budget, duplicate or mismatched assets |
| `text` | interfaces and documentation | collect strings from every state and read as a stranger | no ambiguous labels or unactionable errors |
| `main-flow` | nothing else fits | use the authorized host driver at phone and desktop sizes, capturing each stage, failure and recovery | no failed step or console error |

A check that flips between pass and fail is a finding. Repair it or replace it with a reliable equivalent and record why. Never remove coverage to obtain a pass.

Use the agreed budget: `after-polish` by default; `quick-only` records skipped checks and why, never a pass; `full` adds the main flow. Keep sound off.

### Steps 2 to 5

- **Write** the check in the project’s test folder. Move screen-code rules into input-only functions first. Exercise the actual functions, not a duplicate implementation. There is no external template requirement.
- **Save** the exact command, output, revision and exit status for each run. Keep failures separate from passes. Use a private evidence directory; never overwrite earlier results. For each important state use the all-rotate matrix and inspect individual captures. Legacy reports call this `100x shots <url> --label must-not-break --matrix all-rotate --resize-test` with `--steps`. A layout computed only at load breaks on rotation. Use an actual live resize and check the reflow, not just the static landscape size. For screen-size checks make and view `contact-sheet.png` as well as the individual images; follow `hundredx:100x-ref-kinds`.
- **Break it** in a disposable reviewed fixture: plant one real defect, require failure naming it, then undo. Green on the broken input means the check does not test the project. Use the approved `runtime/local_checks.py mutate` adapter for in-memory single edits; examine all survivors and reject invalid runs.
- **Fix** the app, not the check. Never loosen a limit, drop a case or widen a range. Keep numbers before and after.
- **Record** the actual outcome once per rule with `run.py verify`. Put the type, reason, safe command reference and summary in the evidence. Inspect `run.py recover`: compare the original observations, latest evidence and current rule status. A previous green observation is not current if the rule went stale. Always put counts **and totals in the summary**, e.g. “2 failures of 20 examples”. For existing compatible reports the two fields correspond to `100x log must-not-break` and `100x run push mustNotBreak` with status `pass`, `fail` (exact failure) or `skipped` (reason). Never mark a skip green.

**Example: register the money check before editing.** In the existing private build journal, inspect `hx verify status` and `hx verify cover checkout.py` for the actual affected path. `NO RULE` means coverage is missing. Only for a new, uncovered rule, adapt the following to the real property, reviewed check and exact project-relative files. `--command` is a label; it runs nothing.

```sh
python3 -IB "$HX/100x.py" verify add tax --kind numbers --property 'Round tax once to minor units' \
  --level bounded --command 'Checkout tax examples' --covers checkout.py
python3 -IB "$HX/100x.py" verify cover checkout.py
```

Confirm `tax` is among the returned rules. After edits record each changed path using `hx verify changed checkout.py` with the actual path. For a previously passing rule now marked `stale`, compare the current implementation and tests with the promise. Only if the promise still applies, record the actual review, for example:

```sh
python3 -IB "$HX/100x.py" verify sync tax --note 'Checkout still calls the single tax function; the rounding rule is unchanged'
```

Sync leaves the result stale until a real recheck. Do not sync a new or skipped rule. If the obligation itself changed, preserve the old record and follow the approved amendment process in `hundredx:100x-ref-properties`.

**Prove the detector can fail.** Suppose the actual rule is 5% tax rounded half up once to whole cents. For a 249-cent subtotal, 12.45 cents rounds to 12. In a disposable copy of the real function, introduce a first rounding to tenths: 12.45 → 12.5 → 13. Repeat at 449 cents (22.45 → 22.5 → 23 instead of 22). Require the test to fail naming the subtotal and expected and actual tax. If it stays green, stop: the check missed the defect. Trace which function and cases ran, fix the check and repeat the control. Restore the fixture, confirm only the intended change was undone and rerun the same cases.

**Record two different facts.** The legacy `100x run push mustNotBreak` stored status (`pass`, `fail` or `skipped`); use `verify run` for that. `100x log must-not-break` stored the decision; use `log must-not-break` for that. For the registered `tax` rule, only if these are the real results:

```sh
python3 -IB "$HX/100x.py" verify run tax --reported fail --evidence 'Double rounding: 249: 13 instead of 12; 449: 23 instead of 22; 2 of 20 failed' --counts 18 20
# Restore the fixture and retest the actual implementation first.
python3 -IB "$HX/100x.py" verify run tax --reported pass --evidence 'All 20 of 20 checkout totals match hand-worked minor units' --counts 20 20
python3 -IB "$HX/100x.py" log must-not-break 'Round once in the tax function' 'Two rounding sites disagreed' 'measured. Tax probe: 18/20 with defect, 20/20 restored' keep --alternate 'Round again in checkout' --change 'Removed duplicate rounding'
python3 -IB "$HX/100x.py" verify status
```

**Unavailable instead?** Use only the actual reason, without invented counts:

```sh
python3 -IB "$HX/100x.py" verify run tax --reported skipped --evidence 'No approved checkout fixture; amount accuracy unverified'
```

Report “Skipped: checkout totals are unverified.” After a skip, a direct pass is refused: re-establish the failing control, then rerun the restored check. A successful write can still record a failure. In `verify status`, compare the history in `observations.tax` with the latest `evidence.tax` and `reported_checks.tax`. Require a current pass, matching totals and no uncovered paths. Check the tested revision against the saved test output separately; the journal does not inspect Git. Neither a `keep` decision nor `verify sync` makes the check green.

## Must-not-break kinds

**Canvas or a report of cropping on rotation → screen-sizes.** For each important state, in a fresh private folder, review the self-contained page, interaction steps and dependencies. For the bundled **100x shots** interface (HX = absolute toolkit/hundredx; PW = approved Playwright package), capture `MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots page.html --label must-not-break --matrix all-rotate --resize-test --steps steps.json --playwright "$PW"`. Keep the same session across resizes. Before counting a pass, prove the expected state was reached and content, controls and hit targets stayed visible and usable after rotation. A page screenshot can hide clipping inside a canvas: compare painted board bounds to the visible rectangle and actually play on the resized board. The native batch supplies individual PNGs and `shots.json`. Use the index procedure below to make the missing sheet. Require zero broken, every weak item decided and both sheet and originals viewed.

**Rotation is a transition.** A layout measured once at load can pass two independent viewport screenshots yet keep portrait offsets after rotation. Catch this with `--resize-test`: end `steps.json` with `["fits","board"]` for an untransformed, full-view `<canvas id="board">` on a standards-mode page. A portrait canvas still 844 CSS px high after rotating to 844×390 fails at `rotated` even if its wrapper hides the overflow. Recalculate layout on resize, redraw and recheck the same state. The fit check measures box geometry, not incorrect offsets painted inside an otherwise correct box. For reviewed self-contained pages run `MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" page.html all-rotate --steps steps.json` with a checked action list. Compare the no-reload rotated capture with direct landscape and recheck the trailing assertions. For other apps rotate the real host without resetting state. View the index sheet and inspect every individual capture at native size. Zero broken, every weak item decided, and evidence for the actual state are all required.

### screen-sizes

Choose `screen-sizes` whenever the product uses a canvas. Preview the intended coverage without launching a browser:

```sh
python3 -IB "$HX/100x.py" shots --plan --label must-not-break --matrix all-rotate --resize-test
```

Check `rotate: true` and both `390x844` and `844x390` in `sizes`. These are **planned** sizes, not results. The operator accepts `--resize-test` only with `all-rotate`; the direct Node command already includes that test in `all-rotate`.

Use a fresh private evidence folder per state. Pilot the actions first (`hundredx:100x-ref-shots`). After the full capture, check the `shots.json` receipts against the plan:

- Expect 15 fresh-load final images and one live rotation per completed run. Named checkpoints add images for the fresh loads, not extra rotations. End the plan in the actual state you need to rotate; a checkpoint alone will not restore it.
- Compare `shot-390x844.png` before rotation, `shot-rotated.png` after the live resize and `shot-844x390.png` from a fresh landscape load. In step replay, `recheckedOnly: true` on the rotated receipt means the trailing assertions ran without repeating clicks.
- Check the same board position, score, bottom row and controls. Match the painted corners against the playable area; an intact outer canvas can still contain a cropped board. Verify the same edge move works before and after the resize.

`--steps` supports button clicks and DOM assertions, not arbitrary taps inside a canvas. For live apps and canvas input use the authorized host driver to replay each important state. Try a target near the edge before and after rotating; verify which object moved or was selected. Matching dimensions cannot prove that pointer coordinates or drawing scale updated. If the interaction cannot be tested, record the gap. Fix:

- No viewport meta (`width=device-width, initial-scale=1`): 980 px layout, `zoomedOut`.
- Fixed pixel sizes: prefer `min()`, `clamp()`, container units, `aspect-ratio`.
- `100vh`: use `100dvh` or `100svh`.
- Notches: `viewport-fit=cover` and `env(safe-area-inset-*)` on fixed bars and edge controls.
- Canvas: backing store = CSS size times device pixel ratio; redraw on resize and rotation; scale pointers the same way.
- Fixed-ratio games: one scale factor letterboxes the whole scene.
- Phone text under 12 px; tap targets under 44 px.
- Headers or footers that eat a landscape phone (844x390).
- Big numbers (1.234e45, long currency): compact notation; test the longest value.
- Layout computed only at load: the no-reload rotation (the old `--resize-test`) exposes stale sizes. Verify canvas pixels and pointer coordinates, not just overflow.

Plant a real fixed-width defect in a disposable fixture, require a failure naming it, then undo. Zero document overflow alone is not a pass.

### Make and inspect the rotation index

`shots` supplies individual PNGs, not a sheet. In one private `all-rotate` output directory, match all 16 final images to `shots.json` and inspect each original at full size first. Keep named checkpoints separate. Use only the reviewed, regular PNGs from this run. If a trusted local FFmpeg with `xstack` grid support is already available, set `FFMPEG` to its approved absolute executable path. This Bash example makes a new offline 4×4 index without globbing or overwriting. Run separately per state:

```bash
(
  set -eu
  frames=(
    shot-390x844.png shot-rotated.png shot-844x390.png shot-280x653.png
    shot-320x568.png shot-360x640.png shot-430x932.png shot-640x360.png
    shot-768x1024.png shot-1024x768.png shot-1280x720.png shot-1366x768.png
    shot-1440x900.png shot-1920x1080.png shot-2560x1440.png shot-3440x1440.png
  )
  [[ $FFMPEG == /* && -x $FFMPEG && ! -e contact-sheet.png && ! -L contact-sheet.png ]] || exit 1
  inputs=(); graph=''; tiles=''
  for i in "${!frames[@]}"; do
    f=${frames[i]}
    [[ -f $f && ! -L $f && -s $f ]] || exit 1
    inputs+=(-protocol_whitelist file -threads 1 -f image2pipe -c:v png -i "$f")
    graph+="[${i}:v]scale=320:320:force_original_aspect_ratio=decrease,pad=320:320:(ow-iw)/2:(oh-ih)/2,setsar=1,format=rgb24[t$i];"
    tiles+="[t$i]"
  done
  "$FFMPEG" -nostdin -n -v error -filter_complex_threads 1 "${inputs[@]}" \
    -filter_complex "${graph}${tiles}xstack=inputs=16:grid=4x4[sheet]" -map '[sheet]' \
    -frames:v 1 -threads 1 -c:v png -f image2pipe contact-sheet.png
)
```

If that tool is unavailable, use an already approved offline image editor: create a 1280×1280 canvas, place the same images left to right in four rows, fit each inside its 320×320 cell without stretching or cropping and export a fresh `contact-sheet.png`. Do not install tools. If neither method works, a file is missing or the sheet cannot be viewed, report the missing evidence and leave the gate open.

**Done means zero broken, every weak line decided, and both `contact-sheet.png` and every original viewed.** Open the sheet and verify the order against the list. The first three cells are portrait, live rotation and fresh landscape. Reopen any suspect original at native size; a thumbnail can hide clipped pixels. Inspect named checkpoints too. A successful conversion does not prove playability. Example after checking: “Game in play: 16 originals and contact-sheet.png viewed. Zero broken. One weak score label enlarged and rechecked. Edge move and bottom row stayed playable.”

### numbers

Use the project’s real functions and verify independent, hand-calculated expected results before testing broad ranges.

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
2. Export actual transitions from the project functions, with explicit guards, postconditions and failed states. Use `python3 -IB "$HX/check.py" model < states.json` for reachable states, deadlocks and optional `progress` obligations. It cannot infer omitted transitions, validate source guards or assume fairness for you.
3. Try zero, a negative, a fraction and a value past each limit. Say how a refusal fails. Pin every field a step changes.
4. Register each rule with `run.py rule ID KIND PROPERTY LEVEL CHECK PATH...`. Label exhaustive, bounded or sampled, and name limits. Execute the approved project tests separately; `run.py` never executes ledger text.
5. Use `runtime/local_checks.py mutate` with a reviewed fixture to plant single edits in memory. Record the actual failures and inspect survivors. Never count an invalid candidate or a timeout as detection.

Done: no failed, stale, untested or uncovered property. Recheck the real revision. Report the actual search level. Explain guard mismatches and any terminal or cyclic path that misses its progress goal.

### game-economy

- Rules as functions of game state and seconds, shared with the simulator, so the numbers cannot drift apart.
- Use real numbers. For a prestige or reset loop, run `PRESTIGE=1` or play the loop with the game's own rules.
- Greedy play for `HOURS`. Fail on NaN or Infinity, a slow first purchase, a first-hour buy waiting over five minutes, a stall past `STALL_MINUTES`, or offline progress unlike the same play time. The `runs` check goes red under three minutes.
- Read the milestone table: a curve with a rising gap, not a cliff or a flat line.
- Seed an isolated test profile with a synthetic late save through the project’s test driver. Check phone layouts at 1e15, 1e60 and 1e300, prestige, missing fields and damaged saves. Inspect each screenshot for truncated counts.
- Show it can fail: run with `TAPS=0` (dead start) or a growth rate of 2 (stall).

Done: simulator checks pass; no late-game finding is broken.

### fresh-data

For each authorized local JSON snapshot, run `python3 -IB "$HX/check.py" fresh --field updated_at --max-age-hours 24 --array items < snapshot.json`. An old fixture must fail naming the field and age. Check the source and acquisition time separately; this tool performs no requests.

Try empty, failing, slow, offline and hours-old states. Each needs a clear screen, never an endless spinner, and capture every state using the reviewed fixture or approved live driver. Check that the page shows when its data was last updated, that time zones are right, and what happens at each source's limits.

Done: fresh data passes; old data fails naming the field and age; every state is on screen.

### assets

1. `python3 -IB "$runtime/studio.py" assets icon.png body.woff2` checks local supported headers, sizes and dimensions. Compare actual dimensions and byte totals with budgets, check duplicate content and fully decode each file with trusted local tools. A readable header is not a decode.
2. View each asset at its actual displayed size. Inspect individual screenshots and a grid of items normally off-screen.
3. Judge the set, not each piece, with your own eyes: one style, palette, light direction, detail and loudness. The odd one out is the finding.
4. Read the edges: halos, seams, clipped borders, blurry upscales, sprites off their pivot, clicking loops.
5. Record the license of every asset not made here.

Done: script passes, every asset was seen in use, and the set looks hand-made.

### text

- Exercise every state, collect the actual visible strings and match each to its context. No automatic extraction is assumed.
- Use the bundled writing workflow and the project’s approved linter if present. Distinguish UI, documentation, article, message, marketing and narrative. Lint only plain prose as prose.
- Read every shown string once as a stranger. Vague labels, padded sentences, generic empty states and errors that blame the user are findings. Check numbers and names against their data.

Done: actual copy checked in context, any available lint passes, and a stranger read finds nothing vague. Identify any omitted check.

### main-flow

Use the approved host driver for a staged walkthrough on phone, tablet and desktop, with a capture per stage. Include invalid input, a refresh mid-flow and the back button. The offline screenshot tool only clicks supported fixture buttons; it is not a live application driver.

Done: the flow finishes at phone and desktop sizes, with no console error and no failed step.

### Depth

- `test.budget` decides: `after-polish` (default) runs this stage once; `quick-only` skips it (record `skipped` and say why); `full` adds a `main-flow` check to the kind you picked.
- Sound stays off. `--sound` is the owner's choice only.
- A check that flips between pass and fail is a finding: fix it, or remove it and say which.
- Cannot test here? Say what is missing, mark it `skipped`, and name the nearest check you did run.
