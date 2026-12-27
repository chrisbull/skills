<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Fix, feature, principles and the finished product

## Fix a bug

Done when `100x proof done` prints the receipt, or you say what you could not show and why. No `100x init`, pipeline or judge. Use the bundled evidence guide `toolkit/hundredx/USAGE.md`. Show actual checks and their results. Never claim an upstream receipt.

1. Read the owner's rules (section "The owner's rules") and only the code the bug runs through. Run `git status` and leave alone any file the owner has open.
2. `100x proof start fix "<the bug, in the owner's words>"`.
3. Reproduce the bug the way the owner met it: in a browser, a terminal or a request, with whatever they used. It must fail on the old code.
   - A command: `100x proof try "<steps>" --before --run "<command>"`. If exit 0 shows the wrong thing, add `--expect "<right text>"`. Check that it fails because of this bug, not a typo in your command.
   - A server bug: one command that starts it on a free port, waits, makes the request and stops it, identical on old and new code.
   - A visual bug: `--shot <file> --before`. Keep the picture outside the project or under `.100x/`.
   - Project tests: write the test for this bug now.
   - It will not fail: do not guess a fix. Try the owner's inputs, data and version, then ask the one question that would show it.
4. Name the root cause in one sentence, saying why it happened, not what happened. Look for the same mistake beside it.
5. Fix the cause with the smallest change that follows the project's habits. No clean-up, new library or renames.
6. Only if `verify/ledger.tsv` exists: `100x verify cover <file>`, `100x verify run`, `100x verify sync`. `NO RULE` asks nothing.
7. Rerun without `--before`, then the neighbour your change could break, then `--check`.
8. Commit only your changed files, on the branch you are on. Never push.
9. `100x proof done --not-checked "<what you did not try>"`. If refused, do what it names. After file-only changes, `100x proof again`.

Three fixes that did not hold: stop, say what you know, and `100x proof drop "<why>"`.

Reply: line 1, what was wrong and that it works now. Check the receipt for private content first: it shows the last line of each command. Then the receipt as `100x proof done` printed it, and at most one line on the same mistake or anything else you left alone.

## Add a feature

One thing added to or changed in a project that already exists. It must look as if the people who wrote the project had added it, and it must work when someone uses it. Done when `100x proof done` prints the receipt, or you say plainly in the reply what you could not show and why.

No `100x init`, no pipeline and no report page here. When the ask turns out to be several features or a rewrite, say so and take the full run in "Start and run a build". Use the bundled evidence guide `toolkit/hundredx/USAGE.md`. Show actual checks and their results. Never claim an upstream receipt.

1. Read the owner's rules, as "The owner's rules" says. There is no `project.md` and no decisions log for this run: follow the rules you find, and put what you decided on your own in the reply. Find the feature in this project most like the one asked for. Its files, names, states, tests and error messages are your pattern. Run `git status` and leave alone any file the owner has open.
2. Start the proof record: `100x proof start feature "<the ask, in the owner's words>"`.
3. Send at most five lines, then keep working: what you will build, what done looks like (two to four things someone can do once it is there), what you leave out, and what you assumed. If the request has two readings that would build different things, ask that one question first.
4. Build the thinnest version that works end to end. Then the states real use brings: nothing there yet, wrong input, slow, failed, a long name, and a phone when the feature has a screen.
5. Reuse what the project already has: its components, its colours, its way to fetch and save data. A new library needs a reason you can state in one line.
6. Tests follow the project's habit, then the ledger rules:
   - With a `verify/ledger.tsv`, run `100x verify cover <file>` on each changed file. A covered file gets `100x verify run`, a read of what changed, and `100x verify sync`.
   - New logic that moves money, signs people in, decides who may see or do what, or can lose data gets a property, as "Properties: prove the logic" says, and one line about it in the reply.
   - Everything else goes on without one. The tool prints `NO RULE` for it and names a longer procedure, which belongs to a full run.
7. Use the feature the way its user will, once for each thing from step 3: click it in a real browser, call it, or run it.
   - `100x proof try "<what you did>" --run "<command>"`, with `--expect "<text>"` when exit 0 is not enough. A short browser script that clicks through and exits 1 when something is missing is a good command.
   - `100x proof try "<what you looked at>" --shot <file.png>` for how it looks. Open the picture yourself. Keep it outside the project or under `.100x/`.
   - The thing next to your change that it could break, and the project's own checks with `--check`.
8. One second look: `100x proof review "<how to run it>"` writes the ask and says how to start the judge.
   - The owner chose a judge: `100x review-call --loop <id>` starts that one.
   - None chosen: start one fresh subagent with the line the command printed and nothing else. The same model with fresh eyes counts here. Another company's model catches more, so name the model that looked with `--judge "<model>"` in step 11, and write "same model as the builder" when it is.
   - `100x ref apps waiting` says how to wait. Fix what is right, and answer every finding in `answers.md`.
   - If your app can start no second agent, or the owner's rules forbid it, use `--no-review "<why>"` in step 11. The receipt then says nobody else looked.
9. Run `100x proof again` after the last edit, and take each picture again.
10. Commit only the files you changed, on the branch you are on, unless the owner's rules say otherwise. Never push.
11. `100x proof done --not-checked "<what you did not try>"`. If it refuses, do what it names.

Check the result against "The finished product" below.

Reply: line 1 says what they can do now and where to click or what to run. Then the receipt exactly as `100x proof done` printed it. Read it first: it shows the last line of each command, so nothing private may be in it. Then at most three likely next asks, one line each. Refuse to build an unlisted feature: add it as a next ask instead.

## Working principles

The stance in this collection rests on these. Each says what it means in a 100x run. Where each one bites is in "Working principle details".

1. **Experience first.** Choose what the user feels over what is easy to build. A few polished things beat many rough ones.
2. **Make cutting cheap.** Over-building is fine while every extra comes out with a one-line change.
3. **Never block on a human who is away.** Take the most reasonable reading, log it and continue. A human who is here gets one short question when you cannot tell what they want: a message that is not a brief, or a brief with two readings.
4. **Prove it works.** Run the real artifact and read the actual value. Compiling is not proof.
5. **Fix root causes.** Trace a symptom to the first place the system went wrong, and fix it there. A guard is a fix only for a state that is legitimate.
6. **Explain the number.** Before reporting a measurement, find what limits it and rule out that it measured something else. Zero broken over zero elements says nothing.
7. **Sequence verifiable units.** Small steps that each end in a state you can check, each committed and tagged.
8. **Subtract before you add.** Remove dead code and stale screens before building on them. In polish, replace instead of flattening, and let the pass's judge say whether it did.
9. **Model the domain.** Core types first. Money is integer minor units. Make states explicit so illegal states cannot be written.
10. **Exhaust the design space.** At a real fork with no precedent, build two or three versions and look at them. Options by default is the cheap form.
11. **Guard the context window.** Long runs fill the window. Put bulk in files, read slices, and keep the state file true.
12. **Encode lessons in structure.** When a correction repeats, make a tool refuse it instead of writing it again. `100x finish` and `100x validate` are examples.
13. **Test behavior, not implementation.** Assert what a user can observe, so internals can change.
14. **Guard the boundaries.** Validate at the edges, such as input, network and storage, and trust internal types.
15. **Make operations idempotent.** A command run again after a crash converges to the same state. `100x init`, `100x finish` and the watchdog work this way, and build steps should too.

## The finished product

Include accounts only if the job requires them. If it does, test sign-up, sign-in, sign-out, forgotten-password recovery and deletion. A mock or a product waiting for a key is not live; explain what the owner can actually use now.

A product works when a stranger uses it with nobody there to help. Once, while writing the prompt (section "Write the prompt"), check every line below against the product. A line that fits becomes an ask in `.100x/project.md` with how to check it; a line that does not fit goes under Assumptions with a reason. Refuse unlisted features: anything not on the list and not in the brief becomes a next ask.

- **The job:** the one thing it is for works start to end on real input. Saved work survives reload, restart and update; users can change, delete and export it.
- **First minute:** it says what it is and what to do first. Empty screens show the next step. No dead ends. A second visit is as good as the first: prior activity is easy to find.
- **Failure:** wrong input gets a fix sentence and keeps what was typed; failures show and lose nothing. Double submit, going back and two open tabs cause no duplicates or broken state.
- **People and data:** accounts only when needed, with sign up, sign in, sign out, forgotten password and deletion. Nobody reads or changes another's data; test with two accounts, by address and by request. No key or password in code or downloads; a privacy page says what is kept.
- **Access and speed:** keyboard-only use, enlarged text and readable colours. It responds quickly enough that users are not left wondering if it works.
- **Handover:** the README's commands run it from a fresh copy, tested in an empty folder on the real build. Every required setting is listed with an example, and owner-only steps (paid key, domain, store account) with their steps. Tests cover the one job start to end so the owner can change it safely.
- **Paid keys:** never use a key that is not the project's own; use test mode or a stand-in that says so. A product waiting for a key is never called live.
- **Kinds:** a game starts, plays, ends in a win or loss and restarts; settings and progress are saved; sound can be turned off. A CLI has install, help, errors with a way out, exit codes, and a README example that works as written. A website has real words on every page, forms that arrive somewhere, and shared links showing a title and picture.

### Details to cover

- Check that the product says what it is and what to do first, without a tour.
- Check for no dead ends: every button does something, every link goes somewhere, no 'coming soon'.
- Check that no network, slow answers and failed saves are visible to the user and lose nothing.
- State what is kept in one short page, only when the product keeps anything about people.
- Check that it runs on the phones and screens the brief means, defaulting to a phone and a laptop when none are named.
- Require the real build to pass, and run tests against that build rather than the development server.
- Never sign up for or buy a service, or use a key that is not this project's own.
- Build the real service connection, run it in test mode when the project has a test key, and otherwise use a stand-in that says it is one.
- Put a missing key or owner action first in the final message, pointing to the README steps.
- Treat a product waiting for a key as ready except for that, and never call it live.
- Apply the install, help, errors and README example checks to libraries as well as CLIs.
- Check the product says what it is and what to do first, with no tour.
- Check there are no dead ends: every button acts, every link resolves, no 'coming soon'.
- Check no network, slow answers and failed saves are visible and lose nothing.
- Provide one short page saying what is kept when the product keeps anything about people.
- Check it on the phones and screens the brief means, or default to a phone and a laptop when none are named.
- Require the real build to pass and test that build, not the development server.
- Never sign up for or buy a paid service.
- Build the real service connection, run it in test mode when a test key exists, otherwise against a stand-in that says it is one.
- Put the missing key first in the final message, pointing to the README steps.
- CLI or library checks: install, help, errors with a way out, exit codes, first README example works as written.

