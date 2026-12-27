<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Fix, feature, principles and the finished product

## Fix a bug

**Reconcile evidence before closing.** Record one original failure, the actual attempted revision and changed outcome, the reviewer and gaps. Run `python3 -IB "$HX/100x.py" proof report` and check each line before delivery. If `proof done` refuses, read `proof status` and its diagnostic, supply the missing passing reproduction or review evidence and retry only when valid. A blocked attempt is not a closed receipt. No `verify/ledger.tsv` means no inherited verification rows; do not create one to make a command pass.

**Start before editing.** Without a recorder, preserve manual before/after evidence, label the missing receipt and never invent one. Skip journal verification steps when there is no journal. When available, open one **100x proof** with `hx proof start fix TARGET 'owner’s exact non-sensitive complaint' EXPECTED`. Reproduce with the same inputs and data. An exit code of zero with wrong output needs a failing assertion on that output (use the literal `--expect` form below); do not treat a setup failure as reproduction. If it won't show, try the owner's conditions, then ask the single question that would make it reproducible. Never guess a fix. Record `hx proof try --before TARGET fail REVISION OBSERVED` only for a real red control; retest identically with `hx proof try --after TARGET pass NEW_REVISION OBSERVED` only after it passes. Record failures as fail, not pass. Close with `hx proof done --review REVIEW --not-checked GAPS` after review, or `hx proof drop REASON` on abandonment. No push from a fix receipt. See COMPAT.md for the combined offline proof alternative.

In these examples `hx` means `python3 -IB "$HX/100x.py"`, where HX is the absolute bundled `toolkit/hundredx` directory. Substitute real observations; never run a launcher from PATH.

Fix one wrong behaviour in an existing project. No pipeline, setup questionnaire or second controller. Follow the project’s rules and preserve unrelated edits. Start a private receipt with the bug in the owner’s own words and exact conditions. Keep the expected result distinct from the observed one. Record `git status` and the base revision, then inspect the failing path.

**A zero exit with the wrong output is a failure.** When an exact printed line is the oracle, supply the actual observed text instead of a pass/fail flag. For example, in a fresh private proof, with `hx` standing for `python3 -IB "$HX/100x.py"`:

```sh
hx proof start fix cart 'Saving loses the cart' 'Cart updated'
hx proof try --before cart r1 'Cart missing' --expect 'Cart updated'
hx proof try --after cart r2 'Cart updated' --expect 'Cart updated'
```

Run the actual probe separately on both revisions. These example observations are not evidence. The before comparison must fail. Use exactly the same expected line for every attempt. Never switch modes, use a setup error as a red control, or write sensitive output to a receipt.

1. **Show the failure first.** Reproduce with the owner’s version, data shape and entry point. Add a failing test for that exact defect. Confirm that it fails for the right reason, not a typo, missing dependency or startup error. Do not guess a fix when you cannot reproduce it. Request only the input that would distinguish the remaining explanations.
2. **Use one probe on both revisions.** For an offline text fixture, review the executable and both inputs. `python3 -IB "$runtime/local_checks.py" proof --approved /absolute/adapter expiredSession old.txt new.txt` checks a target plus its neighbours. Write the adapter against the project’s real function, never the expected answer. For a server, use the same trusted command to launch on a free port, wait for readiness, make the request, assert its status and body, and stop only that instance even on failure. For a visual bug replay the exact interaction at the same viewport, capture before/after PNGs and inspect both. A zero exit without checking the value is not proof. When a command succeeds but gives the wrong value, assert the expected value explicitly and record the failing comparison before changing the code.
3. **Explain why.** Trace the first broken assumption. “It crashed on null” is the symptom; explain how null reached code that required a session. Look for the same mistake in neighbouring paths. Fix the cause with the smallest project-consistent change. No unrelated refactor or dependency.
4. **Recheck.** Repeat the original steps, a neighboring regression and the project suite. If a local journal exists, check path coverage, record edits with `run.py changed PATH`, rerun the affected properties and report results. Respect the repository’s branch, review and delivery policy. Only commit authorized files. No push unless explicitly required by the owner’s delivery instructions. Preserve both the failing and passing output against their exact revisions.
5. **Stop after three fixes that did not hold.** Discard the failed hypothesis, not the evidence. Describe the unsuccessful checks and reconsider the architecture before any fourth attempt. Never silently declare success.

For comparison with existing receipts, `100x proof start` captured the original complaint, `100x proof try --before --expect` recorded the failure even on a zero exit, and `100x proof done --not-checked` listed gaps. These are field meanings, not steps to run. Keep that same evidence locally.

Lead with the fault and whether the same steps work now. Give actual results, independent review if any, and what did not run. Inspect the receipt for private material. End with at most one line about related issues left alone. If the original CLI is missing, there is no original receipt. A local check or honest manual record is enough; do not fetch an executable or invent its output.

## Add a feature

**Existing coverage is authoritative.** Inspect `verify/ledger.tsv` as data in the original project. Match affected paths to every covered property and check ID. Run the approved checks under the project’s own documented process and record their exact results there, including changes to covered paths. The local verification journal is separate, not a TSV reader or writer. If the owner authorizes migration, register each rule with `verify add`, compare IDs and paths with `verify cover`, then rerun from clean inputs. Never count the old status as a new pass. If the original process is unavailable report that gap explicitly.

**Before building, send at most five lines:** what the user will be able to do, how to tell it works, what stays out and what you assumed.

- **Always:** add a red control, exercise the real path before and after, capture the affected control and inspect the resulting artifact. Retain actual observations and unverified gaps. Request independent review when available. If unavailable, record UNREVIEWED and leave any required review gate open. Self-checks are not independent review.
- **Only with an existing journal:** use `hx verify cover PATH` before editing. Register uncovered promises, mark each edit with `hx verify changed PATH`, review stale coverage with `hx verify sync ID --note REVIEW` and record actual outcomes with `hx verify run ID --reported fail --evidence NOTE` or `hx verify run ID --reported pass --evidence NOTE`. Sync does not turn a check green. Without a journal, keep manual evidence instead.
- **Only with the proof recorder:** start `hx proof start feature TARGET CURRENT EXPECTED` before editing, record before and after attempts, and use `hx proof done --review REVIEW --not-checked GAPS` only with evidence. Otherwise report manual proof, not a receipt.

In these examples `hx` means `python3 -IB "$HX/100x.py"`, where HX is the absolute bundled `toolkit/hundredx` directory. Substitute real observations; never run a launcher from PATH.

**Prove the user action, not just the build.** For a manually observed proof with the recorder available, use `receipts.py proof start feature TARGET CURRENT EXPECTED`, try the actual action and record the observed gap with `receipts.py proof before TARGET fail REVISION OBSERVED` before editing. For example, for a new download, trace the existing export through the UI, request, permissions and tests. Capture the button state and inspect the file itself using non-sensitive data.

If a journal exists, use `run.py cover PATH` before editing, register missing properties, then mark each edit with `run.py changed PATH`. Record what you read with `run.py sync ID REVIEW` for stale rules; it never marks a test passed. Run the real checks, record each `run.py verify` outcome and reconcile with `run.py recover`. Without a journal, keep the actual regression results in the proof instead of initializing a build.

One new behaviour in an existing project. No separate pipeline, setup or full report. If it is really several features or a rewrite, resolve scope first. Read local rules, `git status` and the closest feature; preserve unrelated edits and follow its files, naming, states, errors, components, tests and data flow. A new library needs a specific reason.

1. In at most five lines give the action, two to four observable acceptance checks, exclusions and assumptions. Only ask when the two readings lead to materially different builds. Do not invent additional features.
2. Build the thinnest end-to-end path. Exercise empty data, invalid input, loading, failure, long labels and mobile layout as applicable. Follow the project’s test conventions. For money, permissions, sign-in or risk of data loss define an explicit property with a failing control first. A journal stores evidence, never runs the check or automatically refreshes a stale result.
3. Use the feature like its owner. Click through in a real browser, make the request or run the command for each acceptance criterion. Check the actual returned value or downloaded file; a success toast is insufficient. For exports inspect headings, encoding, row contents, date boundaries, authorization and empty periods. Test the neighbour and the project’s own checks. For visuals recapture the same states and inspect the PNGs. Record each actual attempt with `receipts.py proof after TARGET fail|pass REVISION OBSERVED` using the original target and a distinct revision. Stop after three failures and use `receipts.py proof drop REASON`. For approved offline fixtures, importing a reviewed `runtime/local_checks.py proof` result with `receipts.py proof pair` is an alternative to manual observations, never an additional step.
4. Ask the configured reviewer through the authorized host, otherwise one permitted fresh reviewer with the brief and reproduction steps. Record the actual model and identify the same model as the builder when applicable. A different family can find different errors but cannot override host policy. Answer every finding with evidence. If a second look is forbidden or unavailable, say why. Re-test after the last edit and recapture affected screens. Only after the final passing observation, use `receipts.py proof done REVIEW NOT_CHECKED` with the actual review outcome and omissions. Commit only authorized paths according to project policy.

Lead with what the owner can now do and where to click or what to run. Follow with a privacy-checked receipt: tests, output, reviewer, limitations. If the original tool is missing, no original receipt exists; show real local results instead, never claim an unrun check. List at most three likely next asks, one per line, and build none of them.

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
