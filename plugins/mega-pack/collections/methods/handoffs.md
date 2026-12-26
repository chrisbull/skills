# Work contracts for an existing coordinator

## Separate parallel work from shared causes

Use these checks to design assignments, not to launch agents. `projects-task-router` owns eligible execution. Honor read-only, plan-only, worker, budget and no-delegation restrictions. If no controller or worker is available, provide the breakdown or handle authorized work inline; never simulate a delegation.

1. Cluster symptoms by likely cause, not by file count. Reproduce one representative failure per cluster. If all failures started at the same setup step, diagnose that step first. For each cluster list `question | required inputs | files read/written | mutable resources | output | acceptance test | owner`.
2. Draw a dependency whenever one output feeds another or one assignment can change what another reads. Include ports, test databases, shared fixtures, clocks, generated files, caches, quotas and external effects. A separate branch does not prevent two suites from resetting the same database. Use isolated fixtures or serialize. Give a shared contract one owner; freeze shape, errors and examples before parallel consumers start.
3. Recommend a concurrent wave only for independent questions or disjoint changes with bounded checks. Combine small identical edits under one checklist. Keep coupled work together; avoid the cost of parallel reviews when setup dominates. Respect resource limits. Name one integrator for shared files and final behavior, and end the wave with a combined test that runs every returned change together.

In plan-only or read-only requests, label each wave as proposed, state that no workers were started, and list the evidence each worker returns. Don't split when failures share a cause, when judging needs the whole system's state, when the cause is still unknown, or when workers would touch the same files or resources. If the coordinator sends several independent assignments, put them in one response so they run together. Example: "Fix the 3 failing tests in tests/export.test.ts. Find the root cause first; do not just raise timeouts. Return the cause and the changed files."

**Assignment card:** `ID / base / symptom and smallest reproducer / expected result / owned paths and resources / forbidden changes and side effects / limits and stop signal / return cause, changed locations, proof and unknowns`. For an intermittent failure explicitly forbid hiding it with retries or wider timeouts. Provide just the relevant sanitized facts, not the session.

**Join:** compare actual ranges, file lists and contract assumptions before combining. On overlap stop both edits and reconcile ownership, not just merge markers. Integrate in dependency order through the permitted process. Spot-check a representative result from each family for a repeated mistaken assumption, rerun focused tests together, then the full required suite. Record unapplied items and any disagreement. A missing reply says nothing about whether a change occurred.

## Gate delegated implementation and resume interrupted reviews

This is a handoff format for a plan already assigned to a coordinator. No new controller, worker launch or nested delegation. Keep task identity, plan revision, starting base, workspace, owner, attempt count and last verified state in the permitted progress record. Match those fields to actual history and live ownership after a restart. Check for a returned patch, partial changes and outstanding side effects before continuing. A timeout is not a cancellation. Resume the next open step or fix round; don't repeat completed tasks or reset the retry count.

**Preflight.** Cross-check each task's tests against its promised behavior and each shared file or interface against neighboring tasks. Record conflicts and corrections against the approved spec before giving out work. Separate decisions from mechanics: batch repetitive edits with explicit per-file expectations; isolate tasks needing distinct judgment or rollback. Fit effort to uncertainty and budget, reserving independent judgment for consequential changes.

Model tier per role: mechanical edits get the least capable model that can do them, integration and judgment tasks a stronger one, and architecture and final review the most capable. Always set the model explicitly; an omitted one inherits the session's.

```text
Implementer: ID, exact outcome, global constraints, dependencies and accepted decisions.
Work only in <assigned tree> at <base>, within <write set>. No delegation or publication.
Inputs, output contract, failure cases, tests and required gates: <specific list>.
Stop on <authority, conflicting contract, unsafe operation, budget>. Self-check the diff.
Return: state | range or patch | files vs checklist | evidence before/after | concerns | next need.
```

- **Ready:** verify the actual change, ownership and test evidence before review. For a patch check its expected base and integrity before authorized application. A report alone isn't a change.
- **Concerns:** separate scope or correctness doubts from optional observations. Resolve the former before acceptance; carry the latter to the final review.
- **Missing context:** supply the precise contract, example or failed check; don't just repeat the brief.
- **Blocked:** distinguish missing permissions, bad plan, excessive scope and reasoning difficulty. Stop on authority gaps. Otherwise correct the spec mismatch, shrink the assignment or recommend fresh expertise through the same controller. Don't retry unchanged.

**Independent review card:** `Read-only; no delegation. Compare <base..head plus outstanding diff> to <brief and constraints>. Report first missing, extra or misinterpreted behavior per file, then quality, test gaps and integration risks. Cite location, consequence and smallest check. Mark what this evidence cannot establish.` Resolve cross-task or unchanged-code unknowns at the integration boundary; they are not implicit passes.

**Correction card:** `Open finding IDs and evidence | decisions already made | fix baseline | permitted scope | covering tests and output | new range`. Group related fixes; check that the update answers the original failure. Re-review that range for the named gaps and regressions introduced by the correction. Defer minor observations explicitly, not actual contract failures. Use project limits; absent a stricter rule, rounds 1-3 resume the same implementer, rounds 4-5 go to a fresh, stronger one, and the task stops after five. At the stop, record a ruling (decision, why, cost if wrong) or park the task with its state. Escalate unresolved disagreements through required arbitration with both arguments, evidence and cost of reversal. Exhausting a budget is not acceptance.

**Files, not pasted text.** Give each writer its own worktree when two may run at once. Keep one scratch folder per plan, using the commands in `superpowers:executing-plans`, with the task text, the worker's report and the review file. Pass paths, so long text stays out of the coordinator's context. Build the review file from the base saved before the task, never from `HEAD~1`:

```sh
# work and n: as in the plan record; round: 1 for the first review
head=$(git rev-parse HEAD) round=1
base=$(cat "$work/task-$n.base")
if [ "$base" != "$head" ] && git merge-base --is-ancestor "$base" "$head"; then
  { git log --reverse --format='%h %an: %s' "$base..$head"
    git diff --stat --patch --unified=15 "$base" "$head"; } > "$work/task-$n-round-$round.diff"
else
  echo "nothing to review: the head commit must come after the saved start"
fi
```

It leaves out uncommitted work, so commit first or attach that diff separately. For a re-review, raise `round` and set `base` to the last commit the reviewer saw. Ask for one verdict per finding, `fixed` or `still open`, plus anything the correction broke. Log each round as `Task 3: round 2 of 5 | fixed | still open | range`. In other version control systems, produce the same three parts: change list, file summary and full diff.

Before release, have the coordinator reconcile all tasks against the full spec and original base, including deferred items and neighboring consumers. Group final corrections into one scoped pass, recheck the diff and integrated suite, then surface remaining blockers instead of opening an endless review loop. Return the decisions, reasons, downside if wrong, evidence and outstanding owners. List anything that could not be verified as unverified, with the missing evidence. A local self-check never substitutes for required independent review.
