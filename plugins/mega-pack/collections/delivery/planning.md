# Delivery planning

A proposal is not approval. Work in the reply for plan-only or read-only requests. Resolve a consequential choice with one short question at a time; use the available selector, or lettered alternatives with a recommendation. Do not ask again about a decision already made. No stage here dispatches workers or starts implementation.

## Pick a delivery stage

Use the **next requested output**, not every verb in the brief. For a report-only pass, state explicitly that it dispatches nothing, edits nothing and starts no browser. Identify evidence already available and the first missing decision:

- An idea without a specific user's problem needs a discovery conversation. A known outcome without boundaries needs a spec. A proposed approach needs plan review, not a diff verdict.
- Changed code calls for review; a running build supports observation. Choose a report when fixes are not requested. A render critique asks how it feels; a QA pass asks what breaks.
- A verified revision can support a release draft. Publication, landing, deployment and monitoring are distinct actions. Never infer the next permission from the previous step.

Name the current stage, required input, exit evidence and deferred step. If asked only to choose, stop. For “assess this plan then test it,” resolve contradictions first and park QA until a build and safe test surface exist. If the target is unclear, distinguish the plan, current diff and specific path before reviewing.

## Test the idea before specifying it

Distinguish a commercial bet from a learning project. For a business, ask about the last incident: who experienced it, what workaround they paid for in time or money, who could switch and who controls the budget. For a personal build, identify the capability to learn and a satisfying demonstration. Follow the weakest link with one concrete question, not a survey.

Open with a reality check: has the idea produced one real outcome yet, one paying user or one person who used it this week without being asked? Name them. Take a position on each answer and say what evidence would change it. Push past the polished first answer; do not accept "that could work" as a verdict. Confirm the numbered premises with the user before proposing solutions, and revise and re-confirm any premise they reject. Search only general category terms, never the product name, to see how existing solutions handle the same pain.

Write the premise and its strongest counterexample. Compare doing nothing, a manual service and a small product using the same success signal, and stop for explicit approval before any build. Separate observed demand from compliments, estimates and speculation. For example, manually sort a shared inbox for five consenting teams for one week; proceed to automation only if three ask to keep using it. If nobody returns, investigate the original pain rather than adding features. End with the experiment, time box, stop rule and next decision; do not contact anyone.

## Turn intent into a testable work order

1. Record the actor, current behavior, desired change, why now and protected behavior. Inspect permitted entry points, tests and related work. Keep missing evidence labeled.
2. Resolve the single ambiguity that would most change implementation. Walk a normal example and a counterexample with concrete inputs and outputs.
3. Define observable invariants, exclusions, affected interfaces and rollback. Split work only where each part can be accepted independently; name prerequisites and the order to land them.
4. Draft a ticket: problem, baseline, proposed behavior, acceptance checks, test setup, guardrails, effort assumptions, dependencies and recovery. Tie each claim to a location or mark it proposed.
5. Walk the draft as an implementer. If success, failure or cleanup cannot be judged, return to that gap. Keep it a draft unless filing is explicitly authorized; check destination and duplicates before publication and verify the resulting identifier.

Choose the form that fits: a standard work order for one change, an epic form for several independently accepted parts, or an audit form for a read-only review that yields findings. Before publication, scan the draft for secrets, customer data and other people's names, and remove or replace anything found. Archive a superseded draft with a link to its replacement.

For resumable imports, distinguish the last **durably committed** row from the last read row. Interrupt after commit 80 of 100, resume twice and expect exactly 100 unique rows. Back out by disabling new resumes while preserving checkpoints.

## Challenge the scope without taking it over

Restate the customer outcome without the proposed solution. Compare today's workaround, the smallest change using existing capabilities and the best plausible longer-term outcome. Ask what evidence would make the investment pointless. Check cost now, cost of waiting and support obligations after adoption.

Honor the chosen mode. **Hold** protects the boundary; **reduce** proposes cuts; **selective expansion** offers individual additions; **expand** explores a different ceiling. If unspecified and scope would change, present the choice before treating any change as accepted. For each option give the beneficiary, success signal, incremental burden and reversible first step. Keep proposed changes apart from approved ones and recheck dependencies after each material decision.

Give the 10x version a rough cost of about twice the effort, and the platonic ideal a top engineer with perfect taste would build from the user's experience. Use both to widen the options, not as scope. Require ASCII diagrams for each new flow, state machine, pipeline, dependency or decision. For each new path, list its failures, the rescue path and what the user sees.

Example: a scheduled file may solve a weekly reconciliation job. Under hold, keep the dashboard out. Revisit only if repeated ad hoc queries survive the export trial. Finish with the retained promise, rejected alternatives, open decisions and a date or signal for reconsideration.

## Sequence a whole plan review

Pin one plan version and collect explicit constraints. For an interactive request of uncertain depth affecting at most three files, offer a focused review versus a full pass **only** if there is no access, money, persistence, synchronization, release, new model call or cross-system risk. Honor an explicit full review. A shortcut is not approval to implement.

Review in order, carrying a short decision record forward:

1. Challenge the user outcome, alternatives and scope.
2. If people interact with a UI, trace states, navigation, accessibility and recovery.
3. If developers consume the feature, walk setup, first useful result, error handling and upgrade.
4. Last, test architecture, durability, failure containment, verification and rollback against the resulting plan.

Classify each decision before acting. **Mechanical**: one clearly right answer; decide it and note why. **Taste**: close options, borderline scope of three to five files, or reviewers who disagree; recommend one and list it for the owner. **User challenge**: the plan's direction or a premise looks wrong; never decide it alone. Break ties by complete real cases over speculative precision, reuse before new parts, fewer moving parts at equal coverage, explicit over clever, and action on reversible steps. End with one final gate listing each user challenge and taste choice, where the owner approves, changes or asks about each.

Record why any conditional pass was skipped. Resolve mechanical consistency against the contract; label reversible preferences as recommendations. Never silently decide a changed premise, retention policy, spend or scope. For a wizard plus SDK, keep both experience passes. If retention is unresolved, qualify the storage design and hold approval. On a late change, invalidate dependent passes and resume from the earliest affected decision.

## Review the interaction before building

Identify whether the target is the proposed flow, an existing diff or a particular surface. If several fit, resolve that before critique. Skip visual scoring when no UI changes. Compare the existing system and comparable screens with the proposed hierarchy. Identify what the user must notice first, the next action and how to return.

Check information architecture first: what sits at each level, which item is primary, and whether labels use the user's words. Walk the journey and note the emotional arc at each step, where it drops and where it recovers. Check the proposal against the existing design system's tokens and components; a new one-off value is a finding. Flag generic AI-look patterns such as identical card grids, centered hero blocks, decorative gradients and stock-photo filler. Confirm touch targets of at least 44 px and landmark and label structure for assistive technology.

For every important transition record starting state, trigger, feedback, pending affordance, success, cancellation, timeout and correction. Check keyboard order, focus restoration, announcements, narrow screens and long copy. Mark each item specified, missing or contradictory; do not score a proposed improvement as already present.

For immediate archive, prevent repeated activation while pending. Move focus to the next item or a stable heading, announce the removal and restore the row on failure. Decide whether undo cancels or compensates, including late acknowledgments. Recommend a change and an acceptance walkthrough; no mockup or plan edit in a review-only pass.

## Walk a proposed developer journey

Check applicability: a private visual polish change without an integration surface needs no SDK score. Otherwise name the consumer, environment and first useful outcome. Simulate a fresh start from the proposed docs. Count prerequisites, manual handoffs, concepts, blind waits and context switches; on the first useful run, report each switch between tools or windows as its own friction point with the step where it happens. Name the context switch in the answer: the step where the user leaves for another tool, counted. Trace one correct request, a mistake, a retry and an upgrade using old inputs.

Score the seven characteristics (usable, credible, findable, useful, valuable, accessible and desirable) as labeled judgments with their evidence, not measurements. Name the consumer persona and the magical moment, the first point where the product visibly works. Compare the first-run path with one named alternative. Check naming consistency, required inputs against defaults, and whether a common task fits in one call. Check whether the docs' first page answers the first task and whether an error message's fix is findable by search. Note the editor, lint and debugging support, and where people get help.

Require discoverable defaults, stable machine output, actionable errors without sensitive data, accessible alternatives and a migration window. For each friction point give an observable pass criterion and a way to measure it later. Do not report predicted timings as measurements: keep predicted friction (from reading the docs) and measured onboarding time (from a timed run) in separate lists, each number labelled with its source.

For a bulk CLI, a dashboard-only setup step interrupts automation. Provide a documented noninteractive path or state the limitation. A partial import must surface a documented nonzero status, per-row outcomes and safe retry guidance, not a generic success. If the contract is unclear, settle it before accepting the plan.

## Review the engineering plan at its seams

Lock the target and revision. Trace one input through validation, ownership, writes, external effects and the response. Mark every durability boundary. For each boundary ask what survives a crash immediately before and after it, which actor retries and what prevents duplicate effects. Include cancellation, stale readers, concurrent writers and exhausted capacity.

Review code quality against the codebase's own patterns: duplication, abstractions with a single call site, naming and error handling. Map every new path, branch and failure to an existing or missing test, and list each gap with the test that would close it. Check the hot path for query count, payload size and load assumptions. Sketch two genuinely different shapes before choosing, and compare them at these seams. Draw the data flow and state transitions in ASCII. List what is out of scope and what existing code already does, so the plan does not rebuild it. Say which parts can land in parallel and which must serialize; a plan names them and dispatches nothing.

Compare the smallest reuse of existing machinery against a new component. Record consistency requirements, load assumptions, operating burden, rollout order, backward compatibility and the point beyond which rollback requires data repair. Give each failure a signal, handling path and test. Reject readiness if a promised invariant has no owner or recovery path.

For example, a process can die after saving an order but before sending its job. Compare reconciliation against recording delivery intent with the order in one transaction. Stop after commit, restart the dispatcher, deliver twice and verify eventual completion with one business effect. Make that restart test a gate: the plan is not approved until it passes on the chosen design. Revisit any related scope decision if neither design fits the constraint.
