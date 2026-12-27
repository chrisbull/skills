# MegaPack as a self-contained Claude Code plugin: scope

> **ECC was removed from MegaPack in 0.14.0.** Its collection, agents, commands and guards were deleted, so the ECC rows, sections and counts below describe what MegaPack held before that release. They are kept as the record of those decisions; the ECC plugin itself stays installed. See the [changelog](../plugins/mega-pack/CHANGELOG.md#0140--remove-ecc).

> **Historical design record.** This plan was written before MegaPack was built. Since 0.11.0, the `chrisbull-skills`, `megapack-hooks` and `skill-suggest` plugins are removed, and their skills and hooks live in `plugins/mega-pack/`. Rows that name those plugins are kept as history, not as current options.

**Status:** the [first pass](#first-pass) is built in MegaPack 0.4.0, with two layout changes: the whole folder moved from `skills/mega-pack/` to `plugins/mega-pack/`, like every other standalone plugin, and the two new skills are in its `skills/` folder. Everything under [Deferred](#deferred) is not built, and nothing has been tried in a live session. The rest of this document is the plan as it was written, so its layout sections use the old path. Claude Code side only; Codex and the other harness folders are out of scope.

**Goal:** installing one plugin gives the MegaPack guides plus the commands, agents and hooks people relied on in feature-dev, frontend-design, claude-md-management and ECC, with none of those four installed.

**Sources**, pinned. Copy from Git at these commits, not from a locally synced copy (see [Risks](#risks)).

| Source | Version | Commit | Licence |
| --- | --- | --- | --- |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official): feature-dev, frontend-design, claude-md-management | 1.0.1, 1.1.1, 1.0.0 | `6690391` | Apache-2.0, no NOTICE file |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | 2.2.3 | `4adeee6` | MIT |

## First pass

20 new components beside the 24 existing guides. All are portable, and all are Markdown except the two guards. None needs an MCP server, a package install or a secret; `review-pr` uses the network through `gh`, and the three Anthropic agents can through WebFetch and WebSearch. This takes everything in feature-dev, frontend-design and claude-md-management except their READMEs and example images.

### Commands (6)

| Command | From | Depends on | Edits needed for the port |
| --- | --- | --- | --- |
| `feature-dev` | feature-dev | 3 agents below | Use scoped agent names (`mega-pack:code-explorer`). Pass the diff to the reviewer, which has no Bash. Say it is the one controller, so `projects-task-router` does not start too. Follow the user's own question style and the project's required checks. |
| `review-pr` | ECC | 6 agents below, `gh` | Scoped agent names. Report only: `code-simplifier` can write files, so tell it to propose, not edit. Without `gh`, review the local diff. |
| `build-fix` | ECC | The project's build tool | None beyond frontmatter. |
| `refactor-clean` | ECC | The project's tests, Git; optional knip, depcheck, ts-prune, vulture | Its undo step, `git checkout -- <file>`, also discards the user's uncommitted edits: require a clean file first or undo only its own change. Don't let `npx` download tools without asking. |
| `test-coverage` | ECC | The project's test runner | None beyond frontmatter. |
| `revise-claude-md` | claude-md-management | Read, Edit, Glob | It writes `.claude.local.md`; Claude Code reads `CLAUDE.local.md`. Search with Glob, since Bash is not in its allowed tools. If `CLAUDE.md` only imports `AGENTS.md`, edit `AGENTS.md`. |

`revise-claude-md` stays model-invocable, because that is how it gets used. The other five are user-invoked (`disable-model-invocation: true`): they start agents or change code, and this keeps them out of every session's context.

### Agents (10)

| Agent | From | What it does | Tools, model |
| --- | --- | --- | --- |
| `code-explorer` | feature-dev | Traces a feature from entry point to storage | Read-only, Sonnet |
| `code-architect` | feature-dev | Returns one implementation blueprint | Read-only, Sonnet |
| `code-reviewer` | feature-dev | Reports bugs and rule breaks at 80+ confidence | Read-only, Sonnet |
| `comment-analyzer` | ECC | Finds wrong or stale comments | Read-only, Haiku |
| `pr-test-analyzer` | ECC | Checks that tests cover the changed behaviour | Read and Bash, Sonnet |
| `silent-failure-hunter` | ECC | Finds swallowed errors and bad fallbacks | Read and Bash, Sonnet |
| `type-design-analyzer` | ECC | Rates types on invariants and encapsulation | Read-only, Sonnet |
| `code-simplifier` | ECC | Simplifies recent code, same behaviour | Can edit, Sonnet |
| `planner` | ECC | Writes a phased plan with risks | Read-only, Opus |
| `a11y-architect` | ECC | Designs and audits for WCAG 2.2 | Can edit, Sonnet |

- None needs another file, MCP server or environment variable.
- ECC also has a `code-explorer`, `code-architect` and `code-reviewer`. One plugin can't hold both sets. Keep Anthropic's: they are what `feature-dev` was written for, and the reviewer already uses the 80+ confidence rule `review-pr` asks for.
- Remove tool names Claude Code no longer documents from the three Anthropic agents (`LS`, `NotebookRead`, `KillShell`, `BashOutput`).
- Drop "Automatically activated" and "PROACTIVELY" from `planner`, so the guides and `projects-task-router` keep ownership of planning.

### Skills (2)

| Skill | From | Depends on | Edits needed |
| --- | --- | --- | --- |
| `claude-md-improver` | claude-md-management | Its 3 reference files | Same `CLAUDE.local.md` fix. Drop the `#` key tip, which the current memory docs don't mention. Drop `tools:`, which is not a skill field; don't turn it into `allowed-tools`, which would pre-approve Bash and Edit. |
| `frontend-design` | frontend-design | None | None. Keep its `LICENSE.txt`. |

Each also needs `agents/openai.yaml`, as every skill in this repo does.

### Guards (2 hooks, off by default)

| Guard | From | What it blocks | Files | Median time |
| --- | --- | --- | --- | --- |
| `block-no-verify` | ECC | `git commit` or `git push` that skips Git hooks | 2 (86 KB) | 33 ms |
| `config-protection` | ECC | Edits to an existing linter or formatter config; creating a new one is allowed | 2 (10 KB) | 32 ms |

- Node 18+ only, no packages. Both ran correctly on their own outside ECC.
- Switch: `MEGAPACK_GUARDS=git|config|all`. Unset means nothing starts. Do not reuse `MEGAPACK_HOOKS`: people who set it to `all` agreed to hints, not blocks.
- On an allowed call both scripts print the hook input back. Claude Code tries to read that as hook output, so the port must print nothing.
- Rename the `ECC_*` variables they read.
- Not a security boundary. `block-no-verify` says it does not catch a bypass built at run time. If Node is missing, calls are allowed.

## Layout

Make `skills/mega-pack/` itself the plugin root. No existing file moves.

```text
skills/mega-pack/
├── .claude-plugin/plugin.json   new: name "mega-pack", version 0.4.0,
│                                explicit skills, commands and agents lists
├── commands/*.md                new: 6
├── agents/*.md                  new: 10
├── hooks/hooks.json             new: guards only
├── hooks/guards/*.js            new: 2 guards and their 2 helper files
├── tests/                       new: guard and packaging tests
├── claude-md-improver/          new skill
├── frontend-design/             new skill
├── CREDITS.md, licenses/        new: file-by-file source, commit, licence, changed or not
├── megapack-*/                  unchanged: 24 guides
└── catalog/ collections/ benchmarks/ runtime/   stay where they are
```

Add one entry to `.claude-plugin/marketplace.json`: `mega-pack`, source `./skills/mega-pack`. Names become `/mega-pack:feature-dev`, `mega-pack:code-explorer`, `mega-pack:megapack-review`.

| Alternative | Why not |
| --- | --- |
| New `plugins/mega-pack/` | An installed plugin can't read files outside its own folder, so the guides, collections and `pack.py` would have to move or be copied. |
| Extend `chrisbull-skills` | Everyone with the 14 small skills would get 24 guides, 10 agents and guards, with no separate switch. |
| Extend `megapack-hooks` | Doctor and its own `--check` compare its hook commands exactly, so any new hook reports an error. It also promises no blocking. Leave it as it is. |

**Tested in a throwaway copy of the repo:** `claude plugin validate` passes with 26 skills, 6 commands and 10 agents. The five `runtime/test_*.py` files and `pack.py playbook` pass from an install-like path. `scripts/check.sh` passes once its plugin loop includes this folder and the two new skills have metadata and README lines.

### Code changes outside the new files

1. `scripts/check.sh`: add `./skills/mega-pack/.claude-plugin/plugin.json` to the standalone plugin loop. Check that each file in `commands/` has a description.
2. `runtime/pack.py`: recognise a plugin install. Run from a copied install on a machine that also links the guides, Doctor gives 48 false "stale link" warnings; `discover` only knows Skillshare links.
3. `collections/stacks/map.json`: update the `reason` for `feature-dev`, `build-fix`, `refactor-clean`, `review-pr` and `test-coverage`. Leave `retain` alone until the behaviour is compared.

## Docs that become wrong

| File | What changes |
| --- | --- |
| `README.md` | "Not bundled in the default plugin" needs the new install route. Add `mega-pack` under **Plugins**. Extend the "two routes gives you every skill twice" warning to it. |
| `AGENTS.md` | "Standalone plugins ship under `plugins/`" gets one exception. The bucket list omits `mega-pack/`. Add rules for commands and copied files. |
| `skills/mega-pack/README.md` | "Keep the originals for tools", "24 host entries" and the skill lists. Add commands, agents, guards and an install line. |
| `skills/mega-pack/OPERATIONS.md` | "Not part of the default plugin", install and removal, `discover`, hook checks, and "never replace them with upstream text". |
| `skills/mega-pack/CHANGELOG.md` | 0.4.0 entry. |
| `skills/mega-pack/catalog/README.md` | "No source was cleared for redistribution" needs a pointer to `CREDITS.md`. |
| `plugins/megapack-hooks/README.md` | Point to the guards and say they use a separate switch. |
| `plugins/projects-task-router/README.md` | "Enable only one orchestrator": say `/mega-pack:feature-dev` runs only when typed. |

## Collections added in 0.13.0

Five collections were added after this plan, condensed from 21 MIT-licensed repositories pinned in [CREDITS.md](../CREDITS.md). They are lookup material only: each section is condensed, and lookup installs nothing.

| Collection | Sections | Source | Covers |
| --- | --- | --- | --- |
| `motion` | 21 | 11 iart-ai video repositories | Short-form, explainer, ad, talking-head, map and Manim video |
| `craft` | 20 | iart-ai motion, javascript-animation, kinetic-typography, lower-thirds, generative-illustration | After Effects, Remotion, canvas animation, beat sync and sound |
| `webmotion` | 16 | iart-ai web-animation, webgl-animation, freelance-motion | Web, WebGL, SVG and Lottie motion, brand motion, pricing and briefs |
| `hundredx` | 48 | DeadInternetStudios/100x-engineer-skill | The 100x build loop and its reference sections |
| `visual` | 8 | nicobailon/visual-explainer | Visual pages, figures, state machines, plans, reviews and decks |

They have no model trials yet, so their scores are not evidence. Thirteen `hundredx` sections are split from sibling sections and fully traced to their upstream files. Five are partly traced: the traced parts are copied, and the untraced parts are written for MegaPack, not copied (see CREDITS.md).

## Deferred

### ECC commands that the collections map to

46 of ECC's 99 commands have a row in `collections/stacks/map.json`: 37 as `source-command-*` and 9 through a skill of the same name. Four are in the first pass (`build-fix`, `refactor-clean`, `review-pr`, `test-coverage`), and ECC's shorter `feature-dev` is replaced by Anthropic's. The other 41:

| Commands | What they do | Depends on | Portable | Why deferred |
| --- | --- | --- | --- | --- |
| `orch-add-feature`, `orch-build-mvp`, `orch-change-feature`, `orch-fix-defect`, `orch-refine-code` | Plan, test, build, review and commit in gated steps | `orch-pipeline` skill, which names 12 agents | With edits | A second controller beside `projects-task-router`. |
| `hookify`, `hookify-configure`, `hookify-list`, `hookify-help` | Turn a complaint into a project hook rule | Rule engine on 4 events, `conversation-analyzer` | With edits | Runs project-supplied rules on every tool call; needs its own safety review. |
| `learn`, `promote`, `projects`, `prune`, `instinct-status`, `instinct-export`, `instinct-import` | Learn habits from sessions | Python CLI, background observer, private state folder | No | Records every tool call. Saving skills to a private folder conflicts with this repo's `continuous-learning`. |
| `epic-claim`, `epic-decompose`, `epic-publish`, `epic-review`, `epic-sync`, `epic-unblock`, `epic-validate` | Coordinate work through GitHub issues | `github-coordination.js`, `gh`, label scheme | No | Writes to shared issues; needs an issue workflow not in use here. |
| `plan-canvas`, `ui-canvas` | Review a plan or mockup in the browser | Local web server, browser, 2 hooks | No | Large runtime with its own state. |
| `go-build`, `go-review`, `cpp-review`, `gradle-build`, `fastapi-review` | Language-specific fix or review | That language's agent and skills | Yes | Low use. Add per language on demand. |
| `update-docs`, `update-codemaps` | Regenerate docs from source | None | Yes | Creates new doc trees; the writing guide covers the method. |
| `issue-review` | Checks a GitHub issue against the code | `gh`, its skill | Yes | First candidate for the second pass. |
| `marketing-campaign` | Plans a campaign and its copy | Web tools, `marketing-agent` | Yes | Not core; the business and writing guides cover it. |
| `security-scan` | Scans agent settings and hooks | `npx ecc-agentshield` | No | Downloads and runs an outside package. |
| `token-card` | Commits a usage card to the repo | Session logs, its skill's script | No | Publishes private usage figures. |
| `setup-pm` | Saves a preferred package manager | Script, `CLAUDE_PACKAGE_MANAGER` | With edits | the session hints already give it. |
| `auto-update`, `ecc-guide`, `skill-host-compat` | Maintain ECC itself | ECC repo scripts | No | No use without ECC. |
| `jira` | Reads and updates tickets | `JIRA_*` secrets or MCP | No | Already excluded by the map. |

### ECC commands with no row in the map (53)

| Commands | Why deferred |
| --- | --- |
| `plan`, `plan-prd`, `code-review`, `pr`, `checkpoint`, `aside`, `model-route` | Portable text, but Claude Code, the guides or `projects-task-router` already do it. `code-review` and `pr` also publish to GitHub. |
| `prp-prd`, `prp-plan`, `prp-implement`, `prp-commit`, `prp-pr` | Adapted from a third project (PRPs-agentic-eng) whose licence is not included. So is the PR mode of `code-review`. |
| `python-review`, `react-build`, `react-review`, `react-test`, `vue-review`, `rust-build`, `rust-review`, `rust-test`, `kotlin-build`, `kotlin-review`, `kotlin-test`, `flutter-build`, `flutter-review`, `flutter-test`, `go-test`, `cpp-build`, `cpp-test` | One language each, with its own agents, skills and rules files. React and Python are second-pass candidates. |
| `multi-plan`, `multi-execute`, `multi-workflow`, `multi-backend`, `multi-frontend`, `santa-loop`, `astra-review` | Need other vendors' CLIs, an outside runtime or extra MCP servers. |
| `gan-build`, `gan-design`, `loop-start`, `loop-status`, `orch-review` | Long-running loops or the Workflow tool, with several agents each. |
| `save-session`, `resume-session`, `sessions`, `cost-report`, `skill-health`, `evolve`, `learn-eval`, `skill-create` | Read or write private session history and metrics. |
| `project-init`, `harness-audit`, `quality-gate`, `pm2` | ECC installer and scripts, or a separate process manager. |

### ECC agents (72: 7 in, 65 not)

| Agents | Why deferred |
| --- | --- |
| `code-explorer`, `code-architect`, `code-reviewer` | Replaced by the feature-dev versions. |
| `architect`, `security-reviewer`, `tdd-guide`, `build-error-resolver`, `refactor-cleaner`, `doc-updater`, `database-reviewer`, `performance-optimizer`, `e2e-runner`, `typescript-reviewer`, `python-reviewer` | Portable and referenced by mapped skills, mainly `orch-*`. Every agent's description loads in every session, so add them with the workflow that calls them. |
| The other language or framework reviewers and build resolvers (cpp, csharp, dart, django, fastapi, flutter, fsharp, gdscript, go, harmonyos, java, kotlin, php, pytorch, react, ruby, rust, swift, vue) | Portable, low use. React and Vue also read ECC rules files. |
| `gan-planner`, `gan-generator`, `gan-evaluator`, `loop-operator`, `harness-optimizer`, `agent-evaluator`, `conversation-analyzer`, `spec-miner` | Belong to deferred loops or need ECC scripts. |
| `docs-lookup` | Needs the Context7 MCP server. |
| Specialists: `bengali-reviewer`, `chief-of-staff`, `commit-reviewer`, `healthcare-reviewer`, `homelab-architect`, `marketing-agent`, `mle-reviewer`, `network-architect`, `network-config-reviewer`, `network-troubleshooter`, `opensource-forker`, `opensource-packager`, `opensource-sanitizer`, `rag-pipeline-reviewer`, `seo-specialist` | Outside the core coding workflows. |

### ECC hooks

ECC runs its hooks through a shared launcher that alone pulls in 13 files (115 KB). The two guards are the smallest useful ones that run without it.

| Hook | What it does | Why deferred |
| --- | --- | --- |
| `gateguard-fact-force` (Bash, PowerShell, edits) | Refuses the first edit until questions are answered | 16 files, 367 KB. Already switched off locally. |
| `commit-quality`, `git-push-reminder`, `tmux-reminder`, `auto-tmux-dev`, `doc-file-warning`, `suggest-compact`, `context-gate` | Reminders and commit checks | Already switched off locally. |
| `stop:format-typecheck`, `edit:accumulator`, `quality-gate` | Format and typecheck edited files | Runs project tools without asking and changes files after a turn. Best second-pass hook. |
| `check-console-log`, `edit:console-warn`, `design-quality-check` | Style warnings | Noise; review and `pixel-audit` cover it. |
| `hookify-runtime` | Runs project rule files | Ships with the hookify commands. |
| `observe`, `evaluate-session`, `session-start`, `session-end`, `session-end-marker`, `pre-compact` | Save and restore session memory | Store private content; two can call `claude -p`, which costs tokens. |
| `cost-tracker`, `metrics-bridge`, `context-monitor`, `session-activity-tracker`, `skill:track`, `command-log`, `governance-capture` | Metrics and audit logs | Write private logs; nothing in the first pass reads them. |
| `mcp-health-check` | Blocks calls to unhealthy MCP servers | Reads MCP settings, contacts servers, can run a reconnect command. |
| `plan-canvas-sessions`, `plan-canvas-pending` | Deliver browser feedback | Ship with Plan Canvas. |
| `desktop-notify`, `pr-created`, `build-complete` | Notifications | Claude Code has its own notifications. |

### ECC scripts

ECC has 416 script files. The first pass takes four: the two guards, `shell-scan.js` and `recovery-hints.js`. The rest serve the deferred commands and hooks above, other harnesses, or ECC's own installer, tests and releases. ECC's `rules/`, `contexts/`, `mcp-configs/` and `workflows/` folders are also out: nothing in the first pass reads them.

## Risks

- **Licence.** The repo is public and this is its first bulk copy of upstream text. Apache-2.0 needs the licence text and a note in each changed file; MIT needs its copyright notice. Set the manifest licence to `MIT AND Apache-2.0`.
- **Altered local copies.** `scripts/plugin-skill-filter` adds two lines to ECC's commands and skills, in the synced source as well as the install. Copying from there would ship `disable-model-invocation: true` by accident.
- **Every guide twice.** Skillshare already links the guides into Claude. Enabling the plugin as well loads all 24 again, so one route must go (see the open question).
- **Overlapping triggers.** `frontend-design` competes with `megapack-design` and `megapack-frontend`. Rerun the trigger probes; if it wins wrongly, make it user-invoked.
- **Context.** Agents and the three model-invocable additions cost about 600 tokens a session (description bytes divided by four), about the same as the 24 guides.
- **Guards block.** A wrong match stops real work, which is why they are off by default.

## Not verified

- No live session ran the plugin. Command, agent and guard behaviour inside Claude Code is unproven, and so is parity with the originals.
- Whether an agent starts when only some of its listed tools exist. The docs cover only the case where none do.
- How Skillshare treats `commands/` and `agents/` inside a bucket, or installs this plugin.
- Upstream guard tests need work: 909 of 911 `block-no-verify` tests pass outside ECC (the other two need ECC's launcher), and almost all `config-protection` tests go through that launcher and must be rewritten.

## Acceptance checks for the build

1. `bash scripts/check.sh`, the five `runtime/test_*.py` files and `test_inventory.py` pass.
2. Guard tests: block, allow, off by default, silent when allowed, oversized input, Node missing.
3. A packaging test: every component is in `CREDITS.md`; no file mentions `ecc:`, `ECC_`, `~/.claude/plugins` or `hidden-by`; every agent a command names exists.
4. With the four originals disabled, one `claude --plugin-dir plugins/mega-pack` session on a sample repo runs `feature-dev` to the approval stop, `review-pr` on a small diff, `claude-md-improver` to its report, and both guards.
5. Doctor reports no errors or false warnings from the checkout and from a copied install.

## Open question

**How should machines that use Skillshare get the guides on Claude?** Recommended: add this checkout as a local marketplace, where plugins load in place and edits stay live, then exclude `_chrisbull__plugins__mega-pack__*` from Skillshare's Claude target only. Codex keeps its links. This changes what is enabled, so it is the owner's decision and not part of the build.
