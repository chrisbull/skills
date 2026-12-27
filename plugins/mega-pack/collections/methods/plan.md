# Implementation plans

## Write a plan another contributor can execute

**Announce at start:** "I'm using the writing-plans skill to create the implementation plan."

**Context:** if you work in an isolated worktree, it should have been created with `superpowers:using-git-worktrees` at execution time.

Write for an engineer who has not seen this codebase or this spec. Assume idiomatic code in the project's language once they know the exact interface and test; document the decisions they cannot make alone: files, names, signatures, spec values and the tests that prove each task. Give the whole plan as bite-sized tasks: DRY, YAGNI, TDD, frequent commits.

Start from the approved spec and outcome, not a file list; state the reading you take. Check the actual entry points, related tests, conventions and commands before planning. Name missing evidence instead of inventing paths or files. Plan-only work produces no implementation; provide the plan inline unless a file is authorized.

**Scope check:** if the spec covers several independent subsystems, suggest one plan per subsystem; each must produce working, testable software on its own. Separate independent projects that can ship on their own.

**Where it goes:** in a repo, save the plan as `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` (user preferences override); for plan-only work, provide it inline.

**Plan header:** `Goal | Architecture | Tech Stack | Spec link | Global Constraints copied verbatim from the spec | outcome and exclusions | acceptance examples | verification and review gates | rollback boundary`. Open it with a note that names the required sub-skill (`subagent-driven-development` or `executing-plans`) and says steps use checkboxes. Add a **Review Focus** section: five uncovered input classes or failure modes the spec implies that most likely bite a user, one line each, with the expected behavior. Pin each to a test in the task that owns the code.

**Structure.** Before defining tasks, map each file to one responsibility and group files that change together. A task is the smallest unit with its own test cycle. Split by responsibility, not by technical layer. Follow the patterns already in the codebase; don't restructure a large file unilaterally. Fold setup and docs into the task that owns the behavior. Split when a reviewer could accept one result while rejecting another.

Use this card for each independently testable result. In a plan file, head each card `### Task 3: outcome` so one task can be pulled out by number:

```text
ID / outcome / prerequisite IDs
**Files:** Create, Modify (with line ranges where known), Test paths
**Interfaces:** Consumes and Produces, with exact names, parameters, units, return types and errors
[ ] Name a failing example and write its assertions as code, with literal expected values.
[ ] Give the focused command and the specific failure expected on the old behavior.
[ ] State the smallest change, including any algorithm or wording fixed by the spec.
[ ] Repeat the command; specify passing assertions, then wider checks and expected results.
[ ] Inspect scope, update affected docs and identify the permitted checkpoint.
[ ] Commit: the exact git add paths and the commit message.
```

Each step is one checkable action: write the failing test, run it to see it fail, implement the minimal code, run it to see it pass, then commit. A later task refers to an earlier task's Interfaces block rather than repeating its code.

For a pure move or rename, use passing characterization checks on both sides instead of new failing tests. For example, if a parser feeds a view, specify `read_count(raw: str) -> int` raising `ValueError` outside 1–8. Pin `assert read_count('8') == 8` and rejection of `'9'`; `pytest -q tests/test_count.py -k ceiling` should expose the missing rejection, then pass with the named case selected. Give the view task the same error type and a visible message assertion. Use real project commands in the final plan.

**Before handing off:** trace each requirement to a task and an assertion. Run a producer and consumer consistency check: compare each producer with all its consumers, including defaults and version support, and check type and name consistency across tasks. Rank up to five likely missing failure cases (empty, retry, interrupted write, old input, permission loss) and assign a test to the owner of each relevant case. Remove placeholders, duplicated implementation and unneeded features. Mark each assumption, and whether a shipped mistake would be costly. **Step scan:** each step must let the implementer write exactly one reasonable thing; a line that decides nothing is a gap, and a body the signature and tests already determine is a transcript. **Proportion:** a plan several times longer than its spec is a transcript of the program: replace bodies with signatures, test names and assertions where the step stays unambiguous.

**Execution handoff:** give the plan's location or text, unresolved assumptions and the first ready task. Ask the user to choose subagent-driven or inline execution, with your recommendation and its rationale. Where the choice is genuinely open, explain the cost of independent per-task review versus inline work with a final review. Name the required sub-skill for the chosen mode and honor its required review. A plan is not dispatch authority.

## Carry out a plan inline and recover progress

Use when the existing process assigns implementation here. No worker dispatch. Read the plan and spec once, note the global constraints, and load the test-driven-development method before Task 1. Reconfirm permitted scope, isolated checkout, starting revision, current spec and plan version. Use the using-git-worktrees method to create or verify the isolated checkout. Inventory the named checks before edits. Compare tasks sharing files or interfaces in a row per dependency: `producer and promise | consumer and expectation | mismatch | resolution`. Check each task's test against its own promised result. A plan that disagrees with the approved spec needs a correction, not code that violates the spec. If the spec is unavailable, mark assumptions provisional; stop on material uncertainty.

Keep one progress record for this plan in an authorized tracker or private project scratch, not a shared basename. Include plan identity and revision, worktree, branch and original base. Where persistence is disallowed, use an inline checkpoint and disclose that recovery requires the handoff.

```text
Task / state / starting commit or snapshot / current head and outstanding edits
Step / expected → observed / command, selected tests, result / evidence location
Decision / reason and authority / consequence if wrong / affected later tasks
Review round / open findings / next safe action
```

1. On resume, match the record to plan and checkout, then reconcile with history, the diff including uncommitted work, prior test evidence and any current owner. Leave foreign records alone. Skip confirmed completions. A commit without a result is not completion: resume at the first unverified step. If the record is missing, reconstruct from history and recheck doubtful results. Never clear ignored files to reset progress.
2. Read the exact task and relevant decisions. Capture its base **before** editing. Follow each step red then green: watch the intended test fail, correct the cause, then compare every Expected line with a fresh run. On mismatch, distinguish a broken fixture, an implementation defect and an incorrect plan. Route a code-wrong outcome to the systematic-debugging method and isolate it before patching. Record small reversible corrections and notify affected consumers. Pause for unresolved authority, sensitive side effects, unsafe changes or a blocker that invalidates the plan.
3. Require every named case to exist and run, final task checks to pass, deviations to be explained and required reviews to hold. Record the entire range, not just the last commit. Checkpoint only as allowed. Continue ready tasks without routine permission prompts. Redirect long output to a log and read its tail, not the whole output.
4. Review the combined change from the original base against the spec and deferred findings. Give the final reviewer the plan's Review Focus section and the ruling list, on the most capable model available. Obtain required independent review through the project process, or label a self-check as a self-review. Treat the reviewer's severity labels as advice; handle the Declined-to-judge list as rulings. Govern every completion claim with the verification-before-completion method: rerun the exact command on the current result. Then hand off to finishing-a-development-branch with changes, evidence, decisions with consequences, blockers and next step. Do not equate finishing tasks with permission to merge.

Only four things stop the run: an irreversible or destructive operation, a security-sensitive action, an outside side effect that needs approval first (a merge, a push to a shared branch, a publish), and a plan so broken that every path is a guess. Anything else is a ruling: record `Ruling: decision — why — cost if wrong`, then continue. After the final review, fix Critical and Important findings in one pass, each with a test that failed first. Record Minor findings as deferred. Label a self-review as a self-review. The final message lists every ruling and every deferred item. Never skip watching a test fail, never work from memory of the brief rather than the brief itself, and keep the final review.

If the project provides the shared `sdd-workspace`, `task-start`, `task-done` or `review-package` helpers (from subagent-driven-development), use them in place of the recipe below.

### Keep the record with plain shell and Git

Run these from the checkout being changed. Each block starts a new shell, so the saved starting commit lives in a file. The folder checksum keeps two plans named `plan.md` apart.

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

Spell the plan path the same way each time. After the work, let the test result decide whether a line is written:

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
