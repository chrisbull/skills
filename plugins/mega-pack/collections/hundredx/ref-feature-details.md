<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Feature mode details

## Feature mode details

Use the nearest existing feature as a template for the new files, naming, states, tests and error messages. An independent fresh session of the same model can check the work; a different model family may catch different errors only if authorized. Begin the reply with what the owner can now do and exactly where to click or what to run.

### What a feature is

- One thing to add or change in a project that exists. It should look as if the people who wrote the project had added it, and it should work when someone uses it.
- Use the bundled evidence guide `toolkit/hundredx/USAGE.md`. Show actual checks and their results. Never claim an upstream receipt.

### Steps, the parts the short form leaves out

- Step 1: There is no `project.md` and no decisions log here: follow the rules you find, and what you decided on your own goes in the reply. `git status` says which files the owner has open. Leave those edits alone.
- Step 3: Two readings that build different things: ask that one question first.
- Step 4: Then the states real use brings: nothing there yet, wrong input, slow, failed, a long name, a phone when it has a screen.
- Step 5: Reuse what the project has: its components, its colours, its way to fetch and save. A new library needs a reason you can say in one line.
- Step 6: Tests follow the project's habit.
- Step 7: Click it in a real browser, call it, run it. A short browser script that clicks through and exits 1 when something is missing is a good command.
- Step 8: The same model with fresh eyes counts here. Another company's model catches more, so say which one looked with `--judge "<model>"` in the step that runs `100x proof done`, and "same model as the builder" when it is. The section "Waiting and closed runs" says how to wait.
- Step 10: Commit only the files you changed, on the branch you are on, unless the owner's rules say otherwise. Never push.

### Reply

- Read the receipt first: it shows the last line of each command, so nothing private may be in it.
- Then at most three likely next asks, one line each. Build none of them.
