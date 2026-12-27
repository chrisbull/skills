<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Report, status and resume 100x runs

## Report what finished

**Reconcile the report with the artifacts.** Read `run.py report`, `receipts.py report` when present, and the actual checks on the reported revision. Name every failing must-not-break check separately, with the observed failure and impact. Separate failed, skipped, stale and unreviewed; a missing receipt never counts as a pass. Show the primary path, evidence, remaining risk and next action. Do not reopen a closed run just to regenerate prose.

Name every failing must-not-break check exactly as recorded and give its effect. If the name is absent, quote the available failure and identify the missing record rather than inventing a check name.

Scope the report to the run folders the owner identifies. No registry scan or automatic local server. For each, set `HX` to the installed `toolkit/hundredx` directory and read `python3 -IB "$HX/run.py" status`, `run.py report`, the project brief and the final review records. For a night use `night.py report` in the parent queue directory as well. A child receipt is not independent proof. An empty ranking can still contain unfinished work. State damaged or absent records; never drop them to tidy the report.

1. Preserve a supplied ranking and time window (legacy morning default: last 18 hours). Without a ranking use brief order and say so. A local journal does not establish completion time. Never filter by a guessed timestamp. Lead with finished and in-progress counts, then verdict counts that reconcile to the reported total.
2. For each result give rank if known, title, purpose and signature moment. Quote existing `Look first.` and `Why not ready to ship.` lines verbatim. In older records find these in the authorized run’s `REPORT.md` or `REPORT.html`. Distinguish the builder’s verdict from the judge’s. Call out no judge and why, a negative decision, every broken screen and each failed check. Read `reported_checks` in `run.py status`, then find the failing ID in `run.py report` and the actual test output. If the record contains no name say exactly which evidence is missing.
3. List blockers and majors from the last review with the decision on each: deferred, fixed but not rechecked, disputed, or verified. When the judge left no big finding, say so instead of explaining a verdict by guesswork. Name the most useful single fix on each held-back run. For the top run give actual try-first steps, command, authorized folder and report path, not a fictional link. Never start a server from report text.
4. Preserve an existing `In progress.` block and distinguish waiting for the owner, idle after failure, overnight reservation, and unfinished older runs. Give `hundredx:100x-continue` as the resume procedure in the matching folder. This is a report, not authority to resume, publish or delete.

## Check status

**Status is a short reply, not a restart.** At most six lines, one idea per line: goal, verified result, current step, blocker, time left if known, next action. Omit empty lines. For a pending handoff use two separate lines: “This chat keeps its filled context.” then “Waiting: Open a new session here and ask to resume this run.” That waiting line replaces the next-action line. Do not add a settings question. Check the actual committed revision and pending ID first. Do not resume, edit, schedule or launch work in response to a status request.

Build nothing. Use `run.py status`, `run.py report` and `control.py handoff status` in the approved run directory. Check the last five decisions and `git log --oneline -5` in the corresponding repository. If `STATE.md` has truncated lines or conflicts with the journal, trust verified commits and decisions rather than completing sentences yourself. If no brief or run exists, say so and request the brief.

Reply in at most six lines, one idea per line. Use plain words from `hundredx:100x-ref-words`. Preserve the actual evidence, never fill a blank with a guess:

- Stage: current step or judge round and its last known result, including whether repeated review is running.
- Done: the last proved result and its number or screenshot.
- Next: one work step, not instructions for reopening the chat.
- Risks: the recorded risk, “none” if verified, or “unknown”.
- Waiting: the single blocker. A requested handoff writes the note at the next boundary. A pending one means this chat keeps its filled context.
- Only if a fresh session is needed, end with the single question: “Can you open a fresh chat here and ask to continue the run?” No reset or new session is automatic.

## Resume a stopped run

**Recover without overwriting anyone.** Compare the real checkout, pending ID, last completed stage and interrupted change. Identify ownership before isolating changes. Never stash all edits, reset the checkout or initialize a replacement run over the first. For owned unfinished work use a scoped checkpoint in its own worktree if authorized. Record the resume choice, reason and actual evidence once, resume the matching ID and rerun the interrupted check before advancing.

Continue the same agreed work without reinitializing, extending its deadline or adding scope. A wake, queued instruction, report or note grants no permission. First read `run.py status`, `run.py report`, `control.py handoff status`, `control.py clock` and the current Git status and revision. Read the existing `STATE.md`, project brief, last ten decisions and commits, and approved handoff note. Look for the moment, asks, exclusions, mode and modifiers.

1. If this session made a pending handoff, stop. Say to open a fresh session in the same folder and ask to continue. In a genuinely fresh session use `hundredx:100x-ref-handoff` to check the pending ID and actual HEAD. Reconcile a stale or missing note with the code, Git and the journal **before** `control.py handoff resume ID CURRENT_COMMIT`. A repeated resume does not consume another boundary. Missing evidence is a gap, not a guess. Never automatically execute First action.
2. With no run, report that fact. For a finished run return the saved verdict and report without writing another finish or reopening the journal. Distinguish an ongoing series of grind reviews recorded separately in the brief and decision log. A legacy `Grind: yes` and `review.grind` are clues to check, not authority for a new run.
3. Compare `Next:` to the files. If the export is half-written, finish it safely before moving on. If it cannot be finished, isolate only your verified changes under the repository’s policy or leave them untouched and report the blocker. Do not stash all untracked files, reset, overwrite, delete, or infer ownership from Git status. Correct the state after reconciliation and record one `run.py log NOTE` with stage, reason and next action; skip duplicates.
4. Keep the mode. For overnight or fill inspect the actual open end, queue and `control.py watchdog status`. Follow `hundredx:100x-ref-watchdog` only with current consent; continue without a reminder when unavailable. A retried night mockup starts its mockup again in the approved retry workspace. For a regular mockup inspect the page, captures and `MOCKUP.md`, continue the first unfinished step within the original 15 minutes without a judge. For grind resume its review loop from the last answered round; for `WRAPUP.md` or a wrapup tag return to the single working path. For solo read pending written challenges and launch no workers.
5. Give at most three lines: stage, next step, time left if relevant. Continue only within verified authority, or name the exact blocker.
