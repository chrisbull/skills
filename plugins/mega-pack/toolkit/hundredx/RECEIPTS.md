# Local decisions and before/after receipts

Use Python 3.10+ on macOS or Linux. Set `HX` to this trusted toolkit directory. Run **from an approved, private project work directory**, not the plugin. Use one directory per run or proof. Neither a build journal nor a decisions log is required for a quick fix or feature.

`receipts.py` records what **you** observed. It never runs recorded commands, reads evidence paths, invokes an adapter, authenticates evidence or declares a release ready. It is not the original controller. Use [run.py](USAGE.md) separately for build stages, coverage and finish.

Review all inputs **before** passing them as arguments or stdin. Use short non-secret observations, not raw logs, sensitive paths, personal data, links with credentials or tokens. Arguments can appear in shell history and process listings. A few sensitive patterns are rejected, not every secret. Never interpolate project or report text into a shell command; pass individual arguments as data. The examples below are synthetic, not results to claim.

## Decisions

Record a choice only when someone could reasonably have chosen differently. Routine edits belong in Git. The order is `decision STAGE CHOICE ALTERNATE RATIONALE CHANGE EVIDENCE RESULT`.

```sh
python3 -IB "$HX/receipts.py" decision pivot 'Static page' 'App shell' \
  'The first view needs no interaction' 'Removed hydration' 'measured. first paint 540 ms to 230 ms' keep
python3 -IB "$HX/receipts.py" decision polish 'Wrap labels' 'Clip labels' \
  'Keep the full name readable' 'Allowed two lines' 'measured. pass-1 phone matrix inspected' keep \
  --screens 1 3 5 0 1
python3 -IB "$HX/receipts.py" status
```

- Stages: `start`, `frame`, `core`, `pivot`, `build`, `depth`, `polish`, `round`, `must-not-break`, `review`, `ship`, `ops`, `resume`, `cut`, `done`.
- Give the actual alternative, why you chose otherwise, and what changed or stayed deferred. Start the evidence with `measured. `, `inferred. ` or `guess. ` and give its basis, e.g. `guess. No evidence yet`. Result: `keep`, `revert`, `open`, `done` or a signed decimal (optional minus, up to 12 digits on either side of the point). Case-insensitive duplicate decision rows are refused.
- `decision_rows` counts accepted choices, not proof events, status calls or `run.py log` notes. Use this count for [handoff](CONTROL.md#handoff-at-a-real-boundary) if this is your decision log. `open_rows` counts historical rows marked open, not current unresolved issues. `polish_rows` counts polish decisions, **not** passes.
- Optional `--screens PASS BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER` is for measured polish rows only. Use observed integer counts (0–999999), the same states and the next pass number starting at 1. A broken result, reversal or deferral stays on that number. Only zero broken after with `keep` or `done` advances `reported_screen_passes`. Inspect every image and decide each weak finding separately. No screenshots are checked here. For non-screen work keep actual output comparisons in the evidence, not made-up screen counts.
- Only after the real build finish succeeds, a `done` stage with result `done` seals the decision log. It does not check or change the build journal. Proof has its own close step.

## One proof: manual observations

Start with `proof start fix|feature TARGET GOAL EXPECTED`. Use the actual complaint or feature request, exact conditions and expected behavior. Keep the target stable. For a feature, demonstrate the new acceptance check is unmet on the original. A failing setup or an unrelated error is not a reproduction. Compare the actual value even when a program exits zero.

```sh
python3 -IB "$HX/receipts.py" proof start fix edge 'Ten is rejected at the threshold' 'Accept ten but not nine'
python3 -IB "$HX/receipts.py" proof before edge fail base-17 'Ten and nine were both rejected'
python3 -IB "$HX/receipts.py" proof after edge fail edit-1 'Nine was accepted too'
python3 -IB "$HX/receipts.py" proof after edge pass edit-2 'Ten accepted, nine rejected'
python3 -IB "$HX/receipts.py" proof done 'No independent review' 'Mobile not checked'
python3 -IB "$HX/receipts.py" report
```

`before TARGET fail REVISION OBSERVED` records the original failure once. After each actual change use `after TARGET fail|pass REVISION OBSERVED` with a distinct revision or fixture label. Repeat the same action and check neighbors. A new failure supersedes an earlier pass. A pass permits `done REVIEW NOT_CHECKED`; name the actual review and gaps. If you cannot reproduce the problem, do not guess a fix. Use `proof drop 'Reason and what is still known'` on an open proof. After three failed attempts stop, reconsider the cause and drop with a reason. Dropping preserves all evidence and never counts as success. Neither closed state can be reopened or replaced.

### Exact output instead of a reported pass/fail

If a command returns success with wrong text, use the single expected line as the last field of `proof start`. Then use `receipts.py proof before TARGET REVISION OBSERVED --expect EXPECTED` and `receipts.py proof after TARGET REVISION OBSERVED --expect EXPECTED`. Supply actual observed lines from an independently run check, without a trailing newline. Observed text may be empty and retains significant spaces; the expectation must be nonempty and unpadded. Match is literal and case-sensitive. The expected value must equal the one from the start. A matching baseline is rejected. Neither changing the expectation nor switching to a manual outcome is allowed. The private report contains both lines; never supply secrets. This does not run a command or establish that the observation is genuine.

## Alternative: import an offline pair

After `proof start`, **instead of** manual `before` and `after`, supply the reviewed JSON stdout of [local_checks.py proof](../../runtime/workflows.md#check-a-fix-and-challenge-its-tests) on stdin. For example, with a non-sensitive result already captured from the approved offline check:

```sh
python3 -IB "$HX/receipts.py" proof pair < reviewed-pair.json
```

Import one result per attempt, including failures. Use the same target, original fixture digest and test count, and a distinct new fixture digest. The original must fail only the target; inspect and resolve a wrong baseline separately. A failure anywhere after blocks the proof. The importer checks the report shape, counts, failure lists, digests and `blocking` flag. It cannot establish who generated the JSON, whether files match the digests or whether test identities stayed fixed. Never mix input modes. Close with `proof done` or `proof drop` as above.

## Storage and reporting

`status` returns JSON counts and current proof state. `report` adds the ordered rows with `at` in Unix seconds. Both are read-only, even before the first entry. Review the report privately before quoting it. Lead with any remaining failure and state what was not checked. A missing receipt, a recorded pass or a closed decision log is not independent proof.

- Exit 0: recorded or read successfully, **not** a verdict. Exit 1: a failed `after` or blocking `pair` was recorded. Exit 2: invalid input, state, lock or I/O error; inspect status before retrying.
- Printable text fields: 1–512 characters, no outer whitespace. Target and revision: 1–64 ASCII letters, digits, `_`, `.` or `-`, starting with a letter, digit or `_`. Pair input: at most 64 KiB of UTF-8 JSON.
- The only state is `.megapack-100x-receipts.jsonl` in the current directory (1 MiB maximum). Keep it private and out of source control. The CLI creates it exclusively, appends under a nonblocking lock and revalidates the history on every call. It refuses links, non-regular files, foreign ownership, modes other than `0600`, malformed or partial records and oversize writes. It never truncates, resets or repairs existing data. Local state is not tamper-proof.
