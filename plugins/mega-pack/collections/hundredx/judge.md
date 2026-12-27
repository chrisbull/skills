<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Judge a 100x build

## Judge the build in rounds and triage the findings

A second model, with fresh eyes, is asked "is this ready to ship, be brutal" in rounds: the judge looks, you fix, a fresh judge checks the fixes. Build nothing new here. Reviewed means a different model reviewed it; a look by the builder's own model is a self-review, and the note says so.

Done when `100x triage` says all rounds are done, every accepted finding is fixed and re-checked, and the run is marked reviewed. Otherwise it is UNREVIEWED, with the reason. The review runs only when `review.enabled` is on; `review.enabled false` turns it off. It is the only second agent a run starts by default, and a limit set with `helper.only` or `helper.ceiling` stays in force. Never skip the review because you expect a limit: try to start it.

### Rounds, loops and clock

- `review.rounds` sets the most rounds (default 2). With 1 or 2, every round looks at everything, and a clean first round ends the review. With 3 or more, the lens moves from code and behaviour to UI and UX, and the last round is the ship test over everything. "Three rounds of judging" becomes `100x config set review.rounds 3 --local`.
- Before each round run `100x clock`. `100x review-call` sizes the deadline to it, at most `review.timeoutMinutes`; a judge needs 15 minutes. With no room, stop, run the `100x run set review` command it prints, and finish.
- Loop judges: each fill round, and each polish pass when `polish.judge` is on, asks a fresh judge with `100x review-call --loop <name>`. The ask is `.100x/loops/<name>/ask.md`, the answers `answers.md`, the deadline 20 minutes. The judge looks at what a user sees: single screenshots, flows end to end, numbers with its own inputs. Its first line says how it judged.
- Model, effort, context window, timeout and fallback live in config: `100x config print` shows them, `100x-setup` changes them, and `100x doctor` says whether a reviewer is chosen.
- `100x-grind` is this skill with no round count: rounds go on until a judge says yes.
- Solo run (`run.json` mode solo): no second model starts. The rounds are written challenges by this model, per `100x ref solo`, logged as a self-review. `review.model` is this chat's own model, never one a check names.

### One round

1. Run `100x review-call`. If review is off, run the `100x run set review` command it prints, log it and stop. Note `via`, which decides step 5, and the round and its lens. If `--json` shows `selfReview`, say so in the review note and offer `100x-setup`. With no judge chosen, `via` is absent and step 5's `none` applies. With all rounds done, go to step 9.
2. Commit all work; the reviewer shares this checkout. Stop your dev server.
3. Run `100x brief` and check the top of `.100x/review/brief.md` (asks, moment, must-not-break check, run command). The reviewer gets nothing else. Fix `project.md` and rebuild if it is wrong.
4. `100x log review "starting the second-model review" "<why now>"`, with the model name.
5. Start the reviewer by `via`; the call returns at once. The reviewer sees only the task and brief, so keep your opinions out. Log the start time and the task id or pid.
   - `command`: run `100x review-run` in the background; it works with any vendor's command line tool.
   - `harness`: pass the `delegateTask` object to your subagent tool. In Cursor never use the Task tool (it ran Composer for every helper). Cursor helpers start through the SDK at the 300k window, never MAX: `100x helper run --model <target.model> --effort <effort> --context <window> --task "<task>"`, with `block_until_ms` 0, then wait for its finished notice. Elsewhere, start a subagent on `target.model`.
   - `none`: pick the strongest model from another vendor that this app or a local command line can start, check that it starts, and log the choice and why. With `helper.only` set, `review-call` makes the locked selection the judge.
   - Check the model that ran. An SDK helper's `ran` line is the record; exit code 3 means another model ran. For a Task helper, `100x review-verify --requested <model>` prints ok, mismatch or unknown. On mismatch, stop that helper: it does not count. On unknown, write "model not verified by the app" in the note.
6. Wait without a blocking call. Where the app wakes your thread when the subagent ends, do other work and end the turn; elsewhere run `sleep 240`, then check `.100x/review/findings.md`. Done means that file ends with `## Verdict`, `100x review-run --status` says exited, or the app reports the subagent complete. Read the result once; never poll. A review takes 10 to 60 minutes.
7. `findings.md` holds findings or "No findings". Triage each in `.100x/review/triage.md`, one line each, with a checkable reason (a commit, a file path, a command in backticks, or a number). `100x triage` refuses `ok` and `blah`:
   - `F1 accept. fixed in a1b2c3d, the row wraps at 320px`
   - `F2 reject. the button is hidden on tablets by design, shown in shots/pass-3/tablet.png`
   - `F3 defer. needs a backend, listed under next asks`
   Accept when the evidence holds on your own run, and fix the cause. Reject only with your own evidence; "I disagree" is not evidence, and if you reject more than half, read them again. Defer only what costs more than the owner would pay tonight, and name the cost. A blocker cannot be deferred; a finding whose heading has no severity word counts as a blocker. A weak moment, a generic look or a narrowed ask is a finding to act on.
8. Fix accepted findings, blockers first. Re-run `100x shots` or the must-not-break check for what you touched. Commit.
9. `100x triage` must pass; it closes the round. After round one, run `100x run set review '{"status":"reviewed","model":"<model>"}'`, so a run that stops early still shows a judge looked. The model is the one `review-verify` said ran; add `"note":"model not verified by the app"` when it said unknown. `100x finish` fills in the counts and rounds and refuses while a planned round is missing.
10. `100x log review "<n> findings, <a> accepted, <r> rejected, <d> deferred" "<what changed>" "<evidence>" done`.
11. Boundary. Run `100x handoff check <tokens your app reports>`, never an estimate. On HANDOFF, follow `100x ref handoff`, then end the turn. Do not start the next round in this thread.

### When the call fails

- Model cannot start: retry once with `fallbackTarget` (`review-call --json`), or `100x review-run --fallback` for `via` `command`. A `died` status, or a nonzero exit with an empty findings file, counts as cannot start. Name a builder's own fallback in the note, the report and the final message.
- Mismatch on the fallback too, or on every try: treat it as no second model. Name the model that ran in the note; its look does not count as a review by another model. Review the prototype yourself with the brief's rubric, record `100x run set review '{"status":"unreviewed","note":"no second model was reachable, self-review only"}'`, and say so in the final message.
- Deadline passes and the reviewer still runs: stop it with the app's cancel tool, or `100x review-run --stop` for a command reviewer. Triaged `findings.md` content is "partial" in the note; empty means UNREVIEWED.
- `findings.md` missing but the summary lists findings: the review failed. Never copy the summary into the file; the file is the evidence.

### Details to cover

- Start judging only after polish and the must-not-break check.
- With 3 or more rounds, let a clean round skip the rest of its lens.
- In a solo run, explicitly skip steps 5 and 6, the model check and the call-failure section.
- Follow `100x ref voice` for owner messages: answer first, one idea per line, one question last, every fact kept.
- Start and wait for a loop judge the same way as a round reviewer (steps 5 and 6).
- Have loop judges judge visuals by eye on single screenshots and never from code, run flows end to end, test numbers with their own inputs, and state how they judged.
- Reserve the last fifth of a plain deadline for wrap up, and 5 minutes of a fill clock for triage and finish.
- State the self-review in the step 4 log row as well.
- With no judge chosen, write the start log row only after step 5 has picked one.
- After a mismatch, start the next judge another way, such as `100x review-run` or an app that honors the model.
- Use `100x review-verify --setup` to print the hook that makes Cursor keep a model record.
- Consult `100x ref apps waiting` for how to wait in each app.
- Run `100x handoff check` with no argument when the app reports no token count.
- On HANDOFF, write .100x/HANDOFF.md, run `100x handoff done`, disarm the watchdog and tell the owner to open a fresh session with 100x-continue.
- When no second model can be reached, self-review with the brief's rubric, record unreviewed and tell the owner.
- Trigger rule: use for /100x-judge or when the owner says 'judge it' or 'is this ready to ship'; stage 6 of a normal build runs the same rounds.
- Treat a refused start as the failure covered by 'When the call fails'.
- Solo run: explicitly skip steps 5 and 6, the check of the model that ran, and the call failure section.
- Write owner messages per `100x ref voice`: answer first, one idea per line, one question last, every fact kept.
- Start and wait for a loop judge exactly as in steps 5 and 6.
- Loop judge never judges what a user sees from code.
- Start the review only after polish and the must-not-break check.
- Reserve the last fifth of a plain deadline for wrap up and 5 minutes of a fill clock for triage and finish.
- On selfReview, also say so in the step 4 log row.
- Know that `100x brief` opens the next round, archives the last one and carries earlier findings with your answers to the judge.
- With no judge chosen, write the start log row after step 5 has picked one.
- via none and nothing can start: fall back to the no second model path.
- Use `100x review-verify --setup` to print the hook that makes Cursor keep a record of the model.
- Go back to step 1 for the next round after triage passes.
- Run `100x handoff check` with no argument when the app gives no token count.
- Handoff details: write .100x/HANDOFF.md, run `100x handoff done`, disarm the watchdog, and tell the owner to open a fresh session with 100x-continue.
- When no second model is reachable, self-review with the brief's rubric, record unreviewed with the note, and say so in the final message.
- Say why when stopping a reviewer that passed the deadline.

