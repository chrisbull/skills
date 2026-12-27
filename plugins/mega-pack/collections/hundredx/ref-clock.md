<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Clock, fill and variants

## Clock, fill and variants

**Keep or revert is a measurement decision.** A working build alone is not evidence that a change helped. Compare the same fixture, environment and metric against the best revision. A loss, tie or inconclusive result cannot replace the best. Return to the verified state without discarding anyone else’s work, log “tried, no gain” with both measurements or the missing evidence, then spend remaining time on a different improvement within scope. A losing round does not end the clock.

**Account for early termination.** Before a fill round compare the best verified revision with the candidate on the same evidence. Never retain a change whose benefit cannot be demonstrated. While useful time remains, try a different lens; never invent work to consume time. If the owner stops the run or an actual blocker ends it early, record the reason and timestamp with `run.py log NOTE`, stop dispatch, reconcile workers and cancel only confirmed owned reminders. For a live clock, `python3 -IB "$HX/control.py" clock stop owner-stop` seals the local budget. Use `blocked` or `safety` instead of `owner-stop` for those actual reasons. Check the `stopped` receipt, zero remaining review budget and reminder status. Only the matching host can cancel an active job. The stop does not close an overnight queue or the build journal.

### Fill: use all the time

Use `toolkit/hundredx/CONTROL.md`. A deadline means finish **by** a time; an explicit duration such as “work for ten hours” asks for the full useful interval. Resolve a timezone-aware deadline, recording the owner’s words and the start. In the approved run directory set it once: `python3 -IB "$HX/control.py" clock set fill DEADLINE` or `normal` for a deadline alone. `control.py clock` reports remaining seconds and reserves, not a timer. An ordinary run wraps up for its last fifth. A fill run without a working version also wraps up then. With a confirmed working version, protect at least five minutes for wrap-up. Stop at expiry. No automatic scheduling, resetting, spending or extending.

Get a working version through stage 7 first. Preserve the exact verified revision as best (`100x/best` in existing records). Never move a tag by force. Keep a new change separate until it wins on measured evidence.

#### A round (45 to 90 minutes, one lens)

1. Take the first unused lens; `round-N` is the logged round count plus one. Check remaining time before starting.
2. Measure before, change one kind of thing and repeat the same test, screenshot or measurement.
3. Better: record the verified commit as best. Same or worse: return to the previous best using the approved isolated work area, set aside only your own unsuccessful change and record “tried, no gain”. Do not reset a shared tree, keep an unproved change or add features the owner never requested.
4. Write `loops/round-N/ask.md` with lens, moment, rules, scope, exclusions, run steps, main flow and before/after numbers. Request a fresh authorized critique through the host. `control.py review --working` with prior outcomes checks the standard round budget, not permission. For a loop reserve the full independent review window. Address blockers and majors, answer every finding in `answers.md`, and on “Drifting: yes” go back to the best verified revision. Solo: written challenges, no helper.
5. `run.py log NOTE` with round, lens, change or reason for none, numbers and decision. Update `Next:`. Log empty rounds too. No findings in one lens does not end the run.
6. At a real boundary use `control.py handoff check COMMIT STAGE ROWS [USED]`. Never estimate usage; omit it when unknown. On a pending handoff follow `hundredx:100x-ref-handoff`, disarm the owned watchdog and stop.

#### Lenses

With a screen, the ten lenses are:

- **Fresh eyes:** screenshots on every size and state (offline `shots.mjs` or an authorized live driver), judged as a stranger with ten seconds.
- **Break it:** empty, huge, rapid taps, reload halfway, offline, keyboard only, large text.
- **Must not break:** five new cases in "Must-not-break kinds".
- **Skeptic:** plan one more authorized round with `control.py config set review.rounds N` before the review series; the last is the ship test.
- **The moment:** make the signature moment 10 percent better, or build a rival branch and keep the better.
- **Weight and speed:** load time, size, jank, a 20-minute memory soak.
- **Everyone:** contrast, focus, reduced motion, screen-reader names, touch size.
- **Words:** check the actual copy in context and use the project’s approved linter if available.
- **Cut:** remove what does not earn its place.
- **First five minutes:** run the owner's try-first steps from a clean checkout.

With no screen the same ten apply, each ending in a measurement: a quickstart in an empty folder, bad flags, a read-only folder, the start time, an install. A lens with no findings is logged with what was checked, then the next lens starts. After lens ten, lap two has a harder bar: more sizes, a longer soak, odder data.

#### Last stretch

Before the reserve, stop new rounds. Recheck any changes made after review, then verify the final matrix and must-not-break on the best revision in a clean checkout. Close with `run.py finish SUMMARY` once the staged evidence is complete. Record actual rounds, hours and any early-stop reason. Never sleep to use time, extend the deadline or treat a clock reading as proof of work.

### Variants

For N versions compare N genuinely different mechanics, worlds, layouts or tones, not palette swaps. Assign each an explicit direction from `hundredx:100x-ref-looks` and put one line per direction under Assumptions. Give each an approved separate work area, port and `run.py init GOAL` journal. Never overwrite a previous project. Solo is always sequential. Even if `variants.parallel` is true, prefer sequential unless the owner actually asked for parallel. The parallel path has not been tested end to end. For authorized parallel work verify limits with `control.py helpers CEILING`, check the overnight target against host inventory and give each worker one folder, brief and direction, with no further delegation.

1. Run the core stage for every direction first. Prioritize survivors by measured core score; break ties by owner preference. Run stages 2–8 for survivors. One polish pass can keep comparisons cheap when agreed.
2. If a direction is a dud after the allowed dud-polish passes, **skip depth, must-not-break and independent review**, recording skipped or unreviewed and reasons. Still finish its evaluation: verdict `dud`, core evidence, likeliest single fix, actual hero and matrix of the failed core. Do not fake passes or call a blocked build journal finished. Report it separately.
3. Show all directions in the comparison, including duds. Name the look or mechanic and measured outcome for each; choose the verified best, not a hidden composite.

For a second lap increase difficulty with more sizes, longer soaks or unusual data. For no-screen projects use an empty-folder quickstart, bad flags, huge input, interrupted writes in fixtures, missing files, offline use, read-only folders, time, memory and install size. Check help and errors without color, test the first ten seconds of the demo, cut unused options and try the clean-checkout path again. Record new ideas as next asks, not work.
