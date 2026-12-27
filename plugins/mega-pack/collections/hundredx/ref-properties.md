<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Property checks: state the promises and prove them

## Properties: prove the logic

In MegaPack use `toolkit/hundredx/run.py cover PATH` before an edit. On a gap define the property and register it with `rule`, then record a real failing control and passing result with `verify`. Use the cheapest check that answers the question. When none fits, sample real inputs against the implementation, never a hand model of it. For mutations give counts, actual seed, timeout catches and a separate score excluding timeouts; omit qualitative labels even in disclaimers.

For kind `properties`, before changing code no rule covers. You cannot verify a whole program, only state checkable properties of its well-defined parts.

### When to start

- On by default. Off only if the owner writes `no verification` or sets `100x config set verify.enabled false --local` (or `--global`); then the final message says nothing was verified. Mockup runs skip it. Never disable it yourself.
- The planner adds a `Properties` section at Stage 0. Logic (rules, workflows, money, permissions, state machines, parsers) is kind `properties`.
- Before changing logic, run `100x verify cover <file>`. `NO RULE` starts this procedure; never guess. `100x verify gaps` lists uncovered changed files.
- `stale` in `100x verify status`: do the upkeep pass. Nothing to state (layout, copy, glue): `100x verify waive <path> --why "<reason>"`.

### Procedure

1. Find the well-defined part: input-output rules, state-moving steps, limits, permissions. Move screen-code rules into input-only functions first.
2. Write six properties, one sentence each, in the repo's names, each able to be false: "Refunded never exceeds paid" passes; "money is handled correctly" fails.
   - State: field values (`init`, state object).
   - Transitions: each step, tried with zero, a negative, a fraction and a value past each limit (`actions[]`, `params`, `apply`).
   - Preconditions: when a step may run, and how a refusal looks (`action.pre`, `refuses`).
   - Postconditions: what a step guarantees for each changed field (`action.post`, one clause per field).
   - Invariants: true in every reachable state (`invariants[]`).
   - Liveness: "from A, B is reached", with its fairness (`liveness[]`, `terminal`, `assumptions`).
3. Cheapest tool that answers: `property-checker.mjs` (explicit-state; a pass proves the model within its bounds); `money-checks.test.mjs` for large ranges (level `sampled`); TLA+, Alloy or Apalache for out-of-order events across actors; Dafny, Lean, Kani or Frama-C for every-size proofs, if the team can run them. None fits: a `sampled` check on real inputs, never a hand model.
4. Tie the model to code: `apply` is the project's function; `pre` and `post` are the spec. Missing guards open endless states: the checker follows 2000 (`MAX_OFF_MODEL`), says BOUNDED, and fails the `guard` line.
5. Record: `100x verify add <id> --kind <kind> --property "<sentence>" --covers <paths> --command "<cmd>" --level <level>`, then `100x verify run <id>`. Copy the checker into the project. For must-not-break, add `| tee .100x/must-not-break/properties.txt`.
6. Make it fail: `100x verify mutate <id>` plants single edits in copies, keeps the first caught as `verify/red/<id>.txt`, and logs every result to `verify/mutation/<id>.txt`. `--all` runs every row. Still green: fix the check, not the defect.
7. Report findings: shortest steps in the code's words, plus the harm in a sentence. Never weaken the property, model or bound to get green, or change product code to hide it.

### Write the model so a defect cannot hide

- Try zero, a negative, a fraction and a value past each limit; `pre` refuses them. `values:<step>` names missing kinds. A kind that cannot arrive gets `leavesOut: '<sentence>'`.
- One postcondition per changed field. `pinned:<step>` fails when a field can change with everything still passing. It samples eight values per field, so the result is `sampled`. Invariant-judged fields: `free: { field: '<sentence>' }`. Input-only steps: `pinned: '<sentence>'`.
- Refusals: `refuses: 'throw'` (must raise) or `'unchanged'` (state restored). Unset, a silent no-op passes.
- Keep a few whole-result tests against literals.
- A hand-typed `FAIL` is easy: `100x verify status` names such rows, and `100x finish` warns. `100x verify mutate <id> --replace-red` writes a tool-made file; `status` refuses edited evidence (digest).
- Read every survivor; `100x verify mutate <id>` prints killed, survived, invalid counts. Close each gap and rerun. Report counts: seed, timeout-caught, score without timeouts. Timeouts count as caught; `--min` gates on that score. Never write "strong". It samples 300 single edits (`--max`, `--seed`): no two-edit defects, no wrong promises.

Update project copies by replacing everything below `// ---- ENGINE.`, keeping your model.

### Blocks and the system

Each block gets a contract, properties, ledger row and failing run. With two or more blocks: check the seams (A's guarantee must meet B's `pre`); write a system model with cross-block properties ("money in equals money out"); give it a row covering every block; list leftover assumptions (concurrency, clock, network) under `assumptions`.

### What a pass means

- `exhaustive`: every reachable state visited, for these values and size.
- `bounded`: limit hit, no violation seen. Liveness is never decided here.
- `sampled`: chosen cases only.
- Liveness holds only under the named fairness; strong means every possible step is eventually taken.
- Never write "verified" for `sampled` or `bounded`.

### Keeping it true

- `verify/ledger.tsv` (git-tracked) and append-only `verify/history.tsv` travel with the branch. Each row hashes its code.
- `100x verify status` reports `holds`, `stale`, `broken`, `unproven` or `unchecked`; exits 1 unless all hold. Run in CI. `100x finish` refuses non-holding properties.
- Stale: decide per change: no effect, model no longer fits, promise changed on purpose, or promise may be broken. Fix the model from the code, never the result. Seed a defect, then `100x verify sync <id> --note "<what you read>"`.
- Broken: replay the counterexample on real code. A step the code can't take means the model is wrong; every step possible means a bug: report steps, harm and commit.
- Intended change: `100x verify amend <id> --evidence "<commit, test or doc>" --property "<new sentence>"`; the row is unchecked until it reruns. Never edit a property to get green. Retire: `100x verify retire <id> --why "<reason>"`.
- Only `sync` moves the hash, with a green run and a note. `100x verify run` executes each row's command, so read unfamiliar ledgers first. `status`, `cover`, `gaps` and `finish` run nothing.

### Report it

Say what was verified, each level, assumptions, findings, rerun command and what is not covered. Counts go in the must-not-break summary, e.g. "18 checks pass, exhaustive over 13 states, 5 steps, 3 invariants, 2 liveness lines". Never claim more than the level.

### Details to cover

- Know that `cover` prints the property or waiver covering each file.
- Judge whether the explicit-state checker fits by model size (a few thousand to a few hundred thousand states).
- Use a model checker only when Java and the tool are installed, write the model from the code, and put its command in the ledger.
- In another tool, name the file and function each model step stands for.
- Expect a progress line every 15 seconds on long runs.
- Keep one ledger row per property.
- Mutate code in other languages by supplying `--edits`.
- Seed a defect by hand in a throwaway copy and save the failing output as the red file when the tool cannot.
- Treat a fix for a finding as a separate change.
- Know which tried values do not count: those tried only where `pre` refuses everything, and refused nulls or words.
- Know where pinned sample values come from and that the result reports how many were not asked.
- Put the `pinned` exemption on the whole model to cover every step.
- Set `refuses` on the model and override it on steps that differ.
- Treat the digest as showing edits only, not proving who ran what.
- Recognise that a survivor may be an equivalent edit that changes nothing visible.
- Know that mutation reads only JavaScript and TypeScript on its own.
- Detect an outdated checker engine through `100x verify status` or the `--json` version.
- Expect new `values:` and `pinned:` failures after upgrading an old model.
- Have the system model call the real functions of several blocks in the order the product uses them.
- When the model was wrong, fix it and say what was wrong.
- Judge whether a model is small enough to enumerate (a few thousand to a few hundred thousand states) before choosing the explicit-state checker.
- In a tool other than the checker, name the file and function each model step stands for.
- Mutate code in other languages by giving `--edits` a list of edits.
- Seed a defect by hand in a throwaway copy and save the failing output to `verify/red/<id>.txt` as a fallback.
- Keep a fix for a finding as a separate change.
- Set `refuses` on the model and override it on a step that differs.
- Know that the evidence digest shows edits but proves nothing about who ran what.
- Recognize that a survivor may be an edit with no visible effect rather than a missed defect.
- Know that automatic mutation reads only JavaScript and TypeScript.
- Detect outdated checker engines through `100x verify status` or the version in `--json`.
- Build the system model from the blocks' real functions in the order the product uses them.

