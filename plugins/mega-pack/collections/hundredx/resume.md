<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Report, status and resume 100x runs

## Report, check status and resume a run

These jobs read or resume a run; they plan nothing new.

Messages to the owner follow "Voice and plain words".

### Report what finished

Done when the reply has the ranking, every run's entry and held-back reason, the runs in progress and the page path, all matching the registry.

1. Run `100x morning`; never tell the owner to run it. Window: `morning.windowHours` (18 hours). "since 2d" is `--since 2d`, "all" is `--all`. Any other word: ask what they want to see.
2. Empty ranking: say so, then run `100x registry list --all` before concluding nothing finished. Repeat any damaged-record warning.
3. For clicking, run `100x morning --serve --detach --open`. Keep the address out of your reply; say the page is open. Rerun it to reopen. `100x morning --stop` ends it.
4. Reply from the ranking, in its order, with no table or summary of your own:
   - A counts line, for example "4 finished. 2 ready to ship, 1 fine, 1 needing work."
   - Each run: rank, title, what it is, its moment, and its `look` and `why` lines.
   - The top run's try-first steps and run command.
   - Every run no judge looked at, with its reason. Every run that needs work, with the one change most likely to fix it. Every failing must-not-break check.
   - The `In progress.` block as written. A run waiting for a fresh session is not idle. An idle run may have stopped: say so, and offer to resume it or drop it with `100x registry remove`.
   - Close with the page path and the top run's folder, where the owner asks to resume.
5. Repeat `look` and `why` lines as written; `look` is never your own verdict. Never invent a reason; say so when no big finding is on record. Not ready to ship is normal after one night, not a failure. A thin verdict reason: recommend the hero screenshot and contact sheet. Full rules: "Ship and finish the run". Owner asks why: see "Run report files: REPORT.html and REPORT.md".

### Check status

Answer in at most six lines, one idea per line. Build nothing. Ask only about the one decision the owner must make.

1. Run `100x status`. Read `.100x/STATE.md`, the last five rows of `.100x/decisions.tsv`, and `git log --oneline -5`. Where STATE.md is behind the log, trust the log and the commits.
2. Reply with these lines:
   - **Stage**: in plain words. In judge rounds, add the round and the last judge's word from `Rounds`. Say when a grind is on.
   - **Done**: what is finished and proven, with its number or screenshot.
   - **Next**: the one next step.
   - **Risks**: open risks from STATE.md, or "none".
   - **Waiting**: the one thing waiting on the owner, or "nothing". Handoff PENDING: say "Open a new session here and ask to resume the run." This chat keeps its filled context. Handoff requested: it writes its note at the next closed boundary, then wants a new session.
3. No brief and no run in this folder: say so in one line and ask what they want built.

### Resume a stopped run

Pick up the unfinished run here from its last true state. A watchdog message or retried night child asks for this too, except a retried night mockup, which starts its mockup again.

Done when the run is back at work, or the owner has one line saying why nothing is there.

1. Run `100x status`. If Handoff says PENDING in a new clean session, run `100x handoff resume` first. Then read the note, STATE.md, `.100x/project.md`, the last ten `decisions.tsv` rows and `git log --oneline -10`. If PENDING and this chat wrote the handoff or holds the work, stop: tell the owner in one line to open a new clean session here and ask to resume. If the note is gone, say so.
2. Decide:
   - No `.100x` folder or run: say so in one line and ask for the brief.
   - FINISHED, no handoff resumed, no grind (no `Grind: yes` in `project.md`, `review.grind` off): say so with the verdict and point to the report; start no work. An ask the owner added is a new brief: run `100x init --fresh` first.
   - NOT FINISHED, FINISHED after a handoff, or a grind still going: go on.
3. Never run `100x init` or `100x log --start`. Log one row: `100x log resume "continuing at <stage>" "<why it stopped, or that the owner said continue>" "<the Stage line of STATE.md, as written>"`. Skip it if `handoff resume` logged it.
4. Keep the run's mode:
   - Overnight or fill clock: follow "Run several briefs overnight"; re-arm the watchdog if `.100x/watchdog.json` is missing and the clock or night is open.
   - Mockup: follow the mockup part of "Quick and solo runs: mockup and solo". Skip step 5, keep its 15-minute clock, start no judge.
   - Grind (`Grind: yes`, NOT FINISHED, `review.grind` off): turn it on and follow "Grind until a fresh judge says ready to ship".
   - Wrap-up (`WRAPUP.md`): follow the wrapup part of "Cook and wrapup: finish a product or a deadline".
   - Solo: start no helper and go on at `Next:`. `100x solo check` lists the challenge files still owed.
5. Go on at `Next:` in STATE.md; after a handoff, use the note's `Next:` and First action unless it printed STALE or is gone. If the code disagrees, finish that one step first. If it cannot be finished, set it aside with `git stash push -u -m "100x continue"` (it keeps every change) and say so; if that fails, change nothing and report what `git status` and `git stash list` show. Never reset, check out over or delete changes. Then make STATE.md true again.
6. Reply in at most three lines: the stage in plain words, what you do now, and the time left when a clock runs. Then keep working.
