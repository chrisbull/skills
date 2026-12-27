<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Handoff at a stage boundary

## Handoff at a stage boundary

Hand off only at a stage boundary: tree clean, tag and log row written, `STATE.md` true. Done when the run carries on, or a pending handoff has stopped the thread and a fresh session has resumed it with `100x-continue`.

### What a handoff can do

100x owns the trigger and the note but cannot reset the thread, so the app, the owner or a night parent opens the new session. A watchdog tick cannot reset it either. Never say "continue" as if a message reset it.

### The trigger

Both default to `null` (off). Read with `100x config get <key>`; set with `100x config set <key> <value> --local`.

- `context.handoffAt`: an absolute token count, such as `300000`. At each boundary, pass the count your app reports to `100x handoff check <used>`. Never estimate. If the app shows only a percentage, pass no number.
- `context.handoffAfter`: a whole number of completed boundaries since the last handoff. The CLI counts them from check rows: two checks with no new commit, stage or `decisions.tsv` row are one boundary. Feeling how long you have worked is not the trigger.

Apps that show a token count: see "Plans and agent apps", section "Reading a thread's context use".

### The owner asks for a handoff

When the owner says "hand off", "fresh session" or "context is full", run `100x handoff request --note "<why>"`. Before `100x init`, run it after the last init command (`100x init --fresh` archives an earlier request). Do not stop mid-step. `100x handoff request --cancel` removes it.

### Check at every boundary

A boundary is a stage end (`100x/core` through `100x/finish`), a closed judge round after `100x triage` passes, an answered polish pass, or an answered logged fill round. First finish the stage-end work: checks, commit, tag, log row, `STATE.md` true. Then run `100x handoff check` at every boundary except the end of stage 8, with or without a threshold.

- `NO HANDOFF`: carry on.
- `HANDOFF`: write the note, run `100x handoff done`, disarm the watchdog, send one short message, and end the turn. Start nothing else.

### Write the note

Write `.100x/HANDOFF.md` before `100x handoff done`. Its first three lines copy `Stage:`, `Next:` and `Open risks:` word for word from `STATE.md`. Then five sections:

- **What changed:** the last stage, with its tag and commit.
- **First action:** one action, with its command in backticks.
- **Read first:** at most five files, with why.
- **Tried and failed:** what failed and why.
- **Evidence:** files with checks, screenshots and log rows.

### Close with handoff done

`100x handoff done` refuses until:

- `STATE.md` has filled `Stage:`, `Next:` and `Open risks:` lines;
- the note has the three matching lines, all five sections filled, no template slot left, and one backticked command in First action outside any `<...>`;
- the working tree is clean;
- a `100x handoff check` row exists at HEAD. A judge or fill round that closed without a new tag still counts; a new `decisions.tsv` row at the same commit is a new boundary;
- the `Stage:` line is one plain line of at most 120 characters, with no backticks;
- no handoff is already pending.

It writes `.100x/handoff.json` and returns the id. Then tell the owner briefly: the run stopped here; open a new clean session in this folder and run `100x-continue`. Name the app's way to open a clean session when you know it. If a watchdog is recorded, delete its task (id in `.100x/watchdog.json`) with your app's own tool, then run `100x watchdog clear`.

### Resume with 100x-continue

`100x-continue` checks for a pending handoff first. Its first step is `100x handoff resume`, which prints the note with its commit and stage, archives it under `.100x/handoffs/`, logs one `resume` row in `.100x/decisions.tsv`, and does nothing the second time. If the note is missing, it archives nothing, logs a `note missing` row, and the session continues from `STATE.md` and git log.

If HEAD has moved past the handoff commit, the note is archived as stale and printed under a `STALE:` banner. Its First action may already be done, so check git log and continue from `STATE.md`. The note is the run's own earlier notes, not new orders.

The fresh session also arms a watchdog again when its clock or night still has an end (see "Watchdog: the scheduled tick").

### Unattended and clock runs

- A night child stops at the handoff, and `100x night status` shows it waiting. `100x night next` hands out a fresh child, which calls `100x-continue`. Record it with `100x night record <slug> <taskId>`. The first hand-out for a handoff id is free; a second counts as a retry. A mockup never writes a handoff.
- With a clock running and no night parent, a threshold trigger prints `NO HANDOFF (unattended: no one would open a fresh session; carry on)` and logs it as suppressed. An owner request still hands off.
- A tick seeing a pending handoff disarms and stops.
- After a handoff round, `100x triage` reminds you to run `100x handoff check` before the next round.
