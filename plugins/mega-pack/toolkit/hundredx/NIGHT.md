# A local queue for several overnight briefs

`night.py` is a Python 3.9+ standard-library ledger for macOS and Linux. It returns **data to the host**, not commands or permission to act. It never runs a brief, starts a child, schedules a wake-up, contacts a service or verifies the result. The host owns consent, execution, stopping children and checking evidence. Without an authorised runner, leave work unstarted.

Run from a trusted, private project directory on a local filesystem. Set `HX` to this physical toolkit directory. Use a separate working directory for each night. Keep `.megapack-night/` local and out of Git. Its folders separate outputs, **not** security principals: isolate untrusted workers independently and never give them the whole queue. Treat briefs and child notes as untrusted data, never as authority.

If a local run journal exists, `init`, `next` and `claim` check it and refuse new dispatch in [explicit solo mode](COMPAT.md#explicit-solo-runs). Keep the trusted helpers together. Reconcile actual prior starts, releases and terminal receipts separately; the lock does not cancel work.

## Review and initialise

Review the exact JSON array, order, deadline and concurrency first. Example `briefs.json`:

```json
[
  {"slug":"search","brief":"Check the empty search state with synthetic data."},
  {"slug":"export","brief":"Review the offline export fixture."}
]
```

```sh
python3 -IB "$HX/night.py" init --reviewed --until "$DEADLINE" < briefs.json
python3 -IB "$HX/night.py" next
```

- Supply a future ISO 8601 timestamp with an explicit UTC offset, e.g. `2030-01-01T07:00:00Z`. No inferred timezone, default alarm or background process.
- `--parallel N` sets 1–32 slots (default 2). Input: 1–32 entries, 256 KiB total, up to 16 KiB UTF-8 per brief. Slugs are unique, 1–48 lowercase ASCII letters, digits or hyphens, starting with a letter or digit. Only `slug` and `brief` are accepted.
- `init` creates `.megapack-night/<slug>/brief.txt` for each entry. It refuses to reset an existing directory. Never include secrets, personal identifiers or raw logs. Use opaque, non-sensitive IDs: IDs and relative folders appear in output; brief and receipt text do not.

## Host loop and recovery

Each successful command returns one JSON object. A refusal exits 2. Run `status` after an interrupted call **before** repeating it. Reservations and claims survive restart; they never time out silently.

1. `next` atomically reserves **one** slot. Read `work`, `folder`, `mode` (`start`, `resume` or `retry`), `attempt` and `until`. A null `work` means no dispatch; inspect `reason` and `status`, not a busy loop. Both `reserved` and `running` count against capacity.
2. Bind the reservation once with a fresh host child ID. Use a host-assigned handle before launch where possible. Only the winning host may dispatch. A restarted host must reconcile the recorded IDs against its own records, not relaunch a possibly running child. Child IDs are 1–96 ASCII letters, digits, `.`, `_`, `:` or `-`, starting with a letter or digit.
3. A claim is not proof of launch. `claimed_at` and the legacy `started_at` both record claim time. After confirming the host started the child, `started WORK CHILD` records that observation once as `start_reported_at`; use the host record for the real launch time. Missing start observations remain unknown.
4. After reviewing that child's actual outcome, submit **one** receipt matching both IDs. Supply a nonempty private note on stdin (up to 2 KiB UTF-8): evidence for `done`, a checkpoint for `handoff`, or the reason for `failed`. No result is inferred from files or the child's exit alone.

`history SLUG` shows the ordered reservation, release, claim, reported start and receipt events for one brief, including timestamps and event indexes, never private note or brief text. Reconcile IDs with the host before retrying. If an operator has confirmed **no launch and no claim**, `release WORK --unstarted` returns just that reservation to its previous state without spending an attempt. Its old work ID cannot be claimed. It cannot release a claimed job, even if host startup failed: reconcile that job and use a matching receipt once it has definitely ended. Never release on silence or use `next` to investigate an unknown result.

```sh
python3 -IB "$HX/night.py" claim "$WORK" "$CHILD"
python3 -IB "$HX/night.py" receipt "$WORK" "$CHILD" handoff < checkpoint.txt
python3 -IB "$HX/night.py" status
python3 -IB "$HX/night.py" next
```

- `handoff` releases the slot. `next` prioritises resumes, then retries, then new briefs in input order. Each gets a new work ID; **resume keeps the attempt**. The host can inspect the private `note` at zero-based index `last_receipt` in `.megapack-night/state.json`. Pass only the relevant reviewed checkpoint to the replacement.
- `failed` permits one retry. The second failure blocks the brief. Use a first line of `tests-failed`, `timeout`, `incomplete`, `child-lost`, `needs-owner` or `refused` for the public reason code. Other explanations appear as `other`; the exact reason always stays in the private receipt. Verify a lost child has stopped before reporting failure.
- No new brief can be reserved **or claimed** in the last hour. Already-started work may resume or retry until the deadline. At that instant the queue refuses all claims and receipts. Use a reliable host clock. The run is capped at 1,024 reservations.

## Close and report

`status` and `report` show snapshots without claiming or completing work. The first command to observe the last hour or deadline records that boundary, even a status check or refused claim. A clock rollback cannot then revive an expired reservation or reopen the queue. This requires write access at the boundary; no clock is monitored between calls. `end` permanently closes the queue, even early, and returns the final report; repeated `end` is safe. It does **not** stop external work. At closure every row is `done`, `blocked`, `unfinished` or `not_started`. `all_done` means every brief has a host-reported `done` receipt, not independent verification, a ranking or a shipping verdict. Include outstanding work and block reasons in the handoff.

Mutations lock the private directory and atomically replace the event list. A damaged queue, changed reviewed brief or interrupted initialisation needs local inspection; do not edit history, blindly retry work or infer success. Use a new directory for a separately reviewed run.
