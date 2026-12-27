<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Feature mode details

## Feature mode details

**Trace a sibling end to end.** Follow the nearest comparable feature from entry through validation, storage, failure, recovery and tests. Reuse its conventions rather than copying latent bugs. Protect authorization, error handling and neighboring paths.

If two plausible readings would produce different features, ask one question before coding. Otherwise follow the nearest feature’s files, naming, states, tests and error messages. Begin the reply with what the owner can now do and exactly where to click or what to run.

### What a feature is

- One thing to add or change in a project that exists. It should look as if the people who wrote the project had added it, and it should work when someone uses it.
- Use `toolkit/hundredx/USAGE.md` and the actual browser, request or test result. For a reviewed offline pair, use `runtime/local_checks.py proof`. Missing original program means no original receipt; report the actual evidence instead.

### Steps, the parts the short form leaves out

- Step 1: inspect rules and the nearest feature before coding. `git status` reports edits, not ownership. Protect unrelated work. Put decisions in the reply, without starting a separate project or full run.
- Step 3: Record the original gap with `receipts.py proof start feature TARGET CURRENT EXPECTED` followed by `receipts.py proof before TARGET fail REVISION OBSERVED`. Do not mix manual and imported evidence.
- Step 4: Then the states real use brings: nothing there yet, wrong input, slow, failed, a long name, a phone when it has a screen.
- Step 5: Reuse what the project has: its components, its colours, its way to fetch and save. A new library needs a reason you can say in one line.
- Step 6: Tests follow the project’s habit. Where a journal exists, check `run.py cover PATH` before editing and use `run.py changed PATH` after edits. Inspect stale rules with `run.py recover`, record what changed with `run.py sync ID REVIEW`, run the real tests and record `run.py verify` results.
- Step 7: Click it in a real browser, call it, run it. A short browser script that clicks through and exits 1 when something is missing is a good command.
- Step 8: get an authorized independent look with reproduction steps. A fresh session of the same model may check it; label that “same model as the builder”. A different model may catch different errors, not necessarily more. Name the actual reviewer or explain why no second look occurred. Re-run affected tests after every accepted correction.
- Step 9: Record each actual result with `receipts.py proof after TARGET fail|pass REVISION OBSERVED`. After a passing final check use `receipts.py proof done REVIEW NOT_CHECKED`. A screenshot shows the control, not the contents of a download: inspect the returned file.
- Step 10: Follow the owner’s branch and delivery rules. Commit only authorized paths, after reviewing the staged diff. Do not push unless the owner’s instructions explicitly authorize that delivery step.

### Reply

- Reply with the new action and where to find it first. Then give a privacy-checked receipt: what was tried, what happened, who checked it, and what did not run. Preserve actual failures.
- Then at most three likely next asks, one line each. Build none of them.
