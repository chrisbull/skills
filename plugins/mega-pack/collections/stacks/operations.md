# Environments, delivery and defensive checks

Use approved inventories, sanitized configuration summaries and disposable fixtures. No live probing, privilege changes, installations, publication, or infrastructure mutations follow from these procedures. Give the operator a decision, evidence and safe stopping point.

## Build a reproducible package

Inventory supported architectures, interpreter, package manager, lockfile, build inputs and required runtime files. Resolve conflicting lockfiles from project policy, not modification date. For a Python package build a wheel in an isolated environment and install only the wheel and declared dependencies into a fresh runtime fixture. Check entry points, package data, shared libraries, path handling and exit codes. Test offline installation only against an approved complete cache.

For containers keep compilers out of the runtime stage, pin the base and dependencies, copy an allowlisted artifact set and test as the intended non-root identity. A working developer shell can hide an undeclared binary. Compare two clean builds including architecture, file list, timestamps and provenance. Investigate unexpected drift before updating a freeze lock. Return image identity, component inventory, smoke results and unsupported targets; an image build alone is not a start test.

## Gate a rollout by customer outcomes

Trace ingress → service → ready instance → database → queue → finished customer action. Check Terraform plan scope, workspace, replacement count and dependencies against approved intent. Separate container startup, readiness for traffic and liveness. A shared dependency outage should not trigger a restart storm. Verify network routes and target ports against the intended service without widening exposure.

Set a baseline, minimum sample, observation window, owner and abort thresholds before exposure. Compare matched cohorts for error rate, tail latency, worker lag, resource saturation and domain outcomes. Example: HTTP success stays at 99.9% while oldest export grows from 1 to 14 minutes against a 5-minute limit. Halt promotion. Check worker image, consumer registration and compatible schema before recommending rollback. If old code cannot read new writes, prefer containment and a tested forward repair. Verify recovery by draining backlog and completing a synthetic export, not merely counting ready pods.

For a pre-launch readiness audit, check security, data, payments, operations and UX, citing evidence such as git log, CI results and migration status. Score 0–100 in bands: 0–49 blocked, 50–69 risky, 70–84 launchable with caveats, 85–100 strong. Cap at 69 when sensitive data lacks authorization, payment webhooks are not idempotent, migrations cannot run safely, secrets are exposed, or a high-impact release has no rollback. Cap at 84 when CI is red or the launch path was not tested end to end. End with ship or block and the top risks.

## Triage an owned network from supplied evidence

Draw the intended path using the owner's diagram and dated snapshots. Label interface, segment, address source, gateway, intended resolver and permitted destinations. Compare deltas over the same interval: a historical error counter is not current packet loss. Separate physical link instability, address assignment, routing and name resolution. For routed networks distinguish session state, accepted routes, chosen route and actual forwarding. For remote access distinguish tunnel availability from a permitted return route.

Example: leases and approved numeric destinations still work, but the newly advertised resolver belongs to a disallowed segment. Compare the old and new service bindings and the intended access matrix. Recommend restoring the known-good resolver assignment in a lab rather than loosening segmentation. For configuration automation use a fixture parser and a proposed diff, not a device session. Require an independent recovery path and evidence that permitted and prohibited flows both match policy before a change is considered.

For collection scripts, use read-only show commands with connection, authentication and read timeouts set. Take credentials from environment variables or a prompt, never from source. Cap the worker count, record each failed device as its own error without stopping the batch, and keep raw output next to any parsed result so a mismatch can be checked.

Before a config change, run a pre-flight on the exact snippet: flag reload, erase, format and removed routing processes; check duplicate addresses and overlapping subnets across the full candidate config; confirm VTY lines allow SSH only, with an access-class and an exec-timeout; and flag default or v1 SNMP and password-based local users. Regex checks are warnings, not a parser, so a dry run and a rollback path are still required.

## Verify access policy and dependency provenance

Write a matrix of synthetic principal, tenant, resource, operation and expected decision. Apply deny-by-default rules at the service boundary, not just in navigation. Check the same scope on lookups, updates, exports, cache hits and queued jobs. For Laravel and Rails verify scoped binding, policy and writable fields together; for Spring and Quarkus verify container-enforced method policy in a booted fixture. In Perl keep external values as bound data and encode for the output context. Include absent identity, revoked role and same resource ID in another tenant. Denials must create no effect and log no private payload.

For an approved sanitized manifest, distinguish an exact reviewed version or immutable artifact from a moving tag, range or unresolved variable. Record the selector location and verification gap without expanding variables, contacting registries or running servers. Recommend checking the approved lock and provenance. Mutability is a repeatability concern, not evidence of compromise.

## Inspect a tool installation without changing it

Start with the requested task and a user-approved inventory. For each candidate note owner, supported host, compatibility metadata, declared inputs, access scope, invocation mode and evidence of current use. A directory, terminal tab or cached command proves neither activation nor successful execution. Distinguish selected project and working directory from a similarly named workspace. Do not inspect secrets, startup scripts or hidden skill bodies.

For a repeated task select one visible, allowed primary workflow with a dry example and a stop condition. Keep occasional specialist tools on demand. Classify unsupported metadata, version drift, missing dependencies and duplicate names separately. Mark stale items for owner review, never removal on age alone. A change proposal needs a pinned source, verified ownership, affected hosts, trial fixture and undo steps. If the host cannot expose a capability, give the manual alternative and the exact gap.

## Simulate hooks before enforcement

Write a truth table for event, action, normalized path, origin and expected outcome. Split advisory checks from mandatory gates. Use fixture events rather than active hooks: a source edit should yield one proposed format, a read no action, and a formatter-originated edit no recursion. Match path components rather than loose substrings. Reject ambiguous targets for protected writes and explain the reason without echoing the payload.

Keep input as data, limit execution time and output, and define behavior for invalid events, cancellation and missing dependencies. Compare formatting twice for idempotence and verify unrelated files stay unchanged. Document the event version, observed false positives, owner and recovery path. Never change the host's permission policy to get a passing test.
