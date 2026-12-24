# Investigating failures

## Find where observed behavior first diverges

Separate authorized incident containment from diagnosis. A rollback may limit harm but does not establish why a failure happened. In report-only mode use permitted observations and propose experiments; do not change code, state or logging. Never dump secrets, private payloads or whole environments.

1. **Capture the failure.** Record the first actionable error and its stack, expected and actual result, revision, changed dependencies, environment differences, input, order, seed and frequency. Use the smallest safe reproduction. Distinguish setup failure from the assertion that matters. Keep a successful control on the same version when possible.
2. **Trace both directions.** Walk from the failing operation back through callers to the earliest producer of the invalid value. Then compare the failing and working paths forward, including initialization order, defaults, data types and lifetime. Inspect a complete working example, not one similar line. At process boundaries correlate one synthetic request: `stage | input shape | output state | identity/version | elapsed | expected invariant`. Where permitted, instrument just before the side effect using safe metadata; remove temporary probes. If persistence succeeded but a view is stale, compare the stored job ID, notification ID, subscription start and render state before touching the worker.
3. **Disprove one hypothesis.** Write `If X causes this, changing only Y will produce Z; otherwise expect W`. For example, subscribe before releasing a controlled completion event, with identical job ID and data. If the view still sticks, a late subscription alone is insufficient. Record the outcome, restore the experimental variable and update the hypothesis. Don't stack speculative fixes.

### Two intermittent cases

- **Order pollution:** run the victim alone in a fresh sandbox, then replay the failing order and seed. Keep the victim last and shrink the preceding prefix by halves, resetting state between runs. If not monotonic, preserve relative order and remove chunks to find a minimal interacting set. Compare single-worker and concurrent runs. Inspect leftover fixtures, timers, global overrides, paths, ports and transaction cleanup before and after the suspect. Prove the isolated pair or group fails, then passes in either order after correction.
- **Readiness races:** define the actual completion condition, not elapsed time. Prefer subscribing before the action and checking current state to avoid missing fast events. Otherwise re-read state at a sensible interval with a monotonic deadline, terminal-error exit, cancellation and last safe observation on timeout. Release listeners and timers even on failure. For a duration requirement, first observe the starting milestone, then use a controlled clock to test just before and at the threshold. Don't raise a timeout to conceal a missing event.

### Correct and challenge

Write a regression that demonstrates the cause before changing behavior. Repair the producer, then check defenses where independent failures could bypass it: validate form at input, enforce the domain invariant where used, guard side effects against unintended targets, and emit a safe diagnostic for remaining invalid states. Avoid duplicating business logic or swallowing errors. Repeat the original reproduction, a working neighbor, the affected suite and any relevant ordering or timing variations.

When a fix fails, return to observations. After three unsuccessful attempts or symptoms migrating across components, stop patching and reassess shared state, contract ownership or design assumptions. Give evidence and the decision needed before a redesign. If a cause remains uncertain, report what was ruled out, what observation is missing and a bounded monitoring or containment proposal. Retry only proven transient, replay-safe operations; report unresolved failures as unresolved.
