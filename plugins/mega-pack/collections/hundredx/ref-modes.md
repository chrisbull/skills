<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Fix, feature, principles and the finished product

## Fix, feature, principles and the finished product

### Fix a bug

Done when `100x proof done` prints the receipt, or you say what you could not show and why. No `100x init`, pipeline or judge. If `100x` is missing, use `~/.100x/bin/100x`; if that is missing too, say there is no receipt.

1. Read the owner's rules (section "Trust, owner rules and unattended runs") and the buggy code. Leave open files alone.
2. `100x proof start fix "<the bug, in the owner's words>"`.
3. Show the bug on old code: `100x proof try "<steps>" --before --run "<command>"`. It must fail; if exit 0 shows the wrong thing, add `--expect "<right text>"`. Visual: `--shot <file> --before`. Project tests: write the test now. If it will not fail, try the owner's inputs and data, then ask the one question that would show it.
4. Name the cause in one sentence.
5. Fix the cause with the smallest change that follows the project's habits. No clean-up, new library or renames.
6. Only if `verify/ledger.tsv` exists: `100x verify cover <file>`, `100x verify run`, `100x verify sync`. `NO RULE` asks nothing.
7. Rerun without `--before`, then the neighbour your change could break, then `--check`.
8. Commit only your changed files. Never push.
9. `100x proof done --not-checked "<what you did not try>"`. If refused, do what it names. After file-only changes, `100x proof again`.

Three fixes that did not hold: stop, say what you know, and `100x proof drop "<why>"`.

Reply: line 1, what was wrong and that it works now; the receipt as printed; at most one line on what you left alone.

### Add a feature

One thing added to an existing project; it must look as if its authors wrote it, and work. Done when `100x proof done` prints the receipt, or you say what you could not show and why. No `100x init`, pipeline or report page. Several features or a rewrite: say so and take the full run (section "Start and run a build").

1. Read the owner's rules (section "Trust, owner rules and unattended runs"). Check `git status` and leave files the owner has open untouched. Pick the most similar existing feature as the pattern: copy its files, names, states, tests and error messages. Reuse the project's components, colours and fetch or save code; justify any new library in one line.
2. `100x proof start feature "<the ask, in the owner's words>"`.
3. Send at most five lines: what you build, what done looks like (two to four things a user can do), what you leave out, what you assumed.
4. Build the thinnest end-to-end version, then its real-use states: empty, wrong input, slow, failed, long name, phone layout.
5. Follow the project's test habit. With `verify/ledger.tsv`, run `100x verify cover`, `run` and `sync` on the changed files. Logic that moves money, signs people in, decides access or can lose data needs a property test (section "Properties: prove the logic") and one line in the reply. Otherwise the tool says `NO RULE`.
6. Use it as its user will: `100x proof try "<what you did>" --run "<command>"`, with `--expect "<text>"` when exit 0 is not enough; for looks, `--shot <file.png>`, opened by you. Check the neighbour, then `--check`.
7. Second look: `100x proof review "<how to run it>"`. With the owner's judge: `100x review-call --loop <id>`. Otherwise one fresh subagent gets only the printed line; record its model with `--judge "<model>"` in step 10. Wait as section "Plans and agent apps" says; fix what is right and answer every finding in `answers.md`. No second agent possible or allowed: `--no-review "<why>"`.
8. `100x proof again` after the last edit; retake the pictures.
9. Commit only your changed files. Never push.
10. `100x proof done --not-checked "<what you did not try>"`. If refused, do what it names.

Reply: what they can do now and where to click or run it; the receipt; up to three next asks.

### Working principles

1. **Experience first.** Choose what the user feels over what is easy to build; a few polished things beat many rough ones.
2. **Make cutting cheap.** Each extra must come out in one line.
3. **Never block on a human who is away.** Take the reasonable reading and log it. Ask a present human one short question only when the request is not a brief or has two readings.
4. **Prove it works.** Run the real artifact; read the value.
5. **Fix root causes.** Trace the symptom to the first place the system went wrong. Guards only for legitimate states.
6. **Explain the number.** Before reporting a measurement, find what limits it and rule out measuring something else (zero broken over zero elements).
7. **Sequence verifiable units.** Small steps, each ending in a checkable state, committed and tagged.
8. **Subtract before you add.** Remove dead code and stale screens first; in polish, replace rather than flatten.
9. **Model the domain.** Core types first; money as integer minor units; make illegal states unrepresentable. Validate at the edges (input, network, storage); trust internal types.
10. **Exhaust the design space.** At a real fork with no precedent, build two or three versions and compare.
11. **Guard the context window.** Keep bulk in files, read slices, keep the state file true.
12. **Encode lessons in structure.** When a correction repeats, make a tool refuse it.
13. **Test behaviour, not implementation.** Assert user-observable outcomes so internals can change.
14. **Make operations idempotent.** Re-running after a crash converges to the same state.

### The finished product

A product works when a stranger uses it with nobody there to help. Once, while writing the prompt (section "Write the prompt"), check every line below against the product. A line that fits becomes an ask in `.100x/project.md` with how to check it; a line that does not fit goes under Assumptions with a reason. Refuse unlisted features: anything not on the list and not in the brief becomes a next ask.

- **The job:** the one thing it is for works start to end on real input. Saved work survives reload, restart and update; users can change, delete and export it.
- **First minute:** it says what it is and what to do first. Empty screens show the next step. No dead ends. A second visit is as good as the first: prior activity is easy to find.
- **Failure:** wrong input gets a fix sentence and keeps what was typed; failures show and lose nothing. Double submit, going back and two open tabs cause no duplicates or broken state.
- **People and data:** accounts only when needed, with sign up, sign in, sign out, forgotten password and deletion. Nobody reads or changes another's data; test with two accounts, by address and by request. No key or password in code or downloads; a privacy page says what is kept.
- **Access and speed:** keyboard-only use, enlarged text and readable colours. It responds quickly enough that users are not left wondering if it works.
- **Handover:** the README's commands run it from a fresh copy, tested in an empty folder on the real build. Every required setting is listed with an example, and owner-only steps (paid key, domain, store account) with their steps. Tests cover the one job start to end so the owner can change it safely.
- **Paid keys:** never use a key that is not the project's own; use test mode or a stand-in that says so. A product waiting for a key is never called live.
- **Kinds:** a game starts, plays, ends in a win or loss and restarts; settings and progress are saved; sound can be turned off. A CLI has install, help, errors with a way out, exit codes, and a README example that works as written. A website has real words on every page, forms that arrive somewhere, and shared links showing a title and picture.
