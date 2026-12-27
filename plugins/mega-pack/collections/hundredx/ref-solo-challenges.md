<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Solo run: challenge steps and fixes

## Solo challenge steps and fixes

**Recheck each touched property.** Invalidate stale evidence with `run.py changed PATH`, identify the rule via `run.py cover PATH`, then prove the red check again. For a reviewed text adapter use `local_checks.py mutate --approved RUNNER FIXTURE --replace OLD NEW` and require a green baseline plus a targeted failure for the independent mutation. An invalid probe, missing coverage or surviving variant is not a kill. Restore the real input, run the ordinary check, compare neighbors and record actual results. Never corrupt live data for a control.

Run these after the challenge files in "Solo challenges in files" are in place.

### Where each challenge happens

- Stages 0 to 3: `plan` (after `100x prompt check`), then `core`, `build` and `depth`.
- Stage 4, each polish pass: a loop challenge. Stage 5: the red run as usual, then `properties`.
- Stage 6, each round: a round challenge. A fill clock: each round is a loop challenge; its Skeptic lens and last stretch are round challenges with that lens's seat and brief.
- Stage 8: `100x finish`, which checks all of this.

### Property attack

Run it at stage 5 once the ledger has rows, and in every code and ship round. Try as the adversary: a property only the builder tried to break is a claim. Write what it finds as suspicions.

1. For each row, read the code, not the model. Write an input or steps that break the sentence, and run them against the real function. A hit is a finding: amend the row with `100x verify amend`, or fix the code.
2. Write five things that must always hold and no row states: conservation, order, doing it twice, bounds, who may do it. Add each with `100x verify add`, or waive it with `100x verify waive` and a reason.
3. For each row, read what its model leaves out. Widen one bound or add the missing case, and run again. A pass holding only at the smallest size is level `bounded`, and the row says what is uncovered.
4. Re-run the red check for each property a fix touched. The local replacement for a legacy `100x verify mutate <id>` challenge is `python3 -IB "$runtime/local_checks.py" mutate --approved /absolute/adapter fixture.json --replace MATCH REPLACEMENT` on explicitly reviewed inputs. Read every survivor. A timeout or broken adapter is inconclusive, not a caught defect. For unsupported inputs plant a single defect in a disposable test fixture, require the named failure and restore the fixture.
5. `100x verify status` must say every row holds before the round closes.

### Loop challenge

For a polish pass or fill round. Write `.100x/loops/<name>/ask.md` as the sections "Polish passes" and "Clock, fill and variants" say, then run `100x review-call --loop <name>`. It starts nothing and prints ten fixed steps: commit; sit in the named chair; open the pictures before the diff; name how to judge; write five or more suspicions; run the flow yourself; write findings, `Drifting` and `Better`; do the clean-look recheck; then `answers.md`.

`judge.md` keeps the loop judge's shape: `Judged by:` with `looking`, `running`, `numbers` or `words` on line 1; `Seat:` on line 2; `## Suspicions`; `## Findings`, one line per finding and per broken suspicion; `Rechecked:` when there are none; and `Drifting: yes|no` and `Better: yes|no` last. `Drifting: yes` or `Better: no` means the next loop starts with the fix.

Judge the way that is hardest on the work. A visual loop is judged from single screenshots, never the source. Without image sight, the first finding says so as a blocker, the file ends `Better: no`, and no screen look is claimed; `100x finish` warns, and the report says the screens were not looked at. A broken suspicion here is a severity-tagged finding that `100x finish` counts.

### Round challenge

Stage 6, up to `review.rounds`. With 1 or 2 rounds, each is the ship test over everything; with more, code and behaviour, then UI and UX, then the ship test. The owner's `5 rounds of judging` sets the number.

1. Commit, and stop your dev server so its port is free.
2. `100x brief` opens the round and writes the builder's brief in another chair. `100x review-call` names the round and lens and starts nothing. Then run `100x log review "solo round <n>, seat <who>" "self-review by design, no other model" "this chat"`.
3. Read only the brief, and take its seat. Write `.100x/review/findings.md`: `Seat:` first, then `## Suspicions` with at least eight, the brief's findings format, `What is good`, and `Verdict` (`Ready to ship: yes` or `Ready to ship: no`). Each broken suspicion is also a severity-tagged finding. In a code or ship round with ledger rows, run the whole property attack.
4. Apply rule 8 of "Solo challenges in files" to anything that finds nothing, and add a line starting `Rechecked:`.
5. Only now write `.100x/review/triage.md`: one line per finding, with a checkable reason. Fix what you accepted, blockers first, run again, and commit.
6. `100x triage` closes the round and says what is next. Check each accepted finding by running the product, not your commit message.
7. After the first round, run `100x run set review '{"status":"reviewed","model":"<the model of this chat, as your app names it>"}'`. The model is this chat's own, never one from the settings.

`100x-grind` does not apply: it needs a fresh judge to say yes, which this model cannot be.

### Never

- Start another model: the Task tool, `100x helper`, `100x review-run`, `100x night`, `claude -p`, `codex exec`, `cursor-agent` or a browser subagent. The first three refuse in a solo run, and `100x finish` refuses a helper row or judge command. Swap any other judge, backup, fallback, helper, child or subagent step for a challenge.
- Take the solo flag off, or set a clock at the end to make UNREVIEWED look allowed. `100x finish` refuses a clock not set when the run began.
- Change `findings.md` after triage to remove a finding you dislike.
- Write "Ready to ship: yes" without the check in rule 9.
- Skip a look to save time. A short clock shortens the run through the owner's number phrases or wrap up, and `100x finish` refuses a run with a missing round.

### What the owner reads

`100x finish` records the run as solo, judged by the builder. The registry and morning page list it as `(solo)`. The report says `Review (<model>, the same model that built it. A solo run, so no other model looked)`. The card's trust line says "A solo run: the model that built it judged it and no other model looked", in amber, never green. Say so in your own final line.
