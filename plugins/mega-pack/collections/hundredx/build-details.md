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
3. **Only a brief plus old `.100x/` files:** the previous run still matters. The historical fresh-init option (`--fresh`) moved old run files and stage tags aside before initializing. The bundled operator deliberately does neither. Inspect the previous goal, state and tags without changing them. For the same task resume its matching run. For a genuinely different task with old run files, use a separate confirmed work area. In a repo, use a clean task worktree under its ignored `.worktrees/` as shown below. Without Git, use a different approved empty folder or stop. Never move the old records or create a repository inside another one to get around this check.

### Starting the run

**Missing command.** The original launcher tried PATH, then the `100x` executable in the user’s home directory under `.100x/bin`. A missing fallback meant no installation and no original receipt: the owner would have to provision the verified pinned version and complete its own setup before retrying that legacy workflow. Do not search private folders, download software, run another installer or tell a MegaPack user to install the original. Use the bundled operation instead. If the bundle is unavailable, say what prerequisite is missing, preserve manual evidence and mark automated checks and receipts unavailable.

**Check before init.** In the chosen approved directory inspect whether `.megapack-100x.jsonl` already exists. If present, use `python3 -IB "$HX/100x.py" status` and `python3 -IB "$HX/100x.py" recover`. Compare the goal, boundary, open requests and review IDs with the brief, actual HEAD and tested revision. A malformed, inaccessible or mismatched record is a blocker, never permission to initialize. `init` creates just the journal; it neither imports `.100x/` nor clears a separate controller. Check before adopting a directory, even one without a journal:

```sh
python3 -IB "$HX/100x.py" handoff status
python3 -IB "$HX/100x.py" config print
```

A null pending ID or default settings do **not** prove a fresh directory. Reconcile any existing `.megapack-100x-control.json`, decision log, deadline, reminder and project notes with their owner. Do not inherit another job’s clock or create a parallel writer. Example: a `tip-splitter` brief and an earlier `.100x/` alone are not an empty project. Keep the old files, branch and tags intact. For a matching legacy-only run, report that native recovery is unavailable; use its reviewed handoff, not a blank journal posing as a resume. For a different goal with overlapping paths, start only in the separately approved empty task workspace. Neither case requires a global executable.

**Example: “Build a tip splitter here.”** Use `tip-splitter` as the run slug, not as an instruction to make another folder. In an existing Git workspace check `git status --short --branch`, `git branch --show-current` and `git tag --list '100x/*'` before any write. An approved, genuinely unused standalone checkout already on `main` can stay there if its rules allow. A managed repo stays on its assigned task branch. A new slug does not isolate `STATE.md`, the private log or old stage tags. With old records, decide **resume / separate new job / blocked** first. No launcher on PATH or at the old fallback means original setup is unavailable; it does not change that decision.

### Fresh start without moving the old run

**Worked case: a different, approved task in a managed repo.** The owner confirmed `tip-splitter`, the new folder and the task branch. `repo` is the verified absolute main checkout containing the old run, `base` is the independently reviewed full commit of local `main`, `HX` is the trusted absolute bundled toolkit and `goal` is the approved non-sensitive goal from the brief. Do **not** derive the base from the dirty checkout’s HEAD or execute text from the brief. For a truly empty approved standalone folder use only the init and readback below, not this worktree procedure.

1. Inspect `git -C "$repo" worktree list --porcelain`, `git -C "$repo" status --short --branch --untracked-files=all` and `git -C "$repo" check-ignore -v --no-index -- .worktrees/`. Require an unused, unregistered destination under the repo’s own ignored `.worktrees/`, trusted checkout hooks and filters, no operation in progress and no concurrent writer. Check the target folder and branch are authorized before creating either. Leave the source branch and every edit alone. The sample has an untracked `brief.md` and exactly two approved, non-sensitive old records: `.100x/STATE.md` and `.100x/project.md`. Confirm that inventory first. If it differs, account for each authorized record explicitly or stop; never hash unknown or secret files. `hash-object` without a write flag compares bytes without copying them or storing a Git object.
2. Worktrees share tags. Keep old tags (e.g. `100x/core`) untouched. This example reserves the distinct **name** `100x/tip-splitter/...` for any later, separately authorized tags; it creates none. If a required tag is already taken, a shared tag prefix collides, or the project requires reusing an old tag, stop. Do not rename or replace it.
3. Run this block on its own, once. It checks the source, creates only the approved task branch and worktree from `base`, then checks even ignored and tracked state before initialization. A failure stops the procedure; inspect any partial worktree rather than retrying blindly.

```sh
(
  set -eu
  fresh="${repo:?}/.worktrees/tip-splitter"
  test "$(git -C "$repo" rev-parse --show-toplevel)" = "$repo"
  test "$(git -C "$repo" rev-parse --verify 'refs/heads/main^{commit}')" = "${base:?}"
  test -n "${goal:?}"
  test -f "${HX:?}/100x.py"
  git -C "$repo" check-ignore -q --no-index -- .worktrees/
  test ! -L "$repo/.worktrees"
  test ! -e "$fresh" && test ! -L "$fresh" || exit 1
  test ! -L "$repo/.100x"
  for file in brief.md .100x/STATE.md .100x/project.md; do
    test -f "$repo/$file" && test ! -L "$repo/$file" || exit 1
  done
  test "$(git -C "$repo" ls-files --others --exclude-standard -- brief.md)" = brief.md
  source_state() {
    git -C "$repo" branch --show-current &&
    git -C "$repo" rev-parse HEAD &&
    git -C "$repo" for-each-ref --format='%(refname) %(objectname)' refs/tags &&
    git -C "$repo" hash-object --no-filters -- brief.md .100x/STATE.md .100x/project.md &&
    git -C "$repo" status --porcelain=v1 --untracked-files=all
  }
  before=$(source_state)
  branches=$(git -C "$repo" branch --list task task/tip-splitter 'task/tip-splitter/*')
  tags=$(git -C "$repo" tag --list 100x 100x/tip-splitter '100x/tip-splitter/*')
  prior=$(git -C "$repo" ls-tree --name-only "$base" -- brief.md .100x .megapack-100x.jsonl .megapack-100x-control.json .megapack-100x-receipts.jsonl .megapack-night)
  test -z "$branches$tags$prior"
  git -C "$repo" worktree add -b task/tip-splitter "$fresh" "$base"
  test "$(git -C "$fresh" rev-parse --show-toplevel)" = "$fresh"
  test "$(git -C "$fresh" branch --show-current)" = task/tip-splitter
  test "$(git -C "$fresh" rev-parse HEAD)" = "$base"
  state=$(git -C "$fresh" status --porcelain=v1 --untracked-files=all --ignored)
  test -z "$state"
  cd "$fresh"
  for file in brief.md .100x .megapack-100x.jsonl .megapack-100x-control.json .megapack-100x-receipts.jsonl .megapack-night; do
    test ! -e "$file" && test ! -L "$file" || exit 1
  done
  after=$(source_state)
  test "$before" = "$after"
  python3 -IB "$HX/100x.py" init "$goal"
  python3 -IB "$HX/100x.py" status
  after=$(source_state)
  test "$before" = "$after"
  printf 'Source records, brief, branch and tags unchanged. New worktree: %s\n' "$fresh"
)
```

4. Require success, the exact goal and `next: core`. The subshell returned to the original directory. The untracked brief stays there: use the authorized brief **in place** to write the new scoped prompt later. Do not copy, move, stage or archive it. For this new standard run only, verify the new branch and base again and log the evidence **in the new worktree**:

```sh
(
  set -eu
  cd "${repo:?}/.worktrees/tip-splitter"
  test "$(git branch --show-current)" = task/tip-splitter
  test "$(git rev-parse HEAD)" = "${base:?}"
  python3 -IB "$HX/run.py" log "Started tip-splitter separately at $base; verified prior records, brief and tags unchanged"
  python3 -IB "$HX/run.py" report
)
```

Read back the goal and one start note with the reviewed base. Continue in the confirmed new worktree, never in the dirty source. A lost response means inspect `status`, `recover` and `run.py report` there first, not another init or another note. A mismatch means stop and preserve both locations. This is a new journal, not an archive, reset or resume. Check the project’s actual stack, test commands and allowed destinations before building.

### Loop finishes

Each fill round and each judged polish pass needs a named ask, a fresh review and an answer to each finding before the next loop. Follow `hundredx:100x-judge` and inspect `run.py recover` before dispatch. `run.py finish` refuses an outstanding recorded review, not an omitted one. Reconcile every owed loop yourself. A missing review is unreviewed, never clean.
