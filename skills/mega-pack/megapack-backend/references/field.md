# Delivery contracts

## Two submissions, one booking

Scope a request key to principal and operation; associate it with normalized request parameters. Atomically claim that key. A competing request cannot perform the mutation while the first owns it. For an equivalent completed request, replay the recorded outcome after checking current access. For an altered request return a conflict; for work still pending describe how to check status. Record the result and booking together. Define expiry at least across the supported retry window. A separate business uniqueness rule is needed if different keys could also create an invalid duplicate.

## Tied timestamps

With descending order `(created, id)`, page one ends at `(12:00, 7)`. Page two takes rows with earlier times, or the same time and ID less than 7, in the same ordering. Bind the cursor to filters and scope and validate it before use. An item inserted at 12:01 may be seen only on refresh. Mutable sort fields can still cause misses or duplicates. A materialized list of IDs freezes membership only: updating or deleting a row can change or remove its contents on a later page. For a historical export, read all pages from the same database snapshot or retain the exact row versions as of the cutoff, including versions of rows deleted later.

Local comparison points (names only, not dependencies): api-and-interface-design, observability-and-instrumentation, codebase-design.
