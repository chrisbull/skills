# Reconciliation drills

## Diagnose fan-out

An invoice has charges of 12 and 18 and credits of 3 and 4. Joining on invoice ID creates four combinations; summing each side produces 60 minus 14 instead of 30 minus 7. Group charges and credits independently by invoice ID, then left-join to the eligible invoice set. Interpret a missing credit group as zero only if absence means no credit. Confirm one row per eligible invoice, 23 net for this example and 30 for an otherwise identical invoice without credits. `SUM(DISTINCT amount)` would collapse legitimate equal charges.

## Resume a changing table

During overlap, keep one authoritative field and synchronize legacy writes into the new representation. Page by an immutable ordered key. Save the last completed key only after commit, and condition updates on unchanged row version so a concurrent edit wins. Reconcile skipped or newly inserted rows separately. Pause when lock wait, replication lag or mismatch rate exceeds the agreed limit. Switch reads gradually after parity checks. Rollback means restoring the authoritative read path while both fields still exist, not attempting to undo user edits.

Local comparison points (names only, not dependencies): deprecation-and-migration, operations, obsidian-bases.
