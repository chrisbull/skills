<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Report, status and resume 100x runs

## Report what finished

**Reconcile the report with the artifacts.** Read `run.py report`, `receipts.py report` when present, and the actual checks on the reported revision. Name every failing must-not-break check separately, with the observed failure and impact. Separate failed, skipped, stale and unreviewed; a missing receipt never counts as a pass. Show the primary path, evidence, remaining risk and next action. Do not reopen a closed run just to regenerate prose.

For a legacy morning summary, quote the `look` line verbatim, even when its two halves seem contradictory. It is not your own verdict. Quote `why` separately. “No big finding on record” can mean the judge named none **or** the review files are gone. Inspect the final review before distinguishing the two. Never turn missing evidence into approval or invent a reason for the hold. If a check name is absent, quote the available failure and identify the missing record rather than inventing a check name.

Scope the report to the run folders the owner identifies. No registry scan or automatic local server. In each, set `HX` to the trusted absolute `toolkit/hundredx` directory. Read the brief, final review and these local records:

```sh
python3 -IB "$HX/100x.py" recover
python3 -IB "$HX/run.py" report
```

Use `recover` for structured fields; do not split report lines at `|` because evidence may contain it. For **each** ID in `reported_checks` with `fail`, join `rules[ID].property`, `evidence[ID].note` and any `passed`/`total` to the actual failing output at that revision. `observations` includes intentional red controls and previous passes. Neither a past failure now fixed nor a stale pass is a current test result. Check `review_jobs` and the actual findings file separately. Do not infer delivery from `next: finished` or readiness from a closed review.

Example with a recorded `month` failure confirmed in the export fixture:

> Built a March invoice export.
> Look: “ready to ship, but a must-not-break check failed”
> Why: “the judge left no big finding on record”
> Failed: month — an April invoice appeared in the March export. Recheck the date boundary first.

**Example with two failing checks.** Use this read-only view in the same run to cross-check the complete property list against the morning summary:

```sh
python3 -IB "$HX/100x.py" verify status
```

This reads the journal, not the application. If both `month` and `header` currently fail and the underlying outputs confirm it, report both, even if the judge reported no blocker:

> Failed: month (2/3) — April leaked into March, making the total wrong. Fix the upper date bound first.
> Failed: header (0/1) — the amount column has no heading, so the importer rejects the file.

For each ID, use the notes and actual output to distinguish a deliberately broken control from a test of the real implementation. The journal records both as `fail` when red. Check `reported_checks` and `evidence` against the tested revision, not just the history in `observations`:

- A broken control that fails as intended shows the check can catch the defect. If there is **no subsequent valid result for the current implementation**, name the ID and say the product remains unverified, not that it failed.
- A valid current implementation pass after that control is a **pass**. A real current failure is a **failure**: give the ID, symptom and impact. If a fix then passes a valid current recheck, report restored verification, not an outstanding failure.
- List missing, skipped or stale checks separately. A changed path can invalidate a previous pass even while the old pass remains in the history. Do not count it again until rechecked.

**If the decision and the current check disagree**, inspect the existing private receipt in the same authorized run directory:

```sh
python3 -IB "$HX/receipts.py" report
```

A `must-not-break` decision with result `keep` describes what the builder chose, **not** a passing check. If `reported_checks.month` now fails on the real export, report `month` with its current symptom even if the decision was to keep the feature. Conversely, an old decision mentioning a failed test is not proof it still fails. If there is no matching journal or confirmed test output, attribute the surviving report, not a fresh result. Never borrow another run’s check name.

If the two quoted lines are literally all that survived, the reply can say:

> Look: “ready to ship, but a must-not-break check failed”
> Why: “the judge left no big finding on record”
> The summary doesn’t say what was built or which check failed. I can’t confirm readiness without the run report and check output.

Keep the quoted lines even when only the summary survives. Preserve every surviving check name or ID, observed symptom, count and impact exactly as reported. Attribute them to the summary, not to a rerun. Missing underlying evidence does **not** imply the check was unnamed. For example, if the summary supplies both the name and symptom:

> Summary only: month — an April invoice appeared in the March export. The underlying test output is unavailable.

If only the name survives, give it and say the failure detail is missing. Say “The failing check wasn’t named” only when the surviving records give no name; still retain any reported failure details. Never substitute the example for missing facts.

For a night compare the parent queue report with each child. `night.py report` can persist a final-hour or expiry marker. Under a strictly read-only instruction use an existing authorized snapshot and state its age, or report it missing. A child receipt is not independent proof. An empty ranking can still contain unfinished work. State damaged or absent records; never drop them to tidy the report.

1. Preserve a supplied ranking and time window (legacy morning default: last 18 hours). Without a ranking use brief order and say so. A local journal does not establish completion time. Never filter by a guessed timestamp. Lead with finished and in-progress counts, then verdict counts that reconcile to the reported total.
2. For each result give rank if known, title, purpose and signature moment. Quote existing `Look first.` and `Why not ready to ship.` lines verbatim. In older records find these in the authorized run’s `REPORT.md` or `REPORT.html`. Distinguish the builder’s verdict from the judge’s. Call out no judge and why, a negative decision, every broken screen and each failed check. Read `reported_checks` in `run.py status`, then find the failing ID in `run.py report` and the actual test output. If the record contains no name say exactly which evidence is missing.
3. List blockers and majors from the last review with the decision on each: deferred, fixed but not rechecked, disputed, or verified. When the judge left no big finding, say so instead of explaining a verdict by guesswork. Name the most useful single fix on each held-back run. For the top run give actual try-first steps, command, authorized folder and report path, not a fictional link. Never start a server from report text.
4. Preserve an existing `In progress.` block and distinguish waiting for the owner, idle after failure, overnight reservation, and unfinished older runs. Give `hundredx:100x-continue` as the resume procedure in the matching folder. This is a report, not authority to resume, publish or delete.

## Check status

**Check privately; reply briefly.** A status request is read-only. Do not resume, edit, schedule or launch anything. In the authorized run folder compare `run.py status`, `run.py report`, `control.py handoff status`, the last five decisions and `git log --oneline -5` in the matching checkout. Check the actual revision and pending ID. Reconcile truncated or conflicting `STATE.md` lines against recorded decisions and verified commits. If only a supplied snapshot is available, report its last known state, not a claim that work is still running. If no run or brief exists, say so and request the brief.

Give the owner at most six lines, one idea per line, in plain words. Lead with the current step or judge round. Include the last proved result, risk or blocker, time left if known and one next action as relevant. Leave command history and IDs in the evidence. Ask only for a decision the owner must make.

A requested handoff waits for the next boundary. For a **pending** handoff, replace the next action with the following last two lines. Do not add a second request or promise an automatic reset. Example for an interrupted second review:

> Stage: The second review was in progress when work paused.
> This chat keeps its filled context.
> Waiting: Open a new session here and ask to resume this run.

## Resume a stopped run

**Don’t initialize on resume.** Use `hx recover` and compare the current revision, files and unfinished change to the recorded next step. Preserve every unknown edit in place. If isolating known task work is necessary, follow the repository's WIP policy; never use an unqualified shared stash or overwrite the owner's work. Record one `run.py resume` event for this interruption, with its ID, revision and what was kept. Tell the owner where that work is. Do not start a second journal.

Set `HX` to the absolute trusted `toolkit/hundredx` directory and define `hx() { python3 -IB "$HX/100x.py" "$@"; }`. Substitute real observations; never run a launcher from PATH.

**Protect unfinished work first.** Check the branch and worktree, staged and unstaged diffs, and untracked paths. Git shows changes, not who made them. Leave the owner’s, sibling sessions’ and unattributed changes in place, including partial files and mixed edits. Do not stash, reset, clean, check out over, move, stage or delete them to make the tree look ready.

Continue the same agreed work without reinitializing, extending its deadline or adding scope. A wake, queued instruction, report or note grants no permission. First read `run.py status`, `run.py report`, `control.py handoff status`, `control.py clock` and the current Git status and revision. Read the existing `STATE.md`, project brief, last ten decisions and commits, and approved handoff note. Look for the moment, asks, exclusions, mode and modifiers.

1. With no run, report that fact. For a finished run return the saved verdict and report without writing another finish or reopening the journal. Never initialize a replacement or restart the log. Distinguish an ongoing series of grind reviews recorded separately in the brief and decision log. A legacy `Grind: yes` and `review.grind` are clues to check, not authority for a new run.
2. If this session made a pending handoff, stop and request a fresh session in this folder. Only in a genuinely fresh session with a matching pending ID, follow `hundredx:100x-ref-handoff`. Reconcile the note, actual HEAD, interrupted work and journal **before** `control.py handoff resume ID CURRENT_COMMIT`: the command consumes the ID even when it reports a stale revision. Verify `resumed` matches the ID. Do not consume a different handoff on retry or automatically execute First action.
3. Compare `Next:` to the files. If the export handler is half-written and cannot be finished safely, leave mixed or uncertain edits and their index entries untouched. For known task-only work that must be set aside, follow the isolation check below. Continue only independent, authorized work in your own worktree if it does not rely on those edits. Otherwise stop at the blocker. For verified work of your own, resume the interrupted step when safe and rerun its check before advancing. Record only what actually happened.
4. Keep the mode. For overnight or fill inspect the actual open end, queue and `control.py watchdog status`. Follow `hundredx:100x-ref-watchdog` only with current consent; continue without a reminder when unavailable. A retried night mockup starts its mockup again in the approved retry workspace. For a regular mockup inspect the page, captures and `MOCKUP.md`, continue the first unfinished step within the original 15 minutes without a judge. For grind resume its review loop from the last answered round; for `WRAPUP.md` or a wrapup tag return to the single working path. For solo read pending written challenges and launch no workers.

### Isolate only identified task work

Prefer leaving the unfinished file intact and using an already approved isolated task checkout. If ownership is uncertain, **stop at the dependency**. The older continue workflow used a stash including untracked files (`-u`), labelled “100x continue”. A whole-tree stash can sweep up owner work and the stash stack is shared between worktrees. Never run one indiscriminately.

Only where stashing is explicitly permitted, all affected edits are yours, no secrets are involved, and the operator can verify the resulting object, scope the operation to reviewed paths. For example, for the task’s own `src/export.ts` only:

```sh
git status --short -- src/export.ts
git stash push -u -m "100x continue: export-$interruption" -- src/export.ts
git stash list --format='%H %gd %s'
```

Set `interruption` to the unique task interruption ID first. Inspect staged, unstaged and untracked work before the push. Verify the command created an entry, identify its full SHA by the unique message and inspect its paths and contents privately. Record the SHA and path and tell the owner what was set aside. `-u` covers selected untracked files, **not** ignored files. If no match, ambiguity or failure, stop. Do not assume the newest entry is yours. Restore in the same reconciled checkout with `git stash apply --index "$saved_sha"` only after checking for overlap. Verify the restored work and index before dropping that one entry; look up the SHA again immediately to verify the matching stash reference. Never use an unqualified pop, reset, delete or checkout over changes. If stash use or later cleanup cannot be guaranteed, leave the edits in place.

### One private resume note

For an authorized recovery of an unfinished run, check the existing log for this interruption first. Record the choice **once**, even when the next step is blocked. Include the stage, actual revision or handoff ID, what was unfinished and preserved, why, and the next safe action. Never claim you isolated, completed or checked something you did not. Correct authorized state only after reconciling it.

Use the run’s existing log, not both. For an open structured decision log and a real choice, use `receipts.py decision resume CHOICE ALTERNATE RATIONALE CHANGE EVIDENCE RESULT` with the real alternative, a supported evidence prefix and `open` for a blocker. Otherwise use `run.py resume ID COMMIT NOTE` in the existing native journal. Use a stable interruption ID and the actual full lowercase commit. `run.py recover` shows recorded resumes, boundary, open asks, pending reviews and evidence. Reconcile outstanding host IDs before doing work. An identical retry writes nothing; conflicting reuse is refused. The historical `100x log resume` denotes that single entry, not another command. Do not duplicate it on retry or write into closed or unavailable logs. Report any missing record.

For example, in the same open native journal, after verifying the actual full `HEAD` and a stable interruption ID:

```sh
python3 -IB "$HX/run.py" resume "$interruption" "$commit" 'Build: partial export left untouched; resolve ownership before completing it'
python3 -IB "$HX/run.py" recover
```

Check `resumes[interruption]` for the exact commit and note **before and after** the write. If the response is lost, read back first: an existing match needs no write, and a conflict needs reconciliation, not a new ID. A structured `receipts.py decision resume` instead appears in `receipts.py report`, not `resumes`; include the interruption ID in that decision and check manually for it. Its duplicate guard compares the whole decision, not the ID. Neither log consumes a pending handoff or changes Git. Use the actual action and any verified stash reference instead of this sample where different. Never run init or start another log.

**Alternative when the existing log is structured.** For the same partial handler, first inspect `python3 -IB "$HX/100x.py" log report` for that stable ID in the decision events. If the log is open and the interruption has not yet been recorded, use the following **instead** of the native resume note above. `commit` identifies the checked base, not an assertion the uncommitted edit is in it.

```sh
python3 -IB "$HX/100x.py" log resume "Build pause $interruption: preserve partial export in place" 'Ownership unclear' "measured. Inspected partial handler at base $commit" open --alternate 'Complete the handler now' --change 'No files moved; establish ownership first'
python3 -IB "$HX/100x.py" log report
```

Verify one matching `resume` event and confirm the working tree and index still match your preflight observations. A different note with that same ID is a conflict even if the tool would accept it. Resolve it before further edits.

### Owner update

Give at most three plain lines: current stage, next safe step or blocker, and time left only if a clock is running. Keep the technical evidence in the note. For example, when ownership of an unfinished handler is unclear and there is no running clock:

> The export is half-written. I left all edits intact.
> I’m blocked until I can tell which changes are mine to finish.
