<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# The decisions log

## The decisions log

**Translate an existing log before continuing it.** The old five-field notation was `100x log <phase> "<decision>" "<why>" "<evidence>" "<result>"`. Treat this as a record format, not an executable dependency. If asked to explain an old call, show the complete row with the actual phase first, then its native equivalent. For example:

```text
100x log ops "Use local fixtures" "No approved service access" "inferred. Setup requires access not confirmed" "open"
100x log pivot "Keep static page" "Meets loading budget" "measured. <recorded before and after>" "keep"
```

Keep the old phase (`ops` for an environment choice, `pivot` for a change of direction). Split the decision into choice, rejected option and actual change for native storage; don't invent an alternative or a measurement. In either format, require an evidence prefix (`measured.`, `inferred.` or `guess.`) and one result (`keep`, `revert`, `open`, `done` or a number). An old run needs a final `done` row **after** `100x finish` succeeds, not before. Never close an old run just because it was imported.

Log a row only when another reasonable choice existed. Routine edits belong in Git. From the approved job directory use `python3 -IB "$HX/receipts.py" decision STAGE CHOICE ALTERNATE RATIONALE CHANGE EVIDENCE RESULT`. For example:

```sh
python3 -IB "$HX/receipts.py" decision build 'Use demo prices' 'Contact a real provider' 'No approved account' 'Selected local fixtures' 'inferred. Project setup lists a required provider key; no access granted' keep
```

Adapt every field to the real evidence; a setup reference is not proof a credential exists or is missing. Never inspect a secret file. Use `measured. ` for an observed result, `inferred. ` with a stated basis, or `guess. ` with the gap. Use `keep`, `revert`, `open`, `done` or a signed decimal result. For polish only, `--screens PASS BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER` records the measured counts. Inspect every state and resolve each weak finding. A polish decision is not a completed screen pass. `receipts.py status` returns separate counts; `report` returns operator-supplied records, not authenticated proof. `run.py log NOTE` is a plain journal note, never a structured decision. See `toolkit/hundredx/RECEIPTS.md`.

**Closing the log.** After `run.py finish SUMMARY` succeeds, check `run.py status` for `finished`. Write the last row once with **stage `done` and result `done`**. Use the actual outcome, rejected alternative and supporting measurement. For example, only after measuring and verifying a version:

```sh
python3 -IB "$HX/receipts.py" decision done 'Ship the tested page' 'Reopen the dashboard' 'Meets the agreed budget' 'Kept the static export' 'measured. Clean run met the agreed loading target' done
```

`receipts.py` cannot verify the journal for you. If interrupted between the two commands, inspect both statuses and add only a missing closing row, never a second finish. A `done` result on an earlier stage does not seal the log.
