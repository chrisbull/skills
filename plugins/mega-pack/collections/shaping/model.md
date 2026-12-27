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

Say what the thing is in a sentence or two, link related terms and list the words to avoid. Leave out general programming terms, table layouts and plans. The glossary holds no implementation details: it is not a spec, a scratch pad or a log of technical decisions. If one word is right in two parts of the business, such as "account" in billing and in sign-in, keep a glossary for each part and a GLOSSARY-MAP.md at the root that shows how they connect. Do not force one shared definition.

A changed term has a cost. List the affected screens, interfaces, stored values and documents, and rename them as separate work with compatibility for outside users. Until then, note the old name beside the new one.

Some choices found here deserve a decision record. Write one only when reversing it would be costly, a newcomer would question it and a real alternative was turned down. Number records in sequence (0001-…) in docs/adr/. To replace one, write a new record, then delete the old one. Follow the project's format.

## Put more behavior behind a smaller interface

Show the new call, not just its name. For example, `amount = quote.totalFor(member, day)` lets a caller request a result without knowing which rate to load or when to round. Specify what a caller can observe, including an order-sensitive example and an error. Write those interface tests before migrating the first caller. In an advice-only response show this as proposed code, not as an edit.

Use when one idea is spread over many small pieces, callers must know too much, or tests break on every refactor. The interface is everything a caller has to know: arguments, order of calls, errors, configuration and speed, not only the signature. Use module, interface, depth, seam, adapter, leverage and locality with these exact meanings, and avoid component, service, API and boundary. Depth is leverage at the interface, not a property of implementation size: reject a depth measured as implementation lines over interface lines. Ask whether methods or parameters can be reduced and complexity hidden. An adapter's role at a seam is separate from how big its implementation is; one adapter is a hypothetical seam, and two make a real one. Use the `GLOSSARY.md` terms and this vocabulary exactly in every suggestion, so the code stays navigable for an agent. Make the module testable: accept dependencies instead of creating them, return results instead of changing state, and keep the surface small so each test needs less setup.

**Pick where to look.** Honor a named area. Otherwise use recent history to find files that change often and together. Rarely touched code can stay awkward. Read `GLOSSARY.md` and the decision records first, and challenge one only with new evidence.

**Scan for friction in a fresh sub-agent.** Give the walk to a sub-agent with a clean context and note where the code causes friction: one concept needs many small modules to understand, modules leak across their seams, or tests reach past the entry point. Apply the deletion test to anything that looks shallow; a case is real when complexity would concentrate.

**Look for:**

- A helper whose explanation is as long as its body. Imagine removing it: if callers barely change, it was only a pass-through. If the same work reappears in each caller, it earns its place.
- Several callers repeating the same sequence, checks or error handling.
- Rules extracted into neat functions while faults sit in how they are combined.
- Code hard to test through its current interface, or tests that reach past the entry point, because it does not expose the result that matters.

**Shape one candidate, once the user has picked it.** Do not propose interfaces before that: ask which to explore. Then write three realistic calls a real caller would make for the chosen candidate, including a failure case. Sketch at least two clearly different interfaces, in parallel sub-agents where possible, such as fewest entry points against easiest common case. Compare them on depth, locality and seam placement: what each hides, what a caller can still get wrong and which likely change stays in one place. Recommend one and rate the case Strong, Worth exploring or Speculative. Decide where the seam goes as a separate decision from what sits behind it.

When deepening a cluster, treat each dependency by kind:

| Dependency | How to test through the interface |
| --- | --- |
| Pure calculation or memory | Directly |
| Has a faithful local stand-in, such as a test database | Run the stand-in, keep it internal |
| Your own service over a network | A narrow adapter, plus a contract check against the real one |
| Someone else's service | A narrow adapter with a fake that includes its errors |

Add a swap point only where something varies today, and a test double can count. Internal seams stay private to the implementation and serve the module's own tests; the interface is the test surface, and reaching past it is a sign of the wrong shape. One implementation with no second use is extra reading.

**Example.** Four screens each load a tariff, apply a discount, round and format the result. `quote(items, customer, date)` returning lines and a total hides order and rounding. Formatting stays with the screens, because it really differs.

Write the candidates as one self-contained HTML report (Tailwind and Mermaid) in the OS temp directory, not the repo. Open it, report its absolute path to the user, and put a top recommendation first. Make each candidate a card: `where | friction with evidence | proposed interface | what disappears | risk | strength of case`, with a before/after diagram and a Strong, Worth exploring or Speculative badge. After the pick, grill the design: walk constraints, dependencies, module shape, what the seam contains and which tests survive. Then pin current behavior with tests at the new interface, move one caller at a time, then replace the old test layers with tests at the new interface, deleting older tests only where the new ones cover the same failure. Flag a conflict with a decision record only when the friction justifies reopening it, and say so in the candidate. Offer an ADR when the user rejects a candidate for a load-bearing reason, not an ephemeral one. Update `GLOSSARY.md` inline when naming a new concept or sharpening a term. Don't list every refactor a record forbids. If no candidate removes knowledge from callers, recommend leaving the code alone.
