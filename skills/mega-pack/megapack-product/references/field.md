# Experiment design

## An import that quietly guesses

A date such as `03/04` is ambiguous without locale. Show an example conversion and require a format choice before committing uncertain rows. Keep the original input available for correction. Accept a single valid format without unnecessary friction; reject impossible dates with row-level recovery. Leave a general spreadsheet editor out of scope.

Measure eligible import attempts with at least one ambiguous value that complete correctly within a defined window. Decide how retries are grouped; count one logical import, not each click. Watch incorrect dates discovered later as a guardrail. A faster flow that silently guesses wrong fails.

## Avoid an attribution trap

If 10 of 50 new users complete setup and 25 see an error, completion is 20%. The overlap of successful and errored users is unknown. Link events at the user and attempt level, check event loss and inspect retry outcomes. Compare a small fix against a concurrent equivalent cohort when safe; do not deliberately preserve known harmful behavior for a trial. For staged observations, label remaining differences in mix or timing.

Local comparison points (names only, not dependencies): idea-refine, to-spec, onboarding-ux, office-hours.
