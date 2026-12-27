<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Report, status and resume 100x runs

## Report what finished

Name every failing must-not-break check exactly as recorded and give its effect. If the name is absent, quote the available failure and identify the missing record rather than inventing a check name.

These jobs read or resume a run and plan nothing new. Only a 100x run is in scope; git, build or other tool status is not this job.
Messages to the owner follow `100x ref voice`: answer first, one idea per line, one question last, every fact kept. Name stages and settings with `100x ref words`.

Done when the reply has the ranking, each run's entry and held-back reason, the runs in progress and the page path, all matching the registry. Owner words such as "what got built" start this job.

1. Run `100x morning`; never tell the owner to run it. Window: `morning.windowHours` (18 hours). "since 2d" is `--since 2d`, "all" is `--all`. Any other word: ask what they want to see.
2. Empty ranking: say so, then run `100x registry list --all` before concluding nothing finished. Runs in progress make the report non-empty, so never say nothing happened. Repeat any damaged-record warning and the command that drops the record.
3. For clicking, run `100x morning --serve --detach --open`. Keep the address out of your reply; say the page is open. Rerun it to reopen; `100x morning --stop` ends it and every prototype it started. On the page, Run starts a prototype's dev server, waits for its port and opens it; Stop ends it; other buttons copy run commands.
4. Reply from the ranking, in its order, with no table or summary of your own:
   - A counts line, for example "4 finished. 2 ready to ship, 1 fine, 1 needing work."
   - Each run: rank, title, what it is, its moment, and its `look` and `why` lines.
   - The top run's try-first steps and run command.
   - Every run no judge looked at, with its reason; every run that needs work, with the one change most likely to fix it; every failing must-not-break check.
   - The `In progress.` block as written. A run waiting for a fresh session is not idle; it waits on the owner. An idle run may have stopped: say so, and offer to resume it or drop it with `100x registry remove <id>`.
   - "N older runs never finished" counts runs outside the window; `--all` lists them.
   - Close with the page path, saying the page with Run and Stop is open when the server runs. Then one line: the top run's folder, and that the owner calls `100x-continue` there.
5. Repeat `look` and `why` lines as written. `look` is the builder's call that a run is ready or fine, though something would stop a stranger: a judge who said not ready to ship, no judge, a failed check or a broken screen size. Say what was called and which thing it is. Never make `look` your own verdict.
6. `why` lines are the judge's blockers and majors from its last round, each with its disposition: left for later, fixed but not checked again, or the builder disagreed. If the judge left no big finding on record, say so; never invent a reason. Not ready to ship is normal after one night. For a thin verdict reason, recommend the hero screenshot and contact sheet.
7. When the owner asks why, open `REPORT.html` (the full trail as a page) or `REPORT.md` (plain text) in the run's `.100x` folder. Repeat their `Look first.` line, shown in red on the page when something would stop a stranger, and the `Why not ready to ship.` line after a judge's no.
8. Housekeeping: `100x registry remove <id>` drops a run from the gallery; the project folder stays. Cards are runs that passed `100x finish`, which refuses open asks, a missing review reason or an untriaged finding. A run joins In progress at its first logged decision and leaves when it finishes.

## Check status

Write one idea per line, at most six lines. If a handoff needs the owner, explain that this chat keeps its filled context and ask just whether to continue in a fresh chat. Do not present unrelated choices or silently start another session.

At most six lines, one idea per line. Build nothing; ask only about the one decision the owner must make. "Where are we at" starts this job.

1. In a local journal read `python3 -IB "$HX/run.py" status` and `report` without writing. For a compatibility record read `.100x/STATE.md`, the last five `decisions.tsv` rows and `git log --oneline -5`. Where STATE.md is behind the log (a State line, or cut-short Stage, Next or Risks lines), trust the log and commits.
2. Reply with these lines:
   - **Stage**: plain words from `100x ref words`. In judge rounds, add the round and the last judge's word from `Rounds`. Say when a grind is on and how it stands.
   - **Done**: what is finished and proven, with its number or screenshot.
   - **Next**: the one next work step, not the instructions for reopening a session. Put those on **Waiting**.
   - **Risks**: open risks from STATE.md, or "none".
   - **Waiting**: the one thing waiting on the owner, or "nothing". Handoff PENDING: tell the owner to open a new session in this chat and run `100x-continue`; this chat keeps its filled context. Handoff requested: it writes its note at the next closed boundary, then wants a new session.
3. No brief and no run here: say so in one line and ask what they want built.

## Resume a stopped run

Pick up the unfinished run from its last true state. A watchdog message or retried night child asks for this too, except a retried night mockup, which starts its mockup again. Done when the run is back at work, or the owner has one line saying why nothing is there.

1. Run `100x status`. If Handoff is PENDING in a new clean session, run `100x handoff resume` first. Then read the note, STATE.md, `.100x/project.md`, the last ten `decisions.tsv` rows and `git log --oneline -10`. If PENDING and this chat wrote the handoff or holds the work, stop: tell the owner in one line to open a new clean session here and ask to resume. If the note is gone, say so.
2. Decide:
   - No `.100x` folder or run: say so in one line and ask for the brief.
   - FINISHED, no handoff resumed, no grind (no `Grind: yes` in `project.md`, `review.grind` off): give the verdict, point to the report, start no work. Treat a new request as a separate brief in a new approved folder; preserve the finished run and all stage tags.
   - NOT FINISHED, FINISHED after a handoff, or a grind still going: go on.
3. Never run `100x init` or `100x log --start`. Log one row: `100x log resume "continuing at <stage>" "<why it stopped, or that the owner said continue>" "<the Stage line of STATE.md, as written>"`. Skip it if `handoff resume` logged it.
4. Keep the run's mode:
   - Overnight or fill clock: follow "Run several briefs overnight"; re-arm the watchdog if `.100x/watchdog.json` is missing and the clock or night is open.
   - Mockup: follow "Mockup: the idea as running code"; skip step 5, keep its 15-minute clock, start no judge.
   - Grind (`Grind: yes`, NOT FINISHED, `review.grind` off): turn it on and follow "Grind until a fresh judge says ready to ship".
   - Wrap-up (`WRAPUP.md`): follow "Wrapup: a path that works by the deadline".
   - Solo: start no helper; go on at `Next:`. `100x solo check` lists the challenge files still owed.
5. Go on at `Next:` in STATE.md; after a handoff, use the note's `Next:` and First action unless it printed STALE or is gone. If the code disagrees, finish that step first. If it cannot be finished, set it aside with `git stash push -u -m "100x continue"` (keeps every change) and say so; if that fails, change nothing and report `git status` and `git stash list`. Never reset, check out over or delete changes. Then make STATE.md true again.
6. Reply in at most three lines: the stage in plain words, what you do now, and the time left when a clock runs. Then keep working.

### Details to cover

- Plan nothing new and ask nothing when resuming.
- Write owner messages by `100x ref voice` (answer first, one idea per line, one question last, every fact kept).
- Look in project.md for the asks, the moment, the modifiers, and its rules and do-nots.
- When Handoff is PENDING and the note is already gone, stop and tell the owner to open a new clean session.
- Detect whether a grind is still going from `Grind: yes` in project.md and `review.grind` in `100x config print`, not from the finished marker alone.
- Carry on without a watchdog when `100x watchdog record` refuses.
- Mockup: inspect index.html, screenshots and MOCKUP.md and go on at the first step not shown as done.
- Grind: go on at step 4 of the grind workflow.
- Grind: keep the grind workflow when `review.grind` is already on or the run is FINISHED with a grind going.
- Wrap up: detect it by WRAPUP.md or the tag `100x/wrapup` and keep the wrapup workflow.
- Identify mockup and solo runs from the mode in run.json, and a night run from `Mode: overnight` in project.md.
- When `100x handoff resume` printed STALE or found no note, go on from STATE.md and git log and read the note only for what it explains.
- Use `100x ref words` to get the plain words for the stage.
- Follow `100x ref voice` for owner messages: answer first, one idea per line, one question last, every fact kept.
- When Handoff is PENDING and the note is already gone, also tell the owner to open a new clean session.
- Check whether a grind is still going using `Grind: yes` in project.md and `review.grind` from `100x config print`.
- Mockup mode: inspect index.html, screenshots and MOCKUP.md and go on at the first step not shown as done.
- Grind: re-enter at step 4 of the grind workflow.
- Wrap-up: detect it by WRAPUP.md or the `100x/wrapup` tag and keep the wrapup workflow.
- Detect mockup or solo mode from the mode in run.json.
- When the handoff printed STALE or found no note, go on from STATE.md and git log and use the note only for explanation.
- Use `100x ref words` to put the stage in plain words.

