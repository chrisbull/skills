# Operational gates

## Thin canaries

At 40 requests/minute and a 5% split, expect only two canary requests per minute. A minute with zero errors provides weak evidence. For a 100-request gate allow roughly 50 minutes at that rate and verify actual counts. Set the minimum with respect to the acceptable error budget; 100 is illustrative, not a universal confidence threshold. Compare like routes, regions and customers concurrently. Hold on insufficient samples or a broken denominator. Abort on severe correctness loss regardless of sample size. Retire temporary flags and monitoring after a documented stable window.

## A worker rollback can be worse than the incident

Identify which payload versions are queued and which schemas both worker builds can read. If the old consumer cannot decode new messages, a rollback can fill the error queue. Consider pausing expansion and restoring a compatible consumer first. At 70 arrivals and 90 successful completions per minute, a backlog of 600 needs about 30 minutes to drain if rates hold. Verify the end effect using a tagged synthetic job routed to an isolated recording sink. For email, assert one receipt and the expected envelope there, never send a live message as a recovery probe. Confirm oldest age falls and the recorded destination effect completes once. A declining count caused by abandoned jobs is not recovery.

Local comparison points (names only, not dependencies): ci-cd-and-automation, observability-and-instrumentation, canary.
