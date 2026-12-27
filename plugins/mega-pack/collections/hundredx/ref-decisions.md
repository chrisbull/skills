<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# The decisions log

## The decisions log

`.100x/decisions.tsv` is the owner's window into the run: one append-only, tab-separated row per decision, written by `100x log`. Columns: ts (tool-added), phase (`start`, `frame`, `core`, `pivot`, `build`, `depth`, `polish`, `round`, `must-not-break`, `review`, `ship`, `ops`, `resume`, `cut`, `done`), decision, why, evidence (prefix `measured.`, `inferred.` or `guess.`), result (`keep`, `revert`, `open`, `done` or a number).

Run `100x log <phase> "<decision>" "<why>" "<evidence>" "<result>"`. Missing evidence is stored as `guess, no evidence yet`; supply real evidence when you have it. `100x log --tail 10` shows the latest rows.

Write a row when someone could reasonably have chosen differently: a brief reading, a taste fork, a pivot, a cut, a rejected finding, a deferral, a skipped stage, or a failure and your response. Routine edits belong in git.

Strong: `review | Rejected F4, "pause button too small" | The button is 48 px at every phone size | measured. shots pass-3 phone-se, tapTargets 0 weak | keep`

The log ends with a `done` row after `100x finish` succeeds; otherwise the run did not end cleanly.
