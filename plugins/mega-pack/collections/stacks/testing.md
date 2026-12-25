# Verification recipes

Report-only means inspect existing evidence and return findings, not repairs or generated artifacts. When execution is allowed use synthetic fixtures, project-defined commands and isolated resources. Name the tested revision, environment, oracle and skipped layers.

## Turn a requirement into a regression gate

Give the rule a stable ID and a counterexample. For `TAX-07`, two 5-cent lines at 10% distinguish rounding each line half-up (2 cents) from rounding the invoice (1 cent). Confirm which rule owns refunds too. Link requirement → fixture → exact assertion → module → consumers → command. Walk reverse dependencies transitively, including generated clients, reports and queued events. Record unknown edges and ownership.

Run the smallest failing check before a behavior fix; reject failures caused by broken imports or setup. Make the smallest change, re-run it and refactor while green. For behavior-neutral extraction compare passing characterizations before and after. Run each affected consumer's own acceptance command, capture actual exits and test counts, and include type, lint, build and package checks as required. Coverage is a locator for missed branches, not a behavioral oracle. A green run with zero collected tests or a skipped downstream gate is incomplete.

## Choose language-level test seams

Define a shared fixture: input `a`, blank, `b`, with blank forbidden. Expect one emitted value, an error on line 2, no read of line 3 and exactly one cleanup. Include empty, oversized and multibyte records. Pass a counted reader, not a mock of the parser itself. Keep a small real file integration case for encoding and newline differences.

- Go: table-driven subtests, per-test temp resources and cleanup, controlled channels for races. Rust: private unit tests for conversions, public integration tests for the iterator contract, a drop counter for resource release.
- C++: parameterize boundary values, use a scope guard in the fixture and repeat with supported sanitizers. Python: parameterize expected outcomes, use function-scoped fixtures and patch the lookup site. Perl: subtests with explicit expected counts and scoped filehandles.
- C#: await the operation and assert the typed exception and disposal; avoid blocking on task results. F#: pattern-match the result and property-test that every valid prefix round-trips; shrink failures while preserving the invalid separator.

Repeat in reverse order and in parallel where supported. Fail tests on leaked global state or callbacks that arrive after teardown. Preserve the minimal failing seed.

## Verify framework wiring beyond a mock

Test the calculation without a container, the translation through the framework, then a real isolated transaction with the external destination replaced by a counted sink. Force a failure after the dispatch path has run (including any after-commit registration) but before commit. Confirm the path was reached so the test cannot pass by failing too early. Read from a fresh context and assert the row is absent. Instrument enqueue, handler and sink separately: rollback requires zero enqueues, zero handler invocations and zero sink effects even after attempted queue processing. An empty drained queue alone proves nothing. A test wrapped in a never-committed transaction can hide after-commit failures; run a real commit success case too and require one delivery through the same instruments.

In Spring compare a narrow controller slice with a full application test crossing the proxy. In Quarkus use the test profile and verify packaged behavior separately. In Laravel isolate the database per worker, assert dispatch timing with a fake, then exercise a real job handler. For clients use a deterministic scheduler: in React locate controls by role and await the user-visible result; in Swift inject an async protocol fake and assert main-actor state; in Godot advance physics frames and release the scene between runs. A fake that resolves instantly cannot expose a stale completion: reverse two response times.

For Godot, run the cheapest layer first: a headless boot that loads the project and fails on import errors, then unit suites in gdUnit4 or GUT, then scene-runner tests that drive a real scene for a few frames. Put the boot and import commands in CI so a broken resource fails before the suites start. Watch two pitfalls: a scene that needs an autoload the test runner does not provide, and a signal connected twice after a scene reload.

For a Laravel release, run the checks in order and stop at the first failure: environment and Composer validation, then style and static analysis (Pint and PHPStan), then the test suite with coverage, then composer audit. Before deploy, preview migrations with migrate --pretend, warm the caches, and list the schedule and failed queue jobs. These form the release gate; the wiring tests above are a separate, earlier layer.

## Reproduce a broken browser or desktop journey

Write the shortest path as initial state → named control → observable change → next focus. Identify the last reversible step. For a modal, verify its accessible name, initial focus, traversal within the dialog, Escape behavior and focus return. Use role/name or stable automation IDs; on Windows check the active process, window and accessibility tree before blaming a locator. For web apps separate navigation, server response, rendering and hydration waits. Avoid coordinates and fixed sleeps.

Where permitted, exercise a fixture at keyboard-only, narrow viewport and delayed-response settings. Stop before external effects. Compare a fresh profile with a warm one and repeat the failing step in isolation. Distinguish a missing action, disabled control, obscuring layer and stale driver handle. Report exact preconditions, failure frequency, expected versus observed state, available sanitized evidence and untested paths. Never declare a fix based on a retry alone.

## Measure feedback and serving latency

Choose one primary metric, a practical improvement threshold and guardrails before tuning. Pin workload, hardware, version, cache state, input mix and arrival rate. Separate cold starts from steady state; alternate baseline and candidate runs after warmup. Include scheduled arrival to completion, errors, timeouts and throughput, not just successful service time. Show sample size and spread with p50, p95 and p99; collect more samples before making tail claims.

Break latency into queue, compute, storage and network with correlated timings. For browser work compare LCP, INP, CLS and transfer size under fixed device conditions; label lab data separately from field observations. For builds compare fresh and incremental paths on the same edit. Vary one bottleneck per run. A drop from 90 to 60 ms mean with 5% timeouts fails a 1% error gate. Verify equivalent outputs, resource cost and repeatability on held-out inputs before recommending rollout.
