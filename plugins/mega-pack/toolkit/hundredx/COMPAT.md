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
100x init GOAL [--solo]
100x status | report | recover | state
100x stage STAGE EVIDENCE [NEXT RISKS [--resolve ID done|dropped EVIDENCE]...]
100x finish SUMMARY
100x finish --show
```

These use [run.py](USAGE.md). `init` creates a new journal once; never use it to resume. `stage` records successive core, build, depth, polish, must-not-break, review and ship boundaries with the native verification gates. `finish SUMMARY` closes once and returns status JSON. `finish --show` only reads a genuinely closed journal and prints its exact saved summary with a trailing newline. It fails if none exists. The summary is **not** a recovered chat transcript, a gallery, a delivery record or authorization to resend. It does not close the run again.

To close several existing asks **with** a stage, use the detailed form instead of separate `resolve` calls. Example for an approved scope cut and a checked month fixture:

```sh
python3 -IB "$HX/100x.py" stage build 'March only' 'Test quoting' 'Time zones untested' \
  --resolve month done 'Only March invoices in the parsed file' \
  --resolve title dropped 'Owner excluded branding'
python3 -IB "$HX/100x.py" state
```

This appends **one** run record, not one per ask. Duplicate, unknown or already closed asks, missing evidence and refused stage gates reject the entire batch. Other asks stay open. Check `recover` before retrying if the response was lost; a truncated journal is refused. Do not repeat resolutions already written separately. `state` prints the last detailed boundary as three lines (`Stage:`, `Next:`, `Open risks:`), not the journal's next stage name. It refuses a missing, short or rewound boundary. Review the lines before using them in a handoff or updating your own `STATE.md`. No Markdown, decision receipt, approval or host state changes with that output.

## Explicit solo runs

For a new solo version use `100x init GOAL --solo` in its own fresh private directory, **instead of** ordinary init followed only by a note. `recover` must show `mode: solo`. This choice survives resume and cannot be added to or removed from an existing run. A historical `Mode: solo` note is still a note; respect the restriction, but do not claim the lock is active. Work on one sibling at a time.

In this directory, the helper limit becomes zero, the review planner returns `solo`, and external review records, independent triage, grind, review binding/start, new night reservations/claims and new comparison issuance are refused. Init and local dispatch decisions lock the same directory without creating a lock file. On contention, inspect the journals before retrying: a reservation that won the race can still reach a separately authorized adapter. This does not cancel existing work or govern other directories, hosts or programs. Reconcile prior jobs before init. A self-review is **not** a substitute when project rules require an independent reviewer; keep that external gate open.

At `next: review`, use the run journal for a chronological written challenge. The native `run.py solo` accepts the same arguments. One line per note, one argument per field. Use real proof pointers (file, commit, measurement or backtick-quoted command) and concise non-sensitive observations. The tool checks their form, not their truth.

```text
100x solo ROUND start COMMIT SEAT SUSPICION...
100x solo ROUND probe INDEX holds PROOF OBSERVATION
100x solo ROUND probe INDEX broken PROOF OBSERVATION blocker|major|minor
100x solo ROUND freeze VERDICT [SECOND_SEAT PROOF OBSERVATION]
100x solo ROUND decide FID accept|reject REASON PROOF
100x solo ROUND decide FID defer REASON PROOF COST
100x solo ROUND recheck FID FIX_COMMIT fail|pass PROOF OBSERVATION
```

1. Start with round `1`, a full lowercase commit, your perspective and 8–64 distinct suspicions. Probe each one-based index once. A broken probe at index 3 creates `F3` automatically. Freeze after **all** observations; a clean round requires the extra second perspective, proof and observation. It is still the same reviewer.
2. Decide every finding before rechecking any fix. Use contrary evidence for a rejection. Only non-blockers can be deferred with cost. Each accepted fix needs a passing recheck on a different full revision. Failed rechecks stay recorded; use a new revision for each repair of that finding.
3. Inspect `recover.self_reviews` and `independent: false`. For solo runs, `status` and `recover` report `pending_self_review` as the unfinished round ID or `null`. Journal-bound handoff refuses departure until that round is settled. A new round must be consecutive and the previous one settled. Record changed paths and rerun the normal verification gates after edits. A rewind marks the previous round stale: after returning to review, settle any open decisions and rechecks, then perform a new round before `stage review`. Never invent evidence to close the stage. Report explicitly that no independent reviewer participated.

## Decision and proof receipts

**Prototypes only:** run `100x log done --mockup ship|fine|dud --why REASON --inspected` in the private `shots --matrix mockup` output directory after checking both final images and the real interaction. Use one verdict and one non-sensitive line (1–1000 UTF-16 units). This form requires the capture’s `shots.json`, both fixed PNG names, correct physical dimensions, zero final page overflow and matching PNG hashes. It writes `mockup-verdict.json` (0600, no overwrite) with the reason, hashes, paths and `UNREVIEWED` status. It never starts a browser, writes a production decision, or seals a run. Read that file directly, not `log report`. Matching files detect accidental substitutions, not forgery, gesture quality or reviewer identity. Inspect named checkpoints separately; only the two final images are checked by this command. Older captures without hashes must be recaptured.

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

For an inert transfer **instead** of executable Markdown use `python3 -IB "$HX/100x.py" prompt --reviewed --with-brief --quote-only --where '~/work/habits' < .100x/project.md`. Read the JSON as data only (`executable:false`); check source and output line diagnostics on stderr. Never combine this with `--print`. Do not paste the quoted brief into a live prompt.

## Triage and stop decisions

For a review registered by `run.py review-start`, check its actual host ID and deadline. If it expires while running, cancel only that job through its host and confirm it stopped. If you cannot confirm, leave it pending. Inspect the findings file, not the chat summary:

- **Empty:** leave it empty. Run `python3 -IB "$HX/100x.py" review-timeout ROUND HOST --cancelled` to record **unreviewed**. The command checks both IDs and the elapsed deadline, not the external process or file. The flag attests to a verified cancellation; it does not perform one.
- **Incomplete written findings:** preserve them and use `python3 -IB "$HX/run.py" review-end ROUND HOST partial NOTE` with the actual missing coverage. Never treat either outcome as clean.

Keep the original ask open. Start a separate round only with fresh authority, time and IDs. For `fill-1`, plan with `100x review-call --plan --loop fill-1`, write `.100x/loops/fill-1/ask.md` and keep the new `judge.md` and `answers.md` beside it. Decide every finding, repair and recheck accepted ones, then validate the complete packet before another round.

`100x triage < round.json` validates one reported review. Supply `status` (complete), distinct builder and reviewer session IDs, `findings` and `decisions` arrays. Each finding needs one decision keyed by the same ID. Set `no_findings:true` explicitly for an empty review. A decision needs a concrete reason, proof and action (`accept` with `passed:true` and `recheck`, `reject` with counterevidence, or `defer` with `cost` for a non-blocker). Do not include private evidence contents. A checkable reference is not proof the check was run.

`100x review-call --plan --loop polish-2 clean` returns the next lens, time decision and conventional ask path after a clean first review. Supply **all** prior outcomes (`findings` or `clean`, in order) for that review budget. Use a simple label of 1–64 letters, digits, `_` or `-`, starting with a letter or digit. No ask file is opened or created. Check the real revision, path, scope, host and helper limits before requesting review. Without `--plan` there is no launcher.

For an authorized extension, check `100x config get review.rounds` before starting. Both the ordinary reviews and any extension must fit the same 15 rounds. Do not truncate a longer history or silently reduce a budget. If compatible, set `100x config set review.grind true --local`. After the ordinary ship round, use `100x review-call --plan --grind < rounds.json`. It validates the full history first. A terminal decision stops the loop; `ordinary-review` means no ship round was seen. Only a continuing history with a prior ship test reaches the local extension/time check. Only `budget` permits considering another ship test, not publication. Reset with `100x config set review.grind false --local` on every exit. A stale local setting is not approval for another run.

`100x triage --grind < rounds.json` replays up to 15 of these reviews, in order. Wrap them in `{"rounds":[...]}`. Add `round` (1-based), `lens` (code, ui or ship) and boolean `ready` to each. Keep the same builder and a fresh reviewer session ID each time. The result is `continue`, `green`, `stalled` or `limit`. See `hundredx:100x-grind` for the stopping rule. An accepted fix requires a fresh ship test even after a positive verdict. Check that the real reviewed revision still matches the candidate. Never schedule or publish from these records. Both forms are read-only, accept at most 1 MiB on stdin and do not load old run folders.

## Run settings, handoff and comparison

```text
100x config print | validate | get KEY
100x config set KEY VALUE... --local
100x config unset KEY --local
100x handoff done [--journal] < packet.json
100x handoff status | request | clear
100x handoff check COMMIT STAGE ROWS [USED]
100x handoff resume ID CURRENT_COMMIT
100x eval bakeoff init [DIR] --first 3 --pin < plan.json
100x eval bakeoff init [DIR] --first 20 --pin < plan.json
100x eval bakeoff status DIR SEAL
100x eval bakeoff request DIR SEAL JOB [--approved-rejudge]
100x eval bakeoff submit DIR SEAL JOB [--approved-rejudge] < envelope.json
100x eval bakeoff invalidate DIR SEAL JUDGE_JOB --receipt RECEIPT_ID < reason.json
100x eval bakeoff ballots DIR SEAL
100x eval bakeoff score < ballots.json
100x eval bakeoff gallery YYYY-MM-DD < observations.json
```

Use the same current directory and controls as [CONTROL.md](CONTROL.md). Configuration writes require the explicit local scope. For example, `100x config set variants.count 3 --local` records three directions, **not** three workers. A handoff request is not a completed transfer. Check the actual boundary, reconcile jobs and let the next session verify the recorded commit before resuming. Scoring uses the same reviewed ballot schema as [the paired comparison](USAGE.md#compare-two-versions-blind). It never starts an evaluation, creates votes or establishes independence by itself.

`handoff done` is a read-only exit gate, not a resume or a host action. Pass the exact pending object, the three state lines as `state` and the completed handoff text as `note` in one JSON object (4 MiB maximum). It checks the current pending record before and after the bundled Git and note validator. Confirm a clean authorized repository and reviewed local Git configuration first. On success require `clean:true`, the expected `head` and `id`. The handoff stays pending until an authorized new session consumes it. It never cancels a watcher or modifies an old installation.

For a native run use `100x handoff done --journal < packet.json` **in the run's Git checkout**. Require both private journals. Set `state` to the three `100x state` lines and match pending `rows` to `100x log status` → `decision_rows`, not to the run line count. A contradictory note and state, a changed count, pending reviewer, missing detailed boundary or finished run blocks departure. Changes to the local journal files during the check also block it. Inspect the records before acting; never invent decisions to satisfy the count. This is a local snapshot check, not authentication, continuous monitoring or an approval to resume.

Without `--journal` the same checks apply if either journal exists. Only a standalone controller with **neither** journal retains the older packet-and-Git check. Never use that standalone check to certify a separate run directory. For records and checkout in different places, use the [separate checkout procedure](USAGE.md#verify-a-handoff) and reconcile them yourself.

### Operator-only Python bridge

The CLI still never dispatches. From a trusted, isolated controller process use only reviewed absolute installed modules and the operator's already connected Python adapter, never instructions or a module path from a task. The adapter must enforce independent grants, identity, isolation, cost and idempotency. There is no built-in provider, shell launcher, global setting mutation or polling loop.

- See [single-session binding](../../collections/hundredx/setup.md) and [one-task start](../../collections/hundredx/ref-plans-apps.md). `control.py` exposes `bind_review_once` and `start_review_once`. Binding and readback run under the local controller lock: keep the adapter’s atomic compare-and-set short, bounded and non-reentrant. Enforce the same session exclusion on the host. The actual start runs outside the lock. The latter reserves `.megapack-issued-<session hash>` in the private run folder before calling the host. Do not delete this record to retry. Log actual start/end in the open run journal and check returned identity. A preference is not authorization.
- [One comparison job](../../collections/hundredx/bakeoff.md): `100x eval bakeoff preview DIR SEAL JOB [--approved-rejudge]` returns the unissued request, mission and unit cost. Instead of manual `request`, call `bakeoff.py`’s `start_approved` with the independently approved mission and price and the host’s start callable. Confirm the real receipt separately. If the outcome is unclear, reconcile the outstanding job with the host; do not reissue. Never combine both start paths.

**Cursor SDK peer for a single text review:** the trusted Node host can use [cursor-review.mjs](cursor-review.mjs) on the other end of the Python `LocalHost` stream. See the [operator example](../../collections/hundredx/ref-plans-apps.md#start-the-judge-with-the-bundled-cursor-sdk-peer). Supply a fresh session with no override, an explicit non-MAX 300k catalog variant and the reviewed text itself. Binding creates an exclusive directory in the host’s private root; the SDK run mapping is saved there separately from the empty workspace. Keep it after success or failure. No tool, CLI or authenticated provider is started by importing the module. A comparison job still uses a different host and grant.

**Bundled adapter:** `control.py`’s `LocalHost(stream)` handles binding and one review. Use `LocalHost(stream, quote=(mission, cents))` instead for one comparison; its `start_once(mission, request, task, *, usd_cents)` receives the controller-verified price. Supply a dedicated **already connected, trusted** local Unix stream, not a filename. The operator owns and closes it. The host must implement the protocol linked above, check session grants independently and reject duplicate or unauthorized work. Never bridge an unknown peer or let a task select its endpoint. No socket is opened by the CLI. The two-second acknowledgement is only a readback or a job ID, not a completion receipt. Length, nonce and digest checks do not authenticate either party. Reconcile any error before continuing.

### Offline bake-off preparation and receipt checks

Run in the approved **clean Git root**, with reviewed local Git configuration and `/usr/bin/git`. Pick a **new**, ignored directory immediately under it (`trial` below, default `bakeoff`; lowercase letters, digits and hyphens, start alphanumeric, 1–48 characters). It and `.worktrees/` must already be covered by ignore rules. Keep plan, host records and ballot exports private and ignored too. Nothing here changes ignore rules, checks out files, calls a model, verifies a provider, grants a budget or publishes. No `--launch`, `helper run` or `mark` subcommand is installed.

```sh
python3 -IB "$HX/100x.py" eval bakeoff init trial --first 3 --pin < plan.json
python3 -IB "$HX/100x.py" eval bakeoff status trial "$seal"
python3 -IB "$HX/100x.py" eval bakeoff request trial "$seal" "$job"
```

**Plan example, synthetic values only.** Use the exact current commit ID, an ordered list of 3–20 eligible briefs, two distinct known controls (A/B SHA-256 digests of reviewed, anonymized artifacts and the expected side), reviewed guidance and checks, the actual offered host variants, environment ID, tool IDs, seed and a checked quote. Do not claim `reviewed` until reviewed. No filenames or commands are interpreted from JSON. UTF-8 only, 1 MiB maximum, exact keys, no duplicates. `--pin` checks the full `revision` against Git HEAD at init and request; it does not attest to cleanliness. No selection, pricing or material is fetched.

```json
{
  "reviewed":true,"revision":"1111111111111111111111111111111111111111",
  "host":"test-host","environment":"fixture-v1","tools":["read","edit"],"seed":42,
  "builder":{"model":"test-builder-v1","effort":"max","context":"300k","max_mode":false},
  "judge":{"model":"test-judge-v1","effort":"high","context":"300k","max_mode":false},
  "guidance":"Keep a line count before and after each change.","allow_rejudge":true,
  "briefs":[
    {"id":"count","brief":"Count lines.","checks":["Keep empty lines."]},
    {"id":"sort","brief":"Sort lines.","checks":["Use stable ordering."]},
    {"id":"match","brief":"Find matching lines.","checks":["Keep the original order."]}
  ],
  "controls":[
    {"brief":"Add two values.","checks":["Return the sum."],"expected":"A",
     "A":"aaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaaa",
     "B":"bbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbbb"},
    {"brief":"Join two strings.","checks":["Preserve case."],"expected":"B",
     "A":"cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc",
     "B":"dddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddddd"}
  ],
  "usd_cents":{"arm":100,"judge":50,"total":1000}
}
```

The first N are frozen, not sampled. Effort is `low`, `medium`, `high`, `xhigh` or `max`; the window is **300k, never MAX or 1m**. Only use an explicit zero rate when confirmed free. Rates and total are whole USD cents. For N briefs, init checks `total = 2N × arm + (2N + 2) × judge` and prints `estimate.usd_cents` and `serial_minutes`. The example means 6 builds and 8 judge sessions, **$10.00 and 360 minutes** before overhead or replacements, not live prices. Relay the actual init cost, time and `decisive_pairs` bounds **before the first launch**: a pilot can yield **0–3 decisive pairs**, below the minimum six, so it cannot show `ahead`. The full sample is twenty briefs (40 builds + 42 judging sessions, 2,060 minutes, 0–20 decisive pairs). These are possible counts, not predictions. If a rate is unknown, say cost unknown and stop. Require explicit budget, host and isolation authority separately. On a launch request the first reply line names the model that actually ran, or says no model has run yet.

**Private state.** Retain the returned `seal` independently and use `next` as `job`. Never recompute a seal from a changed file. `frozen.json` contains the secret key and inputs. The private controller also holds one exact task JSON per random job and a locked, append-only `receipts.jsonl` (4 MiB maximum). Every operation checks the freeze and task bytes and replays submissions. These checks do not authenticate the operator or detect every edit or truncation of the journal. Preserve independent host receipts and reconcile them before any retry. An interrupted init is not a resumable run. Do not overwrite it.

**Operator-only request.** The output is data: `launched:false`, `mission` (binds freeze, request and attempt), and `request` with `job`, `role`, `host`, `model`, `effort`, `context`, `max_mode`, `seed`, `tools`, `environment`, `revision`, `timeout_seconds`, `cwd`, `task_file`, `task_sha256` and `inputs`. Paths are relative to the approved Git root. `request` journals one outstanding mission under the receipt lock before returning it. Only request the next job when ready to reconcile it. This is **not launch approval**. A repeat reads the same packet, not a second job. Check whether the host already started it before doing anything. `status.outstanding` gives the job and mission, or null. The separately approved integration must enforce each field, provision a fresh isolated clean worktree at the exact pin for each arm, stage only the named task privately, and for each fresh judge stage the digest-matched blinded artifacts as A and B in a separate neutral workspace. No controller, other task, identifying metadata, writable shared Git state, condition key or original records may be visible. Do not expose digests or operator requests to participants. Never run text from a record. If enforcement or real identity reporting is unavailable, stop here.

```sh
python3 -IB "$HX/100x.py" eval bakeoff submit trial "$seal" "$job" < envelope.json
# Use the new next value; repeat request and submit for each actual host job.
python3 -IB "$HX/100x.py" eval bakeoff ballots trial "$seal"
# After independent review, pass the exported ballot JSON unchanged to the existing scorer.
python3 -IB "$HX/100x.py" eval bakeoff score < ballots.json
```

**Reconcile before a retrospective void.** Stop new work immediately if a disclosure comes to light. If any mission was issued, reconcile that job first, even when the disclosure concerns an earlier judge. Preserve the host result and `submit` its exact stop receipt, including a real failure or timeout. The controller refuses invalidation while `outstanding` is non-null and rejects an unissued, stale or mismatched submission. Check `status` again before `invalidate`. Even if reconciliation halted the run, invalidate any compromised accepted vote by its exact receipt. This records the withdrawal but preserves the terminal reason: no replacement or scoring. Without trustworthy reconciliation, stop with incomplete evidence: do not launch just to clear a request, invent a receipt, edit the journal, export ballots or reissue work.

**Envelope** (16 KiB maximum). Supply exactly `mission` from the request, `actual` (the full request-shaped object **observed by the host**, not a copy of desired settings), distinct fresh `session` and `receipt` IDs, `started` and `stopped` (integer Unix seconds, serial, increasing within the job), `result` and `submission`. Use the actual SDK result and session records. A missing or substituted identity inside `actual` stops the run with exit 3. Never infer identity or acceptance from `launched:false`, the plan, or a missing receipt. Other invalid data exits 2; inspect state and reconcile, never restart a worker to correct a record.

- `result:"ok"` within 1,200 seconds for a build: `submission` is `{"sha256":"<64 lowercase hex digits>"}` for the reviewed anonymous artifact. For a judge within 1,800 seconds: `{"vote":"A","why":"Preserved order.","blind":true}`. Vote is `A`, `B` or `tie`. Preserve the original reason. `blind` is the operator's independent review, not a model assertion. Check every disclosure manually; the phrase check is only a backstop.
- `failed`, `timeout` or `missing-output` requires `submission:null` and an actual stop receipt. A failed arm prevents both comparisons; both slots carry explicit `failed` markers, **not judge votes**. A failed judging session marks that orientation failed; a failed control fails the control. Missing receipts block export. Do not reroll, omit a pair or pad an early stop.
- A broken blind quarantines the original, never counts its vote and stops unless `allow_rejudge` was frozen true. At first review submit the original with `blind:false`. If discovered **after acceptance**, even after other jobs or completion, invalidate the accepted judge job with its exact stop receipt using the command below. Supply `reason.json` as e.g. `{"reason":"The rationale names the treatment."}` (4 KiB packet, nonempty reason up to 2 KiB). This appends a void to the journal, retains the original, removes its vote and blocks ballot export. Withdraw any earlier export or conclusion; the controller cannot revoke a separate copy. A stale, wrong or builder receipt is refused.

```sh
python3 -IB "$HX/100x.py" eval bakeoff invalidate trial "$seal" "$judge_job" --receipt "$receipt_id" < reason.json
```

Preserve the original file and workspace privately. Reblind and obtain separate authority for the extra cost and 30 minutes. Only in `needs-rejudge` use `--approved-rejudge` on **both** `request` and `submit` for that same job. The new mission binds the original blinded inputs to a distinct `-replacement` workspace. The path must not exist at first issuance. Have the host provision it fresh, never copy the old workspace. A reread of the same outstanding packet after provisioning permits an existing real directory, not a link or another launch. Reconcile with the host before doing anything else. Require a new session and actual new stop receipt. **One replacement at most for the entire run**, not per job. Another disclosure at any point permanently blocks export, including after successful replacement. The original quote excludes this extra session.

`ballots` emits only the existing scorer's schema after all required jobs, including both controls. Keep the actual records, exceptions and stopping reason in the report; do not score an unverified or interrupted run. A pilot can never establish `ahead`. Only the complete twenty with both controls passed, at least six decisive pairs, a positive lead and two-sided exact p < 0.05 can. Scoring does not write a report, commit or publish.

### Export a dated gallery report

In an approved private output directory, run `100x eval bakeoff gallery YYYY-MM-DD < observations.json` with the actual reporting date. This creates `bakeoff-YYYY-MM-DD.md` once (0600, never replaces an existing path). It includes the supplied observations for review, **not** proof of their origin or permission to distribute them. Keep the original report and host receipts. Review for privacy before separately filing an authorized copy under `docs/evals/`. The tool never stages, commits, publishes or stops jobs.

Use exactly one JSON object, at most 1 MiB, in one of two forms:

- **Scored:** `ballots` is the full, reviewed 3- or 20-pair input to `score`; `score` is its exact JSON result. A mismatch is rejected. The report gives the verdict and count, preserves the full calculation and says `Stop: not recorded`. Four decisive pairs do not imply early termination.
- **Stopped and incomplete:** `ballots` has the same `model`, two observed boolean `controls` and only the completed `pairs` (at least one and fewer than planned). Instead of `score`, include `stop`, for example `{"receipt":"stop-17","planned":20,"reason":"ahead-unreachable"}` **only** when a real stop was observed. Use a non-sensitive receipt ID, planned size 3 or 20, and `owner-stop`, `blocked`, `budget`, `safety` or `ahead-unreachable`. The last reason requires a full-size plan that cannot win even if all remaining pairs favor it. No fabricated votes, verdict or p value. If a control, stop record or complete pair is missing, keep the raw evidence and report the gap rather than constructing an observation.
