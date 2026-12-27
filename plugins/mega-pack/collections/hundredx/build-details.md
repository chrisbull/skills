<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for starting and finishing a 100x build

## Modes, the app folder, the install fallback and loop finishes

**Start by identifying the run, not by installing a command.** Confirm the directory, branch and journal the owner intends to use. The bundled entry point is `python3 -IB "$HX/100x.py"`, with `HX` set to the trusted absolute `toolkit/hundredx` directory. Check it and `run.py` before using either. The operator delegates to the same journal; never initialize through both.

### Modes

For a mode-selection question, name the invocation, explain what it does, and state the boundary: only explicit invocation selects a mode, never a word inside a brief. The names below are original skill names. In this pack use the corresponding `hundredx:` playbook, not an uninstalled slash command.

- `100x`: a fix, a feature or an app, sized by Stage 0.
- `100x-cook`: one sentence in, a finished product out. It builds and goes on until a fresh judge says it is ready to ship.
- `100x-mockup`: your idea as running code, fast; only the moment has to work. It runs no judges and ignores any time, versions or rounds of judging in the message. It ends UNREVIEWED and says so on its card and in the final message.
- `100x-wrapup`: deadline mode; the main path works, the rest is hidden.
- `100x-overnight`: you are leaving; one shared deadline, an explicitly authorized watchdog if available, and separate child briefs.
- `100x-report`: what finished, ranked, with a gallery. Nothing builds.
- `100x-setup`: one question, tell me your models; they get sorted into jobs.
- `100x-continue`: pick up the unfinished run in this folder.
- `100x-judge`: judge rounds on what is built. Nothing new builds.
- `100x-grind`: judge, fix and judge again until a judge says ready to ship; a brief builds first. It stops early after three ship tests in a row that bring nothing better, at 15 rounds, or when the clock has no room.
- `100x-solo`: the whole run in this one chat, with no subagents, no helpers and no second model. It judges its own work in writing, from another chair, and says so in the report and final message.
- `100x-status`: where we are at, answered short.

### The app folder

1. Check the approved folder for the brief, project files and earlier state. Check whether it belongs to a parent repository. Where Git applies, inspect `git status --short --branch` and `git worktree list`. Preserve every pre-existing edit. Use a short approved slug (at most four lowercase hyphenated words, e.g. `tip-splitter`) consistently as the project-folder name, branch suffix and log ID wherever applicable.
2. **Standalone, only a brief:** stay in the current approved folder. The standalone convention was `main` for a new repository, not a command to change branches. Use that branch only where explicitly allowed. In a managed repo, its task-branch and in-repo worktree rules take precedence; never assume the current branch is writable.
3. **Only a brief plus old `.100x/` files:** the previous run still matters. The historical fresh-init option (`--fresh`) moved old run files and stage tags aside before initializing. The bundled operator deliberately does neither. Inspect the previous goal, state and tags without changing them. For the same task resume its matching run. For a genuinely new standalone job, reuse the approved location only if the private journal and outputs cannot collide with the old run. Otherwise use a new authorized work area (in a repo, a clean task worktree under its ignored `.worktrees/`). If that is unavailable, stop rather than move the old records.

### Starting the run

**Missing command.** The original launcher tried PATH, then the `100x` executable in the user’s home directory under `.100x/bin`. A missing fallback meant no installation and no original receipt: the owner would have to provision the verified pinned version and complete its own setup before retrying that legacy workflow. Do not search private folders, download software, run another installer or tell a MegaPack user to install the original. Use the bundled operation instead. If the bundle is unavailable, say what prerequisite is missing, preserve manual evidence and mark automated checks and receipts unavailable.

**Check before init.** In the chosen approved directory inspect whether `.megapack-100x.jsonl` already exists. If present, use `python3 -IB "$HX/100x.py" status` and `python3 -IB "$HX/100x.py" recover`. Compare the goal, boundary, open requests and review IDs with the brief, actual HEAD and tested revision. A malformed, inaccessible or mismatched record is a blocker, never permission to initialize. `init` creates just the journal; it neither imports `.100x/` nor clears a separate controller. Check before adopting a directory, even one without a journal:

```sh
python3 -IB "$HX/100x.py" handoff status
python3 -IB "$HX/100x.py" config print
```

A null pending ID or default settings do **not** prove a fresh directory. Reconcile any existing `.megapack-100x-control.json`, decision log, deadline, reminder and project notes with their owner. Do not inherit another job’s clock or create a parallel writer. Example: a `tip-splitter` brief and an earlier `.100x/` alone are not an empty project. Keep the old files, branch and tags intact. For a matching legacy-only run, report that native recovery is unavailable; use its reviewed handoff, not a blank journal posing as a resume. For a different goal with overlapping paths, start only in the separately approved empty task workspace. Neither case requires a global executable.

Only for a confirmed new job without a journal, set `goal` to the approved non-sensitive goal, then:

```sh
python3 -IB "$HX/100x.py" init "$goal"
python3 -IB "$HX/100x.py" status
```

Stop on a refusal. Check the returned goal and `next: core`. Check the project for its real stack, test commands and permitted destinations. Use only approved paths when staging; never move files or tags to force a fresh start.

### Loop finishes

Each fill round and each judged polish pass needs a named ask, a fresh review and an answer to each finding before the next loop. Follow `hundredx:100x-judge` and inspect `run.py recover` before dispatch. `run.py finish` refuses an outstanding recorded review, not an omitted one. Reconcile every owed loop yourself. A missing review is unreviewed, never clean.
