# Implementation plans

## Write a plan another contributor can execute

**Announce at start:** "I'm using the writing-plans skill to create the implementation plan."

**Context:** check that an isolated worktree was created with `superpowers:using-git-worktrees` at execution time.

Write for an engineer who has not seen this codebase or this spec. Assume idiomatic code once they know the exact interface and test. They will make a reasonable choice wherever the plan leaves one open, so document the decisions they cannot make alone: files, names, signatures, spec values and the tests that prove each task. Give the whole plan as bite-sized tasks applying DRY (no duplicated implementation), YAGNI (no unneeded features), TDD and frequent commits.

Check entry points and conventions before planning; name missing evidence rather than inventing paths. Plan-only work produces no implementation: give the plan inline unless a file is authorized.

**Scope check:** if the spec covers several independent subsystems, suggest one plan per subsystem, each producing working, testable software.

**Save to:** `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md` (user preferences override).

**Plan header:** a title, then Goal, Architecture, Tech Stack, Spec link, and Global Constraints copied verbatim from the spec, which every task implicitly includes. Add a note for agentic workers that names the required sub-skill (`subagent-driven-development` or `executing-plans`) and says steps use checkbox syntax.

**Review Focus:** five uncovered input classes or failure modes the spec implies and that most likely bite a user, one line each with the expected behavior. Spec silence on an input is not permission for it to break the program. Pin each to a test in the task that owns the code.

**Structure.** Before defining tasks, map every file to be created or modified, with its one clear responsibility, and group files that change together; prefer small, focused files. A task is the smallest unit with its own test cycle and reviewer gate. Each task ends with an independently testable deliverable. Fold setup, configuration, scaffolding and docs into the task that needs them; split only where a reviewer could reject one task while approving its neighbour. Split by responsibility, not by technical layer. Follow existing patterns and don't restructure a large file unilaterally, but include a split when a modified file has grown unwieldy.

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

Each step is one checkable action: write the failing test, run it to see it fail, implement the minimal code, run it to see it pass, then commit. Test steps carry the test name and assertions as code, with the spec's exact values. Code steps carry the exact signature, file and spec-pinned values; write a body only for an algorithm the signature and tests do not determine, or exact copy the spec fixes. Verification steps give the command and the output that means it passed. Later tasks refer to an earlier task's Interfaces block rather than repeating its code.

For a pure move or rename, use passing characterization checks on both sides instead of new failing tests.

**Before handing off:** run the self-review yourself as a checklist, not a subagent dispatch. Fix issues inline and add a task for any uncovered requirement, without a re-review round.
- **Spec coverage:** point to a task for each requirement and list any gaps.
- **Step scan:** each step must let the implementer write exactly one reasonable thing. Undecided lines ("TBD", "handle edge cases", "add validation") are defects; a body the signature and tests already determine is a transcript.
- **Type consistency:** names, signatures and types match across tasks.
- **Review Focus:** each listed input class has a test; an empty section means you checked and found none.
- **Proportion:** a plan several times longer than its spec is a transcript; replace bodies with signatures, test names and assertions where the step stays unambiguous.

Also run a producer and consumer check, including defaults and version support; mark each assumption and whether a shipped mistake would be costly; rank up to five likely failure cases (empty, retry, interrupted write, old input, permission loss) and give each a test.

**Execution handoff:** link the plan's location or text, unresolved assumptions and the first ready task for review, and wait for that review before implementation. If the user has already named an execution method, ask whether the plan captures what they want, then use that method. Otherwise ask them to choose, with your recommendation and a one-sentence reason (task dependency, task count, cost of a shipped mistake):
- **Subagent-driven:** a fresh subagent per task and a fresh reviewer per task, then a whole-branch review. Most thorough; costs a fresh context per task and per review. REQUIRED SUB-SKILL: `superpowers:subagent-driven-development`.
- **Native (inline):** you implement every task in this session, then one fresh reviewer checks the whole branch. Cheapest and fastest; no independent review until the end. REQUIRED SUB-SKILL: `superpowers:executing-plans`.

A plan is not dispatch authority.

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
