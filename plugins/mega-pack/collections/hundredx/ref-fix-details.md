<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Fix mode details

## Fix mode details

Three fixes that did not hold mean the proposed cause is in the wrong place. Trace the next boundary before another change. After a successful reproduction test, open with what was wrong and that it now works. If the test still fails, lead with the remaining failure instead.

### What a fix is

- Something in a project that exists is wrong. Show it going wrong, change as little as fixes the cause, and show the same steps working.
- No pre-flight. There is no `project.md` and no decisions log here: follow the rules you find, and what you decided on your own goes in the reply.
- Use the bundled evidence guide `toolkit/hundredx/USAGE.md`. Show actual checks and their results. Never claim an upstream receipt.

### Steps, the parts the short form leaves out

- Step 1: `git status` says which files the owner has open. Leave those edits alone.
- Step 3: Show the bug on the old code, the way the owner met it: in a browser, a terminal, a request, whatever they used.
- Step 3: A server: one command that starts it on a free port, waits until it answers, makes the request and stops it, so the same line works on the old code and the new.
- Step 3: Read the output: it has to fail because of this bug, not a typo in your command.
- Step 3: Something you can only see: take a PNG and record it with `--shot <file> --before`. Keep it outside the project or under `.100x/`.
- Step 4: Find the cause and say it in one sentence. "It crashed on null" is what happened, not why. Look for the same mistake beside it, and name it in the reply if you leave it.
- Step 6: A covered file gets `100x verify run`, a read of what changed, and `100x verify sync`. `NO RULE` asks for nothing here. The test from step 3 is enough for a fix, and the longer procedure the tool names belongs to a full run.
- Step 8: Commit only the files you changed, on the branch you are on, unless the owner's rules say otherwise. Never push.

### Stop rule and reply

- Three fixes that did not hold means the cause is somewhere else. Stop, say what you know now, and drop the proof with `100x proof drop "<why>"`.
- Read the receipt first: it shows the last line of each command, so nothing private may be in it. Then the reply's line 1 says what was wrong and that it works now.
