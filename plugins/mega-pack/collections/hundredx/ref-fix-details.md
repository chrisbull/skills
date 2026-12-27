<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Fix mode details

## Fix mode details

**Three fixes failed? Stop.** The attempts did not resolve the observed failure. That alone does not disprove the diagnosis: a repair may be incomplete or another defect may mask its effect. Do not try a fourth patch. Preserve all three attempts, drop the open proof with a reason and reassess the hypothesis. Tell the owner what still fails, what the evidence actually rules out, what remains uncertain and which observation would distinguish the remaining explanations. Never announce success on this path.

**Missing command? Keep the reproduction, not a pretend receipt.** In the original workflow, if the shell could not find `100x`, its fallback was the `100x` executable in the owner’s home directory under `.100x/bin`. If that too was missing, the reply said “There is no receipt from the original tool; it was not installed.” This is historical context, not a request to search private folders, install or run it. The bundled workflow below works without it. If no recorder is available, report what you actually ran, what it printed and that there is no receipt.

For a local receipt set `HX` to the absolute trusted `toolkit/hundredx` folder. From the approved private proof directory use `python3 -IB "$HX/100x.py" proof status`, then `python3 -IB "$HX/100x.py" proof start fix "$target" "$complaint" "$expected"` **only for a new proof**. This is the same recorder as step 2. Run `git status --short --branch` in the project before touching code; leave every pre-existing staged, unstaged and untracked edit alone.

**No command on PATH is not a failed test.** Check the bundled recorder first in the intended proof folder. `not-started` permits one start; `need-before` needs the original failure; `need-after` or `failed` needs a new tested revision. For `reported-pass`, inspect the evidence and remaining checks before closing. For `stop-and-drop` follow the stop path. `reported-done` and `dropped` are terminal. If status itself fails, do not treat the record as empty. An honest fallback report is “No receipt: the recorder was unavailable. The expired-session test failed on the original revision; a corrected revision has not been checked.” Adapt this to the actual observations.

In the trusted checkout, `git status --short --untracked-files=all` shows changed paths, not who has them open. Treat both columns and `??` as protected pre-existing work. If `checkout.py` is already modified, do not restore it or stage over it: isolate the fix or report the overlap.

### Show the same failure before and after

1. Read the project rules, `git status`, the staged and unstaged diffs and the code on the failing path. Treat pre-existing edits as the owner’s work and leave them alone. Status lists changes, **not** open editors or authors. Isolate overlapping work before proceeding. A small fix needs no new full build, project brief, decision log or judge.
2. Write one expectation in the owner’s words and choose one stable target ID. In a fresh private working directory, use the bundled `toolkit/hundredx/receipts.py` with `python3 -IB` and its absolute path. `receipts.py proof start fix TARGET COMPLAINT EXPECTED` opens a local record; it runs no checks.
3. Reproduce the bug as the owner did. For a server, use one reviewed test command that reserves a free port, starts its own test server, waits for readiness with a deadline, sends the request, checks status **and body**, then stops only that server even on failure. Use the same command before and after. For visible defects, inspect before and after PNGs in the same state and viewport; use `toolkit/hundredx/shots.mjs` only for reviewed offline pages. A screenshot path is not an observation.
4. Read the error. The original `--before` trial had to fail for this bug, not for a typo, startup failure or missing fixture. If exit zero hides wrong output, assert the expected value. Only then record `receipts.py proof before TARGET fail REVISION OBSERVED`. An unrelated failure means the baseline is still unknown.
5. Explain the cause, not just the symptom. Check the same pattern nearby. In an existing journal inspect `run.py cover PATH` before edits and record `run.py changed PATH` afterward. Fix the cause, add a regression check, repeat the original steps and test a neighbouring case. Reconcile stale rules and rerun the real checks before recording fresh evidence.
6. Record each changed attempt once with `receipts.py proof after TARGET fail|pass REVISION OBSERVED` using a distinct revision or fixture ID. Alternatively, after start, use a reviewed offline pair from `runtime/local_checks.py proof --approved /absolute/adapter TARGET old.txt new.txt` and `receipts.py proof pair` on the reviewed JSON via stdin. Never mix input modes. Follow project delivery rules and include only authorized changes.

### Example: a probe exits zero but prints the wrong line

In a new private proof, use the actual safe **single line** expected from the start. Run the same reviewed probe separately on each revision. These sample observations describe a failing baseline and one failed fix, not a script to run as a batch:

```sh
python3 -IB "$HX/100x.py" proof start fix checkout 'Expired checkout throws instead of prompting' 'Sign in again'
python3 -IB "$HX/100x.py" proof try --before checkout base 'Null session' --expect 'Sign in again'
python3 -IB "$HX/100x.py" proof try --after checkout edit-1 'Null session' --expect 'Sign in again'
python3 -IB "$HX/100x.py" proof status
```

The **comparison** must fail before editing. A matching baseline is refused; investigate the reproduction instead. A recorded failing baseline returns 0 and `need-after`. A recorded failed after-attempt returns 1 and increments `failed_attempts`; inspect status even if a shell stopped early. A rejected observation is not another attempt. Keep the expected line literal and unchanged, including case. Do not mix this form with manual pass/fail or imported pairs. Use a new revision ID for each actual correction.

Only if three after-attempts failed and status is `stop-and-drop`, adapt this reason to the remaining failure. Read the private report first; after dropping, check that the attempts and reason are preserved:

```sh
python3 -IB "$HX/100x.py" proof report
python3 -IB "$HX/100x.py" proof drop 'Three corrections failed; expired checkout still throws. Recheck where session state is lost.'
python3 -IB "$HX/100x.py" proof report
```

### Close or stop, then reply

- **Still broken:** at three failed after-attempts, `receipts.py status` shows `stop-and-drop`. Inspect `receipts.py report` privately, then `receipts.py proof drop REASON`. This preserves failed attempts. The historical `100x proof drop` meant this abandonment, not a successful close. The operator form is `python3 -IB "$HX/100x.py" proof drop "$reason"`; confirm `dropped` with `proof status`. Lead with “Still failing: [actual behaviour].” Once the drop is confirmed, tell the owner: “I dropped the proof after three unsuccessful fixes. The failed attempts are still on record. There is no successful completion receipt.” If the drop failed, say so and give the actual status. Name the evidence and the next boundary to investigate, not a success or an invented diagnosis.
- **Verified:** only after the same path passes on the final revision use `receipts.py proof done REVIEW NOT_CHECKED`. Record missing review honestly. Line 1 says what was wrong and that it now works, for example “Checkout used an expired session. It now asks you to sign in again.” Only use that wording when verified. Then give the checked result and what remains untested. Add at most one line about related work left alone.
- **Before sharing either result**, read the receipt first. Original receipts exposed the last line of each command’s output. Inspect all text for private information; withhold unsafe content. Label local observations as reports, not independent verification. If there was no usable reproduction, explain what prevented it.
