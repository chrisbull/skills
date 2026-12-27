<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Solo run: challenge rules and files

## Solo challenges in files

Read this before the first challenge. A solo run has one model judge its own work, in writing; the steps for each look are in "Solo challenge steps and fixes".

### The honest limit

No second model looks, so the rules below are the only check. The file rules cannot stop a model set on cheating; honesty rests on the model following the rules and the owner reading the files. Never name a judge you did not run, or write that another model looked. For work that matters, the owner runs `100x-judge` afterwards.

### Where each look falls

- Stage 0: the plan challenge, before building.
- Core, build and depth: one challenge each, at the end of that stage.
- Stage 5: the red run, then the properties challenge when the ledger has rows.
- Each pass or fill round: a loop challenge. The Skeptic lens and the final stretch are round challenges.
- Stages 7 and 8: per their guides, with `100x solo check` before `100x finish`.

### The question

Start every challenge with these words, asked of the work as if someone else had made it:

> Let's analyze this. Is it correct? Is it good? Be brutal. Assume it is not, and find out why.

### The rules of a challenge

1. **Commit first.** The judged thing must not move while you judge it. Stop the dev server before a round so its port is free.
2. **Change chairs.** The `Seat: <who>` line goes under a challenge file's title and on line one of a round's `findings.md`. Until the findings are written, you are a stranger who owes this build nothing and knows none of its reasons.
3. **Read what a stranger reads:** the brief, ask file, running product, screenshots and ledger, not `STATE.md`, decision rows, commit messages or earlier answers. For a screen, write one line per screenshot of what you see in ten seconds, before reading what changed.
4. **Suspect first, then test.** Before running anything, write each suspicion as a sentence that could be false, such as "a second tap while the total loads charges twice". Then run something for each.
5. **Proof from this look.** Each suspicion ends with `Proof:` and `Result: holds` or `Result: broken`. Proof is a backticked command with its output, an opened screenshot, a file path, or a commit. "It looks fine" is not proof, nor is a bare number or words with a slash: put the number beside the command that printed it, and check it a second way in a script sharing no code with the project. Number suspicions `S1`, `S2` and recheck items `R1`. A finding line starts with `blocker`, `major`, `minor` or `nit` (or `F1 [major]`) and ends the suspicion list above it.
6. **Findings before fixes.** Write the whole file with severities, then triage, then fix. A fix made while judging is a finding nobody saw.
7. **Answer as the opponent.** To reject a finding, write the best case that it is right, then the command or screenshot that beats it. Reread the rejections when you reject more than a third.
8. **A clean look is suspect.** Write what each probe would show if the work were broken, then look again from another seat with harder inputs. A clean result stands only when the recheck is clean too.
9. **Yes is the hardest word.** Before writing "Ready to ship: yes", finish "I would not ship this because...". If that finishes with something that reproduces, the answer is no.
10. **Judge the hardest way.** Judge the work the way that is hardest on it.

### Seats

Two looks in a row never share a seat, and a recheck never takes the first. A lens has two seats; the round's place in it picks one. A loop takes its chair by number. The brief and `100x review-call --loop` name the seat.

- **plan:** the owner reading `project.md` cold on day two, who wanted something else.
- **core:** the owner opening the slice cold, with a minute.
- **build:** a stranger on a fresh clone who owes the builder nothing.
- **depth:** the owner who wanted no extra features and will notice each one.
- **properties:** an adversary holding the spec, paid per counterexample.
- **Code round:** a staff engineer paged when it breaks; second code round, a tester paid per bug.
- **UI and UX round:** a stranger on a phone with ten seconds; second, a first-time user on the slowest phone.
- **Ship round:** someone deciding whether to put their name on it, who knows the best alternative, or a competitor seeking a reason not to pick it.
- **Polish pass or fill round:** one of three chairs by number: a stranger on a phone, a user on the slowest phone, or a skeptic who knows the best alternative.

### Plan, core, build, depth and properties: challenge files

`100x solo new <name>` writes `.100x/solo/<name>.md` with the seat, what to read, the questions and the form of a suspicion; it refuses to overwrite. `100x solo check` and `100x finish` say which files are owed and what each lacks: core when a core row was logged and not skipped (`core.enabled` false, or a big change with a clear spec, logged as `skipped`), depth when `run.json` lists features, properties when the ledger has rows.

```text
    # Challenge: build
    Seat: a stranger on a fresh clone

    ## Suspicions
    - S1 The install line in the README fails on a clean checkout. Proof: `npm ci` exited 0 in 41 s. Result: holds
    - S2 Two quick taps on Add make two rows. Proof: `node scripts/double-tap.mjs` printed 2 rows. Result: broken
    (three more, at least five in all)

    ## Fixes
    - S2 fixed in a1b2c3d, and `node scripts/double-tap.mjs` now prints 1 row.

    Verdict: fixed
```

A file passes with at least five suspicions, each with an id, a proof naming a command, file or commit, and a result, and a closed verdict. Each broken suspicion, in the suspicions or the recheck, needs a `## Fixes` item that starts with its id and names a commit, path or command. When nothing broke, the verdict is `holds`, and only after `## Recheck`: its own `Seat:` line, different from the first, and at least three more suspicions in the same form. A recheck that finds a break counts, and the verdict is then `fixed`.

### The property attack

Break each ledger row against real code: try to make it fail. Add the five always-true properties (conservation, order, idempotence, bounds, authorization) as rows or waivers. Widen bounds to level `bounded` and state what is not covered. Red-run the touched properties with `verify mutate` and read the survivors. Confirm with `verify status`.

### Loop and round challenges

- A loop challenge is `100x review-call --loop <id>`. Follow its ten fixed steps in order, starting from `ask.md`. Act on `Drifting: yes` or `Better: no` by starting the next loop with the fix. A broken suspicion in a loop counts as a finding line that `finish` counts. Its `judge.md` holds the `Judged by` line, the `Seat:` line, the suspicions, the findings, a `Rechecked` line, and the `Drifting` and `Better` verdicts. A visual loop is judged from screenshots only; when images are not visible, record a blocker and `Better: no`, and claim no look.
- A round challenge: write the brief, run `review-call`, log the review, then the code, UI and UX, and ship rounds, as many as `review.rounds` sets, in that order. One or two of the rounds act as the ship test. Keep the brief free of the builder's commits and decision notes, and carry earlier findings and answers into the next brief. In a round, each broken suspicion is also a severity finding named by its id. Each round's `findings.md` holds at least eight suspicions written before anything runs, then the findings, a "What is good" section and a `Ready to ship` line. Then `triage.md`: one checkable reason per finding, blockers fixed first, closed with the triage command. Check each accepted fix by running the product, not by reading the commit message.
- After round one, record the reviewing model with `100x run set review`.

### Never

- Never start another model by any route: no Task tool, helper, `review-run`, night, `claude -p`, `codex exec`, `cursor-agent` or browser subagent.
- Never clear the solo flag, or set a clock, to let UNREVIEWED pass.
- Never use `100x-grind` in a solo run: no fresh judge exists.
- `100x finish` refuses helper rows, judge commands or a clock set at the end of the run.
- Never edit `findings.md` after triage to remove a finding.
- Never skip a look to save time.
- The run is reported as solo and judged by the builder in the finish output, the registry and the final message.

### The window

A solo run fills the window faster. Keep `STATE.md` true after every stage and challenge, send long output to files under `.100x/`, and read challenge files back from disk. After a restart, `100x solo check` and `100x status` say where the run stands.

### Details to cover

- Add problems stumbled on during testing to the suspicion list.
- Run the plan challenge at stage 0 after `100x prompt check`.
- Run the judge rounds at stage 6 as round challenges.
- Use a round challenge for the fill clock's Skeptic lens and last stretch, with the seat and brief of its lens.
- Attack each ledger row by reading the code it covers, not the model, and running a breaking input or sequence against the real function.
- On a property counterexample, record a finding and fix the code or amend the row with `100x verify amend`.
- Write five unstated always-true properties and add each with `100x verify add` or waive it with `100x verify waive` and a reason.
- Read what each row's model leaves out, widen a bound or add the missing case and rerun, and mark passes that hold only at the smallest size as `bounded` with uncovered cases stated.
- Require `100x verify status` to show every row holding before the round closes.
- Run the full property attack in every code round and the ship round when the ledger has rows, and record results as suspicions.
- Know the content of the ten loop steps, including at least five suspicions, running the flow with own inputs, and writing `answers.md` last.
- Write a loop's `judge.md` in the exact shape: `Judged by:` with looking, running, numbers or words, then Seat, Suspicions, Findings, `Rechecked:` when there are no findings, and `Drifting` and `Better` as the last lines.
- State in the report that the screens were not looked at when images could not be seen.
- Set the round plan: with 1 or 2 rounds each is the ship test over everything, with more go code, then UI and UX, then ship.
- Take the number of rounds from the owner's phrase, such as `5 rounds of judging`.
- Open a round with `100x brief` and use `100x review-call` to learn the round and lens.
- Log the solo round with the exact `100x log review "solo round <n>, seat <who>" ...` command.
- Add a `Rechecked:` line to a round's findings after a clean look is repeated from another seat.
- Rerun and commit after fixes, then close the round with `100x triage`, which says what is next.
- After round one, run `100x run set review` with status `reviewed` and this chat's own model, never one from the settings.
- Use the specified report wording and the amber card trust line, never the green of a cleared run.
- Replace any judge, backup, fallback, helper or subagent step in other guides with a challenge.
- Shorten a run only through the owner's number phrases or wrap up, since `100x finish` refuses a missing round.
- Add problems stumbled on while testing to the suspicion list.
- Property attack step 1: read the code each row covers rather than the model, and run breaking inputs or step sequences against the real function.
- Record a property counterexample as a finding, then amend the row with `100x verify amend` or fix the code.
- Write five always-true properties that no row states, and add them with `100x verify add` or waive them with `100x verify waive` and a reason.
- Read what each model leaves out and how large it is, widen a bound or add the missing case, rerun, and mark small-size-only passes `bounded` with what is not covered.
- Require `100x verify status` to say every row holds before the round closes.
- Repeat the full property attack in every code round and in the ship round when the ledger has rows, writing results as suspicions.
- In a loop, write `answers.md` only after the findings and the clean-look recheck.
- Choose the `Judged by:` value from looking, running, numbers or words.
- Set round lenses by count: with 1 or 2 rounds each is the ship test over everything, with more go code, then UI and UX, then ship.
- Take the number of rounds from `review.rounds`, which the owner's phrase such as '5 rounds of judging' sets.
- Open a round with `100x brief`, which writes the brief for the builder in another chair.
- Use `100x review-call` to learn the round and lens.
- Log the self-review with the specified `100x log review` arguments (round, seat, 'self-review by design, no other model', 'this chat').
- Add a `Rechecked:` line to a round's findings after a look that finds nothing.
- Write `triage.md` after the findings with one checkable reason per finding, then fix accepted ones blockers first, rerun and commit.
- Close the round with `100x triage`, which says what is next.
- After round one run `100x run set review` with status `reviewed` and this chat's own model, never one from the settings.
- Use the set solo wording in the report's Review line and the card's trust line, shown in amber and never green.
- Replace any judge, fallback, helper or subagent step in another guide with a challenge.
- When time is short, shorten the run only through the owner's number phrases or wrap up, since `100x finish` refuses a missing round.

