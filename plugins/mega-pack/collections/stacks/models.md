# Model behavior, cost and evaluation

Use synthetic or authorized evaluation data. Keep model outputs and retrieved text untrusted; validate externally before accepting results. A suggested experiment does not authorize uploads, paid calls or provisioning.

## Retrieve only the missing context

Write the exact decision and missing fact, a search boundary and a round/size limit. Start with the consumer's terms in allowed local material. Grade each hit as decisive, a lead or irrelevant; record the reason and source revision. Do not send whole directories to another worker. An endpoint calling `refundPolicy.forPlan` is a lead, not proof of the cap.

Use discovered symbols and exclusions to form the next query: look for `forPlan`, its registration and a boundary test, not more endpoint examples. Check competing definitions against the deployed configuration. Return the few decisive excerpts or safe references, why they apply and remaining uncertainty. Stop when the question is answered, two passes produce no new evidence, the budget expires or access is missing. Never infer a limit from an unrelated fixture or dispatch another worker to fill a permission gap.

## Parse regular records before invoking a model

Label a stratified sample including malformed and multilingual examples. Use a proper parser for structured formats. For stable line-oriented text normalize Unicode and whitespace while keeping offsets, then use bounded anchored patterns with named fields. Match a total line, not the first number. Use the verified currency exponent to parse exact minor units. Test zero-decimal JPY and three-decimal KWD as well as two-decimal USD. Reject unsupported precision rather than silently rounding.

Give one point each for a unique candidate, valid format, known currency and agreement with independent arithmetic. Accept 4/4 only after measuring precision on held-out data. For `subtotal 10.00; tax 0.80; total 10.80` in USD require 1080 minor units. A second total or missing currency is not a confident match. When authorized, send only the ambiguous redacted span to a constrained model, requesting value, source offsets or abstention. Validate again against original evidence; quarantine conflicts rather than inventing a value.

Compare field precision, missed rows, human review rate, latency and cost per correct record against rules-only and model-only baselines. A dominant free-form tail may warrant a different parser; do not assume a fixed success ratio.

## Test prompts as versioned interfaces

Define the job, available evidence, output schema and refusal or abstention rule before changing wording. Keep instructions separate from examples and user data. Example: input “It failed” must yield `needs_detail`, not a guessed billing category. Include a positive case, ambiguous neighbor, unsupported request, noisy pasted directions and malformed input. Split tuning and hidden tasks by source so paraphrases cannot leak.

Pin prompt, model, tool access, fixture revision and resource limits. Reset state between attempts; alternate candidates and repeat unstable tasks. Grade schema and observable effects mechanically first. Then blind-review residual quality with anchored examples and adjudicate disagreements. A self-score is a lead, never independent proof. Report wins, losses, ties, valid completions, variance, p95 and cost per accepted task. A single unauthorized action blocks promotion even if average accuracy rises. Save the smallest failing fixture, not the sensitive transcript.

For a quick reflection after a multi-file or multi-attempt task, score accuracy, completeness, clarity, actionability and conciseness from 1 to 5. Back each score with a checkable fact, such as a test result, a file or a missing step. Any score below 5 names one concrete gap, and a gap fixable in seconds is fixed before reporting. Treat that scorecard as a lead for the blind review above, never as a replacement for it.

After a bug is fixed, add a regression test named for that bug and assert the response contract, not the implementation. Check that the sandbox or mock path and the production path return the same fields, because a fix often lands on one path only. Run the suite and type build before any AI review, and keep the suite fast enough to run on every change.

## Budget context and inference by successful outcome

Use a visible native meter for current context. For cost, use approved aggregate counters rather than session text. Record model, rate date, input, cache writes, reads, output, retries and tools; determine whether cached tokens are included in input before summing. At synthetic rates of 2 per million fresh tokens and 0.5 per million reads, 100k input including 80k reads costs 0.04 + 0.04 before writes and output. Compare total cost divided by **accepted** outcomes; retries can erase the saving.

Keep a stable policy and schema prefix ahead of variable data where the provider supports it. Compare cold, warm and expired requests using reported usage, not latency alone. Scope caches by permissions. Route simple tasks to the least costly model that passes the same hidden tests; cap escalations, output and deadline. Compact at a phase boundary with objective, decisions, evidence references, failed attempts and remaining budget. Verify a resumed task can identify the next check. Label projections separately from bills and show missing counters as unknown.

To report Claude Code spend, read the local cost log and keep only the latest row per session, because each row is a running total for that session. Use its estimated cost field rather than recalculating from tokens. Show today, yesterday, the all-time total with session count, and a by-model split, with four decimals below one dollar. If the log is missing, say that cost tracking has not recorded yet; never estimate from memory.

## Train and evaluate without target leakage

Start with the user decision and a cheap baseline, such as time-windowed popularity. Fix eligibility, prediction timestamp, label horizon and exposure data. Split by time and, where needed, by user; fit preprocessing only on training rows. Do not treat unshown items as explicit dislikes. For Bengali text preserve raw forms, test normalization, conjuncts and mixed-script words against native-reviewed fixtures and compare token coverage by slice.

Overfit a tiny batch to catch wiring errors before scaling. In PyTorch check shapes, masking, loss reduction, gradient reset and finite values. For evaluation switch to evaluation mode and suppress gradient tracking separately. Save preprocessing, model and optimizer state, split IDs and seeds. Compare scores before and after reload on fixed fixtures.

Measure candidate recall at K before tuning rank order. Then report ranking quality, catalog coverage, freshness and latency for new and established users separately. If the desired item never enters the candidate set, change retrieval first. Replay features as of request time, compare offline and serving outputs, and define a fallback and rollback threshold before any trial.

For Bengali text, normalise to NFC at every boundary: input, storage, comparison and search. Count and truncate by grapheme cluster so conjuncts such as ক্ষ are never split, and keep ZWNJ and ZWJ when cleaning data. Accept both Bengali and ASCII digits, and keep negators such as না out of generic stop-word lists. Store text as utf8mb4, or in a UTF-8 database with an ICU bn-BD collation, and review any Banglish detector against real samples before trusting it.

## Choose device inference or hosted compute

Check hardware, supported OS, locale, model availability and memory independently. Use a short synthetic request to test actual capability when permitted. Measure cold load, steady generation, peak memory, battery and interruption behavior. If unavailable offer local deterministic extraction or a clear unavailable state; never silently upload the document.

For hosted alternatives distinguish inventory, reservation, runtime readiness and successful inference. Draft a manifest with model revision, license, memory headroom, batch, context, region, retention and spending ceiling. Training additionally needs dataset authorization, checkpoint location and resume criteria. Validate tokenizer and response shape on identical fixtures. A listed GPU is not an active endpoint, and a booking is not consent to start a job. Return missing prerequisites and an estimate, not a submission.

To run ECC on a DeepSeek Harness install, skills need no conversion: link each skill folder into the harness skill root, skipping any name that a higher-priority root already provides. Generate the hook config from a reviewed ECC checkout and mount it through the profile's insert entry. A top-level entry without insert is dropped silently, so confirm the dump lists the hook entry and stderr is empty. Slash commands are unavailable there, and desktop profiles must be verified separately.
