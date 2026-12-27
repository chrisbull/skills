# Review lenses

Each section is one narrow reading of a diff, used after the general pass in `gstack:review` or alone when the user names the risk. Pick only lenses the diff touches. Read the code after the change and the callers it reaches, not only the hunks. Report a finding only with a location, a trigger, a consequence and a smallest fix. No finding is a complete answer. Reviewing changes nothing and runs nothing that writes.

## Check an API contract change against old clients

Assume the old client stays in use: a phone app nobody updated, a partner's script, a queued webhook.

1. List each changed route, field, event and error, before and after.
2. Mark the breaking ones: a field removed, renamed or retyped; a new required input; a tighter limit; a different status, method or default; new sign-in rules; a changed order or page size.
3. Check quiet breaks too. A new enum value crashes a client that lists every case. A field that can now be null breaks one that never checked. An error that moved from `400` to `200` with a message looks like success.
4. For each break, name a real consumer, or say none was found and where you looked. Generated clients, webhook receivers and saved links count.
5. Require a safe path: add beside the old form, support both, tell consumers, measure use, then remove. A version number does not help if the old version changed too.

Also compare with neighbouring routes: same error shape, paging and rate limits, and no internal detail in messages. Check that the schema, docs and examples changed in the same diff. A breaking change needs a version bump, one versioning style per API (URL and header not mixed), and a sunset date for any deprecated endpoint. A changed webhook event schema needs notice to its subscribers.

Example: `total` becomes `{amount, currency}`. An old app shows `[object Object]`. Keep `total`, add `total_money`, and plan the removal separately.

## Check a data migration against running code

For the full method of changing a live table, use the `megapack-data` guide. This lens reads a diff for what will go wrong on release day.

Walk three moments: old code with the new schema, new code with the old schema, and new code after a rollback. During a rolling release at least one really happens. Any failure means the change needs more than one release.

Then check:

- **Loss:** a dropped column still holding data, a shorter type, a merge of two values into one. Rolling back restores the column, not its contents.
- **Locks:** which statement blocks reads or writes, and for how long at the real row count. If the count is unknown, say so. Look for the database's non-blocking form, and check that the migration tool permits it: PostgreSQL cannot build an index concurrently inside a transaction. Combine separate ALTERs on one table into one statement so the lock is taken once.
- **Backfill:** done in batches, able to resume, and safe while users write. A required column needs its values before its rule.
- **Every reader:** raw SQL, views, reports, exports and jobs, not only the models.
- **Way back:** the down step was run, or is marked as impossible.
- **Indexes:** a new foreign key column needs one, unless an existing index already leads with that column.
- **Mixed versions:** a feature flag can keep old and new paths apart while servers still run both versions.

Example: renaming `phone` to `mobile` in one release breaks every old server still running. Add, copy, switch readers, then drop later.

## Check access, secrets and untrusted input in a diff

A finding needs a specific harm: who gets what they should not. "Could be more secure" is not a finding.

- **Access:** for each new route, job, export and download, find the check, then find what happens without it. Test the wrong owner, not only the signed-out visitor. Follow list, detail and file access separately, since they often load the record differently. Check that a lowered role takes effect on old records and open sessions.
- **After a correct refusal:** the error page, log line and timing must not reveal the hidden record.
- **Untrusted input:** follow each outside value to where it is used as a query, command, path, address, template, header or HTML. The defence belongs at that point. Checks only in the browser do not count.
- **Secrets:** look in logs, errors, addresses, process arguments, test data and build output. A fallback to a hardcoded value is a finding. Treat a committed secret as exposed: recommend replacing it, and never repeat it in the review.
- **Tokens:** made by a secure random source, expiring, revocable, and single-use where the flow says so. Passwords need a slow password hash.
- **Inputs at the boundary:** a webhook checks its signature before the body is used; an upload checks type and size on the server; untrusted data never goes to pickle, Marshal or YAML.load-style loaders.
- **Sign-in flows:** an account switch must not clear or regenerate the session before the callback's single-use state is checked, and the denied and error branches must not leave the previous identity live.
- **Hashes and comparisons:** no MD5 or SHA-1 for a security purpose; secrets and digests are compared in constant time, not with `==`.
- **PII:** personal data stored in plaintext where the design expects encryption.
- **Removed lines:** a deleted check or mask is the change under review.

Do not report the user's own configured services as a leak. Do report a new outside destination for customer data. Confirm with an invented account in an isolated copy, never against a live system.

## Check spending limits and release gates in a diff

Two kinds of code fail quietly and expensively: code that spends money, and code that decides whether something may ship.

**Money.** Find every paid call the diff adds or can now reach, including through a retry, a loop or a parallel batch. Multiply it out: 3 retries × 200 rows × 2 models is 1,200 calls. Each path needs a limit that is checked **before** the call, in the same unit as the price, and shared by parallel workers. A missing limit must mean stop, not unlimited. A cap moved behind a flag that defaults to off is a finding. Failed calls that are still billed must be counted, and an estimate must never be stored as the actual cost. An unlimited paid loop is a blocker.

**Gates.** For each check that can stop a merge, release or approval, ask what it does when its input is missing, empty, late or unreadable. Anything but "stop" is a finding. Then check:

- the result belongs to the exact revision being shipped, not an earlier one
- no threshold, required check or allowlist was loosened without a stated reason
- a test was not removed together with the guard it covered
- zero tests found is not reported as all tests passed

Example: `if (report.failures > 0) stop()` passes when `report.failures` is undefined. Require a completed report for this revision, then compare.

Treat a missing report or missing failures value as a failed gate, never a pass. Compute the worst-case paid-call count from the diff's loop bounds and multipliers, and state it. A missing limit is a blocker, not a warning.

## Find performance costs that grow with data

Ask of each changed path: what happens at a hundred times today's rows, users or files? Give the expected scale or mark it unknown. Never invent a timing.

- **Repeated trips:** a query, request or file read inside a loop, a serializer or a per-field resolver. Count them for a typical page.
- **No limit:** lists without paging, caches without a size, queues without a cap, a whole file held in memory.
- **Missing index:** a new filter, sort or join on a large table. Ask for the query plan before asserting it.
- **Nested search:** scanning one list for every item of another. A lookup table usually fixes it.
- **Waiting:** independent calls run one after another, slow work inside a request, a blocking call on an event loop, an outside call with no timeout.
- **Browser:** a large package for one function, unsized images, work repeated on each keystroke, layout read and written in turns. New object or array props that re-render children, barrel imports that pull a whole library into one route, no route-level code splitting, and below-the-fold images without lazy loading.

Rank by how often the path runs times how fast it grows. A nested loop over five menu items is not a finding. Skip caching advice unless the repeated cost is shown and someone can say when the cache becomes wrong.

For each finding give the measurement that would confirm it, such as "log the query count for a 50-row page". Use `gstack:benchmark` when a real before and after is needed.

## Prove every state machine kind and action

Use this when a diff touches records that wait for a decision: approvals, invitations, holds, moderation, proposed changes. Different kinds often share one code path, so a test for one makes the others look covered.

1. **List the kinds** the code handles after the change: enum values, `case` lines and lookup keys. Include those that fall through to another.
2. **List the actions** that end the wait: accept, reject, expire, withdraw.
3. **Fill in a table.** For each pair write what should happen to the target and to the request, from the meaning of the words, before reading the code. Build the table in the answer itself: rows are kinds, columns are actions, and each cell is the expected stored result for that pair.
4. **Add the test** that runs exactly that pair and checks the stored target. A test for a neighbouring kind, or one that checks only the request's status, leaves the cell empty.

| Kind | Accept | Reject |
| --- | --- | --- |
| Delete member | Member gone | Member unchanged |
| Suspend member | Member kept, suspended | Member unchanged |
| Change role | Same member, new role | Old role kept |

If "suspend" runs the "delete" branch, accepting it destroys the member, and a passing delete test hides that. Report wrong results first, then branches that send different kinds to one destructive step, then empty cells. Also check a second accept, and an accept after expiry. Never shorten the table to make it look complete. Where the repo has a test runner, keep the table as data that a test checks against the code's kinds and actions. When the diff changes a shared settle path, the kinds it did not add belong in the table too.

## Judge the tests in a diff

Ask one question of each changed behaviour: which test fails if this breaks? Break it in your head, or in a disposable copy when running code is allowed.

**Missing:** the refused user, the failed call, the early return, the empty and single-item cases, the limit itself and one past it, two at once, and text outside plain English. Also the denied case of every permission check, rate limits that must actually block, and malformed input to each sanitizer.

**Present but weak:**

- It repeats the code's own calculation, so both are wrong together.
- It checks that a mock was called, not that anything happened.
- It checks only that something exists or does not crash.
- Its expected value was updated to match new output without saying why the new output is right.
- It asserts that something is absent, but the diff renamed that thing. It now passes forever. Search the tests for every name the diff removed. Flag any absence check left passing after a rename, naming the removed name.

**Unreliable:** fixed waits, the real clock or time zone, unordered results compared in order, shared data, real network calls, random data with no recorded seed.

A test that something no longer works records a product decision. Ask where it was decided.

Report each gap with the input, the expected result and the lowest level that can catch it: a unit test for logic, an integration test for storage or permissions. Report every gap as one row: input | expected result | level, with no gap left without all three. Do not ask for a test that would catch nothing. A regression test needs a record that it failed before the fix. A new test should answer four things: what behaviour it protects, what regression makes it fail, why existing coverage does not catch that (prefer a new row in an existing table-driven test), and whether it needs a production seam no production caller uses; if so, test at the real boundary instead. Before removing a test, search for its callers and record what it detects and what stronger proof replaces it. Coverage percentage proves a line ran, not that anything checked it.

## Cut structure nobody asked for

This lens only suggests. It never blocks a merge. Look for code that can go without changing what users get:

- an interface, factory or base class with one implementation
- a setting nobody sets, or a parameter every caller passes the same way
- a wrapper that only forwards
- hand-written code the language, platform or an installed package already provides, including manual loops that a built-in expresses in one line
- a new dependency for one small call
- code the diff itself left unused
- a file that exports one thing, where the diff could keep it inline

For each, name what replaces it and about how many lines go. "Nothing" is a good replacement. Before calling something unused, search dynamic lookups, configuration, templates, other packages and public exports. If outside code can import it, it is not dead.

Tag each suggestion with one of five words: `delete` (dead code or unused flexibility; nothing replaces it), `stdlib` (hand-rolled standard library), `native` (the platform or a dependency already does it), `speculative` (one implementation, an unset setting, or a layer with one caller), or `shrink` (the same logic in at least five fewer lines).

**Leave alone:** tests, input checks, error handling, access rules, accessibility, and repetition that makes code easier to read. Two similar blocks that change for different reasons should stay apart. Do not suggest a rewrite of code the diff did not touch.

Say it in one line: `export.ts:14: ReportWriterFactory builds one class. Call the class directly, about 30 lines fewer.` If the saving is under five lines or needs a long argument, skip it. For approved cuts, change one at a time with tests green before and after.

## Find what a diff left out of date

A change is often right where it was made and wrong next door. Take each name, value, condition and rule the diff changed and search the whole repository for the old one.

- **Words:** comments, help text, error messages, docs, diagrams and examples that describe the earlier behaviour. A message whose condition changed may now be false: "Try again later" on an error that never clears.
- **Uneven branches:** one path writes the log, clears the cache, sends the event or updates the related record, and the new path does not.
- **False reports:** a log or toast that says "saved" on a path that skipped saving.
- **Copies:** the same list, limit or rule kept in two places, only one updated. Prefer deriving the second or a check that they match.
- **Text used as logic:** code elsewhere that compares an error message or label the diff reworded.
- **Leftovers:** finished TODOs, old flags, unused settings, commented-out code.
- **Reaching in:** new code that uses another module's private parts, so the next change there breaks this.

Report what is now wrong, not what is merely similar. Give both places: the changed line and the stale one. Example: the upload limit rose from 10 to 25 MB in the server, while the form still refuses 11 MB. Users see no improvement at all.

For a changed limit, search both literal values and converted units, including constants, forms, help pages and tests. Pair the changed file and line with each confirmed stale location. Without access, show a reproducible search and identify which comparisons remain unverified; never invent matches or line numbers.

## Look for what the other reviewers missed

Start the review with a trace, not a list of concerns. For every named step in order, write what it receives, what could fail or repeat, and the effect on the next step. Finish at the user-visible outcome. Include steps that produce no new finding. Report skipped paths and why. Without source, still walk the supplied flow as a hypothesis and label the unverified parts; do not claim code inspection.

1. **Trace the named paths first.** If none are named, pick up to three high-impact flows. Walk each from entry to final effect, including retries, asynchronous boundaries and cleanup. Distinguish a trace through the supplied description from one verified in code.
2. **At each step ask four things:** what if it is slow, what if it fails after doing its work, what if it runs twice, and what if the answer is well-formed but wrong?
3. **Check the unusual start:** first use with no data, the largest allowed input, a missing setting, old records written before this change, and half of the servers still on the old version.
4. **Check who would notice.** For each failure, name the alert, log or message. A job that dies silently is a finding even if it rarely dies.
5. **Combine findings.** Two small ones can make a large one: a slow query plus a retry with no limit is an outage.
6. **Test the assumptions** behind "only our code calls this" and "that is validated earlier". Find the line that does it. Also check a malformed or unexpected answer from an outside service, validation that exists only in the browser, a configuration value assumed present, and a catch-all handler that swallows its error. Try zero, empty and null inputs.

List which paths you followed and which you did not. Give at most five findings, each with a sequence of events that produces it. Drop any you cannot trace through real code. If other reviewers disagree, say what evidence would settle it. Finding nothing new is a valid result.
