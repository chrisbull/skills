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

One thing added to an existing project. It must look as if its authors wrote it, and work. Done when `100x proof done` prints the receipt, or you say what you could not show and why. No `100x init`, pipeline or report page. Several features or a rewrite: say so and take the full run (section "Start and run a build").

1. Read the owner's rules (section "Trust, owner rules and unattended runs"). Copy the most similar feature's files, names, states, tests and error messages.
2. `100x proof start feature "<the ask, in the owner's words>"`.
3. Send at most five lines: what you build, what done looks like (two to four things a user can do), what you leave out, what you assumed.
4. Build the thinnest end-to-end version, then its real-use states: empty, wrong input, slow, failed, phone.
5. With `verify/ledger.tsv`, cover, run and sync changed files as in Fix. Logic that moves money, signs people in, decides access or can lose data needs a property (section "Properties: prove the logic") and one line in the reply. Otherwise the tool says `NO RULE`.
6. Use it as its user will, once per item in step 3: `100x proof try "<what you did>" --run "<command>"`, with `--expect "<text>"` when exit 0 is not enough. For looks, `--shot <file.png>`, opened by you. Check the neighbour, then `--check`.
7. Second look: `100x proof review "<how to run it>"`. Owner's judge: `100x review-call --loop <id>`. None: one fresh subagent gets only the printed line; name its model with `--judge "<model>"` in step 10. Wait as section "Plans and agent apps" says; fix what is right; answer every finding in `answers.md`. No second agent possible or allowed: `--no-review "<why>"`.
8. `100x proof again` after the last edit; retake the pictures.
9. Commit only your changed files. Never push.
10. `100x proof done --not-checked "<what you did not try>"`. If refused, do what it names.

Reply: what they can do now and where to click or run it; the receipt; up to three next asks.

### Working principles

1. **Experience first.** A polished few beat a rough many.
2. **Make cutting cheap.** Each extra must come out in one line.
3. **Never block on a human who is away.** Take the reasonable reading; log it.
4. **Prove it works.** Run the real artifact; read the value.
5. **Fix root causes.** Trace the symptom to the first wrong place.
6. **Explain the number.** Rule out measuring something else.
7. **Sequence verifiable units.** Small, checked, committed, tagged steps.
8. **Subtract before you add.** Remove dead code first.
9. **Model the domain.** Core types first; money in integer minor units; no illegal states.
10. **Exhaust the design space.** At a real fork, build two or three and look.
11. **Guard the context window.** Bulk in files; keep state true.
12. **Encode lessons in structure.** Repeated corrections become tool refusals.
13. **Test behaviour, not implementation.**

### The finished product

A product works when a stranger uses it with nobody there to help. Go through this list once while writing the prompt (section "Write the prompt"). Each line that fits becomes an ask in `.100x/project.md`; the rest go under Assumptions with a reason.

- **The job:** the one thing it is for works start to end on real input. Made things survive reload, restart and update, and users can change, delete and export them.
- **First minute:** it says what it is and what to do first. Empty screens show the next step. No dead ends.
- **Failure:** wrong input gets a fix sentence and keeps what was typed; failures show and lose nothing.
- **People and data:** accounts only when needed, with sign up, sign in, sign out, forgotten password and deletion. Nobody reads another's data; test with two accounts. No key or password in code or downloads.
- **Handover:** the README's commands run it from a fresh copy, tested in an empty folder on the real build. List every setting with an example, and what only the owner can do (paid key, domain, store account), with steps.
- **Paid keys:** never use a key that is not the project's own; use test mode or a stand-in that says so. A product waiting for a key is never called live.
