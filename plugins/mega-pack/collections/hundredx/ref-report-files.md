<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Run report files

## Run report files: REPORT.html and REPORT.md

Repeat the complete `Look first.` line verbatim: it identifies what would stop a stranger. Open the report file only if the owner asks why; otherwise use the summary and never infer readiness from the lack of recorded failures.

Each project's `.100x` folder holds `REPORT.html` and `REPORT.md`. Both are the full trail of a run: the last decisions and each feature with its cut hints. Open one when the owner asks why.

Both start with a `Look first.` line, in red on the page, when something would stop a stranger: a failed check, a broken screen size, no judge, or a judge who said not ready to ship. A judge's no is followed by `Why not ready to ship.` and the same reasons.

When the owner asks why, quote the actual lines, then explain their triggers: `Look first.` identifies what would stop a stranger; `Why not ready to ship.` records a judge’s explicit negative verdict even when all checks passed. Preserve the exact reasons. If the text was not supplied and the report is inaccessible, request it rather than inventing the lines.

### Empty and in-progress reports

An empty ranking is a result. Say so, then run `100x registry list --all` to look for older runs before concluding nothing finished. "N older runs never finished" is a count of runs outside the window, and `--all` lists them. A report with no finished run and a run in progress is not empty, so do not say nothing happened.

### Mockups in the gallery

No judge looks at a mockup, not in loops and not at the end. The owner does, in the morning gallery.
