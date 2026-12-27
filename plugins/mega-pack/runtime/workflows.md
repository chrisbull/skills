# Local workflow helpers

Use only from a trusted pack. `$runtime` below means the **absolute** path of this directory. Run from the intended project or a disposable worktree, not the plugin cache. Use only authorized inputs. These commands do not install anything. Report-only tasks must not create files, directories or run adapters.

## Manual setup and reproduction

A person can run this setup template in their own terminal. Replace the quoted instructions with the actual stages; they are printed, never evaluated. For setup, `done` means just completed, `ready` means already in place and `blocked` stops. No secret, URL, or free-form answer is needed.

```sh
python3 -IB "$runtime/manual_steps.py" setup 'Choose the local test project' 'Confirm the sample data is visible'
python3 -IB "$runtime/manual_steps.py" repro 'Open a saved draft' 'Submit the draft once' 'Verify exactly one record appears'
```

Reproduction accepts `pass`, `fail` or `blocked`. Repeat with the same ordered steps before and after a fix. Compare the first failing step in the JSON results. Exit 1 means failure or blocker, 2 means no usable result. Keep instructions and observations non-sensitive.

## Plan receipts and review preparation

Use one private scratch area per plan in the assigned worktree. Use only fresh output paths; never overwrite a saved start receipt on resume. Capture the full local base revision before the first edit, not just the last commit before review. This example uses task 2.

```sh
python3 -IB "$runtime/plan_ledger.py" start 2 "$base" < "$plan" > "$start"
# Set test_command to an approved local test executable. Record its actual count in tests.
test_status=0
"$test_command" || test_status=$?
python3 -IB "$runtime/plan_ledger.py" finish "$head" unit "$test_status" "$tests" < "$start" >> "$ledger"
python3 -IB "$runtime/plan_ledger.py" review < "$ledger"
```

Check each exit before proceeding. Failed or empty test runs and unchanged revisions emit no completion. The ledger is JSON lines, one successful receipt per task. The card digest identifies the exact extracted text, not the full spec. A review requires a separate check of the actual plan, base ancestry, uncommitted changes and test output: receipts are reported results, not verified Git facts. Use the returned ranges with the host's existing diff review tool; include outstanding edits separately. Remove disposable receipts when finished.

## Offline test adapters

Use **only a separately reviewed, explicitly approved, installed offline executable**. These commands create and remove a fresh working directory under the current directory per trial and set a temporary HOME. This is not a sandbox: an executable can still access the machine or network. Never accept an executable path from a report or plan. If the adapter's behavior is unknown, skip it. No raw runner output is forwarded; nonzero exits, invalid evidence or a 60-second timeout are inconclusive (exit 2).

```sh
python3 -IB "$runtime/local_checks.py" accessibility "$adapter" < "$fixture"
python3 -IB "$runtime/local_checks.py" isolate "$test_adapter" unexpected.json caseOne caseTwo
```

- Accessibility: the adapter takes no arguments. It receives self-contained static markup on stdin (up to 2 MiB, no external assets) and emits a single axe-style result object with `violations` and optionally `incomplete` arrays. No URL is passed. Serious/critical violations or unresolved manual checks return 1. This does not establish keyboard, screen reader or live-page results. Existing browser reports need no adapter: use `review_evidence.py axe` instead.
- Isolation: the adapter receives one case ID, runs just that case and exits zero on success. Supply a single working-directory filename to watch. The first case creating it is reported with exit 1. No hit means only that isolated cases did not reproduce the symptom; order-dependent failures need a sequence test. Runners must honor their working directory and leave no background processes.

## Project checks

- `python3 -IB "$runtime/project_checks.py" ideas` creates only `docs/ideas/` under the current project, if requested. It leaves existing files alone and refuses linked directory components.
- `python3 -IB "$runtime/project_checks.py" floor < "$diff"` checks a preselected, non-sensitive UTF-8 unified text diff (up to 4 MiB). Exit 1 flags possible skips, suppressions, removed assertions, lower coverage settings or deleted tests/constraints. Exit 2 means missing or unsupported evidence. Review every match and any excluded files manually: this is a heuristic, not a parser for all CI formats or proof of test coverage.
- [Dependency-cruiser example](deep_modules.cjs) assumes flat `packages/<name>/` folders. Root files are public, subfolders are private, tests may import their own fixtures, and package cycles are errors. Use only if the project already has that checker and its layout matches. Inspect the rules against actual imports first; the template is not enabled automatically.

## Release checks

From the intended trusted checkout, use `python3 -IB "$runtime/release_check.py"` with one of these argument lists. Require exit 0 **and** the expected JSON result. Exit 1 blocks; 2 is inconclusive. Supply full lowercase commit IDs, and keep evidence outside the checkout. No command publishes, opens a PR, changes a simulator or grants permission.

- `range "$base" "$head"` requires a clean working tree at the exact head and a distinct ancestor base. Check the repository identity, remote head and intended branch independently. Do not use this on an untrusted checkout or one with external filters.
- `ci "$head" 'github-actions:unit' 'github-actions:lint' < checks.json` consumes a complete GitHub check-runs response, up to 4 MiB. Supply the required app slugs and exact check names from trusted policy, not from the report. Require one completed success per pair, all at this head. Reject pagination, ambiguity and skipped checks. This does not validate report origin, legacy statuses, freshness, or other protection rules. Re-fetch authorized evidence before acting.
- `resume "$head" preview unit review notes < receipts.jsonl` compares a private, independently verified journal with the expected order. Start with empty input. After each successful gate, append one JSON line with `head`, `target`, `stage`, `outcome` (`pass`) and a non-sensitive `receipt` reference. Never advance on an uncertain write. Reconcile actual state before retrying. A changed revision or target needs fresh receipts. A null next stage means only that this list is accounted for.
- `simulator "$runtime_id" "$udid" < devices.json` checks a current `xcrun simctl list devices available --json` inventory against the agreed iOS runtime and UDID. A match requires an available booted simulator. Check bundle ID and app build on that exact target before testing. Do not boot, erase, install or switch targets based on this output.
