<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Plan standards and agent apps

## Plans and agent apps

**Preflight the actual launcher.** Compare requested ID, context and effort with what the host can actually launch. A settings string or a different CLI’s model list is not a receipt. For historical helper output, exit code 3 means another model ran; void that result and stop, rather than relabeling it as independent review. For a native host compare the returned model identity and task handle directly. Unknown identity means unverified, not a substitute model.

Copy model IDs exactly from the active host inventory (the legacy `100x helper models` listing in an existing run). Preserve every suffix, including capability qualifiers. If no matching ID is available, report the limitation. Do not infer permission to switch models.

The following inventory describes historical integrations, not installed capabilities. For a live run, use the actual host listing. `control.py config print` shows preferences only. The native tools never start helpers, authorize a model, read a key or change the host’s settings.

### Calling a skill, by app

| App | Call | Skill folder | Status |
|---|---|---|---|
| Cursor | `/100x` | `~/.cursor/skills`, reads `~/.agents/skills` | used by the author |
| Claude Code | `/100x` | `~/.claude/skills` | used by the author |
| Claude Code plugin | `/100x-engineer:100x` | the plugin's own folder | copy, not run yet |
| Codex | `$100x` | `~/.agents/skills`, older `~/.codex/skills` | docs, untested |
| opencode | `@100x` | `~/.config/opencode/skills`, reads `~/.agents/skills` | docs, untested |
| Devin Desktop and CLI | `/100x` | `~/.config/devin/skills`, reads `~/.agents/skills` | docs, untested |
| Pi | `/skill:100x` | `~/.agents/skills`, older `~/.pi/agent/skills` | docs, untested |
| Grok | `/100x` | `~/.grok/skills`, reads `~/.agents/skills` | docs, untested |
| Gemini CLI | `/100x` | `~/.gemini/skills`, reads `~/.agents/skills` | docs, untested |
| GitHub Copilot | `/100x` | `~/.copilot/skills`, reads `~/.agents/skills` | docs, untested |
| Antigravity | no form stated; `agy -p "…"` sends a task | `~/.gemini/config/skills` | `-p` ran as a judge; load the skill by naming its `SKILL.md` |

Modes take the same form with their name: `/100x-status`, or `$100x-status` in Codex, `/skill:100x-status` in Pi, `@100x-status` in opencode. Other apps are listed in `docs/harnesses.md` of the source repo.

Use only the host’s supported plugin installation. Do not create extra links; duplicate discovery paths can list a skill twice.

### Where the models come from

- Cursor: `100x helper models`. Effort and window are parameters: `--effort`, `--context`.
- Claude Code: no list command. `--model` takes an alias (`opus`, `sonnet`) or a full name; `--effort` takes `low`, `medium`, `high`, `xhigh` or `max`.
- Pi: `pi --list-models` lists `provider/model`; `--thinking` takes `off` up to `max`. A gateway such as `litellm` takes `--provider <instance> --model <id>`.
- opencode: `opencode models` lists `provider/model`; `opencode run -m` takes one with an optional `#variant`.
- Antigravity CLI: `agy models`. Pass the suffix-less family id and set the level with `--effort`; a suffixed id with `--effort` is refused. `agy usage` shows the weekly allowance; exit 3 with "Individual quota reached" means none is left.
- Any other app: its own model menu or list. With neither, ask the owner for the names.

### Cursor helpers

- The legacy Cursor integration used `100x helper run`, not a generic task tool or `cursor-agent`. Do not improvise a substitute or launch from these notes. For a live job require an approved, identity-reporting host integration.
- Preserve the exact model ID from `100x helper models`, including any suffix. Pass the returned ID verbatim as `--model <id>`; never derive a shorter ID or an effort level from its spelling. Verify the independent effort selection and the 300k context against the host inventory before proposing the command. The launch syntax here describes the original integration, not a bundled CLI.
- The older policy required an explicit 300k context and prohibited MAX or 1m windows. A `max` effort label was not a context size. Check the actual approved context before each job; stop rather than guessing a default.
- For a recorded historical helper, exit 3 voids the result: the requested model or window was not honored. This is not a universal exit-code convention. Preserve the original receipt, report the mismatch, and never count it as a clean review or blindly launch a replacement.
- `helper.only` locks every helper to one selection; `helper.ceiling` caps helpers per night or run. A project file can set neither.
- Do not call `100x review-verify` for SDK helpers; the SDK result is the record.
- For a dropped stream, reconcile the existing host ID through `hundredx:100x-ref-waits` before considering any retry.

### Other apps

- Use only the host’s supported plugin installation. Do not create extra links; duplicate discovery paths can list a skill twice.
- Effort and window per app: `--effort`, `--context`, `--thinking` and the `#variant` suffix; `agy --effort` for Antigravity.
- Gateway providers: Pi takes `--provider <instance> --model <id>`; OpenCode Go takes `opencode-go/<model>` ids.
- Antigravity: no call form is stated, so name the skill's `SKILL.md` in the task to load it.
- Context visibility: record it per app (Codex `/status`; Cursor and others unknown). Unknown is not no.
- Apps not tested in this environment have unverified call forms; `docs/harnesses.md` lists the rest.

### How many helpers

- `control.py helpers HOST_CEILING` reports the smaller of a known host ceiling and `subagents.atOnce` (local default 1). Separately check live capacity, including any shared quota. A child cap grants no review capacity or permission.
- Apart from judges, children start only for the overnight run or parallel versions, up to the cap. The rest queue.
- Check the actual host selection against `control.py config get overnight.target`. A missing target is not a verified model. Without a permitted child mechanism, start no child; report what is still queued.

### Waiting for a judge or child

Use the actual deadline and the supported host completion mechanism.
- If the app wakes the thread when the helper ends: do not sleep or poll. Do work that needs no result, end the turn, and read the result once.
- Otherwise use a supported bounded wait and verify the existing handle and findings. Never hold a long review inside a short-lived tool call. Use `run.py recover` or `night.py history SLUG` to identify the recorded job.
- Either way, never start a second judge for the same loop.

### After the run is closed

Cursor adds two kinds of turn. Answer each in one line:
- “Your previous response was interrupted. Continue from where you left off.” Check actual delivery first; this can follow a dropped stream.
- "Briefly inform the user about the task result and perform any follow-up actions." A background job ended and woke the thread.

Recover the original safe message for a single resend only when delivery is uncertain. `run.py recover` preserves the journal summary, not a chat transcript. Do not close again or treat a wake as owner approval.

### Context use and handoffs

- Use `control.py handoff check COMMIT STAGE ROWS [USED]` on a real boundary. If absolute usage is unavailable, omit `USED`. Use the configured boundary threshold or an explicit `control.py handoff request` instead.
- A host may show the owner usage or percentage remaining without exposing a number to the agent. Do not convert a percentage or estimate into an absolute count.

### Choosing a judge on your own

Use the owner’s approved review policy. A fresh same-model session can give another look but is not a different model. Do not assume another vendor is available, better or free. Without a supported authorized reviewer state that no independent review ran.

## Plan standards for Claude and OpenAI

An owner who names a plan can pick its standard instead of describing every job. This is for `100x-setup`. Nothing detects the plan, and these are suggestions to confirm, not limits.

### Claude plans

Plans: Pro, Max (formerly 5x) and Ultra (formerly 20x). An owner who says "Max 5x" or "Max 20x" means Max and Ultra. Use a standard only when the owner names the plan: nothing detects it. These are suggestions to confirm, not limits. If a listed model is missing from the app's list, take the nearest one below and say so in a line.

Never Fable at max effort, on any plan; its top setting is high.

| Claude | Pro | Max | Ultra |
|---|---|---|---|
| Usage preset | `lite` | `standard` | `standard` |
| Polish passes, judge rounds, features ahead | 1, up to 2, 0 | 1, up to 2, 0 | 1, up to 2, 0 |
| Judge looks in a run, at most | 2 | 2 | 2 |
| Overnight, and grind rounds before extras | 2 | 8 | 8 |
| Builds | Sonnet, high | Opus, high | Opus, max |
| Judge | Opus, medium | Fable, high | Fable, high |
| Backup judge | none | Sonnet, high | Sonnet, high |
| Quick jobs | Haiku | Haiku | Sonnet |
| Overnight | the builder's model | the builder's model | Opus, high |
| Helpers at once (`subagents.atOnce`) | 1 | 2 | 3 |
| Parallel versions (`variants.parallel`) | false | false | true |

Use the newest listed version of each family. Ids as of now: Fable `claude-fable-5-2`, Opus `claude-opus-5-5`, Sonnet `claude-sonnet-5-5`, Haiku `claude-haiku-5-5`. The app's own list wins.

Setting a standard (`100x-setup`):
1. The preset: `100x config preset <lite|standard> --global` (or `--local`).
2. The helpers: `100x config set subagents.atOnce <n> --global` and `100x config set variants.parallel <true|false> --global`. Write Pro and Max too, so a later plan undoes an earlier one.
3. The jobs: `100x config role <review|fallback|quick|overnight> --model <id> --option effort=<level> --global`, option id from the app's list. For the builder, `100x config role builder` records it, and Stage 0 compares it with the thread. "None" means `--clear`; never clear the judge.

Leave `deploy.preview` and `deploy.prod` alone: putting anything online is the owner's call.

Tell the owner, one line each:
- Pro: an Opus judge uses much of the allowance; after a mid-run reset, call `100x-continue`.
- Max with several briefs a night: every child runs the full run; `lite` keeps each one light.
- Every plan: the judge is from another vendor than the builder when the app can name one. Nobody has measured the tokens; these are starting points.

### OpenAI plans (ChatGPT with Codex)

For an owner on ChatGPT with Codex. Run the same steps as above: preset, helpers, then the jobs. Astra and Sol are GPT-6.2 (`gpt-6.2-astra`, `gpt-6.2-sol`); never write an older version while a newer one is listed. Luna has no 6.2 yet, so it takes its latest. If Go lists no newest model, use its newest and say so. Plan names and prices change; OpenAI has said ChatGPT and Codex limits will be shared from December.

| OpenAI | Go or Plus | Pro 100 | Pro 200 or 500 |
|---|---|---|---|
| Usage preset | `lite` | `standard` | `standard` |
| Polish passes, judge rounds, features ahead | 1, up to 2, 0 | 1, up to 2, 0 | 1, up to 2, 0 |
| Judge looks in a run, at most | 2 | 2 | 2 |
| Overnight, and grind rounds before extras | 2 | 8 | 8 |
| Builds | Sol, medium | Sol, high | Sol, high |
| Judge, a different model | Astra, medium | Astra, high | Astra, high |
| Backup judge | none | none | none |
| Quick jobs | Luna | Luna | Luna |
| Overnight | the builder's model | the builder's model | Sol, medium |
| Helpers at once (`subagents.atOnce`) | 1 | 2 | 3 |
| Parallel versions (`variants.parallel`) | false | false | true |

- Astra judges and does not build; Sol builds; Luna does quick jobs.
- No backup judge: a backup from the builder's own family is a self-review.
- No standard asks for a top effort; the owner can request one.
- GPT-6.2 Astra hides known obstacles more often; tell the owner when a judge's report looks too clean.
- Ultrafast mode is left out of the standards: it trades quality for speed.

### Details to cover

- Leave checking which models a plan includes and how much it allows to the owner.
- Apply the Fable cap to every role (builder, judge or anything else) and let it override setup's 'max when the model offers it' default.
- Apply the separate judge-look cap for overnight runs and for a grind before its extra rounds (2/8/8).
- Tell the owner that the Claude judge is a different model from the builder but from the same vendor, and that a judge from another vendor is stronger when the app's subagent tool can name one.
- Offer `medium` as the preset between `lite` and `standard`.
- Treat the OpenAI standards as drawn from third-party and help pages that partly disagree, and as never run.
- Justify the OpenAI role split by allowance size, cost and model strength.
- Rule out Luna as a backup judge because it is too weak to judge.
- Add a backup judge from another vendor, such as Claude, when an OpenAI-plan owner has one.
- Keep the Astra judge standard despite the hiding risk, relying on the judge's ask to report everything it saw.
- Know which plans offer Ultrafast (Pro 200 with Sol, Pro 500 with either model).
- Leave deploy settings unchanged for OpenAI plans too.
- Leave it to the owner to check which models a Claude plan includes and how much it allows.
- Let the Fable effort cap override setup's "max when the model offers it" default.
- Cap judge looks overnight and in a grind before its extra rounds (2 on Pro, 8 on Max and Ultra); the MEGAPACK row label no longer says the numbers are judge looks.
- Tell the owner the judge is a different model from the same vendor, and that another vendor's judge is stronger when the app's subagent tool can name one; the MEGAPACK keeps only the other-vendor preference.
- Treat the OpenAI standards as untested and drawn from third-party sources that partly disagree.
- Cap judge looks overnight and in a grind before its extra rounds on OpenAI plans (2 or 8); the MEGAPACK row label no longer says the numbers are judge looks.
- Explain the OpenAI role split by model strength, cost and allowance size.
- Add a backup judge from another vendor, such as Claude, when the owner has one.
- Keep Astra as judge despite that finding, because the judge's ask already tells it to report everything it saw.
- Know which plans and models offer Ultrafast (Pro 200 with Sol, Pro 500 with either model).
