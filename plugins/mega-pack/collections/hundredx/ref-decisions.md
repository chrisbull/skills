<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# The decisions log

## The decisions log

**Log a choice when someone could reasonably have chosen differently.** Routine edits belong in Git. A pivot, a cut, a deferred finding or a decision to use a substitute needs a row. Tell the owner what changed, what you did not choose, why and what remains open. A note in `run.py log NOTE` is not a structured decision.

### Reading an existing log

The original `.100x/decisions.tsv` was append-only. The writer added the timestamp to five fields: `100x log <phase> "<decision>" "<why>" "<evidence>" "<result>"`. Keep the actual phase. Evidence must start with `measured. ` for an observation, `inferred. ` for a conclusion with its basis or `guess. ` for a stated gap. Result is `keep`, `revert`, `open`, `done` or a number. `open` means unresolved, not approved.

These are historical record examples, not commands to run. The first assumes the owner supplied the setup facts and the demo choice. The second needs a real measurement in place of the placeholder.

```text
100x log ops "Use demo prices" "Live pricing is unavailable" "inferred. Owner reports the setup example requires a pricing key and the local configuration is absent" "open"
100x log pivot "Replace the dashboard with a static page" "The simpler page meets the loading budget" "measured. <observed load times under the same conditions>" "keep"
```

Never read a secret file. A setup example alone cannot establish what is configured. If the only fact is a missing approval, say that instead. For the first example the owner needs to know: “The demo uses sample prices. Live pricing is still untested.”

### Record the actual decision locally

From the approved private job directory, set `HX` to the physical `toolkit/hundredx` directory. Use `receipts.py decision STAGE CHOICE ALTERNATE RATIONALE CHANGE EVIDENCE RESULT`. Preserve the real alternative and change separately. The equivalent of the first row, **only if those facts and that alternative apply**, is:

```sh
python3 -IB "$HX/receipts.py" decision ops 'Use demo prices' 'Wait for live pricing' 'Live pricing is unavailable' 'Selected local sample prices' 'inferred. Owner reports the setup example requires a pricing key and the local configuration is absent' open
```

The bundled `100x log` accepts the same five positional fields **plus** the alternative and the change. Supply real, reviewed one-line values. This example requires a measured comparison; a missing observation is not a measured result.

```sh
python3 -IB "$HX/100x.py" log pivot 'Use a static dashboard' 'First view needs no interaction' "measured. $comparison" keep --alternate 'Retain hydration' --change 'Removed the client bootstrap'
```

Before recording a row, choose one evidence prefix (`measured.`, `inferred.`, `guess.`) and one result (`keep`, `revert`, `open`, `done` or a number). Only log decisions a reasonable person could have taken differently. Keep the routine patch in Git. Do not import invented evidence or private fields. `receipts.py status` counts accepted rows; `open_rows` counts historical entries, not current blockers. Review `receipts.py report` privately to reconcile later decisions. These are operator records, not authenticated evidence. For measured polish counts only, see `--screens PASS BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER` in `toolkit/hundredx/RECEIPTS.md`. A decision alone cannot complete a screen pass.

**Close once, after the real finish succeeds.** In an old run the final `done` row followed `100x finish`. Locally, after `run.py finish SUMMARY` succeeds, confirm `finished` with `run.py status`, then record the actual closing choice with stage `done` and result `done`. `receipts.py` does not verify the journal. If interrupted, reconcile both statuses and write only a missing closing row. Never repeat finish, and never seal the log just because a prior stage recorded a `done` result.

For a journal that is verified closed and a decision log not yet sealed, use the actual saved finish evidence for the last row. Check `log status` for closure first. The example assumes the alternative really was leaving this run open.

```sh
python3 -IB "$HX/100x.py" log done "$verdict" 'Run closed' "measured. $finish_evidence" done --alternate 'Leave this run open' --change 'Closed the verified journal'
```
