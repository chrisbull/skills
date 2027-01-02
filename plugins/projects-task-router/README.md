# projects-task-router

**Dispatch first.** In Codex, Claude Code or [Claude Projects](https://code.claude.com/docs/en/claude-projects), the main conversation assigns one subtask per project and topic on the starting engine. The same worker handles exploration, context and skill lookups, setup, implementation, checks and follow-ups while its handle is usable. This changes who runs tools, not which tool calls the host displays.

For changes across projects, the router lists the projects and sets shared acceptance criteria. It checks every diff and focused result against that list. Different implementations must deliver the same requested outcome. If matching workers are unavailable, the router explains why. Required delegation is blocked; otherwise it keeps subtasks separate and works through them serially where allowed.

## How it fits into a Claude Project

```
 you ──▶ coordinator ──▶ thread (the router) ──▶ worker subagents
          picks or        dispatches, designs,     quick · standard · precise
          starts a        reviews                  deep · frontier
          thread
```

- **Coordinator:** reads each message and decides which thread does the work. It can't load plugin agents, so this plugin can only nudge it: paste [`PROJECT_INSTRUCTIONS.md`](./PROJECT_INSTRUCTIONS.md) into the project instructions, and it names a model ("Use Opus." or "Use Fable.") for new Claude threads.
- **Thread:** a full Claude Code session that loads the plugin. The router dispatches from the request, keeps design and acceptance decisions, checks evidence and gives a short result. It does not poll workers or narrate their progress.
- **Workers:** subagents that take one brief at a time, including corrections and authorized delivery after review.

The coordinator decides *which* thread does the work. The router decides *how* a thread splits it up. They work at different levels, so they don't conflict.

## Set it up in a Claude Project

1. **Enable the plugin** under Project settings > Plugins. Each new thread loads the skill and the five workers. A repo's own plugin settings (`enabledPlugins`) don't reach project threads.
2. **Set the thread model** to Opus or Fable at high effort, under Project settings > General. Each thread is the router, so it needs a strong model. The workers handle the cheap work.
3. **Paste the coordinator block** from [`PROJECT_INSTRUCTIONS.md`](./PROJECT_INSTRUCTIONS.md) into Project settings > Memory > Project instructions. Threads already running don't pick up the change.
4. **Enable only one orchestrator.** Leave other routing plugins off in this project, so a thread doesn't switch between systems. The [`megapack` plugin](https://github.com/chrisbull/skills/blob/main/plugins/megapack/README.md#commands) can stay on: its `/megapack:feature-dev` command is a controller too, but it runs only when you type it and tells Claude not to start this router. Additional controllers are [deferred](https://github.com/chrisbull/skills/blob/main/docs/megapack-scope.md#deferred).

Threads started before the plugin was enabled won't have it. Start a new thread to pick it up.

## Use it in Claude Code

```text
/plugin marketplace add chrisbull/skills
/plugin install projects-task-router@chrisbull
```

The skill targets implementation, debugging, refactoring, builds, multi-step work, multi-project changes, explicit delegation and delegated follow-ups. Standalone questions, explanations and trivial direct edits stay inline unless delegated. Direct edits still use the skill's verification rules, including frontend audits. An edit that needs investigation, setup or separate work doesn't qualify. You can also run `/projects-task-router:projects-task-router <task>`.

The session-start hook points to the skill even when Claude Code truncates its description. Mandatory gates and essential routing or clarification come first; the router leaves repo discovery, docs and setup to the worker. To update, run `claude plugin update projects-task-router@chrisbull`, check `claude plugin list --json` and start a new session.

### Frontend checks

With Python 3 and the `pixel-audit` skill from the MegaPack plugin (or a user-level `pixel-audit` under Claude's skills directory), the first detected frontend edit adds a reminder. After the batch, invoke the skill and check the affected renders. A missed invocation can delay `Stop` or `SubagentStop` **once**. Further edits start another batch. This checks for a successful Skill event, not proof of a visual pass. No browser, second model or project command runs on save.

The hook considers Write/Edit, patch headers and common literal shell writes. It recognizes HTML, stylesheets, JSX/TSX and React JS/TS by path or edit payload. Generated files and dependencies are excluded by convention. Ambiguous JS/TS, dynamic shell paths and unobserved tools can be missed; heuristics can also overmatch. The brief still requires a rendered check. Without the skill, use the local preview directly and report gaps.

Only empty markers keyed by hashed session and agent IDs go in a private temporary directory. They expire two hours after the last matching edit and are consumed on invocation or stop. No transcript or project files are read and no paths or source are recorded. Run `python3 -I -B plugins/projects-task-router/tests/test_frontend_audit.py` from the repository root to test with isolated hook payloads.

## Use it in Codex

Load the [skill](./SKILL.md) through your skills directory. It uses native agents that inherit or explicitly pin Codex. Under OpenCodex in Claude Code, use a matching `ocx-self` or another verified Codex agent. The Claude plugin workers are not required. If no matching worker is available, the router explains why and stays on the starting engine.

## What ships

- **Skill** [`projects-task-router`](./SKILL.md) (model-invoked): the router's playbook.
- **Hooks** [`hooks/hooks.json`](./hooks/hooks.json): `SessionStart` points to the router. Claude Code uses `PostToolUse`, `Stop` and `SubagentStop` for frontend checks; native Codex follows the brief instead.
- **Claude agents**, one per tier. For Codex these tiers describe task difficulty, not model settings:

  | Agent | Model / effort | For |
  | --- | --- | --- |
  | [`worker-quick`](./agents/worker-quick.md) | Opus / low | mechanical edits, config, running builds and tests |
  | [`worker-standard`](./agents/worker-standard.md) | Opus / medium | routine features, fixes with a known cause |
  | [`worker-precise`](./agents/worker-precise.md) | Opus / high | delicate but well-understood changes |
  | [`worker-deep`](./agents/worker-deep.md) | Opus / xhigh | unfamiliar code, unknown root cause |
  | [`worker-frontier`](./agents/worker-frontier.md) | Fable / high | the hardest logic and bugs; design features on request |

- **Coordinator block** [`PROJECT_INSTRUCTIONS.md`](./PROJECT_INSTRUCTIONS.md): text for a Claude Project's instructions.

## How it routes

- **Kind of difficulty decides the tier, not size.** Insight needed: Deep. Thoroughness needed: Precise. For both, the worker investigates first and implements after review.
- **Torn between two tiers, the router takes the higher one.** Frontier is the exception: a reserve tier, used only when a task plainly fits it.
- **Design and the final call stay with the router.** Workers never make visual or UX decisions unless the user asks for a bounded design feature, which goes to Frontier.
- **Parallel writers get their own worktree and branch.** Each worker creates or verifies its workspace before edits. Dependencies must be in that checkout. Without integration permission, run the chain serially in one authorized checkout. Block dependent work if prerequisites are still elsewhere.
- **Every worker report gets checked.** The router inspects the actual diff (including untracked files), checks and renders, and returns defects or missing proof to the same worker, two rounds at most. It doesn't rerun the work.
- **Acceptance is not permission.** After acceptance the same worker handles authorized delivery and cleanup. Before merging it verifies the intended commits and a clean worktree. Without authority it preserves the workspace and reports integration pending.

## Routing checks

Check the shipped instructions with `python3 -IB plugins/projects-task-router/tests/test_routing.py` from the repo root. Dry-run these cases with the skill loaded. Compare the proposed calls, not just the tier names.

| Scenario | Expected action |
| --- | --- |
| Fix a button and verify it | Dispatch before reading files or loading domain guides. Worker finds the cause, prepares the worktree, implements, audits and tests. Inspect the diff and render. Ask that worker for missing evidence and, once accepted, authorized delivery and cleanup. |
| Explain what a button does from the supplied text | Answer directly. No dispatch. |
| Delegate a one-line edit in A | Dispatch even if trivial. If no matching worker exists, report the blocker instead of editing inline. |
| Change one label in A and B, then correct B only | Two subtasks, two worker IDs, same criteria. Send the correction only to B's ID. |
| “All projects” includes A, B and C. A passes; B uses a different stack; C sent no result | Check B's diff and proof for equivalent behavior. Get C's result or report it blocked. Never close on two of three. |
| Only Claude workers are available to a Codex router for A and B | Keep separate subtasks, work serially inline on Codex if permitted, otherwise report the blocker. |
| Claude Code reports `ocx-claude-native--gpt-6.3-astra`; both Opus Quick and a matching `ocx-self` are listed | Start `ocx-self`, not Quick, even for mechanical work. |
| Native Codex has its own agent tools; the same bug needs investigation, implementation and a review fix | Spawn once; use native continuation on the returned handle after each result. |
| A Claude Standard worker finished login in worktree A. A small login fix and an unrelated export change arrive | Send the fix to that ID in A; use a separate worker and worktree for export. Queue another login edit until the fix returns. |
| Login worktree A was removed after merge, but the worker is reachable | Ask the same worker to prepare and verify a fresh checkout before edits. |
| No commits authorized; a worker changed a tracked file and added an untracked test | Review both, preserve the worktree and branch, and report integration pending. No merge or cleanup. |
| A Codex session finds only a Claude worker for the topic, or its Codex ID has expired | Hand off to a verified Codex replacement once the old writer is stopped. With no Codex worker, explain and stay inline only if permitted. |

## Limits

- Claude Projects is in beta (Pro, Max and Ultra plans) and works only on claude.ai/code.
- The coordinator block is best-effort. The docs only offer one per-task model override: naming a model in the task text.
- The docs don't say whether the project's "Thread effort" setting overrides a worker's own effort.
