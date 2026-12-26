# Verification and recovery

Use the requested surface and project gates. Report-only or plan-only means no output files, edits, commits, external writes or state-changing probes. Work from available evidence if checks would violate that limit. Test in isolation with synthetic data. For any UI changes apply the pack's required pixel audit after each edit batch, or inspect the render manually and report unavailable coverage.

## Run a bounded preflight loop

Identify the project root, revision, affected packages, documented checks and platform-only lanes. Read the check plan for side effects before execution, and ask before the first run of repo-declared commands unless that run is already authorized. A quick pass prioritizes nearby failures; a full pass includes all required checks. No known checks means **unverified**, not green. Never invent a command or silently download a missing dependency.

Record each run's input revision, first actionable failure, exit status and skipped scope. Separate broken setup from a product regression. In repair mode reproduce the cause, change the smallest responsible unit, run its focused check and rerun the full applicable gate after the last edit. Do not weaken thresholds or skip existing tests to pass. Never edit a test, checker config or package script to get green. A touched file that no test covers (UNMAPPED) needs a test that covers it; a selection that runs nothing (ZERO_RUN) needs its selector or test file fixed, not a pass. Report missing tools, services, secrets or network with the log line instead of working around them.

Stop at five runs, when the same failure recurs twice after attempted fixes, or when a required dependency or authorization is unavailable. Report the repeated signature and next discriminating check. For example, compare compiler versions and the resolved source set rather than attempting a third speculative type edit. Mobile tests omitted by quick mode remain outstanding.

## Collect a report without repairing anything

Write a charter per behavior before probing: contract, risk, entrypoint, isolation, exit condition and commands. Start with the user's test plan and named environment, then use changed behavior to fill gaps. Budget a quick browser pass at 180 seconds and a full or regression pass at 900 seconds, and stop once the scoped contracts are tested or blocked. Classify each piece of evidence as pass, fail, superseded or inconclusive. Compare the repo tree before and after the run to show nothing changed. Choose the least invasive evidence per surface: visible browser state, supplied API response, CLI exit and output, job transitions, worker delivery history or webhook receipt. Confirm isolation before any observation. Decline a step that sends a job, mutates data or requires persistent artifacts. Never create screenshots, logs, issue records, tests or reports on disk in this mode.

Return coverage and one entry per distinct failure: impact, environment, preconditions, minimal steps, expected versus observed result, frequency, supporting observation, uncertainty and safe follow-up. Label unexecuted reproductions as proposed. A blocked path is not a pass.

For duplicate receipts after timeout, compare receipt identifiers and attempt timestamps. Two receipts are observed; a retry cause remains hypothetical without a shared operation ID. Propose replaying one synthetic delivery after an acknowledgment timeout in isolation and checking for one durable receipt. Do not perform the replay under a no-send constraint.

## Repair and replay a verified failure

Require explicit repair scope, an isolated clean worktree and a safe target. If unrelated edits interfere, stop or use an authorized clean workspace; never stash or commit them. Baseline the requested journeys, then check empty, long, interrupted, repeated and invalid inputs. For regression mode replay known failures first. Quick prioritizes critical and high impact, standard includes medium, exhaustive adds cosmetic defects. Resolve conflicting scope before expanding work.

For each selected finding, reproduce, isolate its cause and prove the intended failure with a regression assertion before editing behavior. Make one small repair. For UI batches run the required pixel audit, or inspect manually and record gaps. Recheck the original steps, assertion, adjacent happy path and recovery. Example: two rapid submissions must produce one durable order; a later distinct order must still work. Defer footer spacing in a quick pass.

Stop after two reverts or any unrelated edit; ask before going past five fixes, and never exceed 50. Rerun the original coverage set. Report verified, partial, deferred and reverted work separately, and for browser coverage the health-score change from baseline. Undo only your unsuccessful repair when safe, preserve the valid failing test and explain unresolved evidence. No publication or commit without permission.

## Prove integrations against an isolated twin

Map real application code to the external boundary. Prefer a compatible offline simulator, then a pinned contract responder, synthetic read fixtures or a minimal stateful local service when ordering matters. Exercise the real client, persistence and worker, not an internal function stub. Pin the contract version and list unmodeled features.

Keep unit and security tests and review in place: twins supplement them and never replace them, and a thin live smoke check runs alongside. Require synthetic identities, fresh state, runner-level outbound blocking and an ephemeral loopback listener. Reject external destinations, redirects off loopback or missing isolation. Validate request shape and reject unexpected routes distinctly from invalid bodies. Use a controlled clock; calculate retry deadlines when responding. Reset state between cases and close only the test listener.

Return a trace of attempts, timing, effects and final acknowledgment. For a throttled delivery, require no retry before the indicated delay, eventual acceptance and one stored outcome after duplicate or reordered notifications. Include an invalid input case and a restart between persistence and acknowledgment. Missing traces leave the result unverified. Local success says nothing about hosted sign-in, production transport, quotas or the provider's actual retry schedule.

Refuse live keys (`sk_live_`, `rk_live_`, `pk_live_` and production OAuth tokens) and use synthetic test credentials only. Project recorded responses through a per-route field allowlist before writing any cassette, dropping customer text, emails, IP addresses and auth headers. Track contract parity separately from live smoke; a smoke check never proves parity.

## Tell a page regression from noise

Pin page, build, device, viewport, network, data and cache policy. Discover pages from the homepage's same-origin links, skipping logout and delete-style URLs; propose the homepage plus up to five main navigation targets and confirm the list before measuring. Compare equivalent navigation or interaction boundaries. Collect five valid runs per page per side, preserving failures separately. Report medians and min–max spreads for response, paint, largest content, readiness and load, plus request count, transferred bytes and bundle size. Missing data is unknown. Without a matched baseline report absolute budgets only; a zero baseline has no percentage delta.

Use project budgets first. Otherwise compute candidate minus baseline. For timing, if the absolute difference is smaller than either run range, classify the result as inconclusive: an outlier can widen the range. Outside that heuristic, flag an increase over 50% **or** over 500 ms as regression, otherwise over 20% as warning. For bundle or transfer size use over 25% and over 10% respectively. Requests rising over 30% warrant a warning only. Report decreases separately.

An 800 to 1400 ms shift is 600 ms, inside a 750 ms spread; 10 to 14 requests is a 40% warning. Repeat under controlled conditions. Tie recommendations to an observed resource, blocking interval or oversized asset; remeasure before claiming savings.

Against budgets, a metric at or above its limit fails and 90 to 99% of its limit warns. Grade a page by the share of metrics passing: A for all, B for at least two-thirds, C for at least half, D for fewer. Before reporting any delta, name its limiter, confirm both sides were tuned the same way, count failures and timeouts, and confirm the timed work actually ran. Without a named limiter the verdict is inconclusive.

## Find the CI bottleneck before spending more

Audit only unless workflow edits are explicitly requested. Offline, inspect triggers, duplicate runs, timeouts, checkout depth, runner size, cache keys and dependency edges. Mark potential improvements as hypotheses. With permitted run data, separate queue delay from execution, group comparable successful runs and reconstruct the longest required path from start and completion times. Include gate-only dependencies; do not remove them merely because no artifact is consumed.

Example: a 120-second build followed by 100 seconds of tests overlaps independent 80-second lint. With no waits, wall time is 220 seconds; consumption is 300 runner-seconds. Lint optimization saves no wall time here. Compute spend only from known rates and billing units.

Named offline checks cover cache hit rates under 70%, full-history checkout on PR jobs, missing `timeout-minutes`, missing PR concurrency, more than 15% of runs wasted on failure or cancel, sleeps or polls on paid runners, redundant PR runs above 1.5 times and uncached installs. Modes are offline static (no credentials), diff against a base branch, PR speed from GitHub run data and billing reconciliation. Quote the tool's summary lines verbatim.

Investigate weekly spend up at least 25% against the prior four-week median, a critical unsharded median above 90 seconds, or equivalent shards over 1.5 times apart with at least a 15-second tail. Do not compare unlike platforms. Measure cache restore and save costs against actual hits. Recommend one bounded experiment, its expected signal and a revert criterion; report gaps instead of promising savings. In the report, propose no workflow change: name each candidate as a hypothesis for a later, separately approved edit.

## Prove a large port one slice at a time

Pin original, live base and migration head. Build a dependency graph, group cycles, then order prerequisites before consumers. Limit each slice to 5,000 source lines excluding tests, fixtures and lockfiles. A 5,400-line cycle needs a new seam or a blocked plan, not a cap exception. Document old and new contracts, pending differences, parity cases and slice owners.

Planning is read-only. Separate permission for running repository commands, creating refs, updating the migration branch and publishing. For an authorized trial use isolated trees and trusted base-defined tests. Compare three ways to detect lost base edits, deleted files, changed modes and overlapping work. Refresh stale ancestry and revalidate predecessors; unresolved conflicts or an advancing ref stop the update.

Keep at most four slice PRs open and stop when about two slices remain unlanded. Sync base drift every four hours, sort conflicts into five tiers and refuse criss-cross merges. Check free disk space before a run and shard large parity suites in CI. Include a drift check (live base against the pinned base) and an isolated parity check that runs old and new code in separate trees, moving no ref. Before each slice, compare the live base with the pinned base; neither check updates any ref. Move refs only through the tool's compare-and-swap update, never by hand.

Compare successful outputs exactly except for named, expiring tolerances. A shared crash, refusal or compile-only run does not prove parity. In isolation, introduce controlled behavior differences; require detection of every reachable change and report unreachable cases separately. Reject new unsupported calls and weakened baselines. Recheck the verified candidate against current refs before any allowed update; on drift discard only the candidate and recompute.
