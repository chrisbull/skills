<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Working principle details

## Working principle details

The stance in the main skill rests on these. Each says what it means in a 100x run and where it bites. These come from pstack (MIT), condensed and reworded for prototypes.

### Where each principle bites

- 1 Experience first: core, depth, polish.
- 2 Make cutting cheap: build, depth.
- 3 Never block on a human who is away: open, overnight.
- 4 Prove it works: the must-not-break stage, finish.
- 5 Fix root causes: the must-not-break stage, review fixes.
- 6 Explain the number: shots, simulations.
- 7 Sequence verifiable units: build, polish.
- 9 Model the domain: build, numbers.
- 10 Exhaust the design space: core, depth, variants.
- 11 Guard the context window: overnight.
- 13 Test behaviour, not implementation: must not break.
- 14 Guard the boundaries: build.
- 8, 12 and 15 have no stage pointer.

### Sentences the short form leaves out

- 1: Choose what the user feels over what is easy to build.
- 2: Over-building is fine while every extra comes out with a one line change.
- 3: A human who is here gets one short question when you cannot tell what they want: a message that is not a brief, or a brief with two readings.
- 4: Compiling is not proof.
- 5: A guard is a fix only for a state that is legitimate.
- 6: Zero broken over zero elements says nothing.
- 8: In polish, replace instead of flattening, and let the pass's judge say whether it did.
- 10: Options by default is the cheap form.
- 12: The examples are `100x finish` and `100x validate`.
- 13: Assert what a user can observe, so internals can change.
