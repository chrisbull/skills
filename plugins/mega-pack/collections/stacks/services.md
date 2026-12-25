# Service boundaries and request handling

Work inside the owning guide's scope. Use fixtures, not production calls. Check the installed framework version and local extension points before choosing APIs. A report or design request authorizes no writes.

## Record an architectural choice

Read the decision index and relevant records. Verify a requested number is free, or propose the next unused one. If unavailable, mark the number and path unverified. Use the existing layout and status policy. Separate the team's stated choice from formal acceptance; leave unknown facts as placeholders. For report-only, return the draft and proposed index row inline.

**Template, not project evidence.** Replace only fields supported by the request or records. Never infer the owner, business event or rationale from the technology chosen.

> ADR [number] · [decision title] · Status: [confirmed status or pending verification] · Owner: [unconfirmed] · Date: [unknown]
> Context: [constraint and evidence]. Decision: [chosen approach]. Rejected: [alternative and known trade-off]. Consequences: [expected costs and benefits, labeled as hypotheses if untested]. Revisit when: [measurable signal].

Record dissent and supporting evidence where known. Add an index row with number, date, status and relative link. A request not to edit an older ADR does **not** establish that it was superseded. Only link `supersedes` when the replacement is proven; otherwise flag the relationship as unconfirmed. Preserve the older rationale. If the old record is protected, reconcile a proven replacement in the new record and writable index without editing the old file. Whenever the index is protected, leave it untouched regardless of the old record’s permissions. Give its maintainer the proposed row and any proven status correction. Check unique numbers and link targets before claiming consistency.

## Cut a port without rewriting the service

Trace one operation from entry point through side effects. Write a characterization test and label values that cross layers: shipping wants `quote(parcel, destination) → amount + currency | unavailable`, not provider JSON. Put this outbound interface beside the use case. Let an inbound controller translate input, an adapter translate provider states, and the composition root choose implementations. Keep retries in one place and clocks injectable. In an Android module let the screen observe immutable view state; map persistence rows inside the repository, not the view model.

Move one dependency behind the port, compare both implementations on the same saved responses and cut over with a reversible binding. Require unknown provider states to fail explicitly, not become a zero quote. Check the dependency graph for inward references to framework classes. Name the owner of each public interface; keep module notes limited to local exceptions, with links back to shared policy.

Project-wide rules stay in the top-level instruction file. A module's local AGENTS.md adds only its responsibilities, state owners, public-interface pointers and verification commands, and it cannot waive a project rule. Before writing module docs, reuse the existing owners for terms, decisions, contracts and navigation rather than copying them. Check each claimed owner and interface against the code, then run the docs link audit for the module and report any target it could not scan.

## Freeze a consumer contract before parallel work

List consumers, owners, deployed versions and the smallest job each must perform. Capture successful and failed exchanges **before** changing either implementation. Choose one checked-in source: OpenAPI for HTTP, AsyncAPI for events, protobuf for typed RPC or JSON Schema for files. Specify required versus optional, null versus absent, units, enums, retry semantics and evolution policy. Pin generator and contract revisions together; derive client types and mocks from that revision, not a second handwritten model.

For an invoice, keep `totalMinor: 500` and optionally add `paidMinor: 200`. An old response lacking `paidMinor` means unknown, not unpaid. Use fixtures for zero, partial, invalid currency and denial. Compile consumers against generated types; exercise the real serializer and error path against the schema. Compare both sides' fixture results and reject a dirty regeneration diff. Verify old readers tolerate new fields; strict readers may require a new version. Release compatible readers or providers in dependency order, keep old payloads readable through rollback and remove fields only after usage evidence and a deprecation window. Reserve removed protobuf field numbers.

## Design reads and replayable writes

1. Derive scope from the authenticated caller, authorize the resource and validate a bounded body. Define machine-readable errors with stable codes and a trace ID; keep internal causes out of responses. Distinguish invalid input, conflict, denial, throttling and temporary unavailability.
2. For `POST /shipments`, atomically claim `(tenant, operation, requestKey)` with a normalized payload fingerprint. Store result identity and outbox intent in the same transaction. Return the original result on equal retries, conflict on a different payload, and an in-progress status for an unfinished claim. Set retention beyond the retry window. A timeout is an unknown outcome: reconcile by key before any new attempt.
3. Deliver through one bounded worker with a deadline, jittered backoff for transient responses, retry hints and an exhaustion queue. Give the receiving system a stable event ID. Without recipient deduplication reconcile uncertain sends manually. For mail, use a sandbox inbox, check both text and HTML and verify one logical message, not just a successful API response.
4. Page by a unique order such as `(createdAt, id)`, using a strict tuple comparison and fetching one extra row. Bind opaque cursors to tenant, filters, sort and snapshot policy. Test equal times, inserts between pages, expired cursors, concurrent retries and commit followed by disconnect.

## Wire FastAPI and Python services

Follow router → dependencies → application operation → response model. Keep input, stored object and public output separate; reject unexpected writable fields and allowlist returned fields. Give each request its own database session and principal. Use a yielding dependency for cleanup, with explicit commit before returning success and rollback on failure. Do not share the session with a detached job or concurrent tasks. Pass an ID to durable work and reopen resources there.

A synchronous report generator inside an async route still blocks. Bound a thread pool for blocking I/O; move heavy CPU work to a process or queue. Use async clients with deadlines for awaited operations. Exercise the application lifespan, override dependencies only in an isolated test and clear overrides afterward. During a slow export check an unrelated read completes, a rejected request writes nothing, a serialization failure exposes no internal fields and the next request can borrow a connection.

## Compose Node and Nest services

Construct a module graph and count providers, listeners and startup calls. Export a single worker binding from its owner; import that module rather than redeclaring the provider. Keep tenant context out of singletons. Validate DTOs at the boundary, apply guards before side effects and translate known errors in a filter. Persist delivery identity before acknowledging a job. Shutdown should stop intake, drain bounded work and release handles.

Compare an identical lockfile and fixture under the supported Node and Bun versions. Check ESM versus CommonJS entry resolution, native modules, lifecycle scripts, timer ordering and stream cancellation before attributing a failure to TypeScript. Capture the count after two module imports, two duplicate events and one interrupted drain. Revert the runtime switch if the old version passes and parity remains unproven.

## Scope JVM transactions and dependencies

Keep HTTP binding in a controller or resource, invariants in a service and persistence in a repository. Prefer immutable value records and constructor injection. In Spring check bean discovery and whether the call actually crosses a transactional proxy; self-calls may skip interception. Check rollback rules for checked exceptions. In Quarkus verify CDI discovery, qualifiers, build profile and transaction context in the execution mode used; keep blocking JDBC off event-loop threads. In tinystruct trace dispatcher registration → action binding → model mapping in the packaged artifact, not just an IDE run.

Save an order and two lines in one service transaction. Force the second insert to violate a fixture constraint, flush, then query with a **new** session: expect neither order nor lines. On success map to DTOs before closing the session; check serialization adds no lazy queries. Run a packaged startup smoke test with the production-like profile and fake dependencies. Treat native image reflection/resource differences as a separate test target.

## Align Rails and Laravel request lifecycles

Trace route binding, policy, permitted attributes, validation, transaction and job enqueue in that order. Scope records to the caller before binding nested IDs. Never accept ownership or price via mass assignment. Use a form request and policy in Laravel, strong parameters and an explicit policy in Rails. Keep callbacks small: enqueue after commit to avoid phantom jobs; use a transactional outbox if a crash after commit must not lose the notification. Reload by scoped ID in the job, not a stale model snapshot.

Check package registration against the pinned dependency list, provider discovery, cached configuration and worker boot separately. Test rollback, redelivery and two tenants with similar identifiers. Count queries with one and twenty orders to catch lazy relation loads. After a change verify both web and long-lived worker paths in isolation; a refreshed web process alone proves little.

## Bound .NET service lifetimes

Draw the lifetime graph from hosted singleton to scoped repository. Create and dispose a scope for each job, resolve its context inside the scope and await save before acknowledgment. Never run concurrent operations on one context. Feed cancellation from the host through waits and database calls; distinguish intentional shutdown from a transient failure. Use a typed client with an overall timeout rather than creating a connection pool per job.

Process two fixture jobs for one entity with an intervening change. Confirm the second sees fresh state and a cancelled save does not acknowledge. Re-read the committed row outside the original scope, then repeat with two workers and an optimistic concurrency conflict. Return a conflict or reconcile; do not blindly replace the newer row.
