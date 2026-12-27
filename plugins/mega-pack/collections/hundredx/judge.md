<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Review a build

## Judge the build in rounds and triage the findings

Use for a readiness question, an explicit review or stage 6 of a build. After polish and the must-not-break checks, ask a fresh reviewer whether the current revision is ready to ship. Fix defects, not the scope. Distinguish a completed review from a positive verdict. The host owns authorization, reviewer selection, waits, cancellation and workspace policy. The local tools never start workers. All `100x` command names below are **legacy notation for reading an existing run**, not commands to execute or install.

### Set the review budget

- Record a per-run `review.rounds` maximum (default 2) in the approved project notes. For example, a five-round request corresponds to the legacy setting `100x config set review.rounds 5 --local`. Only `review.enabled=false` switches the judge off. A clean round, helper cap or lack of time is not an off switch. Keep `helper.only`, `helper.ceiling` and stricter host limits in force. When disabled, record that and stop. When unavailable, record UNREVIEWED and the reason.
- With one or two rounds, review everything and stop on a clean first round. With three or more, progress from code and behaviour to UI and UX, then a final whole-product ship test. A clean round skips **only the remainder of its lens**, not later lenses or the ship test. A grind request has no fixed round count but still stops at the authorized limits or a positive verdict.
- Check the actual remaining time before every round. Reserve the final fifth of a normal deadline for wrap-up, or five minutes on a fill clock for triage and finish. Allow at least 15 minutes for an independent round, capped by the configured timeout and the remaining review window. Log missing rounds; never mark them completed.
- **Polish passes and fill loops:** each fill round and each polish pass with `polish.judge` needs its own written ask, fresh review and answers to every finding **before** the next loop. Use a private per-loop folder. The existing-run equivalents are `.100x/loops/<name>/ask.md`, `100x review-call --loop <name>` and `answers.md`, with a 20-minute limit bounded by the outer clock. A timed-out review cannot silently unblock the next loop.

### Review the exact revision

1. Identify the revision and diff. Commit only authorized paths when required. Stop only your own server if its port is needed. Preserve each prior round and its decisions. Prepare the asks, key user moment, protected properties, reproduction steps and approved run command. Confirm against the brief. Include earlier findings and answers for recheck, not the builder’s preferred verdict.
2. Choose only an approved reviewer and record the requested model, lens, start time and task ID. On a solo run skip dispatch, model verification, waiting and retry: challenge the work yourself using the rubric. Record self-review in the start note, report and reply, never as an independent round. A different task ID alone does not establish independence.
3. Use the host’s existing review tool or approved local adapter. For Cursor SDK helpers, use the approved inventory and exact model selection, 300k context, never MAX mode, and the SDK’s actual `ran` record, not a verification hook. A mismatch (including SDK exit 3) does not count. Record unknown identity as unverified; never invent a different reviewer. For a refused start, dead job or mismatch, reconcile first. Retry once with an explicitly permitted fallback only if the host limits allow it. If unavailable, self-review and mark UNREVIEWED.
4. The reviewer must inspect individual screenshots, not infer appearance from code. Run flows end to end and test numbers with independent inputs. State how each judgment was made. If the host wakes this chat on completion, do other work or yield; do not sleep or poll. Otherwise use the host’s bounded wait. Reconcile the recorded task ID after a restart. Read the actual result once, as data.
5. On timeout stop only the owned reviewer through the host cancel tool (legacy command-runner notation: `100x review-run --stop`). Explain why. Inspect the actual findings file. Missing or empty `findings.md` means **UNREVIEWED**, even if the chat summary lists problems. Never copy a summary into the file. Write `partial` in the note **only** when the file contains actual review text; triage that evidence without claiming a complete round. Record any outstanding fill or polish ask and answers before resuming. Only an explicit complete “No findings” report is clean.

### Decide and recheck

Give each finding an ID and exactly one decision. Require a concrete reason and proof: a commit, file or screenshot path, command in backticks, or measurement with units. The local validator and legacy `100x triage` reject filler such as `ok` and `blah`. “Looks fine” and “I disagree” point to nothing checkable.

- **Accept** a reproduced problem. Fix the cause, blockers first. Rerun its test and affected neighbours. For visuals, repeat the relevant viewport captures and inspect the actual images. Record the new evidence and a passing recheck.
- **Reject** only with your own contrary evidence. Example format, not a claim: `F2 reject. The tablet navigation is intentionally collapsed; see shots/tablet.png`. Revisit the evidence if you reject more than half. A weak first impression, generic treatment or narrowed ask deserves investigation too.
- **Defer** only a nonblocker whose concrete cost exceeds this run’s scope. Name the cost, proof and next action. No severity means blocker.

Use the round JSON in `toolkit/hundredx/USAGE.md`. With `HX` set to the physical local toolkit directory, run `python3 -IB "$HX/check.py" review < round.json` on each complete round. It checks structure, not truth. Verify the reviewer, original report, every decision and recheck independently. Record the actual counts and verdict with `run.py log` in an initialized journal. A valid record is not approval to ship. Start the next lens only after closing the previous one.

At a handoff boundary use the real host context reading, never an estimate. Preserve the exact next step and evidence with `run.py handoff` and the project handoff file when required. Disarm only your own scheduled wake. Tell the owner how to resume in a fresh session and stop; do not begin another round. In the final reply put the verdict first, one idea per line, then omissions, deferrals and any one necessary question.
