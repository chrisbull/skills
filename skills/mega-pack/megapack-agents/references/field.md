# Handoff protocol

## At a context boundary

Record an as-of time, goal, current owner, base revision, files or resources touched, verified results, open questions and next reversible step. Reference durable artifacts rather than pasting long traces. Mark observations that can expire. A replacement should recheck revision, ownership and current state before acting. If work cannot be verified, label it unverified, not failed.

## Lost acknowledgement

A request was accepted for publication but the worker disappeared. Preserve the original action ID and destination scope. Check the authoritative receipt or existing publication using approved read-only evidence. Confirmed success closes the action. Confirmed non-delivery permits retry only under existing authorization and the same deduplication contract. If state remains unknown, hold for reconciliation. An empty local queue proves neither outcome.

## Evaluate an agent change

Freeze the task set, allowed tools and budgets. Include overlapping edits, stale context and an unavailable dependency. Compare end-state correctness, unsupported claims, unnecessary actions and resource use against the baseline. Keep a held-out task to detect a role description memorizing the examples. Review integration failures separately from worker failures.

Local comparison points (names only, not dependencies): dispatching-parallel-agents, handoff, context-engineering.
