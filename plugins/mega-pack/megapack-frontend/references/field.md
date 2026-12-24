# Interaction probes

## Search with overlapping responses

Control two pending requests independently. Type the shorter query, then extend it. Resolve the newer request first and the earlier one last. Only the latest intent may update options, error or loading state. A sequence ID that advances even when the input is cleared prevents an old result reopening a dismissed list. Cancellation reduces work but does not guarantee an already completed callback will stay out of the UI.

For an editable combobox, keep text focus on the input while navigating suggestions. Reflect expanded state and the active option to assistive technology. Escape dismisses suggestions without committing a choice; Tab can leave. Check a second instance for duplicate element IDs.

## The apparently fast page

Compare a cold request trace with a repeat visit. If a panel starts only after a sibling finishes, ask whether the data actually depends on it. Parallelize independent work but isolate errors so an optional panel cannot hide the primary one. Validate with an intentionally slow sibling and a failed one. A shorter spinner that leaves the primary action unusable is not a performance win.

## Composable states

If a menu has both `isReadonly` and `canEdit`, write a four-cell truth table. Which combinations are valid, and which action shows in each? Replace contradictory combinations with an explicit mode owned by the caller and compose distinct action slots rather than adding another flag. Test the same keyboard sequence as capabilities change; an action disappearing while focused needs a predictable focus destination.

Local comparison points (names only, not dependencies): react-best-practices, composition-patterns, accessibility-engineering.
