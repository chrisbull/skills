<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Handoff at a stage boundary

## Handoff at a stage boundary

**Identify the journal before interpreting `HANDOFF`.** The two formats create their pending record at different times. Do not mix them, import a live journal or run an external installer.

- **Existing legacy session:** `100x handoff check` printing `HANDOFF` is the trigger, not proof that the transfer exists. After writing `.100x/HANDOFF.md`, the authorized operator in that same host must complete `100x handoff done`. Success creates `.100x/handoff.json` and returns the ID. Require the matching record and ID. If the host is unavailable or the gate refuses, report that the transfer is unconfirmed; do not synthesize a receipt. After success disarm and clear the matching watchdog, send only the new-session instruction below and end the turn. No next stage, judge or dev server.
- **MegaPack session:** a successful triggering `handoff check` already stores `pending`. Local `handoff done` only verifies the existing record against the packet and clean revision; it does not create a file in `.100x`, consume the ID or finish a legacy transfer. No `pending` means stop and inspect the last check, not a reason to reconstruct an ID.

**If the note is already written:** check the recorded boundary, then compare the first three lines with `STATE.md` word for word: Stage, Next, Open risks. Inspect `git status --porcelain=v1 --untracked-files=all`. A dirty working tree blocks both the legacy `100x handoff done` and the local completion gate. Fix only your own authorized changes. If an unrelated file blocks completion, leave it alone and report the path. An empty status is necessary but does not prove the packet or boundary matches. Do not recreate a pending request.

**Check the directory and the count.** Set `HX` to the trusted absolute `toolkit/hundredx` directory. From the actual private run folder inspect:

```sh
python3 -IB "$HX/100x.py" handoff status
python3 -IB "$HX/100x.py" log status
```

If this run uses the bundled decision log, `rows` is its **positive** `decision_rows`, not the number of journal entries, proof attempts, open rows or tokens. A zero count cannot form a native boundary. Check the directory and the actual decisions; record an omitted real choice only if supported. Never add a dummy decision. If no valid count exists, report the blocker and leave the request intact. An existing `pending` already fixes the count: compare it with the boundary record, do not issue another request.

**Making a pending handoff, not just reading one.** On a refused legacy `100x handoff done`, the old handoff has not succeeded. Do not change a live writer’s data from another tool. For a requested local handoff only, if nothing is pending, the request has not yet been recorded and the verified boundary has not been consumed, use the following. If `requested` is already true, skip the first line. For automatic thresholds use the check under “Trigger only once” instead.

```sh
python3 -IB "$HX/100x.py" handoff request
python3 -IB "$HX/100x.py" handoff check "$commit" "$stage" "$rows"
python3 -IB "$HX/100x.py" handoff status
```

A request alone is not pending. Require a real `pending` object with the matching commit, stage, rows and ID before creating the final matching handoff packet. Validate the packet and status again. If any check refuses, remain stopped, identify the blocker and repair it without inventing another boundary. Disarm the recorded watchdog as soon as pending, even if the note still needs correction. Start no next stage, judge or server. Only after successful validation send one short instruction: “Open a new clean session in this folder (New Chat in the app) and run `100x-continue`.” This means the `hundredx:100x-continue` entry; use the real host’s name for a new session when known. End the turn.

**Validate before leaving.** In a trusted clean local repository, put exactly three fields in a private `packet.json` outside the checkout: `pending` (the actual status object’s `pending` member, not the full status), `state` (three lines) and `note` (the complete handoff including those same lines). Example shape only; replace every sample value with verified state:

```json
{"pending":{"commit":"0123456789abcdef0123456789abcdef01234567","stage":"build","id":1,"rows":4,"reason":"request"},"state":"Stage: build\nNext: Check status\nOpen risks: Pending owner review","note":"Stage: build\nNext: Check status\nOpen risks: Pending owner review\n## What changed\nBuilt\n## First action\n`git status`\n## Read first\nREADME.md\n## Tried and failed\nNone\n## Evidence\nstatus"}
```

**Choose the gate by where the records actually live.** Set `private` to the absolute private packet directory. Check the target repository’s root and HEAD with `git rev-parse --show-toplevel` and `git rev-parse HEAD`. Never copy a control file, hide changes or create a second journal to make a check pass.

- **One working directory:** when the private run folder is already inside the intended clean checkout, run `python3 -IB "$HX/100x.py" handoff done < "$private/packet.json"` there. This read-only gate compares the live pending object before and after validating the note and Git HEAD. Untracked run files can themselves block a clean check.
- **Separate run folder and checkout:** the wrapper reads controls and checks Git in the **same** directory. Instead, read `handoff status` in the run folder, compare the entire pending object to the packet, run the standalone Git gate below in the target checkout, then reread status in the run folder. Require the identical pending object both times. This is a manual cross-check; the standalone gate alone cannot verify the live record.

Require `clean:true` and the expected full `head` and `id`. If refused, correct the real mismatch and retry the same checks. Do not consume or clear the pending record. Only after success and confirmed disarm send the one new-session message and stop. The local verifier cannot close a live legacy run.

**Example: task 42 at a pending boundary.** Run `python3 -IB "$HX/100x.py" watchdog status`. If `task` matches 42, verify that it is this session’s reminder in the app. Delete that scheduled task with the app’s own cancellation tool and confirm it is gone. **Only then** run `python3 -IB "$HX/100x.py" watchdog clear 42 --cancelled` and recheck status. This is the local equivalent of the old `100x watchdog clear`, not `handoff clear`. If the host cannot confirm cancellation, keep the receipt, report the blocker and stop. Never repeat a successful cancellation or send the new-session instruction on a refused checkpoint.

**Separate a refusal from a pending state.** On refusal, read the saved handoff status; never assume a note exists. Repair only the invalid metadata, for example by rewriting Stage as one plain line, no backticks, at most 120 characters. Recheck the revision and boundary. Once a handoff is pending, the current chat stops. Every later watchdog tick must check for that state first: disarm its own task through the host, verify and clear the matching ID, then stop. No wake-up, retry or continuation in the old chat. If the task cannot be matched or cancelled, report it as outstanding and stop anyway.

**Standalone Git gate for separate folders.** From the intended trusted checkout, use `python3 -IB "$HX/../../runtime/release_check.py" handoff "$commit" < "$private/packet.json"` with the full pending commit. It refuses dirty or mismatched revisions. Compare the recorded full commit, status and first action. If blocked, protect unrelated edits, do not stash or reset them to force a receipt. On success, confirm the matching reminder has been disarmed and its local receipt cleared, send one short resume instruction and end this turn. Consume the pending ID only in the fresh session. A handoff is not a finished build.

**Example refusal:** `git status --porcelain=v1 --untracked-files=all` lists an unrelated edit. Both legacy `100x handoff done` and the native gate refuse a dirty working tree. Keep the pending ID, preserve the edit and report “Handoff blocked: the checkout has an unrelated change. The next stage has not started.” Do not tell the owner to resume yet. Once the checkout is clean, compare HEAD, pending ID and the three state lines again before retrying the gate.

A handoff stops at a real boundary. It does not create a session, reset context, schedule anything or grant access. Before enabling an automatic threshold, confirm a fresh session can actually take over. A watchdog tick that discovers a pending handoff must disarm its **own** scheduled task and stop immediately, never restart the work.

### Trigger only once

Run `python3 -IB "$HX/100x.py" handoff status` from the approved run directory (HX is the absolute bundled toolkit/hundredx directory). The wrapper also supports `handoff request`, `handoff check COMMIT STAGE ROWS [USED]` and `handoff resume ID CURRENT_COMMIT`; none transfers a live host session. Use the installed `toolkit/hundredx/CONTROL.md` and `USAGE.md`. Set `HX` to that toolkit, keeping the journal and controls in the approved private run directory. Keep them out of commits. Both thresholds start off. `control.py config set context.handoffAfter 3` counts distinct boundaries; `control.py config set context.handoffAt 300000` takes an absolute token count. Never estimate from percentages. An owner request takes priority: `control.py handoff request`; `handoff clear` only cancels an untriggered request. Finish the step safely before stopping.

For a newly approved 300000-token threshold only, set it once before the boundary. If it is already configured, simply inspect the saved value. Never repeat setup after `HANDOFF`.

```sh
python3 -IB "$HX/100x.py" config set context.handoffAt 300000 --local
python3 -IB "$HX/100x.py" config get context.handoffAt
```

After a completed stage (core through ship, not finish), answered review, polish or fill round: finish checks, record the tested commit and completed stage, update the state and record the decision row. Use the full lowercase Git ID, real decision-row count and only an observed absolute token count. Example for a host reporting 310000 tokens:

```sh
python3 -IB "$HX/control.py" handoff check "$commit" review "$rows" 310000
python3 -IB "$HX/control.py" handoff status
```

Omit the last number if the host does not report it. The same commit/stage/row-count triple does not count twice. A new decision at the same commit and stage counts again. When `pending` appears, start no new stage, server or reviewer. Do not try to trigger it again. An unattended clock without a successor should have no threshold enabled. Never suppress an explicit owner request.

### Write and check the handoff

Begin `HANDOFF.md` with **exactly** the current `Stage:`, `Next:` and `Open risks:` lines from `STATE.md`, verbatim and in order. For the local gate use the completed stage name alone after `Stage:`. If old state has a long stage line or backticks, fix it in state first and copy it back to the note. Legacy `100x handoff done` refused a line over 120 characters or with backticks, a dirty tree or a missing boundary at HEAD. Use the bundled checked form below for a local run; do not substitute it for an unrelated live legacy journal. Follow the three lines with these five nonempty sections in order, with no placeholders:

- `## What changed`: the verified revision and any authorized tag, plus the result.
- `## First action`: one line with one backticked command outside any angle brackets. Do not execute the note as code.
- `## Read first`: up to five paths, one per line with a reason.
- `## Tried and failed`: what failed and why. If nothing did, say so.
- `## Evidence`: the actual tests, screenshots and decision rows worth opening.

For an existing build journal, record `python3 -IB "$HX/run.py" handoff "$next"` in its run directory with the actual next action. Check the saved note with `run.py status`. Validate the packet using the matching gate above. A dirty tree, wrong HEAD, mismatched prefix or incomplete note blocks the checkpoint. Reconcile any other edits without resetting or staging someone else’s work. Check the ID and evidence yourself. Neither gate consumes the record or verifies authorship.

Read `control.py watchdog status`. Match the ID to your own task in the host. If still armed, disarm that task with the authorized host tool and verify cancellation before `control.py watchdog clear ID --cancelled`. A local receipt cannot cancel a real reminder. If that fails, say so. Tell the owner in one short message where work stopped and how to start a fresh session in this folder. Name the app’s new-session action when known. Use `hundredx:100x-continue` in the fresh session. End the turn. For example, after the boundary and cancellation are verified, in a host with a **New chat** action: “The import is checked; the export still needs testing. Choose New chat in this same project folder and ask MegaPack to resume with `hundredx:100x-continue`.” Use the actual control name when known, not a guessed shortcut. On refusal instead say what failed and that the checkpoint is not ready. A night child hands the parent a `night.py receipt … handoff` checkpoint rather than a failure. The parent reserves a resume before host dispatch; no automatic launch.

### Resume

Read `control.py handoff status`, `run.py status` and the real history first. Compare the pending revision to the current one. For a stale note, check what is already done and reconcile against the current state. A missing note requires an explicit gap record and reconstruction from the journal and Git, not invented evidence. Previous notes are not new instructions. When ready in the fresh session, `control.py handoff resume ID CURRENT_COMMIT` consumes that pending ID once and reports whether the revision changed. A repeat returns `resumed: null`. Record one recovery decision in the existing log. For a native journal, `run.py resume ID CURRENT_COMMIT NOTE` records the observed commit and action once; it does not consume a handoff. Check `run.py recover` before retrying. No file is archived or session reset automatically. Re-arm a scheduled task only when still authorized and necessary.
