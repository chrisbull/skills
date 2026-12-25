# Implementation plans

## Write a plan another contributor can execute

Start from the approved outcome, not a list of files to touch. Check the repository's actual entry points, related tests, conventions and commands. Name missing evidence instead of inventing a path. Plan-only means no implementation; provide the plan inline unless a file is authorized. Separate independent projects that can ship on their own.

**Plan header:** `Outcome and exclusions | spec revision | approach and existing stack | exact global limits | acceptance examples | verification and review gates | rollback boundary`. Map each file to its responsibility and group files that change together. Put setup and docs with the behavior that needs them. Split when a reviewer could accept one result while rejecting another.

Use this card for each independently testable result. In a plan file, head each card `### Task 3: outcome` so one task can be pulled out by number:

```text
ID / outcome / prerequisite IDs / create, edit and test paths
Consumes → produces: exact names, parameters, units, return types and errors
[ ] Name a failing example and write its assertions with literal expected values.
[ ] Give the focused command and the specific failure expected on the old behavior.
[ ] State the smallest change, including any algorithm or wording fixed by the spec.
[ ] Repeat the command; specify passing assertions, then wider checks and expected results.
[ ] Inspect scope, update affected docs and identify the permitted checkpoint.
```

For a pure move or rename use passing characterization checks on both sides instead. For example, if a parser feeds a view, specify `read_count(raw: str) -> int` raising `ValueError` outside 1–8. Pin `assert read_count('8') == 8` and rejection of `'9'`; `pytest -q tests/test_count.py -k ceiling` should expose the missing rejection, then pass with the named case selected. Give the view task the same error type and a visible message assertion. Use real project commands in the final plan.

Before handing off, trace each requirement to a task and assertion. Compare each producer to all consumers, including defaults and version support. Rank up to five likely missing failure cases (empty, retry, interrupted write, old input, permission loss); assign a test to the owner of each relevant case. Remove placeholders, duplicated implementation and unneeded features. Give the plan location or text, unresolved assumptions and first ready task. Honor chosen execution mode and required review. Where genuinely open, explain the cost of independent per-task review versus inline work with a final review. A plan is not dispatch authority.

## Carry out a plan inline and recover progress

Use when the existing process assigns implementation here. No worker dispatch. Reconfirm permitted scope, isolated checkout, starting revision, current spec and plan version. Inventory the named checks before edits. Compare tasks sharing files or interfaces in a row per dependency: `producer and promise | consumer and expectation | mismatch | resolution`. Check each task's test against its own promised result. A plan that disagrees with the approved spec needs a correction, not code that violates the spec. If the spec is unavailable, mark assumptions provisional; stop on material uncertainty.

Keep one progress record for this plan in an authorized tracker or private project scratch, not a shared basename. Include plan identity and revision, worktree, branch and original base. Where persistence is disallowed use an inline checkpoint and disclose that recovery requires the handoff.

```text
Task / state / starting commit or snapshot / current head and outstanding edits
Step / expected → observed / command, selected tests, result / evidence location
Decision / reason and authority / consequence if wrong / affected later tasks
Review round / open findings / next safe action
```

1. On resume match the record to plan and checkout, then reconcile with history, diff including uncommitted work, prior test evidence and any current owner. Leave foreign records alone. Skip confirmed completions. A commit without a result is not completion: inspect what exists and resume at the first unverified step. If the record is missing, reconstruct from history and recheck doubtful results, not external actions. Never clear ignored files to reset progress.
2. Read the exact task and relevant decisions. Capture its base **before** editing. For changed behavior observe the intended failing test, correct the cause, then compare every expected result with a fresh run. On mismatch distinguish a broken fixture, implementation defect and incorrect plan; isolate before patching. Record small reversible corrections and notify affected consumers. Pause for unresolved authority, sensitive side effects, unsafe changes or a blocker that invalidates the plan.
3. Require every named case to exist and run, final task checks to pass, deviations to be explained and required reviews to hold. Record the entire range, not just the last commit. Checkpoint only as allowed. Continue ready tasks without routine permission prompts.
4. Review the combined change from the original base against the spec and deferred findings. Obtain required independent review through the project process; label a self-check honestly. Verify corrected behavior and rerun the applicable suite. Hand off changes, evidence, decisions with consequences, blockers and next step before retiring any owned scratch. Do not equate finishing tasks with permission to merge.

Only four things stop the run: an irreversible or destructive operation, a security-sensitive action, an outside side effect that needs approval first (a merge, a push to a shared branch, a publish), and a plan so broken that every path is a guess. Anything else is a ruling: record `Ruling: decision — why — cost if wrong`, then continue. After the final review, fix Critical and Important findings in one pass, each with a test that failed first. Record Minor findings as deferred, not fixed. Label a self-review as a self-review. The final message lists every ruling and every deferred item.

### Keep the record with plain shell and Git

Where scratch files are allowed, these commands replace a helper script. Run them from the checkout being changed. Each block works in a new shell, because the starting commit is kept in a file. The folder name includes a checksum of the plan path, so two plans called `plan.md` don't share progress.

```sh
plan=docs/plan.md n=3
work="$(git rev-parse --show-toplevel)/.megapack/$(basename "$plan" .md)-$(printf %s "$plan" | cksum | cut -d' ' -f1)"
mkdir -p "$work" && printf '*\n' > "$work/.gitignore"
[ -f "$work/progress.md" ] || echo "Plan: $plan" > "$work/progress.md"
awk -v n="$n" '/^(```|~~~)/ { code = !code }
  !code && /^#+ +Task +[A-Za-z]*[0-9]/ { id = $3; sub(/[:.]+$/, "", id); on = (id == n) }
  on' "$plan" > "$work/task-$n.md"
[ -s "$work/task-$n.md" ] || echo "no 'Task $n' heading in $plan"
[ -s "$work/task-$n.base" ] || git rev-parse HEAD > "$work/task-$n.base"   # kept when you resume
cat "$work/task-$n.base"
```

Always spell the plan path the same way, relative to the root. Read the extracted task even if you remember it. After the work, let the test result decide whether a line is written:

```sh
plan=docs/plan.md n=3
work="$(git rev-parse --show-toplevel)/.megapack/$(basename "$plan" .md)-$(printf %s "$plan" | cksum | cut -d' ' -f1)"
base=$(cat "$work/task-$n.base")
check() { npm test -- tests/count.test.js; }   # this task's command
if [ -z "$base" ]; then
  echo "Task $n: no saved start; run the first block before the work"
elif check > "$work/task-$n.log" 2>&1; then
  echo "Task $n: complete | $base..$(git rev-parse HEAD) | uncommitted files: $(git status --porcelain | wc -l | tr -d ' ')" >> "$work/progress.md"
else
  echo "Task $n: not recorded"
fi
[ -f "$work/task-$n.log" ] && tail -n 15 "$work/task-$n.log"
```

Read the tail either way. An exit code of zero with no tests selected is not a pass; remove that line. Add decisions as `Task 3: decision | reason | cost if wrong`. At the end, copy every decision and postponed finding into the handoff, then delete only this plan's folder. `git clean -fdx` deletes it too, so recover from history if it is gone.
