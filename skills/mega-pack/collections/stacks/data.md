# Data integrity and throughput

Use representative synthetic rows, a disposable store and observed plans. Record versions, scale, skew, result equivalence and resource limits. A proposed migration is not authorization to apply it.

## Change a populated schema without a flag day

1. Inventory readers, writers, replicas, nullable values, indexes, constraints and generated client versions. Estimate lock duration on a representative copy and set an abort threshold. Compare migration history with actual schema before generating SQL; do not repair drift with a destructive reset.
2. Add optional fields, regenerate clients and deploy compatible writers. Cover every writer with transactional dual writes or durable change capture. If legacy writers cannot participate, retire or fence them and reconcile all rows again before cutover. A version check alone misses late edits to already-migrated rows. Do not infer a family name by splitting every string on spaces; preserve the original for unresolved cases.
3. Walk a stable key in bounded batches. Update only rows still at the observed version, commit progress with the batch, revisit conflicts and throttle on replica lag. Crash after batch 3, replay it and verify no new overwrites.
4. If using change capture, replay through the cutover high-water mark, applying only events newer than the stored source revision. Verify both that a late legacy edit is visible and that an older replay cannot overwrite a newer dual write. Compare old/new reads by cohort, totals, null counts and sampled values; test both clients before switching reads. Roll back by switching reads back while continuing compatible writes. Tighten constraints and remove old columns only after a separate retention window, owner approval and a tested restore path. Report unresolved rows, not just completion percentage.

## Diagnose Postgres and MySQL access paths

State the intended grain and key. One order worth 40 with two lines must still contribute 40. Use `EXISTS` for line presence or aggregate lines by order before joining; `SUM(DISTINCT amount)` incorrectly collapses two equal orders. Keep a left join's optional-side filters in its join condition when empty groups matter. Use half-open time ranges in a declared zone and fixed-precision values for money.

For a recent paid-order list constrain tenant and state by equality, then order by `created_at DESC, id DESC`. Compare a matching composite index with a smaller Postgres partial index where the predicate is provable; in MySQL consider leftmost prefix use and the implicit primary key. Avoid wrapping the indexed timestamp in a function. Inspect estimated versus actual rows, repeated loops, sorts, heap/table lookups, spills and lock waits. Actual-analysis plans can execute statements; measure only safe reads on a copy. Refresh stale statistics there before redesigning indexes. Compare cold and warm p95, bytes, insert cost and result IDs on both sparse and hot tenants. Reject a faster plan that drops ties.

## Bound ORM and mapper query counts

Count SQL statements and returned rows separately. For a page of parents fetch an ordered ID slice, then batch related rows for those IDs within the required consistency boundary. Reassemble by parent ID and restore page order; an `IN` clause does not guarantee order. With JPA choose a projection or bounded entity graph and map before detachment. Avoid collection fetch joins that multiply page rows. With MyBatis bind parameters, allowlist dynamic sort names and define explicit parent and child identity in result maps instead of a nested select per row.

Check one, zero and many children, including reused child labels and missing optional relations. Compare page sizes 1 and 100: expect a bounded query count apart from documented batch splitting. Verify row volume and memory too; replacing 101 queries with one Cartesian product is not a win.

## Build a path-independent file cache

Wrap a pure transform with a cache service; keep the processor ignorant of storage. Authorize the input and isolate cache namespaces by visibility. Read a bounded immutable snapshot once (or stream into a private bounded spool), compute its SHA-256 via the standard library and transform **those same bytes**. Compose a key from namespace, digest, processor version and canonical options. Include any relevant external inputs such as font versions. If path affects output or inputs cannot be enumerated, bypass this cache.

Store immutable metadata and result together. Validate schema, digest, length and version on read; treat a corrupt entry as a miss. For a local file store, publish a complete temporary entry by atomic rename in the same directory. Coalesce concurrent misses per key, recheck after locking and never cache failures. Evict by age and size. Measure hashing plus I/O against recomputation; skip caching tiny or rarely repeated transforms.

In a disposable cache, count transforms and compare each result with an uncached reference:

- Rename unchanged input: expect a hit. Change bytes without changing size or timestamp, then change a resize option: expect a miss each time.
- Seed corrupt entries by truncating a result or altering its stored digest. Each must trigger recomputation, never serve damaged bytes, and yield a valid hit on the next read.
- Release two concurrent writers at a barrier for the same cold key. Expect one transform under the per-key lock, identical complete results for both callers and one valid published entry. Verify a reader sees no partial result. Interrupt the first writer before rename and check that the next can recover the lock and publish safely.

## Protect the database during Redis misses

Derive keys from tenant, authorization scope, filter set, representation and data revision. Read through on a miss; bound concurrent fills per key and total origin load. Stagger TTLs and allow stale responses only inside an explicit freshness window. Cache negative lookups briefly only when visibility is equivalent. On committed writes advance a version or invalidate with a revision fence. A slow reader of revision 7 must not populate revision 8 after invalidation.

Replay a synchronized expiry, Redis outage and delayed fill around a write. Verify stale-age bounds, origin queue depth and fallback behavior. Under overload return a controlled retry response rather than unbounded SQL work. Track hit rate alongside tail latency, evictions, key size and source load; a high hit rate can conceal a single hot key.

## Size ClickHouse ingestion and analytical reads

Define the grain, event time, arrival time and duplicate policy first. Choose a coarse partition for retention and an order key matching frequent equality then range predicates, for example tenant then event time. Avoid a partition per user. Batch inserts by bytes and maximum delay; record parts created, merge backlog and freshness. Bound in-flight buffers so slow storage creates backpressure instead of memory growth.

Compare a raw scan, projection and pre-aggregation on the same event IDs. For averages combine sums and counts, not hourly averages. Replacing engines may expose duplicate versions before merges; specify an explicit current-version query or deduplicate upstream. Check a late event and a repeated batch against an independently computed total. Profile decoding, transport, disk and query time separately. Change only the measured bottleneck, then compare rows read, bytes, p95 and event-to-visible lag at equal concurrency.
