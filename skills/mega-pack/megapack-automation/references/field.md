# Replay drills

## Interrupt at each transition

| Interruption | Recovery |
|---|---|
| Before a destination write | Retry eligible work under the same business key. |
| After write but before receipt | Reconcile by key with the destination; unknown stays pending. |
| After receipt but before page checkpoint | Replay the page, skipping confirmed items. |
| After checkpoint | Start at the next stable cursor; reconcile late records separately. |

Do not promise exactly-once delivery across independent stores without a destination guarantee. If reconciliation and deduplication are both unavailable, stop for manual confirmation. A dry run should report would-create, would-update, unchanged and rejected counts while leaving both destination and real checkpoint untouched.

## One digest per local date

Key by destination, schedule and local business date. Choose the first occurrence of a repeated wall time and the next valid time after a gap, if that matches the business policy. For a long run, acquire a bounded lease and prevent expired owners from writing after takeover. Record completion durably. Test a repeated tick, a missed tick, a stale lease and the previous day still running. On disable, stop new triggers and reconcile in-flight work before replay.

## Keep optional hooks cheap

Distinguish session start, per-action and completion triggers. Measure the common no-op path and slow path separately. Reject repeated events cheaply before loading large inputs. Bound input size, elapsed time and emitted diagnostics; never echo whole event payloads. On missing optional dependencies, return a terse status and leave the host usable. For an essential authorization gate, decline only the protected action if its required checks cannot run. A disabled hook should perform no work beyond reading the trusted enable state.

Local comparison points (names only, not dependencies): ci-cd-and-automation, observability-and-instrumentation, agent-browser.
