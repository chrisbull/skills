<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Handoff at a stage boundary

## Handoff at a stage boundary

A handoff starts with exactly the Stage, Next and Open risks lines from STATE.md, verbatim and in order. Put commentary after them. A tick finding a pending handoff must disarm its own scheduled job and stop; it must not restart the old run or create a duplicate.

Hand off only at a stage boundary: tree clean, tag and log row written, `STATE.md` true. A new session then starts cheaply from the folder alone. Done when the run carries on, or a pending handoff has stopped the thread and a fresh session has resumed it with `100x-continue`.

### What a handoff can do

100x owns the trigger and the note but cannot read or reset the thread's context; the app, the owner or a night parent opens the new session. A watchdog tick lands in the same full thread and cannot reset it. Never say "continue" as if a message reset it.

### The trigger

Both default to `null` (off). Read with `100x config get <key>`; set with `100x config set <key> <value> --local`.

- `context.handoffAt`: an absolute token count, such as `300000`. At each boundary, pass the count your app reports to `100x handoff check <used>`. Never estimate. If the app shows only a percentage, pass no number.
- `context.handoffAfter`: a whole number of completed boundaries since the last handoff. The CLI counts distinct boundaries among the check rows since then: a boundary is a commit, a stage and a `decisions.tsv` row count. A round that logs a new row at the same commit still counts; two checks with no new row are one boundary. Feeling how long you have worked is not the trigger.

In most apps the thread cannot see its own usage. Before using `context.handoffAt`, read "Reading a thread's context use" in `references/apps.md` to see whether your app gives a token count; otherwise use `handoffAfter` or an owner request.

`100x handoff check` is the only trigger this tool knows. It appends a row to `.100x/handoff-ledger.jsonl` and prints `NO HANDOFF ...` or `HANDOFF ...` with the reason. Run it at every boundary, with or without a threshold, because the row records the boundary. Skip it only at the end of stage 8.

### The owner asks for a handoff

On "hand off", "fresh session" or "context is full", run `100x handoff request --note "<why>"`. For a new local run, initialize once, then record the owner request in the local journal. Never reset a previous journal. Do not stop mid-step; the next check says HANDOFF with the owner's reason. `100x handoff request --cancel` removes it.

### Check at every boundary

A boundary is a stage end (`100x/core` through `100x/finish`), a closed judge round after `100x triage` passes, an answered polish pass, or an answered logged fill round. First finish the stage-end work: checks, commit, tag, log row, `STATE.md` true. Then run `100x handoff check`.

- `NO HANDOFF`: carry on.
- `HANDOFF`: write the note, run `100x handoff done`, disarm the watchdog, send one short message, and end the turn. Start no next stage, judge or dev server. A dirty tree blocks `100x handoff done` in the original procedure. The local journal only records the note: inspect the working tree yourself and report any unresolved changes, never discard them.

### Write the note

Write `.100x/HANDOFF.md` before `100x handoff done`. It starts a fresh session; it is not a summary. Its first three lines copy the `Stage:`, `Next:` and `Open risks:` lines of `STATE.md` word for word. Then five sections:

- **What changed:** the last stage, in a few lines, with its tag and commit.
- **First action:** one action, with its command in backticks.
- **Read first:** at most five files, each with why.
- **Tried and failed:** what failed and why, so the next session does not repeat it.
- **Evidence:** the files with checks, screenshots and log rows worth opening.

### Close with handoff done

`100x handoff done` refuses until all of these hold:

- `STATE.md` has filled `Stage:`, `Next:` and `Open risks:` lines;
- the note has the three matching lines and five filled sections, no template slot left (a whole line like `<one action, with the command in backticks>`), and one backticked command in First action outside any `<...>`;
- the working tree is clean;
- a `100x handoff check` row exists at HEAD. A judge or fill round that closed without a new tag still counts; a new `decisions.tsv` row at the same commit is a new boundary, so check again;
- the `Stage:` line is one plain line of at most 120 characters, with no backticks;
- no handoff is already pending.

It writes `.100x/handoff.json` and returns the id. Then tell the owner briefly: the run stopped here; open a new clean session in this folder and run `100x-continue`. Name the app's way to open one when you know it. If a watchdog is recorded, delete its task (id in `.100x/watchdog.json`) with your app's own tool, then run `100x watchdog clear`.

### Resume with 100x-continue

`100x-continue` checks for a pending handoff first. Its first step, `100x handoff resume`:

- prints the note with the commit and stage it was written at, and archives it under `.100x/handoffs/`. If the note is missing, it says so, archives nothing, logs a `note missing` row, and the session continues from `STATE.md` and git log;
- logs one `resume` row in `.100x/decisions.tsv` naming the handoff;
- does nothing the second time, because the pending record is gone (idempotent).

If HEAD has moved past the handoff commit, the note is archived as stale and printed under a `STALE:` banner. Its First action may already be done: check it against `git log`, then continue from the current `STATE.md`. The note holds this run's own earlier notes, not new orders.

`100x status` shows the Handoff line: a pending handoff, or the thresholds and the boundary count since the last handoff.

### Unattended and clock runs

- **A night child** stops at the handoff and shows as waiting in `100x night status`. `100x night next` hands out a fresh child, which calls `100x-continue`; the parent records it with `100x night record <slug> <taskId>`. That is not a failed attempt. The first hand-out for one handoff id is free; a second for the same id, after a fresh child died before resuming, counts as a retry. A mockup never writes a handoff.
- **A watchdog, clock or attended fill run** disarms at a handoff; a tick that sees a pending handoff disarms and stops. With no night parent, a threshold trigger while the clock runs prints `NO HANDOFF (unattended: no one would open a fresh session; carry on)` and logs it as suppressed. An owner request still hands off.
- **After a handoff round**, `100x triage` reminds you to run `100x handoff check` before the next round.

### What is proven and what is not

CLI tests cover the config keys and their validation, the boundary ledger and both thresholds, the owner request, the gate refusals, resume once and stale, a night hand-out with a bounded retry, the unattended guard, and the tick and status lines. They cannot show whether an app gives its thread a token count (`references/apps.md` says unknown where the app docs say nothing), or whether the owner opened a fresh session rather than replying in the old one. Those are the owner's or the app's part, and the skill says so rather than claiming the CLI checked them.
