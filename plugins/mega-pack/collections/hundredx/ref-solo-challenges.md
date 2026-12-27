<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Solo run: challenge steps and fixes

## Solo challenge steps and fixes

**Recheck each touched property.** Invalidate stale evidence with `run.py changed PATH`, identify the rule via `run.py cover PATH`, then prove the red check again. For a reviewed text adapter use `local_checks.py mutate --approved RUNNER FIXTURE --replace OLD NEW` and require a green baseline plus a targeted failure for the independent mutation. An invalid probe, missing coverage or surviving variant is not a kill. Restore the real input, run the ordinary check, compare neighbors and record actual results. Never corrupt live data for a control.

Run these after the challenge files in "Solo challenges in files" are in place.

### Where each challenge happens

- Stages 0 to 3: `plan` after checking the brief with `check.py prompt`, then `core`, `build` and `depth`.
- Stage 4, each polish pass: a loop challenge. Stage 5: the red run as usual, then `properties`.
- Stage 6, each round: a round challenge. A fill clock: each round is a loop challenge; its Skeptic lens and last stretch are round challenges with that lens's seat and brief.
- Stage 8: reconcile all owed files and results yourself before `run.py finish SUMMARY`; the journal does not validate challenges.

### Property attack

Run it at stage 5 once the ledger has rows, and in every code and ship round. Try as the adversary: a property only the builder tried to break is a claim. Write what it finds as suspicions.

1. For each row, read the implementation. Try a breaking input or sequence against the real function. A hit is a finding: preserve the failure and fix the code. Never change the promise to get a pass. Only an intentionally changed, approved requirement uses the stale review and amendment path in `hundredx:100x-ref-properties`.
2. Write five unstated obligations: conservation, order, idempotence, bounds and authorization. Register each applicable one using `run.py rule ID KIND PROPERTY LEVEL CHECK PATH...`. For a genuinely excluded proposal use `run.py waive NEW_ID PROPOSED_PROPERTY REASON --approved` only with authority. This records a gap; it cannot erase an active obligation or count as a pass.
3. For each row, read what its model leaves out. Widen one bound or add the missing case, and run again. A pass holding only at the smallest size is level `bounded`, and the row says what is uncovered.
4. Re-run the red check for each property a fix touched. The local replacement for a legacy `100x verify mutate <id>` challenge is `python3 -IB "$runtime/local_checks.py" mutate --approved /absolute/adapter fixture.json --replace MATCH REPLACEMENT` on explicitly reviewed inputs. Read every survivor. A timeout or broken adapter is inconclusive, not a caught defect. For unsupported inputs plant a single defect in a disposable test fixture, require the named failure and restore the fixture.
5. Reconcile `run.py recover` with actual results. Every active rule must have current passing evidence, no unbound rule or uncovered path may remain, and excluded proposals must be reported separately. Never equate an exclusion with a passing check.

### Loop challenge

For a polish pass or fill round, write the loop’s `ask.md`. The old `100x review-call --loop` described a seat and procedure, not a reviewer launch. Record the revision, take the named seat, inspect pictures before the diff, choose a method, write five or more suspicions and run the flow yourself. Record findings, drift and improvement. Repeat a clean look from another seat before `answers.md`.

`judge.md` keeps the loop judge's shape: `Judged by:` with `looking`, `running`, `numbers` or `words` on line 1; `Seat:` on line 2; `## Suspicions`; `## Findings`, one line per finding and per broken suspicion; `Rechecked:` when there are none; and `Drifting: yes|no` and `Better: yes|no` last. `Drifting: yes` or `Better: no` means the next loop starts with the fix.

Judge visual loops from individual screenshots. If you cannot inspect them, record a blocker first, end with `Better: no` and state that no visual review occurred. Give each broken suspicion a severity and a corresponding finding.

### Round challenge

Stage 6, up to `review.rounds`. With 1 or 2 rounds, each is the ship test over everything; with more, code and behaviour, then UI and UX, then the ship test. The owner's `5 rounds of judging` sets the number.

1. Use the verified revision. Commit only authorized changes and stop only your own temporary server if needed.
2. Write the round brief from another seat. Use `control.py review` with the actual previous outcomes for the next lens and budget, not permission to launch. The old `100x review-call` only named the round and lens. Record the real round, seat and self-review in `run.py log NOTE`.
3. Read only the brief, and take its seat. Write `.100x/review/findings.md`: `Seat:` first, then `## Suspicions` with at least eight, the brief's findings format, `What is good`, and `Verdict` (`Ready to ship: yes` or `Ready to ship: no`). Each broken suspicion is also a severity-tagged finding. In a code or ship round with ledger rows, run the whole property attack.
4. Apply rule 8 of "Solo challenges in files" to anything that finds nothing, and add a line starting `Rechecked:`.
5. Only after the written findings, write one checkable decision per finding in `triage.md`. Fix accepted issues, blockers first; rerun the relevant tests and the real product path. Preserve findings after triage.
6. Record the builder’s actual model when known and that this is self-review. Never submit it as independent review. Do not skip an owed round to save time.

Grind requires an independent judge and does not apply. Never start another model or suppress a finding, and never call a missing check green. In the report and final reply say the same model built and judged the work and no other model looked. A solo result is not independent clearance.
