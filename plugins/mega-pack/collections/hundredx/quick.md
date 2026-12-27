<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Quick and solo 100x runs

## Quick and solo runs: mockup and solo

Messages to the owner follow "Voice and plain words".

### Mockup: the idea as running code

Only the moment has to work; the rest can be fake, and code quality does not count (nothing is reused). No judge looks; the run ends UNREVIEWED, on its card and in the final message. Aim for 15 minutes, never past 30.

Done when it runs from one command, its screenshots are looked at, `MOCKUP.md` says whether the idea holds, it is committed, and `100x finish` accepted it.

1. Run `100x config target quick`; if it names another model, say so in one line. Never switch or wait.
2. Build in an empty folder, `mockups/<slug>/` in a project, or `./<slug>/`. Run `100x init` (`--fresh` if one is there), `100x clock set +15m` and `100x run set mode mockup`.
3. Ask one question: "Does <thing> feel <way>?". Run `100x log --start <slug>-<yyyymmdd-hhmm>` and `100x log start "<question>" "<why this reading>"`. Write a short `.100x/project.md`: the brief word for word, the goal, an `## Asks` ledger of `- [ ]` lines, the moment. Infer; never ask the owner. A night child keeps this clock. Send: "Mockup: does <thing> feel <way>? Back in about 15 minutes." Add "Dropped: <what they asked for>" for any time, versions, judging or helpers.
4. One `index.html` with inline CSS and JavaScript, no install or build unless the question needs a server or framework (background it, never with `&`); `100x shots index.html` reads it.
5. Fake the rest: hard-coded data, stub APIs, no login, no saving. Real art for one moment that matters; no gray boxes. Pick a look from "Named visual looks" in ten seconds.
6. Look once: `100x shots <file or url> --label mockup --viewports 390x844@3,1440x900@1`, then `--steps` for the key moment, and look at both. Fix what is blank, clipped or broken, once. No second pass or loop judge.
7. Mark it: `100x run set review '{"status":"unreviewed","note":"mockup mode, no judges by design"}'`.
8. Write `MOCKUP.md`: the idea, the question, the verdict (`holds`, `unclear`, `does not hold`) with one line of why, the run command, three things to check, what is fake, what to replace before building properly (borrowed art and fonts, with source), and a paragraph the owner can paste after the build name. Licences apply: use your own or reusable art, or a marked placeholder, never another product's logo.
9. Close: stop servers, commit, close the asks with evidence, fill `run.json` as "Ship and finish the run" says, and `100x finish`. No polish passes, must-not-break check or judge. `100x finish` turns back a mockup with polish passes, no `MOCKUP.md`, or no short clock. Verdict: `ship` when the moment lands, `fine` when it works but does not land, `dud` (shown as "Needs work") when the idea does not hold. Log it: `100x log done "<verdict>" "<why>" "<screenshot path>" done`.

Rules: no deploy, or tests beyond "it loads and the key moment works". No subagents, versions, `for N hours` or judging rounds. Add a quick check only when a wrong answer would make the idea a lie (money, scores, dates). Dead buttons are fine unless they block the moment. A mockup that cannot answer in 30 minutes: say what blocked it in `MOCKUP.md` and stop. Mute every browser.

Reply: six lines at most, the verdict first; the closing line does not count.

### Solo: one model, challenges in files

This model attacks its own work in writing, with proof from running it, and the run says it is weaker than a second model.

Done when `100x finish` accepts the run, every challenge file passes `100x solo check`, and each round and loop file holds its suspicions.

- No other model, ever: no subagent, helper, child or judge, and not the Task tool, `100x helper`, `100x review-run`, `100x night`, `claude -p`, `codex exec` or `cursor-agent`. `100x finish` refuses a run that started one.
- Run the open steps of "Start and run a build". After `100x init`, run `100x run set mode solo` and write `Mode: solo` under Modifiers. The pre-flight model line reads: "Solo: no helpers. I judge my own work and the report says so." Drop `max N subagents` and say so first.
- Write the plan challenge (`100x solo new plan`) before building; fix `project.md`'s holes.
- Each stage and round writes its challenge as "Solo challenges in files" says (read it first): a round takes the seat the brief names, then suspicions, `findings.md`, triage, fixes and `100x triage`. Put each `Proof:` pointer in before triage, or the finding counts as changed. After round one, run `100x run set review '{"status":"reviewed","model":"<this model, as your app names it>"}'`.
- `NO RULE` from `100x verify cover` still starts verification; each property must fail before it is trusted.
- `3 versions`: one after another, never at once; each sibling folder is its own solo run, as above; a dud ends it, as the variants guide says.
- Challenge files are the evidence: suspicions before anything runs, findings before fixes. Never edit `findings.md` after triage, or say another model looked. A short clock shortens the run through number phrases or wrap-up, never by skipping a challenge. The grind does not apply. A fill clock's watchdog messages this chat: arm it as "Watchdog: the scheduled tick" says.

Every challenge starts with this question, asked of the running work, never of memory:

> Let's analyze this. Is it correct? Is it good? Be brutal. Assume it is not, and find out why.

A challenge written after the fact to satisfy the check is worth nothing.

Reply: `100x finish`'s output is the final message, with one line above it: "Solo run: no other model looked at this. The judging was this model checking itself." Set the lineup first: `100x run set lineup "<this model and its efforts, in your words>"`. Nothing follows its closing line; a later "continue" gets one plain line.
