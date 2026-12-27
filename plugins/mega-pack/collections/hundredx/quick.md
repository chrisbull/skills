<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Quick and solo 100x runs

## Mockup: the idea as running code

Messages to the owner follow "Voice and plain words".

Only the moment has to work; the rest can be fake, and code quality does not count (nothing is reused). No judge looks; the run ends UNREVIEWED, on its card and in the final message. Aim for 15 minutes, never past 30.

Done when it runs from one command, its screenshots are looked at, `MOCKUP.md` says whether the idea holds, it is committed, and `100x finish` accepted it.

1. Run `100x config target quick`; if it names another model, say so in one line. Never switch or wait.
2. Build in an empty folder, `mockups/<slug>/` in a project, or `./<slug>/`. Use `python3 -IB "$HX/run.py" init "<goal>"` in a new approved folder only. Record mockup mode and the 15-minute deadline. Never reset a previous run.
3. Ask one question: "Does <thing> feel <way>?". Run `100x log --start <slug>-<yyyymmdd-hhmm>` and `100x log start "<question>" "<why this reading>"`. Write a short `.100x/project.md`: the brief word for word, the goal, an `## Asks` ledger of `- [ ]` lines, the moment. Infer; never ask the owner. A night child keeps this clock. Send: "Mockup: does <thing> feel <way>? Back in about 15 minutes." Add "Dropped: <what they asked for>" for any time, versions, judging or helpers.
4. One `index.html` with inline CSS and JavaScript, no install or build unless the question needs a server or framework (background it, never with `&`); `100x shots index.html` reads it.
5. Fake the rest: hard-coded data, stub APIs, no login, no saving. Real art for the one moment that matters; no grey boxes. Pick a look from "Named visual looks" in ten seconds.
6. Look once: `100x shots <file or url> --label mockup --viewports 390x844@3,1440x900@1`, then `--steps` for the key moment, and look at both. Fix what is blank, clipped or broken, once. No second pass or loop judge.
7. Mark it: `100x run set review '{"status":"unreviewed","note":"mockup mode, no judges by design"}'`.
8. Write `MOCKUP.md`: the idea, the question, the verdict (`holds`, `unclear`, `does not hold`) with one line of why, the run command, three things to check, what is fake, what to replace before building properly (borrowed art and fonts, with source), and a paragraph the owner can paste after the build name. Licences apply: use your own or reusable art, or a marked placeholder, never another product's logo.
9. Close: stop servers, commit, close the asks with evidence, fill `run.json` as "Ship" and "Finish and close the run" say, and `100x finish`. No polish passes, must-not-break check or judge. `100x finish` turns back a mockup with polish passes, no `MOCKUP.md`, or no short clock. Verdict: `ship` when the moment lands, `fine` when it works but does not land, `dud` (shown as "Needs work") when the idea does not hold. Log it: `100x log done "<verdict>" "<why>" "<screenshot path>" done`.

Rules: no deploy, or tests beyond "it loads and the key moment works". No subagents, versions, `for N hours` or judging rounds. Add a quick check only when a wrong answer would make the idea a lie (money, scores, dates). Dead buttons are fine unless they block the moment. A mockup that cannot answer in 30 minutes: say what blocked it in `MOCKUP.md` and stop. Mute every browser.

Reply: six lines at most, the verdict first; the closing line does not count.

### Details to cover

- Trigger the mode on /100x-mockup or phrases like 'mock it up', 'just show me'.
- Also report when the thread runs at a lower effort than the target.
- Frame one question, 'Does <thing> feel <way>?', and use it to decide what to build and what to fake.
- Skip the stage 0 prompt sections, `100x prompt check` and the 12 line pre-flight.
- Point the owner to 100x for a full build in the start message.
- Use `open index.html` as the run command for a single file, with no server.
- Add a switch for a taste fork only when both sides take under a minute.
- Use original placeholders when an asset licence is uncertain.
- Set polishPasses to 0 explicitly in run.json.
- Know the short clock must be set in the run's first minutes to be accepted.
- Order the reply as verdict, run command, screenshot path, MOCKUP.md, then the `100x finish` closing line last.
- Ask no questions in the final reply.
- Make no sound in the mockup work generally.
- Trigger on /100x-mockup or owner phrases such as 'mock it up' or 'just show me'.
- Run 100x config target quick, report a model mismatch in one line, never switch or wait.
- Skip the stage 0 prompt sections and 100x prompt check.
- Skip the 12 line pre-flight and send one opening line instead.
- Tell the owner in the opening line to call 100x for a full build.
- Use open index.html as the run command for a single file mockup.
- Never let a licence question stop the mockup; list other borrowed material for replacement and carry on.
- Record polishPasses as 0 in the run data.
- Know what makes 100x finish turn a mockup back: polish passes, no MOCKUP.md, no short clock.
- Order the rest of the reply: run command, screenshot path, MOCKUP.md.
- End the reply with the closing line printed by 100x finish, not counted in the six.
- Make no sound in the mockup run.


## Solo: one model, challenges in files

For a local solo run initialize a separate `run.py` journal per variant, immediately log `Mode: solo` and the model, and finish or stop each variant before starting the next. No external reviewer or helper, including Task, `claude -p`, `codex exec` or `cursor-agent`. Write suspicions before investigating. Put each finding and its `Proof:` pointer into findings.md before triage. Only then triage, fix, retest and record the final dispositions. Do not label this an independent review.

This model attacks its own work in writing, with proof from running it. The run says it is weaker than a second model. Done when `100x finish` accepts the run, every challenge file passes `100x solo check`, and each round and loop file holds its suspicions.

- Run the open steps of "Start and run a build": stages 0 to 8 in one chat, each stage per its guide. If an unfinished run in this folder began another way, keep that way and point to `100x-continue`.
- Mode: after `100x init`, run `100x run set mode solo` and write `Mode: solo` under Modifiers. The pre-flight has no builder-model comparison and no doctor judge warning, and stays within 12 lines. Its model line reads: "Solo: no helpers. I judge my own work and the report says so." Drop `max N subagents` and say so first. `100x run unset mode` refuses in a solo run.
- Read "Solo challenges in files" before the first challenge. Settle the owner's rules as "The owner's rules" says, reading the no-subagent rule as what solo keeps.
- Plan: write the plan challenge (`100x solo new plan`) before building; fix `project.md`'s holes.
- No other model, ever: no subagent, helper, child or judge, and not the Task tool, `100x helper`, `100x review-run`, `100x night`, `claude -p`, `codex exec` or `cursor-agent`. This model is the judge. Never ask to switch models or wait for another. A second opinion goes in the final message for the owner to decide.
- Core, build and depth: each ends with a challenge written to a file, `100x solo new core`, `build` or `depth`, then `100x solo check`. Each follows "Solo challenges in files" and takes the seat the brief names.
- Stage 5: the red run, then `100x solo new properties` when the ledger has rows, then the property attack. `NO RULE` from `100x verify cover` still starts verification; each property must fail before it is trusted.
- Passes and fill rounds: each pass ends with a loop challenge: `ask.md`, `100x review-call --loop pass-N`, `judge.md`, `answers.md`. The Skeptic lens and the final stretch are round challenges. Arm the fill-clock watchdog so its ticks message this chat, as "Watchdog: the scheduled tick" says.
- Stages 7 and 8: per their guides, with `100x solo check` before `100x finish`.
- After round one log the actual model and mark the result as self-review only. Do not submit a solo record as evidence of independent review.
- `3 versions`: one after another, never at once; each sibling folder is its own solo run, as above; a dud ends it, as the variants guide says.
- Honour the owner's other number phrases in solo mode, such as `5 rounds of judging` and `for 10 hours`, and "no verification". A short clock shortens the run through number phrases or wrap-up, never by skipping a challenge. The grind does not apply.
- Use `100x brief` and `100x review-call` for rounds as usual, with no judge started.
- Keep `STATE.md` true after every stage and challenge, and read challenge files back from disk.
- Never say another model looked, or name a judge that did not run. Challenge files are the evidence: suspicions before anything runs, findings before fixes. Never edit `findings.md` after triage.
- Owner messages follow "Voice and plain words": answer first, one question last.

Every challenge starts with this question, asked of the running work, never of memory:

> Let's analyze this. Is it correct? Is it good? Be brutal. Assume it is not, and find out why.

A challenge written after the fact to satisfy the check is worth nothing.

Reply: `100x finish`'s output is the final message, with one line above it: "Solo run: no other model looked at this. The judging was this model checking itself." Set the lineup first with `100x run set lineup "<this model and its efforts, in your words>"`. Point the final message to `100x-report`. End with the closing line `100x-solo: single agent enforced; lineup` and add nothing after it. A later "continue" gets one plain line.

### Details to cover

- Trigger rule: use solo on /100x-solo or when the owner says 'solo', 'do it all yourself' or 'never delegate'.
- Also ban browser subagents, while ordinary tools remain allowed.
- Know the enforcement: helper, review-run and night refuse in a solo run, and 100x finish refuses a run that started another model.
- Wherever any guide calls for a judge, backup judge, fallback or child, do a written challenge instead.
- Ignore the builder, review and fallback settings when deciding who judges.
- Judge the work as if someone else had made it.
- Write the prompt and run 100x prompt check before the plan challenge.
- Keep 100x-setup as a 'call X' line in the pre-flight.
- Do the stage challenge and fix what broke before the stage's commit and tag.
- Run the core challenge only when a core ran and was not skipped, and the depth challenge only when features were built.
- Know that 100x review-call --loop starts nothing and only prints the steps.
- Attack the property ledger again in every code round.
- Run each judging round as a round challenge from the seat the brief names.
- Follow the round order: suspicions, findings.md, triage, fix, then 100x triage.
- Triage before making changes.
- Add each suspicion's checkable Proof: pointer before 100x triage, because 100x finish reports later edits as changed.
- Make the watchdog end with the clock.
- Handle a dud version's ending as the variants guide says.
- End with the exact closing line, including the lineup and the light, with nothing after it.
- Send the final message once; answer a later 'continue' or late job notice with one plain line and no closing line.
- Trigger solo mode on /100x-solo or phrases such as 'solo', 'do it all yourself', 'never delegate'.
- Follow the voice guide for owner messages: answer first, one idea per line, one question last, every fact kept.
- Never use a browser subagent.
- Know that ordinary tools are allowed while handing work to another model is not.
- Know that helper, review-run and night refuse in a solo run and that `100x finish` refuses a run that started one.
- Replace every judge, backup judge, fallback or child step in any guide with a written self-challenge.
- Attack the properties ledger again in every code round.
- Ignore the `builder`, `review` and `fallback` settings when deciding who judges.
- Say in one line that the unfinished run keeps its way.
- Write the prompt and run `100x prompt check` before the plan challenge.
- Keep `100x-setup` as a 'call X' line in the pre-flight.
- Do the stage challenge before the stage's commit and tag, fixing what broke.
- Run the core challenge only when a core ran and was not skipped, and depth only when features were built.
- Know that `100x review-call --loop` starts nothing and only prints the steps.
- Take the seat the brief names in each judging round.
- In each round write suspicions first, then `findings.md`, then triage, fix and run `100x triage`.
- Add each suspicion's checkable `Proof:` pointer before `100x triage`, because later edits are reported as changed.
- End the watchdog with the clock.
- End with the closing line `100x-solo: single agent enforced; <lineup>. <light>` and nothing after it.

