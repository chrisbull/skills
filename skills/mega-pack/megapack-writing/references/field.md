# Editorial checks

## Tighten without changing the promise

Original: “A temporary interruption to document rendering may impact your workflow.” Known facts: the editor saves changes, previews are delayed and there is no recovery estimate.

Revision: “Your edits are saved. Previews are delayed.”

The first sentence answers the likely fear. The second names the affected operation. Adding “Try again in five minutes” would invent both a deadline and a useful action. In an alert, keep the message itself separate from an internal note about what remains unknown.

## Technical pass

Write down the starting version, affected audience, unchanged behavior, new behavior and exact place to switch. Walk the instructions as a new user and as someone upgrading. Verify that a reader can tell whether they need to act. If the example has not been exercised, identify it as illustrative.

## Voice pass

Underline abstract nouns and unsupported superlatives. Replace them with an actor and observed result where evidence exists. Read just the opening sentences: they should form a coherent argument without introducing a term before its explanation. Restore intentional technical distinctions lost in shortening.

## Architecture decision records

Read the project index and recent ADRs. Continue their location, sequence, filename, extension, markup, section structure and status conventions. Use a new record to supersede an old decision rather than rewriting history. Cross-link both records and preserve the old rationale. Keep alternatives and consequences concrete; name what the chosen option makes harder. Check the last number again before assigning the next one.

Local comparison points (names only, not dependencies): writing-shape, documentation-and-adrs, handoff.
