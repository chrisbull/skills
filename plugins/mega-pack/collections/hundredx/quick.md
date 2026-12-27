<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Quick and solo 100x runs

## Mockup: the idea as running code

**Decide from the interaction.** Before writing `MOCKUP.md`, run `python3 -IB "$HX/100x.py" shots` with the arguments below, inspect 390x844@3 and 1440x900@1, and try the real gesture. For an untransformed canvas prototype, add `["fits","board"]` as the last step for `id="board"`. A clipped board can fail even if the page itself never scrolls. Passing that check does not prove the gesture worked. A screenshot plan is not evidence. Use `HX` for the trusted absolute bundled `toolkit/hundredx` directory and `PLAYWRIGHT` for the reviewed absolute package directory.

For “mock it up” or “just show me”, test one moment, not the whole product. Work alone. No deployment, helpers, comparing versions, judging rounds or background reminders. Aim for 15 minutes, stop by 30 or an earlier agreed deadline. Do not stretch the run to fill time. State any known model or effort mismatch without switching or waiting. Only the key interaction has to work; make clear what is fake. Code quality is not the verdict on a disposable idea.

1. Turn the request into “Does <thing> feel <way>?” This is your test, not a question for the owner. Send one line, for example: “Mockup: does the recipe swipe feel natural? Back in about 15 minutes. Dropped: three versions and five rounds of judging.” Name only extras actually dropped. For production work, invite a separate full build request in plain words.
2. Use a new approved private folder in the project. Keep the brief, moment, start, cutoff and open requests in temporary intake notes, not a premature verdict. Skip full-build intake and the production journal: a disposable experiment does not pass its release gates. Never reset an existing run or invent a review.
3. Build a self-contained `index.html` with inline CSS and JavaScript. Use original or licensed art or clearly marked stand-ins. No installs, login, saving, external requests or sound. Stub unrelated controls, never the central interaction. Try a second look behind a switch only if both take under a minute. Check any calculation the verdict depends on.
4. Inspect both initial and interactive states. Set `HX` to the installed `toolkit/hundredx` directory. Review the file, scripts, dependencies and action plan first. In separate fresh directories with the same reviewed input, use:

```sh
python3 -IB "$HX/100x.py" shots --plan --matrix mockup --label mockup
MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots index.html --matrix mockup --label mockup --playwright "$PLAYWRIGHT"
# In the second directory, with a reviewed, supported local control sequence:
MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots index.html --matrix mockup --label mockup-after --steps steps.json --playwright "$PLAYWRIGHT"
```

   Read `USAGE.md` for the approved Playwright path and step schema. The operator uses bundled `shots.mjs`. Check the plan for sizes `390x844`, `1440x900` and scales `[3,1]`. **Before writing `MOCKUP.md` open the actual images** in each set: `shot-390x844.png` (390x844@3, 1170×2532 pixels, touch) and `shot-1440x900.png` (1440x900@1, desktop). Labels are metadata, not file prefixes. Match `shots.json` receipts to file, viewport, `deviceScaleFactor`, overflow and, on replay, `verifiedSteps` and the reviewed steps digest. Exit 2 with a published overflow receipt needs inspection; a refused command or missing output means incomplete, not an overflow measurement. Even exit 0 requires visual review. Offline mode is not a sandbox. A click is not a swipe: use an approved host browser for real gestures and unsupported states or mark those unverified. Fix blank, clipped or broken content once, then inspect fresh captures. No polish loop.
5. With both sizes inspected, write `MOCKUP.md` with the brief, moment, timing, question, verdict below, one reason, local run instruction (e.g. `open index.html` on macOS), screenshots, three checks, fakes, assets and licences, what must be replaced and a paragraph for a real build. Record the evidence for each request or why it was dropped. Mark **UNREVIEWED** with “mockup mode, no judges by design” and zero polish passes. Stop any server you started. Commit only if authorized, never include private receipts. If blocked by the cutoff, record the blocker and stop rather than pretending success.
6. Use `ship` when the moment lands, `fine` when it works but does not land, `dud` (shown as “Needs work”) when the idea does not hold. Ship here describes the idea; it never authorizes publishing. Record **why** and the **real screenshot path** with the verdict. In the reviewed interactive capture directory use the bundled `log done --mockup` form below, never a production `log done`. Example only if you inspected both final images and tried the swipe:

```sh
python3 -IB "$HX/100x.py" log done --mockup ship --why 'Swipe landed in the gesture test' --inspected
```

This saves `mockup-verdict.json` once. Check `scope: mockup`, `review: UNREVIEWED`, verdict, reason and the two actual paths and hashes. The command requires an intact `--matrix mockup` image pair and `shots.json`; missing, altered or overflowing final images block recording. The command cannot inspect the images or try the gesture for you. Mark unavailable evidence explicitly. If maintaining a separate human log, use the same decision, e.g. `done | ship | Swipe landed in the gesture test | after/shot-390x844.png | UNREVIEWED`. No production finish. Where a private decision receipt is useful, record the actual comparison once as `core`, not the production seal `done`. For example, only if observed:

```sh
python3 -IB "$HX/receipts.py" decision core 'ship' 'fine' 'Swipe landed in gesture test' 'Prototype only' 'measured. Inspected after/shot-390x844.png and desktop; gesture checked separately' keep
```

**Decide on the swipe, not the code.** Even messy throwaway code can earn `ship` if a real swipe makes the outcome immediately clear. If the card moves and the change works but nobody can tell what changed without a hint, that is `fine`. If the gesture itself makes the idea unusable, record `dud` and tell the owner “Needs work.” A broken capture or an untested gesture cannot decide the idea. Example alternative to the `ship` row above, **only** if that weaker outcome was observed:

```sh
python3 -IB "$HX/receipts.py" decision core 'fine' 'dud' 'Swipe worked but needed a hint' 'Keep as a prototype' 'measured. Gesture completed; after/shot-390x844.png showed no confirmation' keep
```

Use one actual verdict, not both examples. Use the saved verdict as the log if there is no existing human log. Read back any prior entry before retrying; do not overwrite or append a duplicate. If you kept a separate `core` receipt too, verify it in that receipt’s folder:

```sh
python3 -IB "$HX/receipts.py" report
```

Match the `core` event’s `choice`, `rationale` and `evidence` to the verdict word, why and inspected screenshot path in the mockup log. The event’s `result: keep` is **not** the verdict. The screenshot must still open and the recorded look must match it. `decisions_closed` stays false: do not issue a production seal to imitate a disposable mockup’s `done` line. A receipt cannot prove a gesture.

Reply in up to six lines: verdict and UNREVIEWED first, then why, local run instruction, screenshot path and `MOCKUP.md`. No closing question, automatic promotion or fabricated finish receipt.


## Solo: one model, challenges in files

**One model means one model.** An explicit solo request (`/100x-solo`, “do it all yourself”, “never delegate”) replaces every judge, child, helper, fallback and backup with a written challenge by this same model. Never launch a judge, browser subagent, the Task tool, `claude -p`, `codex exec` or `cursor-agent`. No second model even if configured. Ordinary local tools are fine. Do not start a night queue or grind, switch models or wait for a reviewer. A second opinion is for the owner to decide later.

### Open one independent record per version

Follow `hundredx:100x` stages 0–8 with the solo overrides below. Resolve the owner’s rules first. An unfinished non-solo run keeps its mode: state that in one line and point to `hundredx:100x-continue`. Never convert or erase it. For a new run, set `HX` to the trusted absolute `toolkit/hundredx` directory. In each fresh approved folder run these in order, with the actual goal and known model (or “unknown”):

```sh
python3 -IB "$HX/100x.py" init "$goal"
python3 -IB "$HX/run.py" log "Mode: solo; builder and self-reviewer: $model; no helpers"
```

The historical `100x run set mode solo` came immediately after init and locked out other models. Here the immediate log and `Mode: solo` under Modifiers document that commitment; the local journal **does not enforce it**. Check the actual participant history yourself. Never unset solo, use a launcher, or claim solo enforcement if another model participated.

- Drop any “max N subagents” request and say so first. Retain other applicable requests such as five rounds or a ten-hour fill. Respect excluded verification and name the gap rather than faking a pass. A short budget narrows scope or stops work; it does not excuse a missing challenge.
- Write the brief and use `python3 -IB "$HX/100x.py" prompt check < .100x/project.md` before the plan challenge. Correct structural errors. Keep the pre-flight within 12 lines; no builder comparison or missing-judge warning. Include “Solo: no helpers. I judge my own work and the report says so.” Keep the line “Call 100x-setup to change models or the judge.” That is future setup guidance, not a switch during solo.
- For **three versions**, give each a different direction, its own approved sibling folder, port, journal and immediate solo log. Work on one at a time, never in parallel. Run the cores sequentially, then take each survivor through its remaining stages one at a time. After the allowed `polish.dudPasses`, a dud ends that direction: keep the `dud` verdict, core evidence, hero, failed matrix and likeliest fix. Record depth, must-not-break and independent review as skipped or unreviewed with reasons. Include it in the comparison; do not forge stages to close a blocked journal.

### Challenge before committing

Start each look at the running product, not from memory:

> Let's analyze this. Is it correct? Is it good? Be brutal. Assume it is not, and find out why.

Read `hundredx:100x-ref-solo` for the seat and `hundredx:100x-ref-solo-challenges` for file formats. Keep a fresh private file under `.100x/solo/` for plan, core, build, depth and properties as applicable. The old `solo new` and `solo check` created and checked these files. Here write them, read them back and check them yourself. Do not reconstruct a missing challenge after the fact.

- Plan: challenge the brief and fix its holes. Challenge core only if it ran and depth only if features were built. For every required stage, write the seat and at least five testable suspicions before probing. Add evidence, verdict and fixes, recheck from a different seat if clean and fix breaks **before** the stage commit and tag. Update `STATE.md` after each challenge and stage.
- Properties: `python3 -IB "$HX/100x.py" verify cover "$path"` returning `NO RULE` **starts** verification. Write the missing obligation, obtain a failure on an isolated broken control before trusting each property, then attack the real implementation. Register the rule and record both results while verification is open. A missing rule first found at stage 6 is a blocker: the journal refuses new rules past `must-not-break`. Check `run.py recover`. A real changed path (`run.py changed PATH`) or late failed recheck can reopen verification; register missing coverage there and repeat the affected gates. Never invent a change or regression to rewind. Otherwise preserve the missing proof in the challenge and stop short of closure. Repeat the property attack in every code and ship round.
- Every polish pass and fill loop gets `ask.md`, a written `judge.md` with suspicions, drift and improvement, then `answers.md`. `python3 -IB "$HX/100x.py" review-call --plan --loop pass-1` illustrates the planner; use the actual loop name and prior outcomes. It creates no files and starts nobody. Treat the Skeptic lens and final stretch as round challenges. A watchdog, only if expressly authorized, must address this chat and end with its clock. Cancel and verify it in the host before clearing its receipt.

### Stage 6: one round, in order

1. Freeze the revision. Write a neutral brief and take its seat. With one or two rounds review everything; with three or more go from code and behaviour to UI and UX, then ship. Use `control.py review` with the real completed history for the next lens and budget. No external review starts.
2. In the fresh round’s `findings.md`, write `Seat:` and `## Suspicions` first, at least eight falsifiable concerns. Test each, add `Proof:` with a real command and result, opened screenshot, path or commit, then `Result: holds` or `Result: broken`. Turn each break into a severity-tagged finding. On a clean look, repeat from a different seat with harder inputs and add `Rechecked:`. Include what is good and an explicit verdict. All proof pointers must be present **before triage**.
3. Freeze `findings.md`. Write one decision per finding in `triage.md` before editing code. Fix accepted issues, blockers first; retest neighbours and the main path. Record the fixing commit and recheck, contrary evidence for a rejection, or cost and next step for a permitted deferral. Reconcile every finding with exactly one final disposition. Never edit the findings after triage.
4. The original order ended in `100x triage` after fixes. The bundled independent validator requires different sessions, so perform this last reconciliation manually and record the result with `run.py log NOTE`. Check IDs in both directions: one decision per finding, no duplicate or orphan decisions, and evidence for every fix or reason. A missing proof keeps the round open. Never manufacture a second reviewer ID. After round 1 put `{"status":"reviewed","model":"<actual model or unknown>","independent":false,"kind":"self-review"}` and the proof path in the local notes. Say clearly this was self-review.

For example, in the first sibling only: suspicion “April rows leak into March” → `Proof: month fixture returned 3 rows, expected 2` → `Result: broken` and finding F1 in the frozen findings file → F1 accept in triage → fix and rerun → add the actual fixing revision and two-row recheck to triage → reconcile the whole round. Carry no proofs or decisions into siblings two and three; each starts with its own init and immediate solo log when its turn comes.

**If the round uncovers an unguarded export**, inspect coverage and the journal before acting:

```sh
python3 -IB "$HX/100x.py" verify cover export.py
python3 -IB "$HX/100x.py" recover
```

`NO RULE` is a failed lookup, not a recorded test or automatic rewind. In stage 6, round 1, put the failed lookup in that suspicion’s `Proof:` line **before triage**. Record the coverage gap as broken, not the untested product behaviour. Reconcile it with the registered properties:

```sh
python3 -IB "$HX/100x.py" verify status
```

For example, `next: review`, `totals: pass` and no export rule means preserve the finding, record its blocking disposition and stop short of a clean round. Another file’s pass cannot cover it. Verification of the missing property starts now, but adding the rule this late is refused. Only return to the registration step if verification really reopens as described above. No fake rewind, second reviewer or finish output.

**Round 1 example, one sibling only.** Start `.100x/review/findings.md` with the seat and eight suspicions. Suppose suspicion 3 is “A month boundary edit could escape every check.” Before triage add `Proof: verify cover export.py returned NO RULE`, `Result: broken` and `F1 blocker: export coverage missing`. Finish investigating the other seven, then freeze the file. In `triage.md`, accept F1 as unresolved and name the missing red control and real recheck. Don’t call this a fixed finding or run independent triage on yourself. If the real decision is to hold rather than propose cutting the export, record it once:

```sh
python3 -IB "$HX/receipts.py" decision review 'Hold solo round 1 on F1' 'Propose cutting the export' 'No check guards the month boundary' 'Kept the round open; no waiver' 'measured. verify cover export.py returned NO RULE; see .100x/review/findings.md' open
```

Match the open decision to that sibling’s frozen F1. It neither registers a rule nor enforces a hold in the journal. If verification later reopens legitimately, record the red control, fix, recheck and final F1 disposition in order. Reconcile every ID and proof manually before claiming self-review. A retry reads existing notes; it does not start the other two versions in parallel or repeat completed intake.

**If verification is still open**, write the uncovered obligation in that sibling’s properties challenge. Example: an isolated broken export includes April, while the repaired export must return exactly the two March rows. Register the rule, run the approved fixture independently on the broken control and then the real build, and record **each observation only after seeing it**. These commands record results; they do not execute `month fixture`.

```sh
python3 -IB "$HX/100x.py" verify add month --kind logic --property 'Only March invoices' --level bounded --command 'month fixture' --covers export.py
python3 -IB "$HX/100x.py" verify run month --reported fail --evidence 'Broken control: April row leaked; 3 rows instead of 2'
python3 -IB "$HX/100x.py" verify run month --reported pass --evidence 'Real export: exactly 2 March rows; no April rows'
```

If the broken control stays green, repair the check, not the record. Recheck coverage and the path against the current revision. At review time link the observed fixture output to the relevant suspicion in `findings.md`, then freeze that file before opening `triage.md`. For three versions, keep three independent histories. A failed middle direction does not borrow its neighbours’ results or keep the third core from being tried in its own turn.

### Finish and reply

Before ship and finish, read back all owed challenges and the final rechecks. A missing challenge, actual helper or unresolved gate prevents a solo completion claim. Follow `hundredx:100x-ref-finish` for real coverage, clock, handoff, report and closure checks. The operator records only a summary, not a generated message or certification. Record the true lineup, effort if known and status light in the report and owner message, point to `hundredx:100x-report` and identify self-review. Use `python3 -IB "$HX/100x.py" finish "$summary"` once only when eligible; verify `next: finished`. Do not send the status JSON as prose.

When delivering the verified finish message, put exactly this one line immediately **above** it:

> Solo run: no other model looked at this. The judging was this model checking itself.

If given an original `100x finish` message, that message follows unchanged. For a native message use that same one-line prefix once and finish with `100x-solo: single agent enforced; <lineup>. <light>` only when verified, substituting real values. Nothing follows the closing line. Send once. A later routine “continue” or late notice gets one plain line without repeating the close. Use the voice guide: answer first, one idea per line, one question last only when needed, and keep every fact.
