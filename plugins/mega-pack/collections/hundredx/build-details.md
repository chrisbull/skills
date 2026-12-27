<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for starting and finishing a 100x build

## Modes, the app folder, the install fallback and loop finishes

**Protect existing work before starting.** Verify which directory, checkout and branch the owner authorized. A directory with only a brief may still be inside an existing repository. Use the project’s branch and worktree rules. Run `run.py status` before any initialization; resume existing state or choose a fresh owned directory. `run.py init GOAL` refuses to overwrite the old journal. No automatic archival, forced fresh start or assumption that main is writable.

For a new standalone job in a folder containing only the brief, stay there. The upstream default branch is main; existing worktree and branch rules take precedence. Reuse one slug of up to four lowercase hyphen-separated words for folder, branch suffix and log ID. Never overwrite an earlier run to implement this convention.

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

For an app (something new, several features at once, or a rewrite), work in the current folder when it is empty or holds only the brief. Otherwise work in `./<slug>/`, on the main branch. In a repo with history, use branch `100x/<slug>`, stage only the files you changed, and leave the owner's uncommitted files untouched. The slug is the goal in at most four lowercase hyphenated words, like `tip-splitter`, made once and reused for the folder, the branch and the log id.

### Starting the run

Start with `python3 -IB "$HX/run.py" init "GOAL"` from the bundled guide. Read the local project for its actual stack and test commands. The helper does not discover deploy targets.

An earlier journal is not permission to reset it. Check its goal and resume the matching run or choose a fresh approved folder.

If the bundled helper cannot run, report the missing prerequisite. Work from these steps with an explicit record of checks; do not claim an automated receipt or install anything.

### Loop finishes

`100x finish` refuses a loop that owes a judge and has none. Every fill round ends with a fresh judge, and so does each polish pass when `polish.judge` is on.
