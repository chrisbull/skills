# Evaluation bench

## Grounding split

For each question, record audience, effective date, expected source IDs, required facts and whether abstention is correct. Include outdated and out-of-scope near matches. If the correct passage is not in the top set, investigate filtering, chunking and ranking. If it is present but the answer is wrong, inspect evidence use and contradiction handling. Check whether the cited passage actually supports the claim, not just whether the link exists.

Report retrieval hits among answerable cases, supported answers among attempted answers and justified abstentions among unanswerable cases. Score citations independently: for each verifiable claim, check that its cited passage supports it for the relevant audience and date. Divide supported, correctly cited claims by all claims needing evidence, including uncited ones. Keep denominators visible so refusing everything cannot look successful. Compare the same frozen examples across versions; repeat variable runs and report spread, latency and cost separately.

## Policy truth table

For a time-limited return, let the model identify whether a return was requested and quote the relevant text. Compute elapsed days from trusted dates under an explicit time-zone convention. A confirmed request inside the inclusive window can proceed to ordinary authorization; an unclear request, missing date or invalid output goes to review. Outside the window, surface the policy exception path. No model output alone authorizes a transaction.

Local comparison points (names only, not dependencies): typesafe-ai, context-engineering, prompt-lookup.
