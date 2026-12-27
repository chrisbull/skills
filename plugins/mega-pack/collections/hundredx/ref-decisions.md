<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# The decisions log

## The decisions log

**When someone could reasonably have chosen differently, write one row at the decision point.** Routine edits belong in Git. A phase such as `ops` or `pivot` says when; a result such as `open` or `keep` says what happened. Start evidence with `measured.` for observations, `inferred.` for a conclusion with its basis or `guess.` for uncertainty. Results are `keep`, `revert`, `open`, `done` or a number. Close the log with a `done` row only after a successful finish. A pivot, a cut, a deferred finding or a decision to use a substitute needs a row. Tell the owner what changed, what you did not choose, why and what remains open. A note in `run.py log NOTE` is not a structured decision.

### Reading an existing log

The original `.100x/decisions.tsv` was append-only. The writer added the timestamp to five fields: `100x log <phase> "<decision>" "<why>" "<evidence>" "<result>"`. Keep the actual phase. `open` means unresolved, not approved.

These are historical record examples, not commands to run. The first assumes the owner supplied the setup facts and the demo choice. The second needs a real measurement in place of the placeholder.

```text
100x log ops "Use demo prices" "Live pricing is unavailable" "inferred. Owner reports the setup example requires a pricing key and the local configuration is absent" "open"
100x log pivot "Replace the dashboard with a static page" "The simpler page meets the loading budget" "measured. <observed load times under the same conditions>" "keep"
```

Never read a secret file. A setup example alone cannot establish what is configured. If the only fact is a missing approval, say that instead. For the first example the owner needs to know: “The demo uses sample prices. Live pricing is still untested.”

### Record the actual decision locally

From the approved private job directory, set `HX` to the physical `toolkit/hundredx` directory. Use one recorder: the operator below or its native equivalent `receipts.py decision STAGE CHOICE ALTERNATE RATIONALE CHANGE EVIDENCE RESULT`, not both. Preserve the real alternative and change separately. The equivalent of the first row, **only if those facts and that alternative apply**, is:

```sh
python3 -IB "$HX/receipts.py" decision ops 'Use demo prices' 'Wait for live pricing' 'Live pricing is unavailable' 'Selected local sample prices' 'inferred. Owner reports the setup example requires a pricing key and the local configuration is absent' open
```

**A demo key is not sample prices.** If the owner supplied the setup facts and you actually chose a demo key, record that choice instead. Never put the value, a file dump or a configuration path in a receipt. A missing local file does not rule out a host setting. The inference is that live pricing remains unverified, not that the account has no key. For example:

```sh
python3 -IB "$HX/receipts.py" decision ops 'Use a demo pricing key' 'Wait for confirmed live pricing' 'Keep the demo separate from live charges' 'Selected demo mode; live pricing untested' 'inferred. Owner reports PRICING_KEY in the setup example and no local configuration; host setup unknown' open
```

Record **one** of these choices, not all the examples. If the key is only proposed, say so instead of claiming a change. `open` preserves the unresolved live check; it authorizes no service call. Use `measured. ` only for something you observed, `inferred. ` for a conclusion with a basis, or `guess. ` for uncertainty.

Alternatively, to record the actual choice of a demo pricing fixture through the operator, adapt this row to the facts. Keep keys and configuration files private; the example relies on the owner's report, not inspecting their environment.

```sh
python3 -IB "$HX/100x.py" log ops 'Use demo pricing' 'No live pricing key available' \
  'inferred. Owner reports PRICING_KEY is required and local configuration is absent' open \
  --alternate 'Wait for live pricing' --change 'Selected a labelled fixture; live pricing untested'
```

The bundled `100x log` accepts the same five positional fields **plus** the alternative and the change. Use distinct choices and reviewed, unpadded single lines (1–512 characters each). The evidence prefix includes a period **and a space** before its basis. For a numeric result use a plain decimal, e.g. `-0.25`, not `-25%` or a unit; put units in the evidence.

**After a write or an uncertain retry**, inspect the private record in the same directory:

```sh
python3 -IB "$HX/100x.py" log status
python3 -IB "$HX/100x.py" log report
```

Match the `decision` event’s stage, choice, alternate, rationale, change, evidence and result. If it is already present, do not resubmit it; a case-only duplicate is refused. If absent, correct only the rejected fields before retrying. An unreadable record is a blocker, not an empty log. `decision_rows` counts accepted choices, not every event. A later resolution is a new decision, not an edit to the earlier `open` row.

**Example resolution.** Suppose the overnight choice to inspect the existing gallery was `open`. After the owner actually confirms the scope, keep that original guess and append the changed decision:

```sh
python3 -IB "$HX/100x.py" log frame 'Keep the existing report gallery' 'Owner confirmed the intended scope' \
  'measured. Owner confirmed the report page, not a separate photo app' keep \
  --alternate 'Build a separate app' --change 'Resolved the earlier gallery assumption'
```

A two-row report now shows `open` then `keep`; `open_rows` is still 1. State the resolution in words. Do not close the entire run or duplicate the first row to clear the count.

**A pivot needs its own basis.** This example requires a measured comparison; a missing observation is not a measured result.

```sh
python3 -IB "$HX/100x.py" log pivot 'Use a static dashboard' 'First view needs no interaction' "measured. $comparison" keep --alternate 'Retain hydration' --change 'Removed the client bootstrap'
```

For a framework-to-static pivot, `$comparison` might say “First render on the same phone and network, median of five loads: Next.js 2.1 s, plain HTML 0.8 s”. Supply the real timings, not those samples. Do not import invented evidence or private fields. `receipts.py status` counts accepted rows; `open_rows` counts historical entries, not current blockers. Review `receipts.py report` privately to reconcile later decisions. These are operator records, not authenticated evidence. For measured polish counts only, see `--screens PASS BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER` in `toolkit/hundredx/RECEIPTS.md`. A decision alone cannot complete a screen pass.

**Close once, after the real finish succeeds.** In an old run the final `done` row followed `100x finish`. Locally, after `run.py finish SUMMARY` succeeds, confirm `finished` with `run.py status`, then record the actual closing choice with stage `done` and result `done`. `receipts.py` does not verify the journal. If interrupted, reconcile both statuses and write only a missing closing row. Never repeat finish, and never seal the log just because a prior stage recorded a `done` result.

**Recovery check for the dashboard pivot.** In that run directory, check the saved journal and its summary before considering `done`:

```sh
python3 -IB "$HX/run.py" recover
python3 -IB "$HX/100x.py" finish --show
```

The second command only prints a saved summary. A refusal or a `next` other than `finished` means **do not seal**. A `pivot` row with result `keep` records a choice, not a finish. If the journal is closed, compare the printed summary with `finish_summary` and the actual deliverable. Use `log report` above to check the measured pivot and whether a final `done` event already exists. A sealed log with an unfinished journal is a conflict: preserve both, report it and stop. The two recorders cannot enforce this ordering for you.

For a journal that is verified closed and a decision log not yet sealed, use the actual saved finish evidence for the last row. Check `python3 -IB "$HX/100x.py" log status` for `decisions_closed:false` first. After writing, require `decisions_closed:true` and inspect the final row with `python3 -IB "$HX/100x.py" log report`. The example assumes the alternative really was leaving this run open.

```sh
python3 -IB "$HX/100x.py" log done "$verdict" 'Run closed' "measured. $finish_evidence" done --alternate 'Leave this run open' --change 'Closed the verified journal'
```
