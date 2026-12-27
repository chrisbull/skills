<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Quick and solo 100x runs

## Mockup: the idea as running code

**Decide from the interaction.** Create `MOCKUP.md` at intake. Before appending the verdict, inspect the desktop and phone results. `python3 -IB "$HX/100x.py" shots --plan --matrix mockup` shows 390×844 at 3× and 1440×900 at 1×. Planning is not evidence. For a reviewed self-contained moment, capture from a fresh directory using the bundled adapter, explicit per-invocation trust, the reviewed state steps and approved Playwright path. Check the actual gesture too. Write the verdict, why and screenshot path together. Record a disposable verdict in `MOCKUP.md`; the optional standalone receipt below is nonterminal and never closes a production run. HX is the absolute bundled toolkit/hundredx path.

For “mock it up” or “just show me”, test one moment, not the whole product. Work alone. No deployment, helpers, comparing versions, judging rounds or background reminders. Aim for 15 minutes, stop by 30 or an earlier agreed deadline. Do not stretch the run to fill time. State any known model or effort mismatch without switching or waiting. Only the key interaction has to work; make clear what is fake. Code quality is not the verdict on a disposable idea.

1. Turn the request into “Does <thing> feel <way>?” This is your test, not a question for the owner. Send one line, for example: “Mockup: does the recipe swipe feel natural? Back in about 15 minutes. Dropped: three versions and five rounds of judging.” Name only extras actually dropped. For production work, invite a separate full build request in plain words.
2. Use a new approved private folder in the project. Record the brief, the moment, start, cutoff and open requests in `MOCKUP.md`. Skip full-build intake and the production journal: a disposable experiment does not pass its release gates. Never reset an existing run or invent a review.
3. Build a self-contained `index.html` with inline CSS and JavaScript. Use original or licensed art or clearly marked stand-ins. No installs, login, saving, external requests or sound. Stub unrelated controls, never the central interaction. Try a second look behind a switch only if both take under a minute. Check any calculation the verdict depends on.
4. Inspect both initial and interactive states. Set `HX` to the installed `toolkit/hundredx` directory. Review the file, scripts, dependencies and action plan first. In separate fresh directories with the same reviewed input, use:

```sh
node "$HX/shots.mjs" --plan mockup
MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" index.html mockup
# In the second directory, with a reviewed, supported local control sequence:
MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" index.html mockup --steps steps.json
```

   Read `USAGE.md` for the approved Playwright path and step schema. The mockup matrix captures 390×844 at 3× and 1440×900 at 1×. Check both PNGs in each set, their paths and `shots.json`. Exit 2 means overflow; 1 is incomplete. Offline mode is not a sandbox. A click is not a swipe: use an approved host browser for real gestures and unsupported states or mark those unverified. Fix blank, clipped or broken content once, then inspect fresh captures. No polish loop.
5. Finish `MOCKUP.md` with the question, verdict, one reason, local run instruction (e.g. `open index.html` on macOS), screenshots, three checks, fakes, assets and licences, what must be replaced and a paragraph for a real build. Record the evidence for each request or why it was dropped. Mark **UNREVIEWED** with “mockup mode, no judges by design” and zero polish passes. Stop any server you started. Commit only if authorized, never include private receipts. If blocked by the cutoff, record the blocker and stop rather than pretending success.
6. Use `ship` when the moment lands, `fine` when it works but does not land, `dud` (shown as “Needs work”) when the idea does not hold. Ship here describes the idea; it never authorizes publishing. Record the reason and real screenshot path, for example, only if observed:

```sh
python3 -IB "$HX/receipts.py" decision core 'ship' 'fine' 'Swipe landed in gesture test' 'Prototype only' 'measured. Inspected after/shot-390x844.png and desktop; gesture checked separately' keep
```

Reply in up to six lines: verdict and UNREVIEWED first, then why, local run instruction, screenshot path and `MOCKUP.md`. No closing question, automatic promotion or fabricated finish receipt.


## Solo: one model, challenges in files

**Round-one record.** Once the first solo challenge is complete, update the local review record in the run notes with `{"status":"reviewed","model":"<actual host model>","independent":false,"kind":"self-review"}` and the actual proof path. Replace the placeholder from host evidence. The old `reviewed` status describes this model checking its own work; it is not an independent reviewer receipt. With no model evidence mark it unknown. Never send a solo challenge through independent triage.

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

