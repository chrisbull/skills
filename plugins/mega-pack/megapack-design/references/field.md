# Design review passes

## Hold a comparison still

A reviewer matches a payout to an invoice. Put the two amounts, currency, dates and IDs together. Keep the row key visible as a note inspector opens. A filter that removes the current selection should explain the change and protect an unsaved note. On a phone, carry the key and amount into a detail view and restore scroll on return. Never require remembering one exact figure while switching tabs.

## Test the system rather than a hero screen

- Typeset the longest heading, a tiny label, a negative amount and a multi-line action. Check alignment with realistic values; use tabular numerals for repeated comparisons.
- Assign surface, text, muted, accent, focus and error roles. Measure contrast on the rendered background. Pair status color with text or shape. Check focus over both selected and unselected rows.
- Walk the same action with a keyboard and larger text. Remove animation: the final state and origin of the change should remain clear.
- For a first-run surface, compare an empty workspace with a search returning no matches. One needs an entry action; the other needs visible scope and a reset.

Local comparison points (names only, not dependencies): workspace, operations, onboarding-ux, composition-patterns.
