# Device drills

## Durable draft, uncertain save

Persist a draft under account and record ID with base revision, local revision and sync state. Keep a stable operation ID for a retried send. Relaunch offline: recover the draft and visibly mark it pending. On reconnect, first reconcile a lost acknowledgement by operation ID. If the server committed that operation, advance the base to its recorded result revision, not the latest server revision. If the outcome is unknown, keep the operation pending rather than guessing or resubmitting it as new. Compare the current server revision with the reconciled base. If they differ and unsynced edits remain, preserve both versions for comparison or a domain-specific merge. If a success acknowledgement arrives for revision 4 after local revision 5, clear only the acknowledged work. Never replace the newer draft. Verify switching accounts cannot reveal the previous draft.

## Reused rows

Select item A, scroll until it leaves the render window, insert a new first row and return. Selection must follow A, not its old index. Delay thumbnail A until a reused cell displays B; reject the stale image. Repeat with local images to separate decode from network time. A simulator can validate state transitions but does not demonstrate smooth scrolling on an older phone. If device access is absent, report that gap explicitly.

## Screen identity and native interruption

For SwiftUI, trace which identity owns the draft and which transient child only displays it. A new view value must not reset record state. Tie local loading to the selected record, and verify cancellation before publishing a result after suspension. In a native navigation stack, compare an interactive back gesture cancelled halfway with a completed pop. Neither should drop pending work unexpectedly; restoration should reopen only the correct account and record. Check denial and later re-enabling of a permission without relaunching.

Local comparison points (names only, not dependencies): react-native-skills, ios-qa, ios-design-review.
