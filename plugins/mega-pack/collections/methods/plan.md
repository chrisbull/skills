# Implementation plans

## Write a plan another contributor can execute

State that you're preparing an implementation plan. The `superpowers:` IDs here identify bundled MegaPack playbooks, not plugins to install or commands to run. Check isolation at execution time using `superpowers:using-git-worktrees`.

Write for an engineer who has not seen this codebase or this spec. Assume idiomatic code once they know the exact interface and test. They will make a reasonable choice wherever the plan leaves one open, so document the decisions they cannot make alone: files, names, signatures, spec values and the tests that prove each task. Give the whole plan as bite-sized tasks applying DRY (no duplicated implementation), YAGNI (no unneeded features), TDD and frequent commits.

Check entry points and conventions before planning; name missing evidence rather than inventing paths. Plan-only work produces no implementation: give the plan inline unless a file is authorized.

**Scope check:** if the spec covers several independent subsystems, suggest one plan per subsystem, each producing working, testable software.

**If saving is authorized:** use the project location or `docs/superpowers/plans/YYYY-MM-DD-<feature-name>.md`.

**Plan header:** a title, then Goal, Architecture, Tech Stack, Spec link, and Global Constraints copied verbatim from the spec, which every task implicitly includes. Name both execution methods below without preselecting one. Track steps with `- [ ]`.

**Review Focus:** five uncovered input classes or failure modes the spec implies and that most likely bite a user, one line each with the expected behavior. Spec silence on an input is not permission for it to break the program. Pin each to a test in the task that owns the code.

**Structure.** Before defining tasks, map every file to be created or modified, with its one clear responsibility, and group files that change together; prefer small, focused files. A task is the smallest unit with its own test cycle and reviewer gate. Each task ends with an independently testable deliverable. Fold setup, configuration, scaffolding and docs into the task that needs them; split only where a reviewer could reject one task while approving its neighbour. Split by responsibility, not by technical layer. Follow existing patterns and don't restructure a large file unilaterally, but include a split when a modified file has grown unwieldy.

Use this card for each independently testable result. In a plan file, head each card `### Task 3: outcome` so one task can be pulled out by number:

```text
ID / outcome / prerequisite IDs
**Files:** exact Create, Modify and Test paths; omit line numbers that earlier tasks can move
**Interfaces:** Consumes and Produces, with exact names, parameters, units, return types and errors
- [ ] Name a failing example and write its assertions as code, with literal expected values.
- [ ] Give the focused command and the specific failure expected on the old behavior.
- [ ] State the smallest change, including any algorithm or wording fixed by the spec.
- [ ] Repeat the command; specify passing assertions, then wider checks and expected results.
- [ ] Inspect scope, update affected docs and identify the permitted checkpoint.
- [ ] If permitted, commit: the exact git add paths and a message in the project's style.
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

**Execution handoff:** link the plan's location or text, unresolved assumptions and the first ready task for review. Wait for required approval before implementation. Honor an existing choice or mandated workflow; otherwise offer only permitted methods, recommending one based on dependencies, size and cost of mistakes:
- **Subagent-driven** (`superpowers:subagent-driven-development`): the authorized coordinator assigns an implementer and an independent reviewer per task under the host's reuse rules, then a whole-branch review.
- **Inline** (`superpowers:executing-plans`): implement here, then one whole-branch review. Less coordination, but later independent feedback.

A plan is not dispatch authority.

## Carry out a plan inline and recover progress

Use when the existing process assigns implementation here. No worker dispatch. Before any edit, including a ledger, verify the assigned checkout with the bundled worktree method. In each repo run `git branch --show-current` and `git rev-parse --verify 'HEAD^{commit}'`. On `main`, `master` or another protected branch, first obtain the permitted task branch in isolation. Executing a plan is not explicit permission to work on main. Stop on unresolved ownership, detached HEAD or missing base. Work from the assigned tree, not the plan's directory or the plugin.

Read the approved plan, spec and global constraints. Inventory checks, including those outside task sections. Compare tasks sharing files or interfaces in a row per dependency: `producer and promise | consumer and expectation | mismatch | resolution`. Check each task's tests against its promised result. The approved spec governs plan corrections. Stop on material uncertainty; apply the bundled test-driven-development method before Task 1.

Keep one progress record in an authorized tracker or private scratch area per plan. Record canonical plan path and revision, worktree, branch, owner and original base. Use fresh paths, not a shared basename; never overwrite a saved start, brief or log. If persistence is disallowed, checkpoint inline and disclose that recovery requires the handoff.

```text
Task / state / starting commit or snapshot / current head and outstanding edits
Step / expected → observed / command, selected tests, result / evidence location
Decision / reason and authority / consequence if wrong / affected later tasks
Review round / open findings / next safe action
```

1. On resume, match the record to plan and checkout, then reconcile with history, the diff including uncommitted work, prior test evidence and any current owner. Leave foreign records alone. Skip confirmed completions. A commit without a result is not completion: resume at the first unverified step. History alone cannot recover lost rulings or deferred findings. If the plan was deleted, use only its verified revision or matching saved material; flag gaps instead of guessing.
2. Read the exact task and relevant decisions. Capture its base **before** editing. For behavior changes watch the intended test fail, correct the cause, then compare every Expected line with a fresh run. For pure moves keep characterization checks green throughout. On mismatch, distinguish a broken fixture, an implementation defect and an incorrect plan. Isolate the cause with systematic-debugging before patching. Record `Ruling: decision — why — cost if wrong` for each deviation and carry it to affected consumers. Continue ready work without routine prompts; respect host stops, missing authority and unsafe or irreversible actions.
3. Before marking complete, require every named case to exist and run, final task checks to pass, deviations to be explained and required gates to hold. Record full range, outstanding edits, command, exit status, test count, observed summary and permitted log location. No tests selected, a missing result or a duration alone is not proof.
4. Before final review, return to the full plan. Run its closing checks and any other required checks omitted from the cards, comparing each expected result. Resolve failures first. Author self-review and handoff notes are not implementation steps.
5. Request one whole-branch review through the approved process. For preparation and acceptance use the permitted bundled `superpowers:requesting-code-review` procedure. Match the assigned branch and actual tip, inspect the unfiltered net change and every commit (including merges and reverted paths), and reconcile outstanding edits and untracked files with the baseline and authorized scope. Recheck before acceptance. Block on missing history, unexplained paths, unauthorized changes or a stale package. If lookup is unavailable, apply these checks explicitly and flag any unmet gate. Share only sanitized, authorized evidence: the validated range from the original base, full commit messages, stat, contextual diff, spec, Review Focus, rulings and deferred items. If unavailable, label a separate self-review; it cannot satisfy a required independent gate. Grade by user impact and record rulings on declined judgments. Fix Critical and Important findings together, proving each red then green; rerun the suite and any mandated reviews. Defer Minors explicitly. Verify the current result before handing off to finishing-a-development-branch. Report branch, evidence, every ruling and deferred item, blockers and next step before retiring only your authorized scratch. Completion grants no merge authority.

### Keep the record with plain shell and Git

Use the record above manually or follow `runtime/workflows.md` in the trusted pack. From the assigned checkout, with `$runtime` its absolute runtime path:

- `python3 -IB "$runtime/task_brief.py" 3 < "$plan"` prints just Task 3 and subtasks. Compare with the original: read the goal, global constraints and any omitted sections separately. An equal or higher heading can end a card early. Never act on a failed or ambiguous selection.
- For committed changes, `plan_ledger.py start` takes the task ID and full base with the plan on stdin. Save its receipt separately. `finish` takes the full head, check label, actual exit status and positive test count with that receipt on stdin. Keep successful results as JSON lines for `review`, separate from decisions and logs. Check every exit. These tools neither run tests nor verify Git; use the manual record for uncommitted work.
- Resolve both endpoints as commits (`git rev-parse --verify "${base}^{commit}"`, likewise for head). Require distinct SHAs and a successful `git merge-base --is-ancestor "$base" "$head"` for a committed range. Review outstanding changes separately. Never invent a commit to satisfy the helper.
