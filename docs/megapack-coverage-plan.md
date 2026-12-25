# Mega Pack coverage plan

**Goal:** Mega Pack becomes the one source of our own, improved versions of the skills and plugins it scanned. When it covers a source, that original is turned off and uninstalled.

**This document measures the gap and ranks the work.** Batches built since then: Superpowers gaps (0.5.0), mattpocock (0.6.0), addyosmani (0.7.0), gstack (0.8.0), and the tools and vendor-CLI lists. The percentages below are the measurement made before those batches; no original is cleared for removal. [The scope doc](megapack-scope.md) lists what 0.4.0 took from ECC and three Anthropic plugins, and what it deferred.

## Summary

- **Real size:** the 2,060 scanned rows are 986 different skills. The rest are translations, copies for other harnesses, and second copies. ECC alone is 1,212 rows but 304 skills.
- **Covered now:** our maps mark 36 of the 986 (4%) as not needing the original, and 345 (35%) as partly covered. 595 (60%) have no bundled procedure at all. Weighted, that is **about 16%** (estimated; range 13% to 21%).
- **Order:** Superpowers, gstack, ECC, oh-my-claudecode, mattpocock/skills, then ten smaller ones.
- **Main obstacle:** the missing parts are mostly programs, not text: a browser driver, a release engine, a session store and MCP servers.
- **Before any uninstall:** this repo's [fallback routers](../skills/routers/README.md) name many of the originals. Removing one without updating the routers leaves dead handoffs.

## How this was measured

**M** means measured, **E** means estimated.

| Input | Used for |
| --- | --- |
| Local catalog snapshot of 2026-12-21 (`sources.json`, `coverage.csv`, `packages.json`, `attribution.json`) | All row, byte, hook, tool, mixed and licence counts (M). It is private, ignored by Git and not committed. It is not in a fresh checkout. |
| `plugins/mega-pack/collections/*/map.json` | Which skills have a bundled section, and whether the map says to keep the original (M). |
| Installed copies of the top sources, read only | Commands, agents, hooks, scripts and dependencies (M). |
| `pack.py playbook` lookups on 28 topics | Whether a topic from an unmapped source finds anything (M). |
| Skill-run log, Claude Code only, 11 days in December 2026 | Usage bands (M, shown only as bands because this repo is public). |

- The snapshot matches the [reference run](../plugins/mega-pack/catalog/README.md#reference-run-aggregates-only): 2,060 rows, 19,239,387 bytes, 476 translations, 228 adapters, 137 mixed.
- "Skills" below means different names among primary rows. The column adds up to 1,011, not 986, because some names appear in more than one source.
- Coverage levels are about content, not proof. No live session has compared Mega Pack with any original, so even "full" means "the map says so".

## Every origin

Columns: rows, skills, thousands of bytes, rows that declare hooks, rows that declare tools, mixed rows. All M. **Now** is the coverage level (E), except for the four mapped sources, where it comes from the maps.

| Origin | Rows | Skills | KB | Hooks | Tools | Mixed | Now | What covers it, and why that level |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |
| ECC | 1,212 | 304 | 10,701 | 0 | 42 | 116 | Partial | `stacks` collection (330 IDs, 67 sections), 4 commands, 7 agents, 2 guards. Sections hold 2.5% of the source text; the map keeps 323 of 330. |
| CLI-Anything | 130 | 79 | 752 | 0 | 0 | 0 | None | `megapack-tools` covers choosing a CLI. The source wraps one desktop app per skill. |
| oh-my-claudecode (OMC) | 85 | 85 | 761 | 0 | 0 | 2 | Partial | About 20 overlap build, review, testing and `projects-task-router`. No map; its runtime is absent. |
| Paperclip | 80 | 22 | 834 | 0 | 2 | 3 | None | Drives its own server. |
| gstack | 71 | 70 | 1,290 | 5 | 66 | 1 | Partial | `delivery` collection (58 IDs). The map keeps 47; 14 skills are unmapped. |
| iart-ai (19 repos) | 57 | 56 | 611 | 0 | 0 | 1 | Partial | `megapack-media` and a few ECC sections give the method, not the techniques or templates. |
| mattpocock/skills | 40 | 31 | 182 | 0 | 0 | 1 | Partial | About 14 overlap testing, build, review, architecture and product. Tickets, triage and domain modelling are missing. |
| addyosmani/agent-skills | 26 | 26 | 364 | 0 | 0 | 2 | Partial | About 21 overlap a guide. Observability and deprecation lookups find nothing. |
| Superpowers (2 copies) | 25 | 15 | 267 | 0 | 0 | 0 | Partial | `methods` collection covers all 15; the map releases 9. 0.5.0 changed 7 sections: `writing-plans` and the other 6, which stay until compared, and `brainstorming` still lacks its preview server. |
| emilkowalski/skills | 22 | 22 | 300 | 0 | 0 | 0 | None | One ECC motion section. Lookups for animation, gesture and layout shift find nothing. |
| Taste | 17 | 17 | 41 | 1 | 0 | 0 | Partial | `studio` collection covers all 17; the map releases 11. The parent bundle has 120 MB of scripts and assets. |
| 100x-engineer-skill | 16 | 14 | 151 | 0 | 0 | 0 | None | A second controller; `projects-task-router` has that job. |
| context-mode | 9 | 3 | 3 | 0 | 0 | 0 | None | The value is its MCP server, not the 3 skills. |
| vercel-labs/agent-skills | 9 | 9 | 70 | 0 | 0 | 1 | Partial | About 3 overlap frontend and writing. |
| anti-slop | 7 | 7 | 194 | 0 | 7 | 1 | Partial | About 4 overlap `studio` copy and design sections. |
| agent-desktop | 7 | 5 | 107 | 0 | 0 | 0 | None | Instructions for its own binary. |
| ponytail | 6 | 6 | 21 | 0 | 0 | 0 | Partial | `megapack-review`, `code-simplifier`, `refactor-clean`. |
| ui-ux-pro-max | 6 | 6 | 46 | 0 | 0 | 1 | Partial | About 2 overlap `megapack-design`. Its searchable design data is missing. |
| vercel-labs/skills | 4 | 3 | 22 | 0 | 0 | 0 | Partial | This repo's `skill-finder` does the main job. |
| MemPalace | 3 | 3 | 23 | 0 | 0 | 0 | None | Drives its own MCP server. |
| prompts.chat | 2 | 2 | 4 | 0 | 0 | 0 | None | Needs its online registry. |
| Stand-alone skills (35 folders) | 36 | 36 | 537 | 1 | 7 | 1 | Partial | About 8 overlap design, writing and research. |
| OpenAI investment-banking | 23 | 23 | 383 | 0 | 0 | 2 | Partial | `megapack-finance` has DCF and LP bridges only. |
| OpenAI templates | 20 | 20 | 30 | 0 | 0 | 0 | None | Document templates; the value is the files. |
| OpenAI Figma | 19 | 19 | 288 | 0 | 0 | 1 | None | Drives Figma's MCP server. |
| OpenAI, other bundles and built-ins | 52 | 52 | 560 | 0 | 0 | 2 | None | App connectors and host features. |
| Hermes built-ins | 43 | 43 | 453 | 0 | 0 | 2 | Partial | About 5 overlap build and testing. Ships with Hermes. |
| Cursor built-ins | 26 | 26 | 212 | 0 | 0 | 0 | None | Ships with Cursor. |
| Other small plugins | 7 | 7 | 34 | 0 | 2 | 0 | None | Interface and messaging add-ons. |
| **Total** | **2,060** | **986** | **19,239** | **7** | **126** | **137** | | |

- **Not in the scan:** feature-dev, frontend-design and claude-md-management. 0.4.0 already ports them, except READMEs and example images, so they add to coverage without changing these counts.
- `declares_hooks` counts hooks named inside a skill file. It misses a plugin's own `hooks.json`: ECC has 26 hook entries there and OMC has 30 (M).

### By domain

| Domain | Rows | Skills | KB | Hooks | Tools | Mixed |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| agents | 287 | 155 | 2,609 | 0 | 23 | 11 |
| testing | 188 | 52 | 1,814 | 0 | 21 | 7 |
| media | 145 | 106 | 1,385 | 0 | 6 | 1 |
| build | 139 | 61 | 1,511 | 0 | 9 | 6 |
| design | 137 | 97 | 1,459 | 2 | 16 | 3 |
| review | 101 | 51 | 828 | 1 | 14 | 6 |
| writing | 90 | 49 | 704 | 0 | 6 | 4 |
| automation | 88 | 39 | 702 | 0 | 4 | 9 |
| backend | 86 | 17 | 870 | 0 | 0 | 11 |
| infrastructure | 83 | 37 | 806 | 0 | 5 | 10 |
| finance | 71 | 39 | 749 | 0 | 0 | 2 |
| productivity | 70 | 46 | 364 | 0 | 0 | 1 |
| data | 67 | 25 | 656 | 0 | 2 | 16 |
| product | 65 | 33 | 577 | 1 | 4 | 7 |
| research | 65 | 28 | 379 | 0 | 2 | 7 |
| business | 64 | 22 | 934 | 0 | 0 | 6 |
| ai | 63 | 24 | 510 | 0 | 1 | 5 |
| frontend | 61 | 20 | 610 | 0 | 0 | 11 |
| mobile | 58 | 23 | 582 | 0 | 5 | 8 |
| security | 55 | 18 | 638 | 3 | 6 | 2 |
| tools | 48 | 28 | 274 | 0 | 0 | 0 |
| architecture | 29 | 18 | 280 | 0 | 2 | 4 |

Media and design hold the most different skills after agents, and the least bundled detail. The four maps are almost all engineering, except Taste.

## Coverage total

| Level | Skills | Share |
| --- | ---: | ---: |
| Full: the map says the original is not needed | 36 | 4% (M) |
| Partial: a section exists, but the map keeps the original | 345 | 35% (M) |
| Excluded on purpose | 10 | 1% (M) |
| Nothing mapped | 595 | 60% (M) |

**Weighted total, about 16% (E).** Full counts 1. Partial counts 0.6 for Superpowers (0.8 after 0.5.0, which adds about 0.1 points and leaves the total at 16%), 0.5 for Taste, 0.4 for gstack and 0.25 for ECC. The roughly 88 unmapped skills that overlap a guide count 0.3. Moving only ECC's weight between 0.15 and 0.4 gives 13% to 21%.

How much source text each collection keeps (M):

| Collection | Source skill files | Bundled sections | Kept |
| --- | ---: | ---: | ---: |
| Superpowers (0.5.0) | 143 KB | 54 KB | 38% |
| gstack | 1,265 KB | 70 KB | 5.5% |
| ECC | 2,952 KB | 74 KB | 2.5% |

Shorter is not worse by itself: in the [paired trials](../plugins/mega-pack/benchmarks/README.md#bundled-workflow-trials-03) the bundled sections passed 28 of 30 cases and the originals 18 of 30. That sample is small, text-only and picked by us.

## Ranked backlog

**Score = size + missing + 2 × usage − licence risk.** Usage counts double because covering something nobody runs saves nothing. Ties go to higher usage, then lower risk, then work already started. Scores are judgement (E) on measured inputs.

- **Size:** skills, commands and agents together. 1 is under 10, 2 is 10 to 19, 3 is 20 to 49, 4 is 50 to 99, 5 is 100 or more.
- **Missing (0 to 5):** value we lack and could build. Things only the source's own server or app can do don't count.
- **Usage (0 to 5):** 5 is 100 or more logged runs, 3 is widely installed without logged runs, 2 is a few runs or links, 1 is available only, 0 is switched off with no runs.
- **Risk (0 to 3):** 0 is MIT or Apache-2.0, 1 has third-party notices or no licence file, 2 is mostly unlicensed, 3 is restrictive or no licence found.

| # | Origin | Size | Missing | Usage | Risk | Score | Licence | Why here |
| ---: | --- | ---: | ---: | ---: | ---: | ---: | --- | --- |
| 1 | Superpowers | 2 | 2 | 5 | 0 | 14 | MIT | Most-used source we could replace, and closest to done: text added in 0.5.0; the preview server and live comparison are left. |
| 2 | gstack | 4 | 4 | 3 | 1 | 13 | MIT, with Apache-2.0 and MIT parts | More of its skills are switched on than any other original's. Port the useful few, not the engine. |
| 3 | ECC | 5 | 4 | 2 | 1 | 12 | MIT; 8 skills Apache-2.0, 1 CC BY-SA 4.0 | Largest gap: 93 commands, 62 agents, all but 2 hooks. Licences, map and tests already exist. |
| 4 | oh-my-claudecode | 5 | 4 | 2 | 1 | 12 | MIT; 37 skills credit other projects | A text search finds no runtime calls in 65 of 85 skills, so most of it is portable text. |
| 5 | mattpocock/skills | 3 | 3 | 2 | 0 | 10 | MIT; `pr` copies text from another project | Small and nearly all text. Fills tickets, triage and domain modelling. |
| 6 | emilkowalski/skills | 3 | 4 | 1 | 0 | 9 | MIT | Our clearest topic hole: animation, gestures, layout shift. No scripts. |
| 7 | Taste | 2 | 3 | 2 | 1 | 8 | MIT, bundled fonts under OFL | Text is done. Only checkers and assets remain. |
| 8 | iart-ai | 4 | 4 | 0 | 0 | 8 | MIT | 56 video skills against one thin media guide. No recorded use, so wait for a real need. |
| 9 | addyosmani/agent-skills | 3 | 2 | 1 | 0 | 7 | MIT | Mostly overlap. Take observability, deprecation and the 5 agents. |
| 10 | ui-ux-pro-max | 1 | 3 | 1 | 0 | 6 | MIT | Its searchable palettes and font pairs are data we could rebuild. |
| 11 | Stand-alone skills | 3 | 3 | 1 | 2 | 6 | 28 of 35 folders have no licence file | Rewrite the design ones as one set. Leave the tool wrappers alone. |
| 12 | vercel-labs/agent-skills | 1 | 3 | 1 | 1 | 5 | MIT in the README, no licence file | React and React Native rules worth having in frontend and mobile. |
| 13 | CLI-Anything | 4 | 1 | 0 | 0 | 5 | Apache-2.0 | One wrapper per desktop app. Take the build method, not the 79 wrappers. |
| 14 | ponytail | 1 | 1 | 1 | 0 | 4 | MIT | Review and simplify already overlap. Add the debt list. |
| 15 | anti-slop | 1 | 2 | 1 | 1 | 4 | MIT, with third-party parts | Long rule lists that overlap Taste. Merge them into the design pass. |

**Next after these:** OpenAI investment-banking (score 4, no licence found, so write from scratch only) and 100x-engineer-skill (3, a second controller).

**Usage limits.** The log covers skills the model started. It misses typed commands, Codex, and every session after ECC's tracking hook stopped. gstack may be used more than it shows.

## Top 5 in detail

**P** is portable with small edits. **R** needs a rewrite. **D** cannot be done without a dependency Mega Pack does not have.

### 1. Superpowers

**Batch 1 (0.5.0):** the scripts and prompts below now have short equivalents of our own inside the seven changed sections, written as text and inline commands. Not built: the visual companion, which opens a port and needs a page design and a security review. No live comparison has been run, so the counts of full (36) and partly covered (345) skills do not change.

| Kind | What to match | Mark |
| --- | --- | --- |
| Commands | None upstream | |
| Agents | None packaged. Implementer, task reviewer and re-review prompts sit inside `subagent-driven-development` | P |
| Hooks | One SessionStart hook that loads the skill rules | R: `megapack-hooks` already prints a start hint; don't add a second |
| Scripts | `task-start` and `task-done` (progress), `task-brief`, `review-package`, `sdd-workspace`, `sdd-repo` | P: shell and Git only |
| Scripts | `find-polluter.sh` and a typed waiting example | P |
| Scripts | Visual companion for `brainstorming`: local web server, page template, answer capture | P: Node built-ins only, but it opens a port and needs its own review |
| Scripts | `render-graphs.js` | D: needs Graphviz |
| Skills | `diagnosing-superpowers`: 11 analyst and scrub prompts, 4 templates, redaction rules | P |
| Skills | `writing-skills`: pressure-test method and discovery notes | P: its copied best-practices page should become a link |
| External | None required | |

### 2. gstack

All 66 skill folders checked call at least one of its own programs. They use 143 of the 229 files in `bin/`, mostly Bun TypeScript and shell (M).

| Kind | What to match | Mark |
| --- | --- | --- |
| Commands | None; each skill acts as one | |
| Agents | None packaged; reviewers are prompts inside skills | P |
| Hooks | `careful` (block destructive commands), `freeze` and `guard` (limit edits to one folder) | R: shell scripts with fixed install paths; same shape as our guards |
| Hooks | Plan handoff in `plan-ceo-review` and `autoplan` | R |
| Scripts | Checkpoints, learnings and question history: `context-save`, `context-restore`, `learn`, `plan-tune` | R: small local store |
| Scripts | Health dashboard, CI audit, review records, test removal proof | R |
| Scripts | Release engine: `ship`, `land-and-deploy`, `landing-report`, `captain` | R: large; needs `gh` and a deploy provider |
| Skills | 9 released by the map | Done as text; not compared live |
| Skills | 14 unmapped: 5 for iOS, 3 OpenClaw copies, 2 memory sync, 4 other | iOS needs Xcode (D). Skip the rest |
| External | Browser driver, named in 22 skills, including `browse`, `qa`, `canary`, `design-review` and `scrape` | D: Bun and Playwright. Use the host's own browser tools instead |
| External | Second opinions through the Codex CLI, named in 15 skills | D: optional CLI; report the gap when it is missing |
| External | `pair-agent` | D: ngrok tunnel |

### 3. ECC

The [scope doc](megapack-scope.md#deferred) gives a reason for every deferred item. Grouped by effort:

| Kind | What to match | Mark |
| --- | --- | --- |
| Commands | 22 build, review and test commands for single languages | P: add one language when a project needs it |
| Commands | `issue-review`, `update-docs`, `update-codemaps`, `marketing-campaign` | P |
| Commands | `orch-*` (6) | R: fold into `projects-task-router`, never a second controller |
| Commands | `hookify*` (4), `loop-*`, `gan-*`, session commands | R |
| Commands | `learn`, `promote`, `prune`, `instinct-*` and related | R: `continuous-learning` in this repo is the base |
| Commands | `prp-*` (5) | R from scratch: the original project's licence is missing |
| Commands | `multi-*`, `santa-loop`, `astra-review` | D: other vendors' CLIs |
| Commands | `epic-*` (7) | D: shared GitHub issue scheme |
| Agents | 29 language reviewers and build resolvers | P: add with the language |
| Agents | `architect`, `security-reviewer`, `tdd-guide`, `database-reviewer`, `performance-optimizer`, `e2e-runner` | P: each one loads in every session, so add only what a command calls |
| Hooks | Format and typecheck after edits | R: best next hook |
| Hooks | Session memory, metrics, `gateguard`, MCP health check | R: private logs and blocking; needs a decision first |
| Scripts | Installer, dashboards, release tools | Skip: they only serve ECC |
| Skills | 287 partly covered, 261 of 304 are a single text file | P as text. Deepen by use, not one by one |
| Skills | 10 excluded, including the CC BY-SA one | Keep excluded |
| External | Chrome DevTools MCP by default, 37 optional MCP configs, AgentShield | D |

### 4. oh-my-claudecode

| Kind | What to match | Mark |
| --- | --- | --- |
| Commands | 21, mostly thin wrappers over skills | P for `trace`, `verify`, `deepinit`, `release`; skip setup, HUD and doctor |
| Agents | 19. We lack `critic`, `debugger`, `tracer`, `scientist`, `qa-tester`, `git-master`, `verifier`, `document-specialist` | P |
| Hooks | 30 entries on 11 events, on every prompt and tool call | R: take only what a ported skill needs |
| Scripts | Worktree and team runners, status line | R or skip |
| Skills, no runtime calls found | 65, such as `fix-ci`, `fix-merge-conflicts`, `why`, `how`, `correct`, `benchmark-checklist`, `create-verification-skill`, `show-me-your-work` | P: carry over their credits, mostly pstack (MIT) |
| Skills, runtime | 20, such as `ralph`, `team`, `autopilot`, `ultragoal`, `graph`, `deep-interview`, `wiki` | R: loops belong to `projects-task-router` |
| External | Its MCP server: about 45 tools for code intelligence, code search and replace, Python, shared state, notes and wiki | D: native packages. Prefer the host's language-server plugins |
| External | tmux (6 skills); Codex, Gemini or Grok CLIs (8 skills) | D |

### 5. mattpocock/skills

| Kind | What to match | Mark |
| --- | --- | --- |
| Commands | None | |
| Agents | None | |
| Hooks | Script that blocks dangerous Git commands (`push`, `reset --hard`, `clean`, `branch -D`) | R: add to our Git guard, which only stops skipped checks |
| Scripts | `wizard` and human-in-the-loop shell templates | P |
| Skills | `domain-modeling`, `to-tickets`, `triage`, `wayfinder`, `prototype`, `to-questionnaire`, `teach` | P: nothing bundled today |
| Skills | `grilling`, `tdd`, `diagnosing-bugs`, `code-review`, `to-spec`, `handoff`, `codebase-design` | P: compare, then keep the better rule |
| Skills | `migrate-to-shoehorn`, `scaffold-exercises`, setup and router skills | Skip: tied to the author's own projects |
| External | An issue tracker (GitHub, GitLab or local files) for tickets and triage | P for local files; `gh` optional |
| External | Husky, lint-staged and dependency-cruiser in three setup skills | D: per-project packages |

## What our guides cannot replicate

| Capability | Where it comes from | Handling |
| --- | --- | --- |
| Blocking a command or an edit | gstack, mattpocock, ECC | **Rewrite** as guards, off by default like the current two |
| Browser control and page measurement | gstack, ECC, agent-browser | **Retain** the host or an existing browser tool; write a thin adapter |
| Durable state across sessions | gstack, OMC, ECC, MemPalace | **Retain** MemPalace. **Defer** a second store |
| Watching sessions to learn habits | ECC | **Defer**: records every tool call |
| Unattended loops and agent teams | OMC, ECC, 100x | **Rewrite** once, inside `projects-task-router` |
| Release and deploy engines | gstack | **Defer**: keep `ship` until a rewrite handles one real release |
| Code intelligence and structural search | OMC | **Retain** the host's language-server plugins |
| Second opinion from another vendor | gstack, OMC, ECC | **Retain** as an optional CLI step |
| Vendor apps and connectors | OpenAI bundles, Figma, prompts.chat | **Retain**: they need the vendor's account |
| Features tied to a running product | Paperclip, MemPalace, agent-desktop | **Retain**: the skill is that product's manual |
| Built-ins of another harness | Hermes, Cursor, Codex | **Retain**: they can't be uninstalled separately |
| Large asset kits | Taste, iart-ai, OpenAI templates | **Retain** the bundle; **rewrite** only small checkers |
| context-mode's MCP server | context-mode | **Retain or drop**: Elastic License 2.0 limits reuse, so don't copy it |
| One wrapper per desktop app | CLI-Anything | **Drop** unless an app is really in use |

## Before turning an original off

1. Every skill in it is full, deliberately dropped, or listed above as retained.
2. The replacement was compared with the original in a live session, not only from text.
3. The [fallback routers](../skills/routers/README.md) no longer name it. Today they name 32 of 40 mattpocock skills, 21 of 22 from emilkowalski, 16 of 26 from addyosmani, and all of vercel-labs/agent-skills, anti-slop, ponytail and ui-ux-pro-max (M).
4. It is off on every harness, not only Claude Code.

## Not verified

- Behaviour. No original was run, and no Mega Pack part was compared with one live.
- Overlap counts for sources without a map. They come from names, descriptions and section titles, not a full read.
- Usage on Codex, Cursor and Hermes, and of typed commands.
- Licences beyond the files and notes found in each copy.
- ECC's command count: the installed copy has 98, the scope doc says 99.
