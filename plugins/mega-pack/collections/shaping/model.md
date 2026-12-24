# Words and modules that carry the design

Work from the project's own language, records and code. In a review or discussion, propose changes and leave files alone. A tidy name or diagram does not prove the design is right.

## Settle the domain vocabulary before naming code

Use when people mean different things by one word, use two words for one thing, or are about to name a new concept. Reading an existing glossary for its terms needs no procedure.

1. **Collect real usage.** Look in the glossary, decision records, screens, support wording, types and tables. Note where each term appears and what it means there.
2. **Find the collision.** One word with two meanings needs two names, or two separate contexts. Two words with one meaning need a single preferred term.
3. **Test with a case at the edge.** Ask something only a precise definition can answer: "A member pauses for a month. Are they still a member on the renewal date?" Ask one at a time and offer your best reading. The people who run the business own the meaning.
4. **Compare with the code.** If they say an order can be partly cancelled and the code cancels all of it, report both. Either could be wrong. Do not quietly rewrite the definition to match the code.
5. **Record it when settled**, if edits are authorized. Create the file with its first entry, not before.

```text
**Hold**: A reserved copy waiting for one **Member** to collect it.
Not: booking, reservation. Differs from **Loan**, which starts at collection.
```

Say what the thing is in a sentence or two, link related terms and list the words to avoid. Leave out general programming terms, table layouts and plans. If one word is right in two parts of the business, such as "account" in billing and in sign-in, keep a glossary for each part and a short map of how they connect. Do not force one shared definition.

A changed term has a cost. List the affected screens, interfaces, stored values and documents, and rename them as separate work with compatibility for outside users. Until then, note the old name beside the new one.

Some choices found here deserve a decision record. Write one only when reversing it would be costly, a newcomer would question it and a real alternative was turned down. Follow the project's format and its rule for replacing old records.

## Put more behavior behind a smaller interface

Use when one idea is spread over many small pieces, callers must know too much, or tests break on every refactor. The interface is everything a caller has to know: arguments, order of calls, errors, configuration and speed, not only the signature.

**Pick where to look.** Honor a named area. Otherwise use recent history to find files that change often and together. Rarely touched code can stay awkward. Read decision records first, and challenge one only with new evidence.

**Look for:**

- A helper whose explanation is as long as its body. Imagine removing it: if callers barely change, it was only a pass-through. If the same work reappears in each caller, it earns its place.
- Several callers repeating the same sequence, checks or error handling.
- Rules extracted into neat functions while faults sit in how they are combined.
- Tests that reach past the entry point, because it does not expose the result that matters.

**Shape one candidate.** Write three calls a real caller would make, including a failure. Sketch at least two clearly different interfaces, such as fewest entry points against easiest common case. Compare what each hides, what a caller can still get wrong and which likely change stays in one place. Recommend one.

Treat each dependency by kind:

| Dependency | How to test through the interface |
| --- | --- |
| Pure calculation or memory | Directly |
| Has a faithful local stand-in, such as a test database | Run the stand-in, keep it internal |
| Your own service over a network | A narrow adapter, plus a contract check against the real one |
| Someone else's service | A narrow adapter with a fake that includes its errors |

Add a swap point only where something varies today, and a test double can count. One implementation with no second use is extra reading.

**Example.** Four screens each load a tariff, apply a discount, round and format the result. `quote(items, customer, date)` returning lines and a total hides order and rounding. Formatting stays with the screens, because it really differs.

Return at most a few candidates: `where | friction with evidence | proposed interface | what disappears | risk | strength of case`. After approval, pin current behavior with tests at the new interface, move one caller at a time, then delete older tests only where the new ones cover the same failure. If no candidate removes knowledge from callers, recommend leaving the code alone.
