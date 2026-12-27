<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for starting and finishing a 100x build

## Modes, the app folder, the install fallback and loop finishes

**One entry point.** Set `HX` to the installed plugin’s absolute `toolkit/hundredx` folder. Confirm `100x.py` and its sibling `run.py` are present and trusted. `python3 -IB "$HX/100x.py" init "$goal"` delegates to `run.py`; these are alternatives, not two initialization steps. Inspect status before resuming. Do not initialize an unrelated live journal or assume a local record is an import of a legacy one.

**Old run beside a new brief.** Inspect the worktree and previous run before choosing a path. A folder holding only the new brief can normally be reused when it is the owner-approved workspace; an old `.100x` journal is state, not rubbish. Do not move its files, overwrite it or retag prior work. For a new run use a clean authorized task branch in a separate ignored worktree within the repo, or stop if that is not allowed. Follow the project’s branch rules, not a generic default. Use one short approved slug (up to four lowercase hyphenated words). In the new folder run `python3 -IB "$HX/100x.py" init "$goal"` then `python3 -IB "$HX/100x.py" status`; verify the new run and next stage. The local journal is distinct from old stage tags and does not require a global installation. Record missing kit access as a blocker, not an invitation to install another package.

**Check the folder before choosing a branch.** Derive a short ID from the deliverable (up to four lowercase hyphenated words, e.g. `invoice-export`); reuse that ID for folder, task branch suffix and log reference. A brief-only folder with old run metadata is not empty. Preserve the brief and old journal, check branch and ownership, then use an approved fresh worktree inside the repository for new code. For a new private journal use `python3 -IB "$HX/100x.py" init GOAL` (HX = absolute bundled toolkit/hundredx). Never auto-install, reset old work, or claim a missing receipt.

**Protect existing work before starting.** Verify which directory, checkout and branch the owner authorized. A directory with only a brief may still be inside an existing repository. Use the project’s branch and worktree rules. Run `run.py status` before any initialization; resume existing state or choose a fresh owned directory. `run.py init GOAL` refuses to overwrite the old journal. No automatic archival, forced fresh start or assumption that main is writable.

### Modes

For a mode-selection question, name the invocation, explain what it does, and state the boundary: only explicit invocation selects a mode, never a word inside a brief. The names below are original skill names. In this pack use the corresponding `hundredx:` playbook, not an uninstalled slash command.

- `100x`: a fix, a feature or an app, sized by Stage 0.
- `100x-cook`: one sentence in, a finished product out. It builds and goes on until a fresh judge says it is ready to ship.
- `100x-mockup`: your idea as running code, fast; only the moment has to work. It runs no judges and ignores any time, versions or rounds of judging in the message. It ends UNREVIEWED and says so on its card and in the final message.
- `100x-wrapup`: deadline mode; the main path works, the rest is hidden.
- `100x-overnight`: you are leaving; watchdog on, clock set, briefs run as children.
- `100x-report`: what finished, ranked, with a gallery. Nothing builds.
- `100x-setup`: one question, tell me your models; they get sorted into jobs.
- `100x-continue`: pick up the unfinished run in this folder.
- `100x-judge`: judge rounds on what is built. Nothing new builds.
- `100x-grind`: judge, fix and judge again until a judge says ready to ship; a brief builds first. It stops early after three ship tests in a row that bring nothing better, at 15 rounds, or when the clock has no room.
- `100x-solo`: the whole run in this one chat, with no subagents, no helpers and no second model. It judges its own work in writing, from another chair, and says so in the report and final message.
- `100x-status`: where we are at, answered short.

### The app folder

For a new standalone job, stay in the approved current folder when it is empty or holds only the brief. Reuse a slug of at most four lowercase hyphenated words, such as `tip-splitter`, for folder, branch suffix and log ID when permitted. In a repository follow its task-branch and worktree policy even if the current folder looks empty. Stage only your authorized files. A historical default of main is not permission to edit main.

### Starting the run

From the approved directory, inspect the current run first. If the journal exists use `python3 -IB "$HX/run.py" recover` and compare the goal, boundary, outstanding requests and review IDs with the actual revision. Check the project for its real stack and test commands; the helper does not discover deploy targets.

Only if there is no journal and this is an authorized new run, use `python3 -IB "$HX/run.py" init "GOAL"`. A malformed or inaccessible journal is a blocker, not an empty directory. Never move old files or tags aside to get a fresh start.

If the bundled helper cannot run, report the missing prerequisite. Work from these steps with an explicit record of checks; do not claim an automated receipt or install anything.

### Loop finishes

Each fill round and each judged polish pass needs a named ask, a fresh review and an answer to each finding before the next loop. Follow `hundredx:100x-judge` and inspect `run.py recover` before dispatch. `run.py finish` refuses an outstanding recorded review, not an omitted one. Reconcile every owed loop yourself. A missing review is unreviewed, never clean.
