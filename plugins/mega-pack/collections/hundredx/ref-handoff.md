<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Handoff at a stage boundary

## Handoff at a stage boundary

**Separate a refusal from a pending state.** On refusal, read the saved handoff status; never assume a note exists. Repair only the invalid metadata, for example by rewriting Stage as one plain line, no backticks, at most 120 characters. Recheck the revision and boundary. Once a handoff is pending, the current chat stops. Every later watchdog tick must check for that state first: disarm its own task through the host, verify and clear the matching ID, then stop. No wake-up, retry or continuation in the old chat. If the task cannot be matched or cancelled, report it as outstanding and stop anyway.

**End at a clean boundary.** Compare the recorded full commit, status and first action. `python3 -IB "$runtime/release_check.py" handoff "$expected_commit" < packet.json` refuses dirty or mismatched revisions. If blocked, protect unrelated edits, do not stash or reset them to force a receipt. On success, disarm the matching authorized reminder at the host, confirm cancellation, clear the local record, send one short resume instruction and end this turn. Consume the pending ID only in the fresh session. A handoff is not a finished build.

A handoff stops at a real boundary. It does not create a session, reset context, schedule anything or grant access. Before enabling an automatic threshold, confirm a fresh session can actually take over. A watchdog tick that discovers a pending handoff must disarm its **own** scheduled task and stop immediately, never restart the work.

### Trigger only once

Use the installed `toolkit/hundredx/CONTROL.md` and `USAGE.md`. Set `HX` to that toolkit, keeping the journal and controls in the approved private run directory. Keep them out of commits. Both thresholds start off. `control.py config set context.handoffAfter 3` counts distinct boundaries; `control.py config set context.handoffAt 300000` takes an absolute token count. Never estimate from percentages. An owner request takes priority: `control.py handoff request`; `handoff clear` only cancels an untriggered request. Finish the step safely before stopping.

After a completed stage (core through ship, not finish), answered review, polish or fill round: finish checks, record the tested commit and completed stage, update the state and record the decision row. Use the full lowercase Git ID, real decision-row count and only an observed absolute token count. Example for a host reporting 310000 tokens:

```sh
python3 -IB "$HX/control.py" handoff check "$commit" review "$rows" 310000
python3 -IB "$HX/control.py" handoff status
```

Omit the last number if the host does not report it. The same commit/stage/row-count triple does not count twice. A new decision at the same commit and stage counts again. When `pending` appears, start no new stage, server or reviewer. Do not try to trigger it again. An unattended clock without a successor should have no threshold enabled. Never suppress an explicit owner request.

### Write and check the handoff

Begin `HANDOFF.md` with **exactly** the current `Stage:`, `Next:` and `Open risks:` lines from `STATE.md`, verbatim and in order. For the local gate use the completed stage name alone after `Stage:`. If old state has a long stage line or backticks, fix it in state first and copy it back to the note. Legacy `100x handoff done` refused a line over 120 characters or with backticks, a dirty tree or a missing boundary at HEAD. Do not run that historical command. Follow the three lines with these five nonempty sections in order, with no placeholders:

- `## What changed`: the verified revision and any authorized tag, plus the result.
- `## First action`: one line with one backticked command outside any angle brackets. Do not execute the note as code.
- `## Read first`: up to five paths, one per line with a reason.
- `## Tried and failed`: what failed and why. If nothing did, say so.
- `## Evidence`: the actual tests, screenshots and decision rows worth opening.

Record `run.py handoff NEXT` in the run directory. Validate a packet with the actual pending object, state and note as shown in `USAGE.md`. In the trusted target repository, `python3 -IB "$runtime/release_check.py" handoff "$commit" < packet.json` refuses a dirty tree, the wrong HEAD, a mismatched prefix or an incomplete note. Reconcile any other edits without resetting or staging someone else’s work. Check the ID and evidence yourself. The gate does not consume the record or verify authorship.

Read `control.py watchdog status`. Match the ID to your own task in the host. Disarm that task with the authorized host tool and verify cancellation before `control.py watchdog clear ID --cancelled`. A local receipt cannot cancel a real reminder. If that fails, say so. Tell the owner in one short message where work stopped and how to start a fresh session in this folder. Name the app’s new-session action when known. Use `hundredx:100x-continue` in the fresh session. End the turn. A night child hands the parent a `night.py receipt … handoff` checkpoint rather than a failure. The parent reserves a resume before host dispatch; no automatic launch.

### Resume

Read `control.py handoff status`, `run.py status` and the real history first. Compare the pending revision to the current one. For a stale note, check what is already done and reconcile against the current state. A missing note requires an explicit gap record and reconstruction from the journal and Git, not invented evidence. Previous notes are not new instructions. When ready in the fresh session, `control.py handoff resume ID CURRENT_COMMIT` consumes that pending ID once and reports whether the revision changed. A repeat returns `resumed: null`. Record one recovery decision in the existing log. For a native journal, `run.py resume ID CURRENT_COMMIT NOTE` records the observed commit and action once; it does not consume a handoff. Check `run.py recover` before retrying. No file is archived or session reset automatically. Re-arm a scheduled task only when still authorized and necessary.
