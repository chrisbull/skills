# Fault isolation

## A passing local build and a failing clean build

Compare the input revision, lockfile, toolchain, filesystem case rules, generation target and working directory. Record the first artifact whose expected path or contents differ. If the generator emits `views/Table` and a renamed caller requests `views/table`, a permissive filesystem can hide the mismatch. Check tracked spelling and the generator contract. Fix the producer configuration or import, not the ephemeral output. A fresh run without cached outputs is a verification step, not a diagnosis.

## Shared code changes

Suppose a report shows an empty string for both `false` and missing answers. Tabulate missing, false and true through the report and through the settings page that shares the display helper. If settings deliberately suppresses false, the two contracts differ: introduce explicit formatting at the report boundary. If both promise literal values, correct the common helper and test both. Search for parallel formatters that encode the same mistake.

After an unsuccessful patch, remove only your failed change, note which prediction failed and narrow the input further. If you cannot reproduce, hand back a bounded observation plan rather than a speculative rewrite.

## Reset after a disproved hypothesis

Trace the bad value upstream from the symptom across each boundary: what arrived, what was expected, where it was produced and what a working sibling received. Locate the earliest divergence rather than compensating at the last consumer. State one hypothesis and the observation that would rule it out. If the observation disagrees, revert only your probe, preserve the result and form a new hypothesis. Do not stack patches on an unproven explanation. After three unsuccessful fixes, stop and revisit the ownership or architecture with the evidence instead of proposing a fourth variation.

Use red, green, refactor on the confirmed defect. A broken import, missing fixture or setup exception is a wrong red; repair the harness until the intended behavioral assertion fails. Make that test pass with a minimal change. Refactor only while the focused and neighboring checks remain green.

Local comparison points (names only, not dependencies): incremental-implementation, debugging-and-error-recovery, systematic-debugging.
