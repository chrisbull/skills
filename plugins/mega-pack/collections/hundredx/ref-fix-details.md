<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Fix mode details

## Fix mode details

**Check ownership before writing.** Inspect the project’s rules, diff, worktree and `git status`; status describes changed files, not who owns them or which editors are open. Leave unrelated work untouched. Start a local `receipts.py proof start fix TARGET COMPLAINT EXPECTED` before the baseline. After three failed fixes stop, state what is known and `receipts.py proof drop REASON`. No receipt if the tool is unavailable. If verified, lead with what was wrong and that the same steps now work; otherwise say it remains broken, without implying success. Give the observation and the next bounded check.

Three fixes that did not hold mean the proposed cause is in the wrong place. Trace the next boundary before another change. After a successful reproduction test, open with what was wrong and that it now works. If the test still fails, lead with the remaining failure instead.

### What a fix is

- Something in a project that exists is wrong. Show it going wrong, change as little as fixes the cause, and show the same steps working.
- No pre-flight. There is no `project.md` and no decisions log here: follow the rules you find, and what you decided on your own goes in the reply.
- No upstream executable is required. If an imported procedure needs it and it is missing, no upstream receipt exists. Do not install it or search private directories. Use `runtime/local_checks.py proof --approved /absolute/adapter target old.txt new.txt` on reviewed offline fixtures, or report actual manual before/after observations, never a fictional tool pass.

### Steps, the parts the short form leaves out

- Step 1: inspect `git status` and the diff before editing. It shows changes, not who owns them. Preserve unrelated edits.
- Step 3: Show the bug on the old code, the way the owner met it: in a browser, a terminal, a request, whatever they used.
- Step 3: A server: one command that starts it on a free port, waits until it answers, makes the request and stops it, so the same line works on the old code and the new.
- Step 3: Read the output: it has to fail because of this bug, not a typo in your command.
- Step 3: for visual failures, record reviewed before and after PNGs under a private project scratch directory using the same size and state. Inspect both. Use `toolkit/hundredx/shots.mjs` for reviewed offline pages, the host for live pages.
- Step 4: Find the cause and say it in one sentence. "It crashed on null" is what happened, not why. Look for the same mistake beside it, and name it in the reply if you leave it.
- Step 6: inspect any existing property with `run.py cover PATH`; record `changed PATH` for each edit and rerun the real check before recording new evidence. A quick fix without a journal still needs a regression test and a neighbouring check.
- Step 8: Follow the owner’s branch and delivery rules. Commit only authorized paths, after reviewing the staged diff. Do not push unless the owner’s instructions explicitly authorize that delivery step.

### Stop rule and reply

- Record each real failure once with `receipts.py proof after TARGET fail REVISION OBSERVED`. At three failed attempts, stop patching. Inspect `receipts.py report` privately, then `receipts.py proof drop REASON`. Name what failed, why the cause likely lies at a different boundary and what you now know. Dropping preserves the failed attempts; do not mark the issue fixed.
- Review evidence for private content first, especially the last line of every command, which older receipts expose. For success, say what was wrong and that the same steps now work. For failure, name the unresolved behaviour first. Give the actual before/after evidence, untested areas and at most one line on related issues left alone.
