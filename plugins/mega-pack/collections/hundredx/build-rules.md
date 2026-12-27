<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Rules for unsure asks, stage order and the always checks

## Unsure asks, stage order and always checks

**Start with intake, not dispatch.** A number phrase changes the intake list; apply it at step 6 after determining which mode is active. A maximum is a ceiling, not an instruction to fill every slot. Without a brief or resumable job ask only “What would you like me to build?” This holds for grind and overnight too. With multiple briefs check independence, available slots, authorization and stop conditions before reserving work.

**Bare invocation.** Neither “grind” nor “overnight, max 5 subagents” supplies a brief. With no run to resume, the entire response in either mode is one line:

> What would you like me to build?

Stop there: no settings, intake form, timer, queue or work folders. With a resumable job, verify the matching record instead of asking for the brief again.

**Three briefs, “max 5 subagents”.** Before creating any queue or work areas, check every brief’s rules and authority read-only. In the approved parent use the trusted bundled `HX` to inspect the current limits without changing them:

```sh
python3 -IB "$HX/100x.py" config print
```

Only then establish one night end and reconcile the one parent watchdog (or record why it is off). Before launching children, the parent passes **each brief once** through stage 0 intake: rules, intent, size/mode, workspace, new or existing run, then step 6 for number phrases, the scoped prompt, modifiers, start row and pre-flight. Do not rerun intake on a retry. Reuse the same end and reminder; a child must not reset either. Count three briefs, not five projects.

The **parent** applies the shared number phrase at intake step 6, not once per launch. Record the same ceiling on each brief; it is not five slots per child. In the approved parent directory (`HX` = trusted absolute `toolkit/hundredx`), for an authorized local change and a known positive host ceiling:

```sh
python3 -IB "$HX/100x.py" config set subagents.atOnce 5 --local
python3 -IB "$HX/100x.py" config get subagents.atOnce
python3 -IB "$HX/control.py" helpers "$host_ceiling"
```

Check each result. Without write permission omit the set, respect the lower existing limit (default one) and still enforce the owner's cap. `helpers 4` with the example setting returns `child_limit: 4`, **not** free slots or dispatch permission. Count already active and reserved jobs once against each applicable limit; include the chat and judges where the host counts them. With three waiting briefs, two free queue slots and only one spare host slot, reserve one, not two or five. Recheck before the next reservation. Unknown capacity, no authority or a failed readback means no launch. Record each reviewed prompt and mode in its own folder without changing the queue’s `brief.txt`. A retry uses that intake, not fresh settings.

**Prove each brief passed intake once.** The queue records a brief and attempts, not completed intake. At step 9 in **each** initialized child run, include the parent’s step 6 decision in the one start note (`run.py log NOTE`) alongside the goal and rationale. For the three independent briefs, replace `<slug>` with `habits`, `receipts` or `quiz` and use the actual limits:

```text
Intake 0: <slug>; overnight; step 6: parent max 5 shared, host ceiling 4, queue parallel 2; step 9: scoped prompt recorded
```

Then complete step 10 and keep the actual pre-flight in the brief. Read back the start note in that child’s own directory:

```sh
python3 -IB "$HX/run.py" report
```

Before reserving, match all three notes to the respective goals, reviewed briefs and prompts. A missing note calls for reconstructing **which steps were completed** from the evidence, not certifying intake from a waiting queue entry. On retry, read that child’s original note and check current capacity again. Do not replay the start row, apply step 6 a second time or multiply the parent limit by three.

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
- **Failure.** A needs-work verdict is a legitimate result. Record it immediately, preserve what worked and continue from the best verified state, not from the last failed change. Follow the failure path below.
- **Review, in full.** Verify availability and authority. Never infer a failed launch from an expected limit. If authorized, record the actual task and reconcile the outcome using `hundredx:100x-judge`. If unavailable, refused or incomplete, record the facts and what went unchecked. Native finish cannot detect omitted reviews. In solo, use written challenges instead and identify the builder as reviewer.
- **Where things are.** The references are named by their headings in this collection: "Finished product details" (what a finished product has, for `100x-cook`), "Build rules and product kinds" (kinds), "Screen runs and phone-first web" (screen runs, and before the first screen on a phone, a touch screen or a game), "Properties: prove the logic" (the verification procedure and the ledger), "Watchdog: the scheduled tick" (unattended runs and fill clocks), "Trust, owner rules and unattended runs" (deciding without the owner), "Plans and agent apps" (how apps differ, and plan setups), "Named visual looks", "Solo challenges in files", "Handoff at a stage boundary", "The decisions log" (what a log row holds) and the four sections of ref-modes: "Fix a bug", "Add a feature", "Working principles" and "The finished product".

### When something fails

1. Record the actual verdict, failed behavior, revision or fixture, expected versus observed result, attempt number and next safe action. Keep the original evidence. For a core verdict of `dud` report “Needs work”, the reason and the single likeliest fix. A missed quality target is not automatically a failing property. If a test could not run, name the blocker and the untested path rather than reporting a measured failure or pass.
2. For a real failed check record its result **as well as** the verdict note. Example only for a registered `month` rule with one failed case on the third distinct fix attempt. In the live private run directory, `HX` is the trusted absolute `toolkit/hundredx` directory. Check each result before proceeding:

```sh
python3 -IB "$HX/run.py" verify month fail 'March export fixture: 3 invoices including April 1; expected 2' 0 1
python3 -IB "$HX/run.py" log 'Must not break: needs work | month 3/3 | end-of-day fix still leaks April 1 | simplify to one exclusive upper bound; keep export open'
python3 -IB "$HX/run.py" recover
```

3. Inspect `reported_checks`, `observations`, `open_asks` and `next` in recovery, and read the plain note in `run.py report`. A note does not change a check. If a write failed or its response was lost, reconcile before retrying; notes and observations are not deduplicated. A late failure can rewind to `must-not-break`. Update `.100x/STATE.md` with the real stage, next action and open risk. Do not advance a blocked stage, close its ask or turn an incomplete review into approval.
4. Before another attempt, read what failed and why. Change one hypothesis, keep the same reproducer and compare against the best verified revision. Never repeat a failed fix unchanged or count rerunning one probe as a new fix. **After three failed tries at the same thing, stop that approach, simplify and move on.** Prefer a smaller in-scope implementation preserving the promise. Test the simpler path and neighbors; repeat any reopened gates. If the promise still cannot be met, leave the failed check and ask open, state the blocker and continue only independent authorized work. If none remains, report the stop. Never weaken a check, discard edits or cut a requirement without authority. The three-try count is an operator rule, not an automatic retry or a replacement for tighter mode limits.
