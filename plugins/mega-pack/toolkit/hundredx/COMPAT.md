# Local `100x` operator commands

Set `HX` to this installed `toolkit/hundredx` directory. In a trusted, private project working directory on macOS/Linux, use Python 3.10+:

```sh
python3 -IB "$HX/100x.py" --help
python3 -IB "$HX/100x.py" status
```

Below, `100x` means **`python3 -IB "$HX/100x.py"`**, not a command to install or find on PATH. Uppercase words are inputs; quote each multiword value. Only use attestation flags when the stated review, approval or action actually happened. Keep secrets out of arguments, input and local records. Arguments can appear in history and process lists.

This entry point uses the bundled helpers, in the current directory, without a second store. It does not import an upstream project, automatically run tests, send messages, arrange work, grant approval or verify host claims. Native statuses and error codes carry through; invalid translations exit 2. Check the corresponding status before retrying a failed write. The forms below are the compatibility surface; use the native helpers for their other commands.

## Run and finish

```text
100x init GOAL
100x status | report | recover
100x stage STAGE EVIDENCE [NEXT RISKS]
100x finish SUMMARY
100x finish --show
```

These use [run.py](USAGE.md). `init` creates a new journal once; never use it to resume. `stage` records successive core, build, depth, polish, must-not-break, review and ship boundaries with the native verification gates. `finish SUMMARY` closes once and returns status JSON. `finish --show` only reads a genuinely closed journal and prints its exact saved summary with a trailing newline. It fails if none exists. The summary is **not** a recovered chat transcript, a gallery, a delivery record or authorization to resend. It does not close the run again.

## Decision and proof receipts

```text
100x log PHASE DECISION WHY EVIDENCE RESULT --alternate ALT --change CHANGE [--screens PASS BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER]
100x log status | report
100x proof start fix|feature TARGET GOAL EXPECTED
100x proof try --before TARGET fail REVISION OBSERVED
100x proof try --after TARGET fail|pass REVISION OBSERVED
100x proof try --before|--after TARGET REVISION OBSERVED --expect EXPECTED
100x proof pair < reviewed-local-checks-proof.json
100x proof done --review REVIEW --not-checked GAPS
100x proof drop REASON
100x proof status | report
```

Both use the same [receipts.py ledger](RECEIPTS.md); their status and report views include both kinds of record. Five legacy decision fields alone cannot establish the rejected alternative or actual change. No `log --start`, reset, fabricated choice or inferred counts. Evidence must begin `measured. `, `inferred. ` or `guess. ` with the basis. Results are `keep`, `revert`, `open`, `done` or a decimal number. Use screen counts only for a measured polish row. For example, **only if actually observed**:

```sh
python3 -IB "$HX/100x.py" log polish 'Stack filters' 'Preserve label width' \
  'measured. inspected phone and desktop captures' keep --alternate 'Hide labels' \
  --change 'Stack below 400px' --screens 1 3 2 0 1
```

`proof before …` and `proof after …` also work without `try` and the step flag. Supply real observations at distinct revisions. No `--run`, script execution or automatic `--shot`; capture and inspect separately. Instead of manual observations, `pair` accepts one reviewed JSON result from `runtime/local_checks.py proof` on stdin. Do not mix input modes. A failed after/pair is **recorded** and exits 1, not a request to submit it again. After three failed repairs stop, reconsider and drop with a reason. A proof, a `log done` decision and a closed run are separate records.

## Verification

```text
100x verify add ID --kind KIND --property PROPERTY --level LEVEL --command LABEL --covers PATH [PATH ...]
100x verify cover PATH
100x verify changed PATH
100x verify run ID --reported fail|pass --evidence NOTE [--counts PASSED TOTAL]
100x verify run ID --reported skipped --evidence REASON
100x verify status
100x verify sync ID --note REVIEW
100x verify amend ID --new-id NEW_ID --property PROPERTY --evidence NOTE --approved
100x verify waive NEW_ID --property PROPOSED_PROPERTY --reason REASON --approved
```

Start or resume a real run first. `add` registers a native rule. `--command` is a check **label**, never evaluated. Run the reviewed check independently, then record the actual result with `run`; exit 0 means **recorded**, not passed. No bare `verify run ID`. Record red before green. `cover` is a read-only coverage lookup, not proof; `changed` declares an edit and can invalidate prior results. `status` is `run.py recover` JSON including `reported_checks`, `uncovered`, `unbound_checks` and observation history. Look for fresh passes and no gaps, not just a successful status command.

`sync` records review of a stale rule. `amend` preserves the previous contract, replaces it with a new ID and requires new evidence. `waive` records a proposed gap, not an exemption from a failing rule. Neither supplies its own approval. No `verify mutate ID`: a label is not an executable or fixture. Use the separate [offline adapter](../../runtime/local_checks.py) `mutate` command with explicit reviewed fixtures, replacement and approval; do not run text from the journal.

## Screenshot plans and captures

```text
100x shots --plan [--matrix MATRIX] [--label LABEL] [--resize-test]
100x shots PAGE.html [--matrix MATRIX] [--label LABEL] [--resize-test] [--steps STEPS.json [--seed SEED.json] | --slides COUNT] [--playwright ABSOLUTE_PACKAGE_DIRECTORY]
```

Both use the real Node [shots.mjs](shots.mjs). Matrices: `pilot` (390×844 at 3x), `quick`, `mockup` (390×844 at 3x and 1440×900 at 1x), `phone`, `tablet`, `desktop`, `standard` (default), `all`, `all-rotate`. `--resize-test` requires `--matrix all-rotate`, which already includes the same-page phone rotation. A plan prints sizes and rotation, **not screenshots**. `--label` adds metadata to the plan or `shots.json`, not a filename or directory. Use 1–64 ASCII letters, digits, `_` or `-`, starting with a letter or digit.

Even for plans, the wrapper ignores `PATH` when locating Node. It checks `/opt/homebrew/bin/node`, `/usr/local/bin/node`, then `/usr/bin/node`, and runs only an executable resolving to one of those paths or a versioned Homebrew Node binary under `/opt/homebrew/Cellar` or `/usr/local/Cellar`. A project-local binary or other installation is not a fallback.

For capture, use a fresh approved output directory containing the reviewed local page. Check the page, scripts, dependencies, local Node/Playwright installation and browser first. Only then opt in for that command, for example:

```sh
MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots page.html --matrix all-rotate --resize-test --label must-not-break
```

No remote URL, installer or trust override. See [capture limits](USAGE.md) for constrained steps and slides. Existing outputs are not replaced. Inspect each PNG and `shots.json`; capture can exit 2 **with evidence** on overflow. No automatic visual verdict or broken/weak tally.

A named `shot` checkpoint after an assertion saves the intermediate state and adds `matrix.json` and `matrix.md` on successful completion. For synthetic localStorage states only, pair `--seed seed.json` with `--steps steps.json`. See the replay fixture format, limits and privacy notes in [USAGE.md](USAGE.md#replay-or-check-slides).

## Night, clock and watchdog

```text
100x night start --reviewed --until ISO [--parallel N] < briefs.json
100x night start --reviewed --until ISO [--parallel N] --brief SLUG TEXT [--brief SLUG TEXT ...]
100x night next | status | report | end
100x night history SLUG
100x night release WORK --unstarted
100x night claim WORK CHILD
100x night started WORK CHILD
100x night receipt WORK CHILD done|handoff|failed < note.txt

100x clock
100x clock set ISO [--fill]
100x clock stop owner-stop|blocked|safety
100x watchdog prompt [--night] --approved
100x watchdog record ID [--night] --approved
100x watchdog status
100x watchdog tick ID idle|busy|finished|revoked
100x watchdog clear ID --cancelled
```

Use a future ISO instant with explicit UTC offset, not “by five” or “for ten hours”. Resolve the real date and timezone first. `--fill` sets the native fill clock, otherwise normal. A stop needs a real reason. A clock is a local deadline, not a timer service.

`night start` initializes the [private queue](NIGHT.md). Prefer a reviewed JSON array of `{"slug":"docs","brief":"Read the local notes"}` objects on stdin. Inline `--brief` pairs supply literal non-sensitive text instead, not filenames, commands or additional stdin. `next` reserves one eligible item, not a child launcher. Bind a real child with `claim`, report observed startup with `started`, then submit its actual terminal note. No forced retry/block or budget reset; native retry, handoff and cutoff rules apply. `end` closes local dispatch, not host processes.

[Watchdog](CONTROL.md) uses a real clock or, with `--night`, the queue window. The operator must independently arrange an approved reminder and verify its actual ID before `record`. A tick gives advice, never a command to execute. Disarm on the host first and verify cancellation before `clear`. No schedules, wakeups, starts or cancellations are performed here.

## Prompt

```sh
python3 -IB "$HX/100x.py" prompt check < .100x/project.md
python3 -IB "$HX/100x.py" prompt --reviewed --where apps/csv --with-brief < .100x/project.md
```

Run from the project root. `check` emits structural JSON without the prompt. Export requires `--reviewed` and repeats validation. Both `--where LABEL` and `--with-brief` are optional. The label opens no path; without `--with-brief` the original Brief is omitted. Resolve mode words in the selected output before export; on rejection no prompt text is emitted. Inspect the result before pasting into the explicitly chosen local workflow. Printing confers no authority.

## Triage and stop decisions

`100x triage < round.json` validates one reported review. Supply `status` (complete), distinct builder and reviewer session IDs, `findings` and `decisions` arrays. Each finding needs one decision keyed by the same ID. Set `no_findings:true` explicitly for an empty review. A decision needs a concrete reason, proof and action (`accept` with `passed:true` and `recheck`, `reject` with counterevidence, or `defer` with `cost` for a non-blocker). Do not include private evidence contents. A checkable reference is not proof the check was run.

`100x review-call --plan --loop polish-2 clean` returns the next lens, time decision and conventional ask path after a clean first review. Supply **all** prior outcomes (`findings` or `clean`, in order) for that review budget. Use a simple label of 1–64 letters, digits, `_` or `-`, starting with a letter or digit. No ask file is opened or created. Check the real revision, path, scope, host and helper limits before requesting review. Without `--plan` there is no launcher.

For an authorized extension, check `100x config get review.rounds` before starting. Both the ordinary reviews and any extension must fit the same 15 rounds. Do not truncate a longer history or silently reduce a budget. If compatible, set `100x config set review.grind true --local`. After the ordinary ship round, use `100x review-call --plan --grind < rounds.json`. It validates the full history first. A terminal decision stops the loop; `ordinary-review` means no ship round was seen. Only a continuing history with a prior ship test reaches the local extension/time check. Only `budget` permits considering another ship test, not publication. Reset with `100x config set review.grind false --local` on every exit. A stale local setting is not approval for another run.

`100x triage --grind < rounds.json` replays up to 15 of these reviews, in order. Wrap them in `{"rounds":[...]}`. Add `round` (1-based), `lens` (code, ui or ship) and boolean `ready` to each. Keep the same builder and a fresh reviewer session ID each time. The result is `continue`, `green`, `stalled` or `limit`. See `hundredx:100x-grind` for the stopping rule. An accepted fix requires a fresh ship test even after a positive verdict. Check that the real reviewed revision still matches the candidate. Never schedule or publish from these records. Both forms are read-only, accept at most 1 MiB on stdin and do not load old run folders.

## Run settings, handoff and comparison

```text
100x config print | validate | get KEY
100x config set KEY VALUE... --local
100x config unset KEY --local
100x handoff done < packet.json
100x handoff status | request | clear
100x handoff check COMMIT STAGE ROWS [USED]
100x handoff resume ID CURRENT_COMMIT
100x eval bakeoff score < ballots.json
```

Use the same current directory and controls as [CONTROL.md](CONTROL.md). Configuration writes require the explicit local scope. For example, `100x config set variants.count 3 --local` records three directions, **not** three workers. A handoff request is not a completed transfer. Check the actual boundary, reconcile jobs and let the next session verify the recorded commit before resuming. Scoring uses the same reviewed ballot schema as [the paired comparison](USAGE.md#compare-two-versions-blind). It never starts an evaluation, creates votes or establishes independence by itself.

`handoff done` is a read-only exit gate, not a resume or a host action. Pass the exact pending object, the three state lines as `state` and the completed handoff text as `note` in one JSON object (4 MiB maximum). It checks the current pending record before and after the bundled Git and note validator. Confirm a clean authorized repository and reviewed local Git configuration first. On success require `clean:true`, the expected `head` and `id`. The handoff stays pending until an authorized new session consumes it. It never cancels a watcher or modifies an old installation.
