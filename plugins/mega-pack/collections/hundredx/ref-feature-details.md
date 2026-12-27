<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Feature mode details

## Feature mode details

**Ask one question before coding only if two plausible readings would produce different features.** Otherwise follow the closest existing feature from entry to saved result. Use its files, names, states, tests and error messages as the pattern. For example, when adding export beside an existing download, follow the same permissions and error handling, then test the exported contents rather than just the button. A missing authorization is still a stop, not a design choice.

### Build one change in the project’s style

1. Read the project rules, `git status` and the diffs. Preserve pre-existing edits; status does not identify their author. Do not start a separate project or full run. Put material choices in the reply.
2. Define what the owner can do, where, and what would prove it. From a fresh private working directory call the bundled `toolkit/hundredx/receipts.py` with `python3 -IB` and its absolute path. Use `receipts.py proof start feature TARGET CURRENT EXPECTED`. Try the new acceptance check on the old revision. Record `receipts.py proof before TARGET fail REVISION OBSERVED` only for the real gap, not a broken test setup.
3. Reuse the project’s components, colours and way to fetch and save. Give a one-line reason for any new library. Handle empty, invalid, slow and failed states, long names, narrow screens and recovery. Test permissions as well as the happy path.
4. Follow the project’s testing habit. If a journal exists, check `run.py cover PATH` before editing. Use `run.py changed PATH` after edits, inspect `run.py recover`, then `run.py sync ID REVIEW` for each stale rule. Run the real checks before recording `run.py verify` results. Sync alone is not a pass.
5. Exercise the action as the owner will. A short browser script that clicks through and exits 1 on a missing result is a good check. Inspect screenshots yourself. For a download inspect the returned file too. Report a blocked interaction instead of claiming a visual pass.

### Get a second look, not a second claim

Give an authorized reviewer the request, revision and reproduction steps, not the builder’s conclusions. Respect any required judge. For this feature workflow the same model with fresh eyes counts: start from a clean authorized session and report “same model as the builder”. Prefer a model from another vendor when allowed: its different blind spots may catch more mistakes. This is not guaranteed, permission to send code elsewhere or a substitute for a stricter independent-review requirement. A reread in the builder’s own chat is self-review.

The original `100x proof review` prepared the request; its close recorded `--judge "<model>"` or `--no-review "<why>"`. No original program is required. Use the host’s actual review record. If a second look is unavailable or forbidden, say nobody else looked and why. Do not turn a request into a completed review.

Resolve findings, rerun the original checks and retake affected pictures after the last edit. Record each actual outcome once with `receipts.py proof after TARGET fail|pass REVISION OBSERVED`, keeping the target fixed and revisions distinct. For approved offline fixtures, `runtime/local_checks.py proof` and `receipts.py proof pair` are an alternative to manual observations, never an addition to them. See `toolkit/hundredx/RECEIPTS.md`. Only a final pass permits `receipts.py proof done REVIEW NOT_CHECKED`; this records the real review status and gaps, not a release authorization. Follow the owner’s delivery rules.

### Reply

Lead with what the owner can do now and where to click or what to run. If it still fails, name the blocker instead. Read the receipt before sharing it: the original exposed the last line of each command’s output. Keep private content out. Include the checked receipt exactly as printed if safe. If it contains sensitive material, withhold it and label a separate safe summary; do not present an edited receipt as verbatim. Give the actual check, result, reviewer and unchecked areas. If no receipt exists, say so. End with at most three likely next requests, one line each. Build none of them.
