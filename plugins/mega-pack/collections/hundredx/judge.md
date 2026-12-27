<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Judge a 100x build

## Judge the build in rounds and triage the findings

A second model, with fresh eyes, is asked "is this ready to ship, be brutal" in rounds: the judge looks, you fix, a fresh judge checks the fixes. Build nothing new here.

Done when `100x triage` says all rounds are done, every accepted finding is fixed and re-checked, and the run is marked reviewed. Otherwise it is UNREVIEWED, with the reason.

### Rounds and clock

- `review.rounds` sets the most rounds (default 2). With 1 or 2, every round looks at everything, and a clean first round ends the review. With 3 or more, the lens moves from code and behaviour to UI and UX, the last round is the ship test, and a clean round skips the rest of its lens. "Three rounds of judging" becomes `100x config set review.rounds 3 --local`.
- The judge is the only second agent a run starts by default. Only `review.enabled false` turns it off; `helper.only` and `helper.ceiling` stay in force.
- Loop judges (fill rounds; polish passes with `polish.judge`): an ask file, `100x review-call --loop <name>`, and the rules in "Polish passes" step 1 and "Clock, fill and variants" step 4. Answer every finding before the next loop.
- Start after polish and the must-not-break check. `100x review-call` sizes each deadline to `100x clock`, at most `review.timeoutMinutes`; a judge needs 15 minutes. No room: run the `100x run set review` command it prints, and finish.

### One round

1. Run `100x review-call`. If review is off, run the `100x run set review` command it prints, log it, and stop. Note `via`, the round and its lens. If `--json` shows `selfReview`, the builder judges itself: say so in the review note and step 4, and offer `100x-setup`. All rounds done: go to step 9.
2. Commit all work; the reviewer shares this checkout. Stop your dev server.
3. Run `100x brief`. Check the top of `.100x/review/brief.md` (asks, moment, must-not-break, run command). The reviewer gets nothing else, so fix `project.md` and rebuild if wrong.
4. Run `100x log review "starting the second-model review" "<why now>"`, with the model name.
5. Start the reviewer by `via`:
   - `command`: run `100x review-run`, in the background.
   - `harness`: pass the `delegateTask` object to your subagent tool. In Cursor never use the Task tool: run `100x helper run --model <target.model> --effort <effort> --context <window> --task "<task>"` at 300k, never MAX.
   - `none`: pick the strongest model from another vendor that can start here, check it starts, and log why. If nothing starts, see "When the call fails".

   The reviewer sees only the task and brief; keep your opinions out. Log the start time and task id or pid. Check the model that ran: an SDK helper's `ran` line (exit code 3 means another model ran), or for a subagent `100x review-verify --requested <model>` (`ok`, `mismatch` or `unknown`). On `mismatch`, stop that helper; it does not count. On `unknown`, write "model not verified by the app" in the note.
6. Wait without a blocking call: end the turn if the app wakes you; else run `sleep 240` and check `.100x/review/findings.md`. Done means that file ends with `## Verdict`, `100x review-run --status` says exited, or the app reports the subagent complete. A review takes 10 to 60 minutes. Never poll.
7. `findings.md` must hold findings or "No findings". Triage each finding in `.100x/review/triage.md`, one line each, with a checkable reason: a commit, a file path, a command in backticks, or a number. `100x triage` refuses `ok` and `blah`:
   - `F1 accept. fixed in a1b2c3d, the row wraps at 320px`
   - `F2 reject. the button is hidden on tablets by design, shown in shots/pass-3/tablet.png`
   - `F3 defer. needs a backend, listed under next asks`
8. Fix the accepted findings, blockers first. Re-run `100x shots` or the must-not-break check for what you touched. Commit.
9. `100x triage` must pass; it closes the round. After round one, run `100x run set review '{"status":"reviewed","model":"<model>"}'` with the model `review-verify` said ran (if unknown, add `"note":"model not verified by the app"`). `100x finish` refuses while a planned round is missing.
10. Run `100x log review "<n> findings, <a> accepted, <r> rejected, <d> deferred" "<what changed>" "<evidence>" done`.
11. Run `100x handoff check <tokens your app reports>`, with no argument if none; never estimate. On HANDOFF, follow "Handoff at a stage boundary", then end the turn. Do not start the next round here.

### Judging findings

- Accept when the evidence holds on your own run, and fix the cause.
- Reject only with your own evidence (command output, a screenshot path); "I disagree" is not evidence. Rejecting more than half: read them again.
- Defer only what costs more than the owner would pay tonight, and name the cost. A blocker cannot be deferred. A finding whose heading has no severity word is a blocker.
- A weak moment, a generic look or a narrowed ask is a finding to act on.

### When the call fails

- Model cannot start: retry once with `fallbackTarget` (`review-call --json`), or `100x review-run --fallback` for `via` `command`. A `died` status, or a nonzero exit with an empty findings file, counts as cannot start. A builder's-own fallback is named in the note, report and final message.
- No second model reachable, or mismatch on every try: review the prototype yourself with the brief's rubric, record `100x run set review '{"status":"unreviewed","note":"no second model was reachable, self-review only"}'`, and say so in the final message.
- Deadline passes, reviewer still running: stop it with the app's cancel tool or `100x review-run --stop`. Triaged `findings.md` content is "partial" in the note; empty means UNREVIEWED.
- `findings.md` missing but the summary lists findings: the review failed. Never copy the summary into the file.

Solo run (`run.json` mode solo) starts no second model: skip the model check and this section (see "Solo challenges in files"). Models: "Choose models, effort and the judge".
