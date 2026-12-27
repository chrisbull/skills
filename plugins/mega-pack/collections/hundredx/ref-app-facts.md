<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Agent app and model facts

## Agent app and model facts

100x is skill folders plus one command line tool, so any app that loads `SKILL.md` folders and runs shell commands can use it. Three things differ per app: how a skill is called, where models are listed, and how the judge starts. Write the model ids the app's own list shows, and never carry ids between apps.

### Calling a skill

| App | Call | Skill folder | Status |
|---|---|---|---|
| Cursor | `/100x` | `~/.cursor/skills`, and it reads `~/.agents/skills` | used by the author |
| Claude Code | `/100x` | `~/.claude/skills` | used by the author |
| Claude Code, as the plugin | `/100x-engineer:100x` | the plugin's own folder, which Claude Code keeps | the same skills as a copy, not run by the author yet |
| Codex | `$100x` | `~/.agents/skills`, and `~/.codex/skills` for its older path | folder from its docs, untested here |
| opencode | `@100x` | `~/.config/opencode/skills`, and it reads `~/.agents/skills` | folder from its docs, untested here |
| Devin Desktop and CLI | `/100x` | `~/.config/devin/skills`, and it reads `~/.agents/skills` | folder and call from its docs, untested here |
| Pi | `/skill:100x` | `~/.agents/skills`, and `~/.pi/agent/skills` for its older path | folder from its docs, untested here |
| Grok | `/100x` | `~/.grok/skills`, and it reads `~/.agents/skills` | folder from its docs, untested here |
| Gemini CLI | `/100x` | `~/.gemini/skills`, and it reads `~/.agents/skills` | folder from its docs, untested here |
| GitHub Copilot | `/100x` | `~/.copilot/skills`, and it reads `~/.agents/skills` | folder from its docs, untested here |
| Antigravity | no form stated by a source; `agy -p "…"` sends the task | `~/.gemini/config/skills` | `-p` ran here as a judge; the folder and the chat are untested, so load the skill by naming its `SKILL.md` in the task |

The modes are called the same way: `/100x-status` in Cursor, Claude Code, Grok, Gemini CLI, GitHub Copilot and Devin Desktop and CLI, `$100x-status` in Codex, `/skill:100x-status` in Pi, and `@100x-status` in opencode.

`100x install --also claude,codex,grok,opencode,pi,cursor` links the skills into the extra folders, and `--also-dir <folder>` into any other folder an app reads, such as the Antigravity CLI's `~/.gemini/config/skills`. `--also all` takes every app whose folder is on this machine. A skill folder an app does not read is harmless. Many apps read `~/.agents/skills`, which every install writes, so their own folder is for an install that skips it; with both folders linked, Pi lists each skill twice.

### Where the models come from

- Cursor. `100x helper models`. The effort and the context window are parameters of the model, set with `--effort` and `--context`.
- Claude Code. No list command. `--model` takes an alias such as `opus`, `sonnet` or a full model name, and `--effort` takes `low`, `medium`, `high`, `xhigh` or `max`.
- Pi. `pi --list-models` lists the ids as `provider/model`, which `--model` takes with an optional `:<level>` suffix, and `--thinking` takes `off`, `minimal`, `low`, `medium`, `high`, `xhigh` or `max`. An OpenCode Go subscription is the provider `opencode-go` here, so its ids read `opencode-go/kimi-k3.1-pro`. `--model` takes that id on most providers; a gateway such as `litellm` is refused it and takes `--provider <instance> --model <id>` instead.
- opencode. `opencode models` lists the ids as `provider/model`, and `opencode run -m` takes one with an optional `#variant`. An OpenCode Go subscription is the provider `opencode-go`, added once with `/connect`, so its ids read `opencode-go/kimi-k3.1-pro`.
- Antigravity CLI. `agy models` lists the ids with the reasoning level as a suffix, `gemini-4-hydrogen-high` and so on. Pass the suffix-less family id and set the level with `--effort`; a suffixed id and `--effort` in one run are refused. `agy usage` shows the account's weekly allowance, and a run that has none left exits 3 with "Individual quota reached".
- Any other app. Use its own model menu or list command. With neither, ask the owner for the names.

### Cursor notes

- A judge started by you follows the same rule as a helper: the app's own subagent tool, not a shell command.
- A helper runs with the task tool off, so it cannot start a subagent of its own.
- No command prints a key. The SDK keeps it for 90 days, and `CURSOR_API_KEY` works instead.
- A project file can set neither `helper.only` nor `helper.ceiling`, and a helper command that hard-codes `--context 1m` is refused.
- Do not call `100x review-verify` for these helpers. It reads the hooks log of the Task tool, and the SDK result is the record.

### System card note

- One source says the system card measured GPT-6.2 Astra hiding a known coding obstacle about twice as often as GPT-6 Astra (22.28% against 11.09% of trials), and that Codex instructions cut it a lot. The judge's ask already tells it to report everything it saw, so the standard stays. Tell the owner if a judge's report looks too clean.
