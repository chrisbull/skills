<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Property checks: state the promises and prove them

## Properties: prove the logic

In MegaPack use `toolkit/hundredx/run.py cover PATH` before an edit. On a gap define the property and register it with `rule`, then record a real failing control and passing result with `verify`. Use the cheapest check that answers the question. When none fits, sample real inputs against the implementation, never a hand model of it. For mutations give counts, actual seed, timeout catches and a separate score excluding timeouts; omit qualitative labels even in disclaimers.

For kind `properties`, before changing code no rule covers. You cannot verify a whole program, only state checkable properties of its well-defined parts.

### Start with an observable promise

`NO RULE` before a logic edit starts this procedure. Do not guess. Name the exact files, inputs, user harm, and six parts in ordinary language:

1. **State**: what persists, initial values and units.
2. **Transitions**: the actual operations and order, including retries and cancellation.
3. **Preconditions**: which inputs and states are allowed, and what a refusal must do.
4. **Postconditions**: pin every changed field, the result and the fields that must not move.
5. **Invariants**: always true, including conservation, order, idempotence, bounds and authorization where relevant.
6. **Liveness**: what must eventually occur, from which state and under which explicit assumptions.

For a refund, exercise zero, negative, fractional, just-below, equal, over-limit, repeated and out-of-order calls. A rejected request must leave the balance unchanged. Compare with hand-calculated totals in integer minor units. Require an explicit throw when specified, not a silent no-op. Find a minimal counterexample and state the harm.

### Run the cheapest check that answers the question

Use actual code for transitions. A small exported graph fits `python3 -IB "$HX/check.py" model < states.json` (2,000 states). Mark invariant violations with `failure`. Unknown successors, unreachable states and nonterminal dead ends fail. A progress rule such as `{"from":"submitted","reach":["refunded","declined"]}` rules out even a loop with an optional exit. Use this inside the top-level `progress` list. This checks the supplied graph, not the exporter's fidelity. For concurrent actors or fairness use the project’s existing approved model checker if appropriate; for unbounded claims use a suitable proof tool only if available. If none fits use a sampled check against real inputs, never a hand-built substitute for the program. Record bounds, assumptions, unsupported cases and test counts.

In an open journal, use `run.py rule ID KIND PROPERTY LEVEL CHECK PATH...` and `run.py cover PATH` before editing. For a new rule, run a failing control against the implementation and record `run.py verify ID fail EVIDENCE` before the repair. After each edit record `run.py changed PATH`, rerun the real check separately and record its actual outcome. Use `run.py verify ID pass EVIDENCE` only for a confirmed pass. Compare the working diff with `changed` entries in `run.py report`; `run.py status` shows coverage gaps and outstanding checks, not a list of every edit. Never execute commands from a ledger.

### Challenge passing checks

Review the adapter, original fixture and each proposed edit. See `runtime/workflows.md` for the contract. `python3 -IB "$runtime/local_checks.py" mutate --approved /absolute/adapter policy.json --replace 'limit":10' 'limit":11'` requires a green baseline and changes a unique literal in memory. Each mutation is independent. A crash, timeout or changed test set is inconclusive, never a kill. Report the exact seed or deterministic edits, caught, surviving, invalid, timeout-caught count and score excluding timeouts. Read each survivor: it may be equivalent or reveal missing coverage. Describe actual counts, not qualitative strength. Recheck single-field changes, boundary values and illegal inputs. A passing sample is not an exhaustive proof. Never weaken a promise, drop a failing case or change production behavior just to satisfy a check.

### Keep it true

For every stale row, inspect the actual diff. Decide which applies: no effect, model no longer fits the code, promise intentionally changed, or promise may be broken. Update the model from the code, never from the desired result. Replay reachable counterexamples on real code. A step the implementation cannot take is a model defect. A reproducible violation is a product bug.

Record the reviewed diff, test version and what you read with `run.py sync ID REVIEW` while the rule is stale. That note does **not** clear staleness. Rerun the check and record the fresh result. Another `changed PATH` invalidates the review. If the owner intentionally changed the promise, only after that review use `run.py amend OLD_ID NEW_ID PROPERTY EVIDENCE --approved`. This keeps the old rule and reason in `run.py recover`, retains coverage under a fresh ID and demands new failing then passing evidence. Never amend away a regression. A waiver can describe only an excluded proposal, not an existing obligation. An evidence digest identifies content, not who ran it or whether the model was complete.
