# Behavior and evidence

## Drive a behavior change with a discriminating test

Start with a failure someone could notice: `given <state>, when <public operation>, expect <result and preserved invariant>; a plausible wrong implementation would <specific break>`. Choose the cheapest layer that includes the mechanism. For plan-only or read-only requests describe the cycle without writing or running mutating checks.

1. Order every bug fix as: observed failure on the old behavior, focused rerun after the fix, then the broader suite. **Make the wrong behavior visible.** Derive expected values from the contract or a hand-worked example, not from the function under test. Use a named case per behavior. Pair a boundary with its neighbor and include the recovery path when relevant. A threshold of 4 for a free item calls for `assert price(3) == 6` and `assert price(4) == 6` if each item costs 2 and the fourth is free. Changing `>=` to `>` should break the second assertion. A source-text match cannot prove the price is right.
2. **Observe the intended failure on the old behavior.** Run the named test and read the actual assertion. An import error, missing setup, zero tests or a failure unrelated to the contract isn't the signal. A surprise pass means check the fixture, selected target, stub or premise. If implementation came first, safely separate your own unverified edits and test the unchanged baseline in isolation; never discard someone else's changes. If impossible, disclose the missing evidence rather than claim test-first work.
3. **Make the smallest general correction.** Exercise the same public path and rerun the identical check before broadening. Fix code rather than weakening the assertion; revisit expectations only with independent evidence the contract was wrong. Check neighboring cases, that output is clean with no errors or warnings, and the project suite. Keep a rename or cleanup in its own change, with characterization tests green before and after; clean up names or duplication only while the behavior stays green. Keep the regression alongside the change.
4. **Challenge detection.** Ask which reasonable defect would escape. Where safe, try a reversible wrong variant in isolation, observe the named failure and restore before the final run. A surviving variant needs a sharper assertion or an explanation of equivalent behavior. Don't add tests whose only signal is a chosen internal arrangement changing.

Test your code's behavior, not the framework's or library's. A fake should mirror the real response's full structure, not only the field under test. Stop and recheck if you hear yourself say "tests after achieve the same purpose", "I already tested it by hand" or "just this once".

**When tests are difficult:** keep real policy and state transitions. Replace only costly, nondeterministic or external boundaries with faithful fakes, including meaningful error fields and side effects. Verify resulting state, not a stub's prearranged answer. Check interactions only when arguments, count or order are the public promise. Too much mocking usually indicates a missing seam. Keep cleanup in fixtures, not production APIs. For generated output test the generator or effective behavior. Don't exempt configuration or prototypes from project gates. For a pure refactor characterize existing behavior and keep it passing before and after; separate any intentional change.

## Verify the exact claim on the current result

Before marking work complete, committing, requesting integration or passing a result onward, write the claim and identify evidence that could contradict it. A process gate may require more than a green test. Never exceed report-only limits to obtain proof: label the missing check instead.

| Claim | Evidence required | Insufficient shortcut |
|---|---|---|
| Regression fixed | Same input exposed the old defect and now passes at the right boundary | A new test that never failed |
| Suite clean | Intended targets selected, run finished, exit status, pass/fail/skip counts and unexpected diagnostics checked | Green filtered run, empty selection, or success of a log filter |
| Build usable | Required target built at current revision and expected artifact inspected or exercised | Type check, lint or previous build |
| User outcome works | Each criterion mapped to an observed result, including required failure or recovery paths and UI checks | A screenshot of the initial state |
| Integrated or delivered | Verified actual destination revision or receipt and required checks there | A worker report, local commit or accepted request |

Re-run the relevant full commands on the current snapshot after the last material edit or merge. Confirm working root, version, environment, configuration and inputs. Read the producer's exit code and complete result, not just the last log line. Investigate retries, skipped cases, unexpected warnings, truncation and missing dependencies. If output is incomplete, get the actual summary and failures before using it. Distinguish pre-existing failures from new ones without calling either green. Inspect delegated changes and verify independently at integration.

**Handoff:** `Claim | revision plus local edits | command or observation | expected vs actual including counts and status | scope not covered | next action`. Example: “Lint passed. The regression filter matched nothing; fix unverified. List the collected cases, rerun the intended one and wait for the build.” Never upgrade a pending, stale, blocked or indirect signal to success.
