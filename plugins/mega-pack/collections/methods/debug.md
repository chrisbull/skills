# Investigating failures

## Find where observed behavior first diverges

For intermittent failures, include a concrete wait contract in the diagnosis: a fixed deadline, a fresh operation ID plus a version past baseline, immediate exit on terminal failure and last observed state and timestamps on timeout. Show how this falsifies the suspected race. After three failed interventions, stop tuning and revisit which component owns state and whether the design can enforce it. Finish the plan with an ordered regression, a neighboring success case and a full-suite run.

Iron Law: no fixes without a completed root-cause investigation. Separate authorized incident containment from diagnosis. A rollback (containment) may limit harm but does not establish why a failure happened. In report-only mode, make no code, state or logging changes: use permitted observations and propose experiments. Never dump secrets, private payloads or whole environments. Read error messages and stack traces completely before acting.

1. **Capture the failure.** Record the first actionable error and stack; expected versus actual result; revision; changed dependencies; environment differences; input; order; seed; frequency. Reproduce it consistently. If it does not reproduce, gather more data rather than guess. Use the smallest safe reproduction, and separate setup failure from the assertion that matters. Keep a successful control on the same version when possible.
2. **Trace both directions.** Check recent changes first: git diff, commits, new dependencies, config and environment differences. Walk the failing operation back through its callers to the earliest producer of the invalid value (backward root-cause tracing). Find a working example in the same codebase and read it completely before applying any pattern. List every difference between the working and broken paths, including dependencies, config, initialization order, defaults, data types and lifetime. Instrument each component boundary and run once to see where the data breaks, correlating one synthetic request: `stage | input shape | output state | identity/version | elapsed | expected invariant`. Where permitted, instrument just before the side effect using safe metadata, and remove the probes afterwards. If persistence succeeded but a view is stale, compare the stored job and notification IDs, subscription start and render state before touching the worker.
3. **Test one hypothesis.** State it as "X is the root cause because Y" and a predicted outcome: `if X, changing only Y produces Z; otherwise W`. Change one variable at a time, with the smallest change. For example, subscribe before releasing a controlled completion event, with identical job ID and data. If the view still sticks, a late subscription alone is insufficient. Record the outcome, restore the experimental variable and update the hypothesis. Don't stack speculative fixes. If the cause is still unclear, say "I don't know", then research or ask rather than guess.

### Two intermittent cases

- **Order pollution:** run the victim alone, then replay the failing order and seed. Keep the victim last and halve the prefix, resetting state between runs. For a non-monotonic failure, remove chunks to find a minimal interacting set. Compare single-worker and concurrent runs. Inspect leftover fixtures, timers, global overrides, paths, ports and transaction cleanup around the suspect. Prove the isolated pair fails, then passes in either order after correction.
- **Readiness races:** before triggering the action, capture a baseline version and new operation ID. Require the expected visible state for that ID newer than baseline. Reject stale successes. On timeout report the ID, elapsed time, last observed version and state at each boundary. Define the actual completion condition, not elapsed time. Subscribe before the action and check current state, so fast events are not missed. Otherwise re-read state with a wait helper: a monotonic deadline, a terminal-error exit, cancellation, and the last safe observation on timeout. The helper returns the matched data, not `true`, and releases listeners and timers even on failure. Don't raise a timeout to hide a missing event. For a duration threshold, test with a controlled clock just before and at the threshold.

### Name the test that leaves something behind

When a stray file or folder appears after a full run, run each test file alone from a disposable checkout, and check for the stray probe after each. Set the first three lines for the project:

```sh
probe=./tmp/leftover
tests() { find src -name '*.test.ts' | sort; }
run() { npm test -- "$1"; }
[ -e "$probe" ] && { echo "$probe already exists; clear it, then start again"; exit 2; }
[ -n "$(tests)" ] || { echo "no test files matched; fix the search first"; exit 2; }
tests | while IFS= read -r t; do
  run "$t" </dev/null >/dev/null 2>&1; code=$?
  [ -e "$probe" ] && { echo "created by $t"; break; }
  [ "$code" -eq 0 ] || echo "exit $code: $t"
done
```

No output and exit code 0 means every matched file ran, passed and left nothing. It says nothing about files the search missed, so compare the list from `tests` with the full suite. Exit code 2 means nothing was checked. If no single file is guilty, use the halving method above. For leftover state that is not a file, replace both `-e` checks with a command that detects it.

### Correct, defend, verify

Before any fix, write a regression test that demonstrates the cause and watch it fail. Then make a single fix that addresses the root cause, with no bundled refactoring. Repair the producer, then guard against bypasses: validate input, enforce the domain invariant where it is used, guard side effects against unintended targets, and emit a safe diagnostic for any remaining invalid state. Avoid duplicating business logic or swallowing errors.

Verify before claiming success: repeat the original reproduction, check a working neighbor, run the affected suite and any ordering or timing variations, and confirm that no other test breaks. Retry only proven transient, replay-safe operations; report unresolved failures as unresolved.

**Architectural signals:** if each fix reveals new coupling, or fixing needs massive refactoring, stop and discuss with your partner before more fixes. After three unsuccessful attempts, reassess shared state, contract ownership and design assumptions, and give the evidence and the decision needed before a redesign.

**Red flags:** guessing, bundled fixes, skipping the test. When one appears, return to step one.

**No root cause:** document what was investigated and ruled out, add retry, timeout and logging handling plus monitoring, and report the failure as unresolved with the observation still missing.
