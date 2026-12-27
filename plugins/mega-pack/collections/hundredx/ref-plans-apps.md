<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Plan standards and agent apps

## Plans and agent apps

**For the historical Cursor workflow, neither the Task tool nor `cursor-agent` was the judge launcher.** It used the SDK through `100x helper run`. The following is the original recipe for interpreting an existing job, not an installed command or permission to start one:

```text
100x helper run --model <id> --effort <level> --context 300k --task-file <file> --cwd <folder>
```

1. Use the exact ID from `100x helper models`, including any suffix. Supply effort separately. Always specify `--context 300k`, never MAX mode or the 1m window. An effort named `max` is different from MAX mode. The old default could select a larger window if context was omitted.
2. In that Cursor host, set `block_until_ms` to `0` on the shell call, not as a CLI flag. Wait for the finished notice. The helper itself ran in the foreground. Retain the real task ID and revision, not just the requested settings.
3. Compare the requested ID with the SDK result. **Exit code 3 meant another model ran.** The run does not count for the requested model. Preserve the mismatch and stop. Do not run `100x review-verify` on SDK helpers; the SDK result is the record.

**For a live job**, use only an authorized host integration that can enforce the requested identity, effort, window and delegation restrictions. If it cannot, report the missing review rather than silently substituting. `control.py config print` shows local preferences, not host capability. `run.py recover` shows existing review handles. Neither command dispatches work. The inventory below describes the pinned integrations, not current installations.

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

### Host restrictions

In the legacy policy `helper.only` locked the selection and `helper.ceiling` limited helpers per run or night. A project file could change neither. The local controls do not install or configure the SDK. See `hundredx:100x-ref-app-calls` for credential boundaries and `hundredx:100x-ref-waits` to reconcile a dropped stream before considering a retry.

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

**Confirm the owner’s plan and the host’s live inventory before assigning roles.** These are historical suggestions, not enforced limits. The original author reported unmeasured token use for every row; the OpenAI proposal was untested. A plan name does not establish availability, price or permission. If the owner names no plan, apply no standard. If an ID is missing, propose the nearest approved model below it and disclose the substitution in one line. Do not substitute when an exact model is required.

### Claude plans

The original Max profile meant the `standard` preset, two children at once, Opus at high building, Fable at high judging and Sonnet at high as backup. The owner’s **Fable ceiling was high for every role**, overriding setup’s “max when offered” rule. Not even a judge could use Fable at max under that policy. The older names “Max 5x” and “Max 20x” meant Max and Ultra in these notes.

| Claude | Pro | Max | Ultra |
|---|---|---|---|
| Usage preset | `lite` | `standard` | `standard` |
| Polish passes, judge rounds, features ahead | 1, up to 2, 0 | 1, up to 2, 0 | 1, up to 2, 0 |
| Judge looks in a run, at most | 2 | 2 | 2 |
| Judge looks overnight or in grind before extra rounds, at most | 2 | 8 | 8 |
| Builds | Sonnet, high | Opus, high | Opus, max |
| Judge | Opus, medium | Fable, high | Fable, high |
| Backup judge | none | Sonnet, high | Sonnet, high |
| Quick jobs | Haiku | Haiku | Sonnet |
| Overnight | the builder's model | the builder's model | Opus, high |
| Helpers at once (`subagents.atOnce`) | 1 | 2 | 3 |
| Parallel versions (`variants.parallel`) | false | false | true |

For an existing Max record, `100x config preset standard --global` was the original preset command. The old setup then set `subagents.atOnce` and `variants.parallel`, followed by roles and effort. It compared the builder preference with the actual session. This is historical syntax, not a global write to perform. The local controls below have no global preset command.

A judge can use a large part of the allowance. If a session resets, reconcile the recorded job before resuming. Each overnight child represents another full run. The old `medium` preset sat between `lite` and `standard`; choose workload with the owner, not from an estimated token count.

### OpenAI plans (ChatGPT with Codex)

For Pro 200 the proposal assigned **Astra to judge, not build; Sol to build; Luna to quick jobs**. It tried to reserve scarce review time for hard decisions and use lower-cost capacity for routine work. Those assumptions came from conflicting pages, not a comparison run. Plan names and prices change; never infer actual IDs or shared allowance from the old table.

| OpenAI | Go or Plus | Pro 100 | Pro 200 or 500 |
|---|---|---|---|
| Usage preset | `lite` | `standard` | `standard` |
| Polish passes, judge rounds, features ahead | 1, up to 2, 0 | 1, up to 2, 0 | 1, up to 2, 0 |
| Judge looks in a run, at most | 2 | 2 | 2 |
| Judge looks overnight or in grind before extra rounds, at most | 2 | 8 | 8 |
| Builds | Sol, medium | Sol, high | Sol, high |
| Judge, a different model | Astra, medium | Astra, high | Astra, high |
| Backup judge | none | none | none |
| Quick jobs | Luna | Luna | Luna |
| Overnight | the builder's model | the builder's model | Sol, medium |
| Helpers at once (`subagents.atOnce`) | 1 | 2 | 3 |
| Parallel versions (`variants.parallel`) | false | false | true |

No backup judge was proposed. Reusing the builder’s family counted as self-review; the quick worker was not assigned to judge. Only consider another vendor when authorized, available and independent. A different vendor is not a quality guarantee. No OpenAI row asks for top effort; the owner can request it in words within actual limits. Ultrafast was left out because it targeted speed rather than quality. An old plan label is not proof of access.

### Translate the profile into a local plan

1. From the approved run directory, use `python3 -IB "$HX/control.py" config print` (`HX` is the physical `toolkit/hundredx` directory). Confirm per-run settings with the owner. Do not change account, global, preview or production settings.
2. Check `control.py helpers HOST_CEILING` against known host capacity. For example, a proposal for two children still needs a real ceiling and two available slots. This calculation grants no permission and starts no work. Record the intended number of versions separately.
3. Compare requested roles with the live host list and actual run identifiers. Tell the owner who built, who checked and which tasks did not run. If a report looks too clean, identify missing probes and reproduce the most important one. See `hundredx:100x-ref-system-card` for the limits of the old report.
