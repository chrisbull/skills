# Delivery planning

A proposal is not approval. Work in the reply for plan-only or read-only requests. Resolve a consequential choice with one short question at a time; use the available selector, or lettered alternatives with a recommendation. Do not ask again about a decision already made. No stage here dispatches workers or starts implementation.

## Pick a delivery stage

Use the **next requested output**, not every verb in the brief. Identify evidence already available and the first missing decision:

- An idea without a specific user's problem needs a discovery conversation. A known outcome without boundaries needs a spec. A proposed approach needs plan review, not a diff verdict.
- Changed code calls for review; a running build supports observation. Choose a report when fixes are not requested. A render critique asks how it feels; a QA pass asks what breaks.
- A verified revision can support a release draft. Publication, landing, deployment and monitoring are distinct actions. Never infer the next permission from the previous step.

Name the current stage, required input, exit evidence and deferred step. If asked only to choose, stop. For “assess this plan then test it,” resolve contradictions first and park QA until a build and safe test surface exist. If the target is unclear, distinguish the plan, current diff and specific path before reviewing.

## Test the idea before specifying it

Distinguish a commercial bet from a learning project. For a business, ask about the last incident: who experienced it, what workaround they paid for in time or money, who could switch and who controls the budget. For a personal build, identify the capability to learn and a satisfying demonstration. Follow the weakest link with one concrete question, not a survey.

Write the premise and its strongest counterexample. Compare doing nothing, a manual service and a small product using the same success signal. Separate observed demand from compliments, estimates and speculation. For example, manually sort a shared inbox for five consenting teams for one week; proceed to automation only if three ask to keep using it. If nobody returns, investigate the original pain rather than adding features. End with the experiment, time box, stop rule and next decision; do not contact anyone.

## Turn intent into a testable work order

1. Record the actor, current behavior, desired change and protected behavior. Inspect permitted entry points, tests and related work. Keep missing evidence labeled.
2. Resolve the single ambiguity that would most change implementation. Walk a normal example and a counterexample with concrete inputs and outputs.
3. Define observable invariants, exclusions, affected interfaces and rollback. Split work only where each part can be accepted independently; name prerequisites and the order to land them.
4. Draft a ticket: problem, baseline, proposed behavior, acceptance checks, test setup, guardrails, effort assumptions, dependencies and recovery. Tie each claim to a location or mark it proposed.
5. Walk the draft as an implementer. If success, failure or cleanup cannot be judged, return to that gap. Keep it a draft unless filing is explicitly authorized; check destination and duplicates before publication and verify the resulting identifier.

For resumable imports, distinguish the last **durably committed** row from the last read row. Interrupt after commit 80 of 100, resume twice and expect exactly 100 unique rows. Back out by disabling new resumes while preserving checkpoints.

## Challenge the scope without taking it over

Restate the customer outcome without the proposed solution. Compare today's workaround, the smallest change using existing capabilities and the best plausible longer-term outcome. Ask what evidence would make the investment pointless. Check cost now, cost of waiting and support obligations after adoption.

Honor the chosen mode. **Hold** protects the boundary; **reduce** proposes cuts; **selective expansion** offers individual additions; **expand** explores a different ceiling. If unspecified and scope would change, present the choice before treating any change as accepted. For each option give the beneficiary, success signal, incremental burden and reversible first step. Keep proposed changes apart from approved ones and recheck dependencies after each material decision.

Example: a scheduled file may solve a weekly reconciliation job. Under hold, keep the dashboard out. Revisit only if repeated ad hoc queries survive the export trial. Finish with the retained promise, rejected alternatives, open decisions and a date or signal for reconsideration.

## Sequence a whole plan review

Pin one plan version and collect explicit constraints. For an interactive request of uncertain depth affecting at most three files, offer a focused review versus a full pass **only** if there is no access, money, persistence, synchronization, release, new model call or cross-system risk. Honor an explicit full review. A shortcut is not approval to implement.

Review in order, carrying a short decision record forward:

1. Challenge the user outcome, alternatives and scope.
2. If people interact with a UI, trace states, navigation, accessibility and recovery.
3. If developers consume the feature, walk setup, first useful result, error handling and upgrade.
4. Last, test architecture, durability, failure containment, verification and rollback against the resulting plan.

Record why any conditional pass was skipped. Resolve mechanical consistency against the contract; label reversible preferences as recommendations. Never silently decide a changed premise, retention policy, spend or scope. For a wizard plus SDK, keep both experience passes. If retention is unresolved, qualify the storage design and hold approval. On a late change, invalidate dependent passes and resume from the earliest affected decision.

## Review the interaction before building

Identify whether the target is the proposed flow, an existing diff or a particular surface. If several fit, resolve that before critique. Skip visual scoring when no UI changes. Compare the existing system and comparable screens with the proposed hierarchy. Identify what the user must notice first, the next action and how to return.

For every important transition record starting state, trigger, feedback, pending affordance, success, cancellation, timeout and correction. Check keyboard order, focus restoration, announcements, narrow screens and long copy. Mark each item specified, missing or contradictory; do not score a proposed improvement as already present.

For immediate archive, prevent repeated activation while pending. Move focus to the next item or a stable heading, announce the removal and restore the row on failure. Decide whether undo cancels or compensates, including late acknowledgments. Recommend a change and an acceptance walkthrough; no mockup or plan edit in a review-only pass.

## Walk a proposed developer journey

Check applicability: a private visual polish change without an integration surface needs no SDK score. Otherwise name the consumer, environment and first useful outcome. Simulate a fresh start from the proposed docs. Count prerequisites, manual handoffs, concepts, blind waits and context switches. Trace one correct request, a mistake, a retry and an upgrade using old inputs.

Require discoverable defaults, stable machine output, actionable errors without sensitive data, accessible alternatives and a migration window. For each friction point give an observable pass criterion and a way to measure it later. Do not report predicted timings as measurements.

For a bulk CLI, a dashboard-only setup step interrupts automation. Provide a documented noninteractive path or state the limitation. A partial import must surface a documented nonzero status, per-row outcomes and safe retry guidance, not a generic success. If the contract is unclear, settle it before accepting the plan.

## Review the engineering plan at its seams

Lock the target and revision. Trace one input through validation, ownership, writes, external effects and the response. Mark every durability boundary. For each boundary ask what survives a crash immediately before and after it, which actor retries and what prevents duplicate effects. Include cancellation, stale readers, concurrent writers and exhausted capacity.

Compare the smallest reuse of existing machinery against a new component. Record consistency requirements, load assumptions, operating burden, rollout order, backward compatibility and the point beyond which rollback requires data repair. Give each failure a signal, handling path and test. Reject readiness if a promised invariant has no owner or recovery path.

For example, a process can die after saving an order but before sending its job. Compare reconciliation against recording delivery intent with the order in one transaction. Stop after commit, restart the dispatcher, deliver twice and verify eventual completion with one business effect. Revisit any related scope decision if neither design fits the constraint.
