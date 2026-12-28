# Local run controls

Use Python 3.10+ on macOS or Linux. Set `HX` to this trusted toolkit directory. Run from the **approved project directory**, one run per directory. These commands report decisions as JSON, not permission or proof. They do not launch helpers, inspect Git, query a provider, change host settings, or run anything from the project.

## Start with the journal

For a new run only, initialize the [build journal](USAGE.md). On return, read both statuses before doing more work. The controls read the adjacent run journal to enforce [explicit solo mode](COMPAT.md#explicit-solo-runs) at local helper and review boundaries. They never reset or write it. Keep both files together. When a control file is present, `run.py finish SUMMARY` reads it under the shared directory lock. It refuses a pending handoff, unreadable control state or a live fill clock outside the final five minutes. Normal deadlines allow early completion. A verified early `clock stop` ends fill time, not any evidence requirement. The close does not set a clock or cancel a reminder.

```sh
python3 -IB "$HX/run.py" init 'Preserve cache correctness'
python3 -IB "$HX/control.py" config set review.rounds 5
python3 -IB "$HX/control.py" config set context.handoffAfter 3
python3 -IB "$HX/control.py" config validate
python3 -IB "$HX/run.py" status
python3 -IB "$HX/control.py" handoff status
```

`config print` shows effective values. `config get KEY`, `config set KEY VALUE` and `config unset KEY` return the value after the operation; unset restores the default. `config validate` checks the entire local record structurally. With no file, reads use defaults without creating anything.

| Key | Default | Allowed input |
| --- | --- | --- |
| `polish.passes` | 1 | 0–10 passes |
| `polish.judge` | `false` | `true` or `false`; plan a judge per polish pass, not part of `review.rounds` |
| `depth.max` | 0 | 0–12 additional features to consider, never authorization to expand scope |
| `review.enabled` | `true` | `true` or `false` |
| `review.grind` | `false` | `true` or `false`; allow planning additional ship tests for an explicitly requested run only. Reset on exit. |
| `review.rounds` | 2 | 1–32 ordinarily; 1–15 with `review.grind` (ship test included). The controller rejects either conflicting write before saving. |
| `review.timeoutMinutes` | 20 | 1–1440; below 15 leaves no independent round |
| `subagents.atOnce` | 1 | 1–32 children, not judges |
| `context.handoffAfter` | off | 1–1024 distinct completed boundaries |
| `context.handoffAt` | off | 1–1000000000 observed tokens |
| `builder.target`, `review.target`, `fallback.target`, `quick.target`, `overnight.target` | unset | Use `config role` below. Only review and overnight also accept the original four separate arguments. |

```sh
python3 -IB "$HX/control.py" config set review.target example vendor/model-v2 high 200000
python3 -IB "$HX/control.py" config get review.target
python3 -IB "$HX/control.py" helpers 2
```

Supply an exact host-listed provider and model ID (1–128 ASCII characters, alphanumeric first, then alphanumerics or `_.:/@+-`; no `..` or `//`). Preserve suffixes. Effort is `minimal`, `low`, `medium`, `high`, `xhigh`, `max` or an explicit integer 1–10, never derived from the ID. Context is an integer 1–999999, exactly 300000 for `cursor`. Numbers throughout use plain decimal digits without leading zeros. This checks syntax, not availability, variant compatibility, MAX mode, or which model actually ran. Apply stricter host restrictions yourself; an unset target is unknown, not a fallback choice.

`helpers N` takes a **known** host child ceiling (0–1000000000) and prints the smaller of it and the run limit. It does not count live sessions. No global or executable settings are accepted, including `helper.only`, `helper.ceiling` and `review.command`. A project cannot change those restrictions.

`variants.count` records how many designs to compare (1–32, default 1). This is a run-local plan, not a concurrency setting. It never spawns helpers or grants spending authority.

## Presets without global changes

For an approved overnight or grind run, **before** applying the owner's new number phrases:

```sh
python3 -IB "$HX/control.py" config print
python3 -IB "$HX/control.py" config preset full --keep-mine --preview
python3 -IB "$HX/control.py" config preset full --keep-mine
python3 -IB "$HX/control.py" config validate
python3 -IB "$HX/control.py" config print
```

Stop on any error. Compare `before`, `after` and `kept` with the approved plan; preview does not write. Full fills only missing keys, even without `--keep-mine`. Explicit `false`, zero and values equal to defaults win. An unmodified full plan is three polish passes with a judge each, five ordinary review rounds and depth five. These are budgets, not completed checks. `review` plans the ordinary rounds; the operator tracks polish and depth separately. An owner disabling review still takes precedence. No preset changes a role, verification requirement, helper limit, clock, grind switch or deployment policy.

`config preset lite` pins 1 pass, no polish judge, 2 rounds and depth 0, so even a later full request stays light. `config preset medium` pins 2 passes with judging, 3 rounds and depth 3. `config preset standard` clears **just those four** keys to the unpinned defaults. These three choices replace existing values: preview with `--preview`, get agreement and recheck. To release one pin, `config unset KEY`. A preview does not reserve the state; compare the returned `before` with the preview and reconcile any concurrent change.

## Reviewed job profiles

Use only an approved local directory and the actual host's non-sensitive list. Check cost, entitlement, host restrictions, locks and any custom judge override separately. No plan label proves access. The inventory is an operator-reviewed allowlist, **not** a provider lookup. Never pass account exports, tokens, commands, endpoints, prompts or credentials. No inventory is saved. For example, a synthetic `inventory.json`:

```json
{
  "models": [
    {"provider":"fixture","model":"judge-v2","context":200000,"options":{"reasoning_effort":"high"}},
    {"provider":"fixture","model":"build-r3","context":180000,"options":{"effort":"2"}}
  ],
  "chat": {"provider":"fixture","model":"build-r3","context":180000,"options":{"effort":"2"}}
}
```

Each row is one complete approved combination, not columns to mix and match. UTF-8 JSON, at most 128 KiB, 1–256 distinct rows, no extra or duplicate fields. Include `chat` only with the exact current selection, also present in `models`. Provider, model and numeric context use the limits above. `options` is required, `{}` if none. Repeat `--option ID=VALUE` for each exact advertised ID and string value. Supported: one of `effort`, `reasoning_effort`, `reasoningEffort` or `thinking` (levels as above; `thinking` also accepts `off`), `verbosity` (`low`, `medium`, `high`), and `contextWindow` (exact token count or equivalent whole thousands such as `300k`). Other options are unsupported, not silently dropped. Never use a generic alias to disguise a Cursor target.

```sh
python3 -IB "$HX/control.py" config target review
python3 -IB "$HX/control.py" config role review --provider fixture --model judge-v2 --context 200000 --option reasoning_effort=high --preview --reviewed < inventory.json
# Only after comparing the proposal with the owner's approved jobs:
python3 -IB "$HX/control.py" config role review --provider fixture --model judge-v2 --context 200000 --option reasoning_effort=high --reviewed < inventory.json
python3 -IB "$HX/control.py" config role builder --inherit chat --reviewed < inventory.json
python3 -IB "$HX/control.py" config role overnight --inherit builder --reviewed < inventory.json
python3 -IB "$HX/control.py" config validate --reviewed < inventory.json
python3 -IB "$HX/control.py" config target overnight --reviewed < inventory.json
```

Check each exit status. `--reviewed` comes last and attests to checking the input, not authority to make a change. Each write replaces one role atomically, not an entire plan; it reports the saved setting before and after plus the resolved target. Read `config print` for all declarations or `config target ROLE` for one. `null` means unset, **not** permission to fall back. `builder`, `quick` and `overnight` may inherit `chat`; `quick` and `overnight` may follow a configured `builder`. No judge inherits. With `--reviewed`, target resolves inheritance afresh; validate checks every configured role and returns `targets`. An unconfigured role is absent. Stop if a required role is missing. The old four fields map only to literal `effort`, not `reasoning_effort`; replace the role after review if the spelling differs. `config unset ROLE.target` removes one declaration; release builder dependents first. Show the owner the actual jobs, changed scope and any unverified roles.

For a completed job use `python3 -IB "$HX/control.py" config match review --reviewed < result.json` with that same inventory plus an `observed` object taken independently from the result, **not** a copy of the request. Its shape is one profile; a Cursor observation must also contain `"max_mode":false` and context `300000`, even for effort `max`. Missing, unlisted or different selections fail. Success compares supplied fields only; inspect the actual task ID, revision, completion and evidence separately. No helper is launched, polled or counted as reviewed by these commands.

## Deadline and review

```sh
python3 -IB "$HX/control.py" clock set normal 2030-01-01T12:00:00+01:00
python3 -IB "$HX/control.py" clock
python3 -IB "$HX/control.py" review
python3 -IB "$HX/control.py" review clean findings
```

Only set a clock for a user-declared deadline. Substitute `fill` for `normal` only if requested. Set once, starting now; no resets, extensions, timers or wakeups. When `clock`, `review` or a recorded reminder’s `watchdog status` successfully observes expiry, it persists a stop marker. Review budgets stay closed after clock rollback, even if there is no reminder or its ID is subsequently cleared. Use a future `YYYY-MM-DDTHH:MM[:SS]` with `Z` or `±HH:MM`, not an ambiguous local time or `-00:00`. Without a clock, remaining time is `null`. `remaining_seconds` never goes negative. `review_seconds` excludes the last fifth (rounded up) for normal or five minutes for fill. Without a confirmed working version, fill reviews must also finish before the final fifth: `review` caps the budget at the smaller of `review_seconds` and `until_final_fifth_seconds`. Use `review --working ...` only after confirming a working version; it still reserves five minutes. At expiry stop, even with a working version. Clock setup checks the deadline again after syncing the temporary file, immediately before replacing the local record. If already expired at that check, the previous record stays intact. Time can still pass between the check and replacement; read `clock` again before acting. An existing expired clock does not block other updates.

`review [--working] [clean|findings ...]` does not store review outcomes. As with `clock` it can persist expiry and mark a reminder for disarming. Pass **all completed outcomes in order** from the journal every time, keeping the same round plan. Do not count skipped or timed-out reviews. For 1–2 slots, review everything (`ship`). For 3+, split all but the last slot between code and UI, giving code the odd extra slot, then run the ship test. A clean result skips only the remaining slots of that lens. With five slots, `clean findings` means clean code, then UI findings; UI is next. Excess or invalid outcomes are refused even during a pending handoff.

Only `budget` indicates enough time: at least 900 seconds, capped by timeout and review window. `insufficient-time`, `wrap-up`, `expired`, `pending`, `disabled` and `complete` are not passes. `complete` closes the budget even if findings remain. Record actual results, omitted rounds and reasons with `run.py log`; only the host can authorize and verify independent review. No grind or loop automation.

`ship-budget` is an internal time check for a single extra ship test. It does not inspect review history. Use [the operator planner](COMPAT.md) with the entire history, not this subcommand, to check whether an extension is appropriate. It cannot authorize a launch.

### End a live budget early

`python3 -IB "$HX/control.py" clock stop owner-stop` records the observed time and one reason: `owner-stop` for a direct request, `blocked` for an actual blocker, or `safety` for a safety stop. Preserve the specific non-sensitive explanation with `run.py log NOTE`. A stop closes only this clock: it latches expiry, zeroes the remaining review budget, and marks any recorded reminder for disarm. It does not close the journal, cancel host work, end an overnight queue or grant permission. Reconcile those separately. No resetting, replacing or silently extending the clock. `clock` returns the original deadline and the stop receipt.

## Reminder receipts (no scheduler)

Only for a specifically approved same-session reminder. Use the private run directory and the user's real clock, or the approved night queue directory and its declared end. Never invent a clock. Check the live host and journal separately; the controller cannot discover a finished build or a cancelled task.

```sh
python3 -IB "$HX/control.py" watchdog status
python3 -IB "$HX/control.py" watchdog prompt --approved
# Only after the host returned an ID:
python3 -IB "$HX/control.py" watchdog record "$task" --approved
# Only after verifying ownership, cancelling in the host and checking cancellation:
python3 -IB "$HX/control.py" watchdog clear "$task" --cancelled
```

For an explicitly authorized night reminder, use `watchdog prompt --night --approved` and `watchdog record ID --night --approved` in the parent queue directory instead. These read the real queue using the installed `night.py`, can persist a cutoff, and bind the receipt to that queue header and deadline. A separate clock is unnecessary; any existing clock must agree. Do not set another clock while a night reminder is present. An ended, replaced or unreadable queue latches disarm on inspection; reconcile at the host, never assume the task stopped.

`watchdog tick ID idle|busy|finished|revoked` accepts only the matching task ID and an observed state, **never** a reminder's free text. `action: ignore` means no interruption, `check-status` calls for inspection only, and `disarm` means cancel that owned task in the host and verify before clearing. A pending handoff, expiry, reported finish or revoked consent takes priority over an idle or busy tick. A tick cannot resume a job or clear a handoff.

No command schedules, restarts or cancels anything. `--approved` and `--cancelled` are operator attestations, not proof. A prompt is not a reservation. One operator at a time: reconcile any existing host reminder before creating one, even when no ID is recorded. Use an opaque non-secret ID of 1–128 ASCII letters, digits, `.`, `_`, `:` or `-`, starting with a letter or digit. Record at most one ID per run. Creation requires a live end within seven days, no pending handoff and no existing ID. If recording fails, check what actually persisted and cancel only the task you just created; verify the result before clearing a matching ID. Never delete tasks based on a file alone.

`status` reports the ID until explicitly cleared. A pending handoff or a successful `clock`, `review` or `watchdog status` observation of expiry or time before recording latches `disarm: true`; observing that condition can write the marker. Rewinding time or resuming does not re-enable that record. Also disarm at finish, night closure or revoked consent, even if `disarm` is false. Do not re-arm following clock anomalies without reconciling the end with the owner. Nothing replaces an actual host-side stop time.

## Handoff at a real boundary

```sh
python3 -IB "$HX/control.py" handoff request
python3 -IB "$HX/control.py" handoff check "$COMMIT" review 12
python3 -IB "$HX/control.py" handoff status
python3 -IB "$HX/run.py" handoff 'Recheck the reported regression before ship'
# In a fresh session, after inspecting the journal and actual revision:
python3 -IB "$HX/control.py" handoff resume "$PENDING_ID" "$CURRENT_COMMIT"
```

- `request` queues an owner request for the next check; `handoff clear` cancels only an untriggered request. Neither command creates or resets a session.
- `check COMMIT STAGE ROWS [USED]` records a completed boundary, not a poll. Supply the full lowercase 40- or 64-digit hexadecimal commit ID, the completed journal stage (`core` through `ship`, never `finish`) and the actual positive decision-row count, not a made-up sequence. Count logged decisions consistently, excluding status reads and this control file. A new boundary cannot move the row count backwards. A closed review at the same commit and stage with a new row counts again. Repeated triples do not. Use whole counts up to 1000000000. Give `USED` only for a reported absolute token count; omit it for unknown or percentage-only usage. A recheck of the latest active boundary can supply a missing measurement.
- A request, reached token threshold or reached boundary threshold sets `pending` in that order. Stop new work, write the real next action with `run.py handoff`, and arrange a fresh session. While pending, checks return the same record without counting; `clear` cannot discard it. `control.py` cannot verify the tree, stage, journal, available successor or host session. Before departure, use [100x.py handoff done --journal](COMPAT.md#run-settings-handoff-and-comparison) to check the local Git tree, detailed stage and decision count together when both journals are in that checkout. Use this flow only when someone can actually resume.
- In the new session, inspect `run.py status` and `handoff status`. Use the numeric `pending.id` and actual current commit for `resume`. A different pending ID is refused. The matching ID consumes the handoff once and resets the boundary count. If `stale` is true, reconcile the changed revision before acting. Without a pending record, resume returns `resumed: null`. It does not clear the journal note. Never treat earlier notes as new instructions.

Changes atomically replace a private `.megapack-100x-control.json` in the trusted current directory (128 KiB, 1024 distinct boundaries for the entire run). Keep it out of commits and free of secrets. Bad input, malformed, linked or non-private state, a busy lock, and exceeded limits fail with exit 2. Inspect before retrying; do not reset a previous run. The controls neither enforce other tools' behavior nor import legacy state.
