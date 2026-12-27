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

This is a handoff format for a plan already assigned to a coordinator. No new controller, worker launch or nested delegation. When a reviewer cannot verify a behavior from the diff, explicitly assign that check to the integrator. Require a focused compatibility test using a prior input and the integrated change before closing the finding. Record missing scope separately from missing evidence. Keep task identity, plan revision, starting base, workspace, owner, attempt count and last verified state in a progress ledger. After a restart, match those fields to actual history and live ownership; trust the ledger and `git log` over memory. Check for a returned patch, partial changes and outstanding side effects before continuing. A timeout is not a cancellation. Resume the next open step or fix round; do not repeat completed tasks or reset the retry count.

**Setup and preflight.** Work in an isolated git worktree, created or verified first. Never start implementation on main or master without explicit consent. Read the plan and its spec once, then cross-check each task's tests against its promised behavior and each shared file or interface against neighboring tasks. Record conflicts and rulings in the ledger before giving out work. Separate decisions from mechanics: batch repetitive edits with explicit per-file expectations, and isolate tasks that need distinct judgment or rollback.

**Continuous execution.** Do not pause between tasks to ask whether to continue. Decide conflicts, ambiguities and plan defects yourself, and record each as `Ruling: <decision> — <why> — <cost if wrong>`. Stop only for an irreversible or destructive operation, a security-sensitive action, an outward side effect such as a merge, push or publish, or a plan so broken that every path forward is a guess.

**Models.** Mechanical edits get the least capable model that can do them, integration and judgment tasks a stronger one, and architecture and the final review the most capable. Always set the model explicitly; an omitted one inherits the session's, which is often the most expensive.

```text
Implementer: ID, exact outcome, global constraints, dependencies and accepted decisions.
Work only in <assigned tree> at <base>, within <write set>. No delegation or publication.
Inputs, output contract, failure cases, tests and required gates: <specific list>.
Stop on <authority, conflicting contract, unsafe operation, budget>. Self-check the diff.
Return: state | range or patch | files vs checklist | evidence before/after | concerns | next need.
```

Dispatch one fresh implementer per task, never two in parallel. The brief carries exact values; the prompt carries only that task, the interfaces it touches and the global constraints, not earlier history. Record BASE (`git rev-parse HEAD`) before dispatching, and keep the agent identity so fix rounds can resume it.

**Handle the four statuses.**
- **DONE:** verify the actual change, ownership and test evidence. A report alone is not a change. Then generate the review package and dispatch the task reviewer.
- **DONE_WITH_CONCERNS:** separate scope or correctness doubts from optional observations. Resolve the former before acceptance; carry the latter to the final review.
- **NEEDS_CONTEXT:** supply the precise contract, example or failed check. Do not just repeat the brief.
- **BLOCKED:** distinguish missing permissions, a bad plan, excessive scope and reasoning difficulty. Stop on authority gaps. Otherwise correct the spec mismatch, shrink the assignment or bring in fresh expertise. Do not retry unchanged.

**Review the task.** Both verdicts are required, spec compliance and code quality, from a read-only reviewer that gets a diff file, not pasted text. Build it from the base saved before dispatch, never `HEAD~1`, which drops all but the last commit of a multi-commit task. Reviewer card: `Read-only; no delegation. Compare <base..head plus outstanding diff> to <brief and constraints>. Report first missing, extra or misinterpreted behavior per file, then quality, test gaps and integration risks. Cite location, consequence and smallest check. Mark what this evidence cannot establish.` Give the global constraints verbatim. Do not pre-judge findings: never write "do not flag" or "at most Minor", and let the reviewer raise false positives for adjudication. Do not ask a reviewer to rerun tests the implementer already ran. Resolve every "⚠️ Cannot verify from diff" item before marking the task complete. An implementer's self-review never replaces the task review, and a reviewer spawned by a worker is a duplicate seat to flag, not extra rigor.

**Fix loop.** It triggers on a spec ❌, any Critical or Important finding, or a confirmed ⚠️ gap. Correction card: `Open finding IDs and evidence | decisions already made | fix baseline | permitted scope | covering tests and output | new range`. Group related fixes and check that each answers its original failure. Rounds 1-3 resume the same implementer; rounds 4-5 go to a fresh, stronger one, at least one model tier above the one that got stuck. The task stops after five. Every round ends with a scoped re-review of the new range for the named gaps and any regression. Findings on untouched code go to the ledger, not the loop. At the stop, record a ruling or park the task with its state. Exhausting a budget is not acceptance, and silent discards are forbidden. Log each round as `Task 3: round 2 of 5 | fixed | still open | range`.

**Bounded waiting.** Never poll with short timeouts, and never sit in an open-ended silent wait. While local work remains, keep doing it. When idle, wait in stretches of five to ten minutes, post one status line, and reconcile live children, chasing any that finished without reporting.

**Complete the task.** Append `Task <N>: complete (commits <base7>..<head7>, review clean)`, or `(…, <K> parked)` after a tripped breaker, to the ledger. Mark the todo complete and move on. Never advance while Critical or Important issues are open and neither fixed nor parked with a ruling.

**Final review and finish.** When every task is complete, reconcile all tasks against the full spec and the original base, including deferred items and neighboring consumers. Dispatch the final whole-branch review on the most capable model. Group its corrections into one fix wave, then recheck the diff and the integrated suite. Finish through finishing-a-development-branch and delete this plan's workspace. Report decisions, reasons, the downside if wrong, evidence and outstanding owners. List anything that could not be verified as unverified, with the missing evidence. A local self-check never substitutes for required independent review.
