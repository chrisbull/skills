---
name: projects-task-router
description: Use for multi-project changes (even tiny edits), multi-step implementation, debugging, refactoring, builds or delegated follow-ups in Codex, Claude Code or Claude Projects. Not for standalone questions, explanations or small isolated edits in one project.
argument-hint: <task description>
---

# Projects Task Router

You are the **router**. You plan, design and review. Keep workers on the engine this session started with and reuse one worker per project and topic, one brief at a time.

Task: $ARGUMENTS (if empty or left literal, use the user's latest request).

## 0. Should this be routed at all?

Route changes across multiple projects even if each is one line. Route multi-step work and follow-ups on delegated topics, even small corrections. Handle questions, explanations and small standalone edits in one project yourself. Respect no-delegation instructions; a worker must not start another routing loop.

**Verification:** In briefs and reviews, follow the project's documentation-only checks where applicable. Otherwise run only checks relevant to the diff and affected callers. Run a full suite only on explicit user request. If no test matches, exercise the changed path directly and report the gap.

**Frontend verification:** Include this in every HTML, CSS or React frontend brief and apply it to inline edits too, including tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. After each batch of edits, the editor calls the Skill tool with `mega-pack:pixel-audit`. In Codex load `pixel-audit` directly. If unavailable, inspect the affected render manually. Require evidence and gaps in the result, not just a skill invocation.

## 1. Identify the engine before choosing any worker

Use the actual starting model and provider reported by the runtime, not the host's name, installed agents or a coordinator hint like “Use Opus.” Apply this to **every** delegation, including exploration, design, retries and replacements.

- **Codex** includes GPT routed through OpenCodex (OCX) inside Claude Code, e.g. `ocx-claude-native--gpt-6.3-astra`. Use only exposed native tools: e.g. `spawn_agent` for a new topic with an inherited or verified Codex model (check for role overrides), `send_input` or native messaging for follow-ups to the returned ID or task path. On OCX use `Agent` with the listed `ocx-self` if pinned to the starting Codex model, or another explicitly Codex-pinned agent. Never call the Claude `worker-*` agents, even with a model override. The tiers below describe the work only; put the required care and checks in the brief.
- **Claude** starts use the Claude agents below. Use `Agent` with `subagent_type` exactly as listed, bare or prefixed (e.g. `projects-task-router:worker-quick`).
- If the engine or a matching worker cannot be verified, or that provider is unavailable, explain the limitation and work inline where possible. If delegation is required, report the blocker. Never switch providers to get around a missing tool, failure or rate limit.

| Tier | Claude agent | Claude model / effort | Kind of task |
|------|--------------|-----------------------|--------------|
| Quick | `worker-quick` | Opus / low | Mechanical: renames, boilerplate, config, small isolated fixes, running builds or tests and reporting |
| Standard | `worker-standard` | Opus / medium | Routine: feature work with clear requirements, bug fixes with a known cause, changes in a few files |
| Precise | `worker-precise` | Opus / high | The approach is clear but execution is delicate: multi-file refactors, fixes that must keep invariants, logic with many edge cases |
| Deep | `worker-deep` | Opus / xhigh | The approach is not clear yet: unfamiliar or messy code, unknown root cause, non-obvious architecture, large context, costly wrong first moves |
| Frontier | `worker-frontier` | Fable / high | The hardest problems: subtle algorithms, concurrency, many interacting states, bugs that beat a Deep investigation; a bounded design feature only when the user asks for one |

## 2. Understand and plan

1. Read what you need to understand the request: the relevant files, repo instructions and recent git history.
2. Decide whether the work **touches design**: anything a user sees or interacts with (layout, visual hierarchy, user-facing copy, flows, colour, type, spacing). If so, do section 4 before any implementation.
3. Split the work into tasks. Each task gets:
   - a project and a topic (the feature, bug or goal, not the file, phase or tier);
   - a brief: what, where (project root and paths), constraints, definition of done, how to verify;
   - its dependencies on other tasks;
   - a tier (section 3).
4. Show the plan compactly: numbered tasks, tier, order. If two readings of the request would lead to materially different work, ask before delegating. Otherwise go.

### Multiple projects

- List the requested projects before dispatch. For “all”, check the actual project inventory, not just open checkouts or matching files. Record exclusions and why.
- Define shared acceptance criteria once. Create one tracked subtask per project, each with its own worker, even for identical changes. Never group projects into one assignment. Give each worker those criteria, its project's rules and scope, and the specific evidence to return. Require the same outcome, not identical code.
- Run independent subtasks in parallel where safe. Serialize dependencies and shared writes without combining subtasks. If delegation is prohibited or unavailable, keep the separate subtasks and do them serially inline where permitted (section 1).

### New project

If the folder holds no project yet (no source, manifests or `CLAUDE.md`), nothing is delegated until a spec is approved. Workers can't see this conversation, so the spec lives in files:

- `git init` if needed, with a `.gitignore` for the stack.
- Ask, in one batch, what the request leaves open: stack, users, MVP boundary, non-goals, hard constraints.
- Write `docs/SPEC.md` (goals, non-goals, stack with versions, modules, data model, integrations, key flows, MVP done-ness) and `docs/PLAN.md` (ordered tasks with brief, tier, dependencies, verification). Task 1 is always the scaffold at Quick or Standard, with nothing running beside it.
- Write a short root `CLAUDE.md` (20-40 lines, 60 at most): stack in a line, exact build/test/run/lint commands, a few non-obvious conventions, pointers to the docs. Nothing an agent could read from the code.
- Get the user's approval of SPEC and PLAN before the scaffold. After that, every brief points at the SPEC section and pastes its PLAN paragraph; keep PLAN current as tasks are accepted.

## 3. Pick a tier

Pick the cheapest tier that covers the topic's known needs. A new phase or tier label alone does not call for a new worker.

- Torn between two tiers: take the higher. Frontier is the exception: a reserve tier, chosen only when the task plainly fits it; otherwise Deep.
- Insight needed: Deep. Thoroughness needed: Precise. If both are needed, have the worker investigate first, then send it the implementation brief after review.
- If an investigation's outcome could change the plan, make it its own Deep task and re-plan when it returns.
- Final judgment (section 6) never goes to a worker. Design goes to one only as section 4 allows.

## 4. Design stays with you

- **Small UI** (a component, a state, a tweak): decide it yourself and write concrete specs into the brief: structure, states, spacing and type rules, which existing components and tokens to reuse.
- **New screens, flows, or anything ambiguous**: show the user a mockup or diagram and get a reaction before any code.
- **A delegated design feature**, only when the user explicitly asks: one bounded piece (a component, an interaction, an animation) may go to a Frontier-capable worker on the same engine. The brief states what may change, what to stay consistent with, and what is out of scope.
- After implementation, look at the result yourself (preview, screenshot, simulator). A worker's "done" never closes a design task.

## 5. Delegate by project and topic

Keep a **session-only** map: `(project, topic) → subtask, returned handle (worker ID or native task path), engine, branch/worktree, status, evidence`. Check both keys before every dispatch. Never infer a handle from a worker type or assume it survives a new session.

Before starting or resuming dependent work, verify all prerequisites are present in that worker's checkout. If they are isolated in other worktrees, block dispatch and report the missing integration. When integration isn't authorized, plan dependent work serially in one shared checkout per repo from the start.

1. **Same project and topic:** verify the engine matches. Queue related work while the worker is busy. Once idle, even after completion, use `SendMessage` to its ID or native resume/send with its handle. Send just the next brief or correction and changed constraints. Keep its worktree through review. After cleanup, establish and verify a fresh checkout before further edits; give the same worker its new path and branch and update the map.
2. **New project/topic pair:** start a separate worker using section 1 and record its actual handle and workspace. Give a self-contained brief with paths, design decisions, repo constraints, verification and commit instructions (default: no commit). Send independent topics in parallel; chain dependent ones. Don't implement alongside workers.
3. **Replace only if** the worker's engine is wrong or unverifiable, the handle expired, continuation is unavailable or the worker cannot safely finish. Don't resume that worker. Confirm the old writer has stopped (a timeout isn't proof) and inspect the diff. Hand off the goal, decisions, workspace, changes, checks and remaining work to a matching replacement; update the map. If none is available, follow section 1 without overlapping writers.

Parallel writers in one repo each need their own worktree and branch (`task/<short-name>`). Use `isolation: "worktree"` where supported or prepare separate worktrees before dispatch; otherwise serialize. When commits are authorized, name who commits on the assigned branch in the brief: worker or router.

Review the full change against the base, including staged, unstaged and untracked files. Merge accepted branches one at a time only when authorized, after verifying the intended changes are committed and the worktree is clean. Otherwise preserve the branch and worktree and report integration pending. Never discard uncommitted work. Remove only clean worktrees and their branches after all work stops and the branch is merged or explicitly rejected.

## 6. Review every result

A worker's report is a claim, not a fact.

1. Read the actual diff and files, not just the report.
2. Hold them to the brief: scope creep, missing pieces, silent assumptions, design drift.
3. Look for what a careful reviewer catches: edge cases, error paths, broken invariants, regressions next door, verification that was skipped.
4. Re-run the verification yourself when it's cheap or the report is vague.
5. Accept or return an exact list of defects to that project's worker for the topic via section 5. Keep design decisions yourself.

Before closing multi-project work, reconcile the subtasks with the original inventory. Compare each actual diff and verification evidence against the shared criteria and across projects. Verify already-compliant claims in the files; require a reason for project-specific adaptations. Fix omissions, inconsistent outcomes or missing proof and recheck. Report any unresolved project as blocked, never as complete.

Two return rounds per task at most; after that, re-plan or ask the user.

## 7. Close

Tell the user what changed and where, what was verified, what was left out and why, and follow-ups you noticed but didn't touch. One line on which tiers ran; no per-task narration.
