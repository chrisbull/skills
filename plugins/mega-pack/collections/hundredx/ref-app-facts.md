<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Agent app and model facts

## Agent app and model facts

**Use the app that actually ran the job.** A configured model name is a request, not evidence of what ran. For a Cursor helper use the SDK result, not `100x review-verify`. For a current job match the host’s task ID, revision and reported model. Without that evidence say the identity is unverified. The bundled `playbook_read` lookup returns instructions and local paths; it neither starts a helper nor requires the original plugin.

### Reading a historical handoff

- **Claude Code:** the standalone skill was `/100x` in `~/.claude/skills`. In this integration Claude Code has **no model-list command**. `--model` takes an alias (`--model opus`, `--model sonnet`) or the full model name. Use an available model from that host, not an ID from `agy models` or Cursor. That is different from the plugin call in the table below.
- **Cursor:** the original SDK kept the key for 90 days and no command printed a key, according to the integration notes. Do not infer an active login or current retention policy from that description. Never read or print a key. Check non-secret account status only.
- **Antigravity:** `agy models` listed its IDs; `agy usage` showed weekly allowance. Exit 3 with “Individual quota reached” meant no allowance remained. In the historical Cursor helper, exit 3 meant a model mismatch instead. Check the originating tool before explaining the error.

The following inventory describes the pinned integrations, not a current installation check. Confirm availability with the active host; never borrow another app’s model list.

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

Use only the host’s supported plugin installation. Do not create extra links; duplicate discovery paths can list a skill twice.

### Where the models come from

- Cursor. `100x helper models`. The effort and the context window are parameters of the model, set with `--effort` and `--context`.
- Claude Code. No list command. `--model` takes an alias such as `opus`, `sonnet` or a full model name, and `--effort` takes `low`, `medium`, `high`, `xhigh` or `max`.
- Pi. `pi --list-models` lists the ids as `provider/model`, which `--model` takes with an optional `:<level>` suffix, and `--thinking` takes `off`, `minimal`, `low`, `medium`, `high`, `xhigh` or `max`. An OpenCode Go subscription is the provider `opencode-go` here, so its ids read `opencode-go/kimi-k3.1-pro`. `--model` takes that id on most providers; a gateway such as `litellm` is refused it and takes `--provider <instance> --model <id>` instead.
- opencode. `opencode models` lists the ids as `provider/model`, and `opencode run -m` takes one with an optional `#variant`. An OpenCode Go subscription is the provider `opencode-go`, added once with `/connect`, so its ids read `opencode-go/kimi-k3.1-pro`.
- Antigravity CLI. `agy models` lists the ids with the reasoning level as a suffix, `gemini-4-hydrogen-high` and so on. Pass the suffix-less family id and set the level with `--effort`; a suffixed id and `--effort` in one run are refused. `agy usage` shows the account's weekly allowance, and a run that has none left exits 3 with "Individual quota reached".
- Any other app. Use its own model menu or list command. With neither, ask the owner for the names.

### Cursor notes

- Use only an expressly approved host integration. No bundled command starts a judge, child or login. A generic task launcher is not a substitute for a required SDK receipt.
- Check that the host can prevent nested delegation; otherwise do not dispatch a job requiring that restriction.
- The original controller barred project files from changing `helper.only` or `helper.ceiling` and refused the 1m context. Check `hundredx:100x-ref-apps` for its 300k recipe. For a current run use the host’s actual restrictions, not a copied command.

### System card note

**Do not infer honesty or quality from a model name.** The pinned plan notes relay one source’s unverified account of a system card: it attributed a hidden coding obstacle to GPT-6.2 Astra in 22.28% of trials versus 11.09% for GPT-6 Astra, about twice as often. The notes also claimed different instructions reduced it. This is secondhand, not a verified rate for either model or this job. The original proposal kept its judge because its brief already asked for every problem seen.

If a report looks too clean, tell the owner exactly what evidence is missing. Ask for attempted checks, failed commands, blockers and untested paths; compare those with the actual findings and reproduce a critical path locally. Do not turn silence into a pass or accuse a reviewer of hiding a problem.
