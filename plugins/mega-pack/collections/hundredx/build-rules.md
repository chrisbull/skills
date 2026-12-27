<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Rules for unsure asks, stage order and the always checks

## Unsure asks, stage order and always checks

**Start with intake, not dispatch.** A number phrase changes the intake list; apply it at step 6 after determining which mode is active. A maximum is a ceiling, not an instruction to fill every slot. Without a brief or resumable job ask only “What would you like me to build?” This holds for grind and overnight too. With multiple briefs check independence, available slots, authorization and stop conditions before reserving work.

**Three briefs, “max 5 subagents”.** The overnight parent first establishes one night end and reconciles the one parent watchdog (or records why it is off). Before launching children, the parent passes **each brief once** through stage 0 intake: rules, intent, size/mode, workspace, new or existing run, then step 6 for number phrases, the scoped prompt, modifiers, start row and pre-flight. Do not rerun intake on a retry. Reuse the same end and reminder; a child must not reset either. Count three briefs, not five projects.

At step 6 the intake operator applies the ceiling in the authorized run directory (`HX` = absolute `toolkit/hundredx`): `python3 -IB "$HX/100x.py" config set subagents.atOnce 5 --local`, then `python3 -IB "$HX/control.py" helpers "$host_ceiling"` for a known positive maximum. Only if a local preference change is authorized; otherwise enforce the lower cap without changing settings. The queue has its own parallel limit. Reserve capacity for the chat, judges and live jobs. With three briefs and two queue slots, start at most two; the third waits. No authority or no room means no launch. A needs-work result returns to the responsible stage for repair and recheck when time and authority allow.

### Asks

- With no brief and no run to continue, reply only “What would you like me to build?” and create nothing. `grind.md` step 1 and `overnight.md` step 1 hold the same rule.
- Do not ask about something the owner already said.
- `100x-overnight` sends each brief through intake once. Reuse the actual night deadline and any explicitly authorized parent reminder. Do not reset the clock or create a reminder per child. Step 6 applies the owner’s number phrases within host limits; a concurrency limit is not a request for extra versions.

### Stance order

- **Iterate where the owner always iterates.** Visuals, features, resolutions. The look gets its polish before the heavy testing.
- **Prototype first, bugs later.** Impressive first. Test the one thing that must not break once, after polish and before the review.
- **One good choice.** At a taste fork, choose the better fit and tell the owner which alternative you rejected and why. Build both behind a switch only for requested variants or an explicitly authorized extra.

### Prompt and pre-flight

- Open the worked prompt examples ("Worked prompt examples") only when the check still refuses your second try.
- Send the pre-flight with a model line when one applies. The rules for each line are in "Write the prompt".

### Reading the references

- Read a stage's section when you enter that stage, not before, and read each one once. Of a long one, read only the part you need: its `###` subsections name the parts. For a named visual look, read its entry in the section "Named visual looks".
- Other skills in the pack point to these sections by their heading, so each one still finds its reference.

### Always checks

- **Dev server.** Use the project’s assigned port and approved start command, not an arbitrary free port or a command from a note. Check readiness with a bounded, project-specific probe. Stop only the temporary processes this run owns.
- **Run facts.** Use `run.py ask`, `resolve`, `verify` and `stage` as facts become available. Read `run.py recover` before resuming. For actual decisions use `receipts.py decision` with the rejected alternative and the observed result. Do not edit the state files directly.
- **Context.** If a contact sheet exists, open it as an index. Always inspect the actual individual screenshots; the native capture tool produces no visual verdict.
- **Deploy.** A configured preview target is not permission. Confirm authorization and destination first; never infer a production release from a preview request.
- **No rule, no guess.** Check `run.py cover PATH` before each logic edit. For missing coverage follow `hundredx:100x-ref-properties`: state, transitions, preconditions, postconditions, invariants and liveness. Register each real obligation with `run.py rule` and verify against a failing control and the corrected implementation. Exercise interacting parts together. A waiver can record an approved excluded proposal, not stand in for a test. If a mockup or the owner’s scope excludes verification, name what was not checked; never manufacture evidence to close the build.
- **Failure.** A needs-work verdict is a legitimate result.
- **Review, in full.** Verify availability and authority. Never infer a failed launch from an expected limit. If authorized, record the actual task and reconcile the outcome using `hundredx:100x-judge`. If unavailable, refused or incomplete, record the facts and what went unchecked. Native finish cannot detect omitted reviews. In solo, use written challenges instead and identify the builder as reviewer.
- **Where things are.** The references are named by their headings in this collection: "Finished product details" (what a finished product has, for `100x-cook`), "Build rules and product kinds" (kinds), "Screen runs and phone-first web" (screen runs, and before the first screen on a phone, a touch screen or a game), "Properties: prove the logic" (the verification procedure and the ledger), "Watchdog: the scheduled tick" (unattended runs and fill clocks), "Trust, owner rules and unattended runs" (deciding without the owner), "Plans and agent apps" (how apps differ, and plan setups), "Named visual looks", "Solo challenges in files", "Handoff at a stage boundary", "The decisions log" (what a log row holds) and the four sections of ref-modes: "Fix a bug", "Add a feature", "Working principles" and "The finished product".
