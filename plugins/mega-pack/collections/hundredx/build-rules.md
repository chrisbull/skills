<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Rules for unsure asks, stage order and the always checks

## Unsure asks, stage order and always checks

**Start with the brief.** Both build and overnight intake start with the same no-brief rule (historically `grind.md` step 1 and `overnight.md` step 1). With neither a brief nor an existing run, ask one line only: “What should I build?” Do not initialize or start helpers on that path. With supplied briefs, keep each goal intact; a numeric worker limit is an upper bound, not a request to manufacture extra work. Check the active host limit and local budget before any child starts. At a reversible taste fork, pick the better option for the intended audience and mention the alternative in the report. A needs-work result returns to the responsible stage for repair and recheck.

With no brief and no active run, ask for the brief in one line and stop, as in step 1 of both grind and overnight. With two viable aesthetic choices, pick the better one and name the rejected alternative in the report. Do not implement both unless variants were requested.

### Asks

- With no brief and no run to continue, reply with one line asking for the brief. `grind.md` step 1 and `overnight.md` step 1 hold the same rule.
- Do not ask about something the owner already said.
- `100x-overnight` sends each brief through the intake list once, with its clock and watchdog already set. Number phrases change that list, and step 6 applies them.

### Stance order

- **Iterate where the owner always iterates.** Visuals, features, resolutions. The look gets its polish before the heavy testing.
- **Prototype first, bugs later.** Impressive first. Test the one thing that must not break once, after polish and before the review.
- **One good choice.** Build both options behind a switch only when the owner wants to compare, or when `depth.max` is above 0.

### Prompt and pre-flight

- Open the worked prompt examples ("Worked prompt examples") only when the check still refuses your second try.
- Send the pre-flight with a model line when one applies. The rules for each line are in "Write the prompt".

### Reading the references

- Read a stage's section when you enter that stage, not before, and read each one once. Of a long one, read only the part you need: its `###` subsections name the parts. For a named visual look, read its entry in the section "Named visual looks".
- Other skills in the pack point to these sections by their heading, so each one still finds its reference.

### Always checks

- **Dev server.** One per stage, on a free port from `100x port`, started from the project's own command as a background job of your shell tool: a foreground server blocks your shell, and a trailing `&` job can die on return. `PORT=$(100x port) npm run dev` is the usual form, or the framework's port flag. Poll until the port answers. Stop it before the review and at finish; none is running when you finish.
- **Run facts.** Write them with `100x run set <key> <value>` and `100x run push <key> <value>` as each stage earns them. Never edit `run.json` by hand. Each stage names its keys, and "Ship" and "Finish and close the run" list all of them.
- **Context.** Open `contact-sheet.png` before single screenshots.
- **Deploy.** Preview when configured. Production only when the brief says so in words.
- **No rule, no guess, in full.** On by default in a full run, and the planner always does it. A fix and a feature follow their own guide. The prompt has a `Properties` section. Only the owner's words `no verification`, `verify.enabled false` and `100x-mockup` turn it off. A `NO RULE` answer starts the six-property procedure in "Properties: prove the logic": state, transitions, preconditions, postconditions, invariants and liveness, each checked and each shown to fail, recorded with `100x verify add`. Code with nothing to state gets `100x verify waive` and a reason; two or more blocks get a system model that calls their real functions, one more row. The ledger is `verify/ledger.tsv`, kept in git with the code.
- **Failure.** A needs-work verdict is a legitimate result.
- **Judge, in full.** Try to start it, and never finish UNREVIEWED because you expect a limit: that word is for a start that failed or was refused, with the reason in the note, and `100x finish` refuses it when no attempt is logged. In `100x-solo` no judge starts, and every look is a written challenge by this model ("Solo challenges in files").
- **Where things are.** The references are named by their headings in this collection: "Finished product details" (what a finished product has, for `100x-cook`), "Build rules and product kinds" (kinds), "Screen runs and phone-first web" (screen runs, and before the first screen on a phone, a touch screen or a game), "Properties: prove the logic" (the verification procedure and the ledger), "Watchdog: the scheduled tick" (unattended runs and fill clocks), "Trust, owner rules and unattended runs" (deciding without the owner), "Plans and agent apps" (how apps differ, and plan setups), "Named visual looks", "Solo challenges in files", "Handoff at a stage boundary", "The decisions log" (what a log row holds) and the four sections of ref-modes: "Fix a bug", "Add a feature", "Working principles" and "The finished product".
