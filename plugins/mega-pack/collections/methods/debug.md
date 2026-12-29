# Investigating failures

## Find where observed behavior first diverges

For intermittent failures, include a concrete wait contract in the diagnosis: a fixed deadline, a fresh operation ID plus a version past baseline, immediate exit on terminal failure and last observed state and timestamps on timeout. Show how this falsifies the suspected race. After three failed interventions, stop tuning and revisit which component owns state and whether the design can enforce it. Finish the plan with an ordered regression, a neighboring success case and a full-suite run.

Iron Law: no fixes without a completed root-cause investigation. Separate authorized incident containment from diagnosis. A rollback (containment) may limit harm but does not establish why a failure happened. In report-only mode, make no code, state or logging changes: use permitted observations and propose experiments. Never dump secrets, private payloads or whole environments. Read error messages and stack traces completely before acting.

1. **Capture the failure.** Record the first actionable error and stack; expected versus actual result; revision; changed dependencies; environment differences; input; order; seed; frequency. Reproduce it consistently. If it does not reproduce, gather more data rather than guess. Use the smallest safe reproduction, and separate setup failure from the assertion that matters. Keep a successful control on the same version when possible.
2. **Trace both directions.** Check recent changes first: git diff, commits, new dependencies, config and environment differences. Walk the failing operation back through its callers to the earliest producer of the invalid value (backward root-cause tracing). Find a working example in the same codebase and read it completely before applying any pattern. List every difference between the working and broken paths, including dependencies, config, initialization order, defaults, data types and lifetime. Instrument each component boundary and run once to see where the data breaks, correlating one synthetic request: `stage | input shape | output state | identity/version | elapsed | expected invariant`. Where permitted, instrument just before the side effect using safe metadata, and remove the probes afterwards. If persistence succeeded but a view is stale, compare the stored job and notification IDs, subscription start and render state before touching the worker.
3. **Test one hypothesis.** State it as "X is the root cause because Y" and a predicted outcome: `if X, changing only Y produces Z; otherwise W`. Change one variable at a time, with the smallest change. For example, subscribe before releasing a controlled completion event, with identical job ID and data. If the view still sticks, a late subscription alone is insufficient. Record the outcome, restore the experimental variable and update the hypothesis. Don't stack speculative fixes. If the cause is still unclear, say "I don't know", then research or ask rather than guess.

### Two intermittent cases

- **Order pollution:** run the victim alone, then replay the failing order and seed. Keep the victim last and halve the prefix, resetting state between runs. For a non-monotonic failure, remove chunks to find a minimal interacting set. Compare single-worker and concurrent runs. Inspect leftover fixtures, timers, global overrides, paths, ports and transaction cleanup around the suspect. Prove the isolated pair fails, then passes in either order after correction.
- **Readiness races:** before triggering the action, capture a baseline version and new operation ID. Require the expected visible state for that ID newer than baseline. Reject stale successes. On timeout report the ID, elapsed time, last observed version and state at each boundary. Define the actual completion condition, not elapsed time. Subscribe before the action and check current state, so fast events are not missed. Otherwise re-read state with a wait helper: a monotonic deadline, a terminal-error exit, cancellation, and the last safe observation on timeout. Return the matching event or, for a count, distinct fresh events satisfying the predicate (e.g. two receipts for this job, not one replayed twice). Include expected and observed counts on timeout. Release listeners and timers even on failure. Don't raise a timeout to hide a missing event. For a duration threshold, test with a controlled clock just before and at the threshold.

For example, given a **synchronous, nonblocking** snapshot of synthetic UI state, poll until the new job is visible. A blocking read needs its own cancellation and deadline. Use only safe diagnostic IDs.

```ts
type View = { id: string; version: number; state: 'pending' | 'visible' | 'failed' };
async function waitForView(read: () => View, id: string, baseline: number,
                           ms: number, signal: AbortSignal): Promise<View> {
  if (!Number.isFinite(ms) || ms <= 0) throw Error('invalid timeout');
  const start = performance.now();
  let last = 'no snapshot';
  for (;;) {
    signal.throwIfAborted();
    const elapsed = performance.now() - start;
    if (elapsed >= ms) throw Error(`timeout ${id} after ${elapsed}ms: ${last}`);
    const view = read();
    signal.throwIfAborted();
    last = `${view.id} v${view.version} ${view.state}`;
    const left = ms - (performance.now() - start);
    if (left <= 0) continue;
    if (view.id === id && view.version > baseline) {
      if (view.state === 'failed') throw Error(last);
      if (view.state === 'visible') return view;
    }
    await new Promise<void>(resolve => setTimeout(resolve, Math.min(10, left)));
  }
}
```

Cancellation is checked at each sample, not during the short sleep. Test stale and unrelated success, fresh failure, cancellation, and a pending view through the deadline before relying on a passing sample.

### Name the test that leaves something behind

First check that discovery completed successfully, covered the intended suite and returned at least one candidate. Failed, partial or empty discovery is inconclusive. For each candidate, use a separate disposable workspace from the same clean baseline. Isolate services and caches too. Check the marker is absent before setup. Only classify a hit after successful setup and confirmed, nonempty execution of the intended case. A failed runner that leaves a marker is **inconclusive**, not a hit. Check cleanup and background workers before moving on.

With an approved offline adapter that enforces those checks, use the absolute trusted runtime path in approved scratch space:

```sh
python3 -IB "$runtime/local_checks.py" isolate "$test_adapter" leftover caseOne caseTwo
```

The adapter receives one case ID in an empty directory. It must fail on wrong or empty selection, setup errors or runner failure, and leave the named marker there only if the case produced it. The helper does not count tests itself. Exit 0 means no hit among selected cases. Exit 1 with a valid hit record identifies a suspect, not proof. Exit 2 or a missing result is inconclusive. Without an adapter, perform the same checks manually. Confirm the suspect alone from clean state, then replay it with the victim. If isolation doesn't reproduce it, use the halving method above.

### Correct, defend, verify

Before any fix, write a regression test that demonstrates the cause and watch it fail. Then make a single fix that addresses the root cause, with no bundled refactoring. Repair the producer, then guard against bypasses: validate input, enforce the domain invariant where it is used, guard side effects against unintended targets, and emit a safe diagnostic for any remaining invalid state. Test each guard by bypassing the previous layer in isolation. For test writes, reject empty targets and check resolved paths against the approved scratch root at a component boundary, not by string prefix: `run-old` is not inside `run`. Include traversal and symlink escapes. Avoid duplicating business logic or swallowing errors.

Verify before claiming success: repeat the original reproduction, check a working neighbor, run the affected suite and any ordering or timing variations, and confirm that no other test breaks. Retry only proven transient, replay-safe operations; report unresolved failures as unresolved.

**Architectural signals:** if each fix reveals new coupling, or fixing needs massive refactoring, stop and discuss with your partner before more fixes. After three unsuccessful attempts, reassess shared state, contract ownership and design assumptions, and give the evidence and the decision needed before a redesign.

**Red flags:** guessing, bundled fixes, skipping the test. When one appears, return to step one.

**No root cause:** document what was ruled out, the missing observation and the unresolved failure. Don't add speculative retries or logging. Only mitigate an evidenced external condition within authority; verify recovery separately from diagnosis.
