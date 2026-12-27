<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Plan standards and agent apps

## Plans and agent apps

### Claude plans

- Plans: Pro, Max, Ultra. "Max 5x" and "Max 20x" mean Max and Ultra. Use a standard only when the owner names the plan.
- Ids: Fable `claude-fable-5-2`, Opus `claude-opus-5-5`, Sonnet `claude-sonnet-5-5`, Haiku `claude-haiku-5-5`. A model missing from the app's list goes to the nearest one below.
- Never Fable at max effort, on any plan or role.

| Claude | Pro | Max | Ultra |
|---|---|---|---|
| Preset | `lite` | `standard` | `standard` |
| Overnight, grind rounds | 2 | 8 | 8 |
| Builds | Sonnet, high | Opus, high | Opus, max |
| Judge | Opus, medium | Fable, high | Fable, high |
| Backup judge | none | Sonnet, high | Sonnet, high |
| Quick jobs | Haiku | Haiku | Sonnet |
| Overnight | builder's model | builder's model | Opus, high |
| `subagents.atOnce` | 1 | 2 | 3 |
| `variants.parallel` | false | false | true |

Every Claude plan: polish 1, judge rounds up to 2, features ahead 0, judge looks per run at most 2.

### Setting a standard

1. `100x config preset <lite|standard> --global` (or `--local`).
2. `100x config set subagents.atOnce <n> --global` and `100x config set variants.parallel <true|false> --global`. Write Pro and Max too, so a later plan can undo it.
3. `100x config role <review|fallback|quick|overnight> --model <id> --option effort=<level> --global`, option id from the app's list. "None" means `--clear`. Never clear the judge.
4. Leave `deploy.preview` and `deploy.prod` alone.

Tell the owner, one line each:

- Pro: an Opus judge uses much of the allowance; after a mid-run reset, resume ("Report, check status and resume a run").
- Every plan: the judge is another model from the builder's vendor. Another vendor is stronger if the app can name one.

### OpenAI plans (ChatGPT with Codex)

Use the newest listed: `gpt-6.2-astra` and `gpt-6.2-sol`. Never an older one while a newer is listed. Luna: its latest. If Go lists no newest, use its newest and say so.

| OpenAI | Go or Plus | Pro 100 | Pro 200 or 500 |
|---|---|---|---|
| Preset | `lite` | `standard` | `standard` |
| Overnight, grind rounds | 2 | 8 | 8 |
| Builds | Sol, medium | Sol, high | Sol, high |
| Judge (a different model) | Astra, medium | Astra, high | Astra, high |
| Backup judge | none | none | none |
| Quick jobs | Luna | Luna | Luna |
| Overnight | builder's model | builder's model | Sol, medium |
| `subagents.atOnce` | 1 | 2 | 3 |
| `variants.parallel` | false | false | true |

Polish, judge rounds, features ahead and judge looks as on Claude.

- Astra judges, does not build. Sol builds. Luna does quick jobs.
- No backup judge: a same-family backup is self-review.

### Cursor helpers

- Every helper (judge, bake-off arm, child) starts with `100x helper run`. Never the Task tool or `cursor-agent`.
- Once per machine: `100x helper setup`, then `100x helper login`. The key lasts 90 days; `CURSOR_API_KEY` works instead.
- Use `100x helper models` ids exactly. `muse-wonder-1.0-max` means `--model muse-wonder-1.0 --effort max --context 300k`.
- Never MAX mode: always `--context 300k`. Every 1m window is a MAX variant. `max` is effort, not MAX mode. The run refuses any selection that could mean MAX. A result reporting MAX exits 3.
- `100x helper run --model <id> --effort <level> --context <size> --task-file <file> --cwd <folder>` runs one helper to its end. Exit 3: another model ran; it does not count. Use `block_until_ms` 0 and wait for the finished notice.
- `helper.only` locks all helpers to one selection. `helper.ceiling` caps helpers per night or run.

### How many helpers

- At most `subagents.atOnce` at once (default 1, or the owner's "max N subagents"). It counts children only and never blocks a judge.
- Apart from judges, children start only for the overnight run or parallel versions, up to the cap. The rest queue.
- Start with the app's subagent tool, passing `target` from `100x config target overnight`. Empty means this thread's model. No subagent tool: no helpers.

### Waiting for a judge or child

A judge or child takes 10 to 60 minutes.

- If the app wakes the thread when the helper ends: do not sleep or poll. Do work that needs no result, end the turn, and read the result once.
- Otherwise run `sleep 240`, check the findings file, and repeat. Never wait in a tool call; those give up after about a minute.
- Never start a second judge for the same loop.

### After the run is closed

Cursor adds two kinds of turn. Answer each in one line:

- "Your previous response was interrupted. Continue from where you left off."
- "Briefly inform the user about the task result and perform any follow-up actions."

Use `100x finish --show` for the one resend (section "Ship and finish the run").

### Context use and handoffs

- Token counts trigger handoffs only when the thread can see one. Use `context.handoffAfter` (a boundary count) or `100x handoff request`.
- Claude Code: `context_window.used_percentage` is a percentage, not tokens. Haiku 4.5 and Sonnet 4.5 get `Token usage: X/Y` after each tool call; pass X to `100x handoff check X`. Never turn a percentage into tokens; run `100x handoff check` with no number.
- Other apps: unknown, and unknown is not no. Pass a real absolute count to `100x handoff check <used>`; otherwise run `100x handoff check` alone.

### Choosing a judge on your own

- Nobody must name a judge. Otherwise a run picks the strongest model from another vendor than the builder that the app or a local command can start.
- If none can start, the run is UNREVIEWED, and says so.
