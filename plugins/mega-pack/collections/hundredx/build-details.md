<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for starting and finishing a 100x build

## Modes, the app folder, the install fallback and loop finishes

### Modes

Each mode is its own skill, and the owner picks it by calling it. A word inside a brief never picks a mode.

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

Run `100x init` in the folder you settled on. It makes `.100x/`, keeps it out of git and prints the stack, run command and deploy hints.

When it says an earlier run is here, this brief is a new run. Run `100x init --fresh`, which moves the old files and stage tags aside and starts clean.

If the shell cannot find `100x`, call `~/.100x/bin/100x`. If that is missing too, install nothing yourself. As the Claude plugin there is no checkout, so tell the owner to install the pinned release (version and checksum are on the repository's install page), then run `100x install`. Where the skill sits in a checkout, tell the owner to run `scripts/install.sh` from that checkout instead. Run no other install command in its place.

### Loop finishes

`100x finish` refuses a loop that owes a judge and has none. Every fill round ends with a fresh judge, and so does each polish pass when `polish.judge` is on.
