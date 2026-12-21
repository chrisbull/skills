# Intermittency and restart drills

## Change one variable per run

| Compare | Hold fixed | What a difference suggests |
|---|---|---|
| Single worker vs several | same seed and fixture scheme | competition for shared state or capacity |
| Shared vs per-worker records | same parallelism | fixture collision or cleanup race |
| Fixed vs shuffled order | same worker count | leaked clock, storage, mock or session |
| Fixed delay vs state predicate | same response schedule | incomplete synchronization |

A longer sleep only changes the likelihood of racing; replace the delay with a bounded check of the actual saved state. Retain the failing seed and first trace. A retry that passes is still a recorded failure. Repeat the failing configuration after the fix and keep a timeout with diagnostic state on every wait.

## Commit is not acknowledgement

In a disposable harness, pause at the boundary immediately after durable commit but before acknowledging the message. End the test worker without normal cleanup, restart against the same isolated store and redeliver the same ID. Assert one business effect, one final record, acknowledged delivery and no stuck lease. Repeat just before commit: this time recovery must create the missing effect. A thrown exception exercises unwinding, which can release resources a terminated process cannot.

## Verify red, green and refactor separately

**Red:** run one new assertion against unchanged behavior and read the actual failure. A missing import, exception in setup, unregistered test or failed network dependency is a wrong red: fix the harness and repeat. If it passes immediately, confirm the test is discovered, exercises the intended branch and distinguishes current from required behavior. Do not weaken the assertion to manufacture a failure.

**Green:** implement only the missing behavior, then run the focused case and relevant existing tests. A skip, retry-only pass or changed expectation is not evidence of the fix.

**Refactor:** remove repetition or improve names with no change to the tested behavior. Repeat the same checks after cleanup. Start the next behavior with its own failing example rather than accumulating a batch of unverified tests.

Local comparison points (names only, not dependencies): test-driven-development, browser-testing-with-devtools, qa-only.
