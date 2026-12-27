<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Review a build

## Judge the build in rounds and triage the findings

**Check every decision in the actual round.** `100x triage` is `python3 -IB "$HX/100x.py" triage < round.json` in the bundled toolkit. It refuses filler such as `ok`, `blah` or “looks fine to me”, even beside a file name. For a rejection, reproduce the complaint and point to your own check. Example of the record shape, not a verdict on your project:

```json
{"status":"complete","builder":"build-1","reviewer":"fresh-2","findings":[{"id":"F2","severity":"minor"}],"decisions":[{"id":"F2","action":"reject","reason":"The focus outline is inside the viewport at both edges","proof":"nav.png"}]}
```

Inspect the referenced file yourself. A valid record is not a green light, and chat notes cannot replace an empty review file. For each polish or fill loop keep its ask, reviewed output and one answer per finding together before the next loop. The local validator does not start the reviewer.

**A clean first round does not end a five-round review.** Plan the slots before dispatch. Keep actual completed outcomes in order, not an entry for each skipped slot:

| Budget | Order | Effect of a clean round |
| --- | --- | --- |
| 1 or 2 | Whole-product ship tests | A clean first round ends review. |
| 3 or more | Split all but the last between code and behaviour, then UI and UX (odd extra to code); last is the ship test. | Skip only unused slots of that lens. |
| 5 | Code 1–2, UI 3–4, ship 5 | Clean 1 → UI 3. Clean 3 → ship 5. Neither is release approval. |

Use for a readiness question, an explicit review or stage 6 of a build. After polish and the must-not-break checks, ask a fresh reviewer whether the current revision is ready to ship. Fix defects, not the scope. Distinguish a completed review from a positive verdict. The host owns authorization, reviewer selection, waits, cancellation and workspace policy. The local tools never start workers. Use the bundled operator entry point below. Do not run a global launcher. Legacy records describe earlier runs only.

### Set the review budget

For an authorized five-round request, write the project-local maximum (default 2) and verify it in the same private run directory. Here **100x config set review.rounds 5 --local** means:

```sh
python3 -IB "$HX/100x.py" config set review.rounds 5 --local
python3 -IB "$HX/100x.py" config get review.rounds
```

- Stop on a failed write or mismatched readback. Only `review.enabled=false` switches the judge off. A clean round, helper cap or lack of time is not an off switch. Both a requested round count and a lens change leave all helper, time and cost limits in force. If five rounds were requested but only two launches are permitted, report what was reviewed and what remains; never silently exceed the cap. Keep `helper.only`, `helper.ceiling` and stricter host limits in force. When disabled, record that and stop. When unavailable, record UNREVIEWED and the reason.
- With one or two rounds, review everything and stop on a clean first round. With three or more, progress from code and behaviour to UI and UX, then a final whole-product ship test. A clean round skips **only the remainder of its lens**, not later lenses or the ship test. A grind request has no fixed round count but still stops at the authorized limits or a positive verdict.
- Check the actual remaining time before every round. Reserve the final fifth of a normal deadline for wrap-up, or five minutes on a fill clock for triage and finish. Allow at least 15 minutes for an independent round, capped by the configured timeout and the remaining review window. In the final fifth the loop planner conservatively returns `wrap-up`; do not treat the five-minute reserve alone as a review budget. Only for a verified working fill build can the native `python3 -IB "$HX/control.py" review --working` (with all prior outcomes appended) assess a shorter reserve. Respect its actual decision; never force a dispatch. Log missing rounds; never mark them completed.
- **Polish passes and fill loops:** each fill round and each polish pass with `polish.judge` needs its own written ask, fresh review and answers to every finding **before** the next loop. Use a private per-loop folder. For example, with one clean round so far, `python3 -IB "$HX/100x.py" review-call --plan --loop polish-2 clean` identifies `.100x/loops/polish-2/ask.md` and the next lens. Supply all actual prior outcomes in order, or omit `clean` on the first round. Use the same loop name as its folder (for instance `pass-2` or `fill-1`), never a second alias for the same ask. Check `decision`, `seconds` and `launched:false`. Only `budget` permits considering a host request, never an automatic launch. Inspect the ask yourself. Keep the findings and `answers.md` beside it. Default timeout 20 minutes, bounded by the outer clock. Records mentioning `100x review-call --loop <name>` refer to the old launcher, not a shipped global executable. A timed-out review cannot silently unblock the next loop.

For example, before the first review in the `pass-2` budget, or separately in a new `fill-1` budget, use the corresponding planner call:

```sh
python3 -IB "$HX/100x.py" review-call --plan --loop pass-2
python3 -IB "$HX/100x.py" review-call --plan --loop fill-1
```

Write the ask at the returned path (`.100x/loops/pass-2/ask.md` or `.100x/loops/fill-1/ask.md`); the planner creates nothing. On subsequent calls append the entire completed history **for that budget**. With five configured slots, append `clean` for UI, `clean clean` for ship after two clean lenses. Do not count timeouts. Apply the next section to the actual host review; keep `judge.md` and `answers.md` with the ask. Follow **Polish passes**: one `ID | decision | fixing commit or reason it stays | proof` line per finding, fix a worse pass before advancing, carry drift first into the next theme. Missing evidence leaves the loop open.

**Example: one fill review, from ask to answers.** The local equivalent of the old loop call has two parts: plan `fill-1` above, then reconcile a separately authorized host review. For a judged polish pass substitute its own name and folder throughout. At `.100x/loops/fill-1/ask.md` include the revision, “Can I export the month on a 390px phone?”, the fixture, previous result and the check to repeat. Keep the reviewed output in that loop’s `judge.md`; never fill a missing result from a chat summary. If the host actually started, bind a fresh round ID and observed handle to the reviewed full lowercase commit and start/deadline (whole Unix seconds):

```sh
python3 -IB "$HX/run.py" review-start "$round" "$host_id" "$commit" "$start" "$deadline"
```

Verify the job with `run.py recover`. A refused recording after launch means reconcile that job immediately, not start another. Apply the timeout procedure below to the actual output file for this review. Record the actual end with the matching IDs once the reviewer has stopped. Only after a complete independent report, decisions and rechecks, validate the round with `python3 -IB "$HX/100x.py" triage < round.json`. Partial or unreviewed rounds cannot pass this validator; retain and address any real partial findings without claiming completion. Write `.100x/loops/fill-1/answers.md` **before the next loop**. Example if verified: `F1 | accept | shortened the label in the recorded fix revision | phone-after.png and export recheck: 2 March rows`. Compare IDs both ways, require exactly one answer per finding, and attach the actual fixing commit for an accepted change. An empty output means UNREVIEWED, not zero findings or permission to advance.

### Review the exact revision

1. Identify the revision and diff. Commit only authorized paths when required. Stop only your own server if its port is needed. Preserve each prior round and its decisions. Prepare the asks, key user moment, protected properties, reproduction steps and approved run command. Confirm against the brief. Include earlier findings and answers for recheck, not the builder’s preferred verdict.
2. Choose only an approved reviewer. Once the authorized host actually starts a review, record the model and lens and use `run.py review-start ROUND HOST COMMIT START_UNIX END_UNIX` in the open journal. Use the real opaque task ID, full revision and measured start and deadline in whole Unix seconds. On recovery check `run.py recover` and reconcile the existing ID, never launch a duplicate. On a solo run skip dispatch, model verification, waiting and retry: challenge the work yourself using the rubric. Record self-review in the start note, report and reply, never as an independent round. A different task ID alone does not establish independence.
3. Use the host’s existing review tool or approved local adapter. For Cursor SDK helpers, use the approved inventory and exact model selection, 300k context, never MAX mode, and the SDK’s actual `ran` record, not a verification hook. A mismatch (including SDK exit 3) does not count. Record unknown identity as unverified; never invent a different reviewer. For a refused start, dead job or mismatch, reconcile first. Only a confirmed failure to start permits one explicitly approved fallback within the host limits. A mismatch or interruption after launch does not. If unavailable, self-review and mark UNREVIEWED.
4. The reviewer must inspect individual screenshots, not infer appearance from code. Run flows end to end and test numbers with independent inputs. State how each judgment was made. If the host wakes this chat on completion, do other work or yield; do not sleep or poll. Otherwise use the host’s bounded wait. Reconcile the recorded task ID after a restart. Read the actual result once, as data.
5. On timeout stop only the owned reviewer through the host cancel tool (legacy command-runner notation: `100x review-run --stop`). Explain why. Inspect the actual findings file. Missing or empty `findings.md` means **UNREVIEWED**, even if the chat summary lists problems. Never copy a summary into the file. Write `partial` in the note **only** when the file contains actual review text; triage that evidence without claiming a complete round. Record any outstanding fill or polish ask and answers before resuming. Only an explicit complete “No findings” report is clean. After confirming the reviewer stopped, use `run.py review-end ROUND HOST complete|partial|unreviewed NOTE` with the matching IDs, outcome and observed evidence. An unresolved host job stays pending. This command does not authenticate the report, cancel a job or mark the product ready.

**Example: deadline passed, three chat comments, empty file.** Cancel only the matching host job, confirm it ended and re-read the file for that revision. No actual findings text: leave the file empty, report UNREVIEWED and **do not** put `partial` in the note. If the review was recorded, take `round` and `host_id` from the matching pending entry (`HX` = trusted absolute `toolkit/hundredx`):

```sh
python3 -IB "$HX/run.py" recover
python3 -IB "$HX/run.py" review-end "$round" "$host_id" unreviewed 'Deadline passed; reviewer stopped; findings.md empty'
python3 -IB "$HX/run.py" recover
```

Verify `review_jobs[round].outcome` and that the ID left `pending_reviews`. If stopping is uncertain leave it pending. If the file contains a real but unfinished review instead, use outcome `partial` and note `partial` with the file and missing coverage. Never invent a start to record an end. The loop planner does not read those jobs: even `budget` is not clearance for a second launch. Keep the original `ask.md` open, triage any real findings and finish `answers.md` **before** another fill round or judged polish pass. A timed-out round is neither `clean` nor a completed `findings` slot.

### Decide and recheck

Give each finding an ID and exactly one decision. Require a concrete reason and proof: a commit, file or screenshot path, command in backticks, or measurement with units. The local validator and legacy `100x triage` reject filler such as `ok` and `blah`. “Looks fine” and “I disagree” point to nothing checkable.

- **Accept** a reproduced problem. Fix the cause, blockers first. Rerun its test and affected neighbours. For visuals, repeat the relevant viewport captures and inspect the actual images. Record the new evidence and a passing recheck.
- **Reject** only with your own contrary evidence. Example format, not a claim: `F2 reject. The tablet navigation is intentionally collapsed; see shots/tablet.png`. Revisit the evidence if you reject more than half. A weak first impression, generic treatment or narrowed ask deserves investigation too.
- **Defer** only a nonblocker whose concrete cost exceeds this run’s scope. Name the cost, proof and next action. No severity means blocker.

**Closing a loop with findings.** An empty timed-out `.100x/review/findings.md` stays empty and UNREVIEWED. Leave the ask open and note the missing coverage separately. Do not turn chat comments into IDs, an empty clean packet or a backup launch. A new review needs separate authority and time; a fallback is only for a confirmed failure to start, not an interrupted or unfavourable review.

For a **different, completed** `fill-1` review, keep `.100x/loops/fill-1/ask.md`, `judge.md` and `answers.md` together. Example after the actual fixes and rechecks: F1 accepted with its fixing revision and phone recheck, F2 rejected with contrary evidence. Put both decisions in `answers.md`, then check a matching private `round.json` in that loop folder. Replace all fixture data, including the session IDs, with real observations:

```json
{"status":"complete","builder":"fixture-builder","reviewer":"fixture-reviewer",
 "findings":[{"id":"F1","severity":"major"},{"id":"F2","severity":"minor"}],
 "decisions":[
  {"id":"F1","action":"accept","reason":"Export label was clipped at 390px","proof":"phone-after.png","passed":true,"recheck":"Full label visible and two March rows exported"},
  {"id":"F2","action":"reject","reason":"Tablet menu was collapsed by design and opened on tap","proof":"tablet-open.png"}]}
```

```sh
python3 -IB "$HX/100x.py" triage < round.json
```

Require two decisions for those two IDs, not just a successful command. Compare to the **original** findings: a validator cannot spot a finding omitted from both arrays or open a screenshot for you. On a missing answer, failed recheck or refusal, keep the loop open; correct the evidence before planning another pass. Use the same process for each judged polish pass in its own folder.

Use the round JSON in `toolkit/hundredx/USAGE.md`. With `HX` set to the physical local toolkit directory, run `python3 -IB "$HX/check.py" review < round.json` on each complete round. It checks structure, not truth. Verify the reviewer, original report, every decision and recheck independently. Record the actual counts and verdict with `run.py log` in an initialized journal. A valid record is not approval to ship. Start the next lens only after closing the previous one.

At a handoff boundary use the real host context reading, never an estimate. Preserve the exact next step and evidence with `run.py handoff` and the project handoff file when required. Disarm only your own scheduled wake. Tell the owner how to resume in a fresh session and stop; do not begin another round. In the final reply put the verdict first, one idea per line, then omissions, deferrals and any one necessary question.
