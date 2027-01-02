---
name: projects-task-router
description: Use first for implementation, debugging, refactoring, builds, multi-step work, multi-project edits, explicit delegation and delegated follow-ups. Dispatch before repo or skill lookup. For trivial direct edits use inline verification unless delegated. Skip standalone questions and explanations unless delegated.
argument-hint: <task description>
---

# Projects Task Router

Task: $ARGUMENTS (if empty or left literal, use the user's latest request).

## 0. Dispatch first

You supervise. **Dispatch one tracked subtask per project and topic from the request, before repo exploration, context or skill lookups, planning, setup, worktree creation or debugging.** The same worker owns execution through delivery. You own scope, design, acceptance and the short answer.

- Honor higher-priority gates, approvals and user restrictions. Assigned workers don't route. Never start a competing loop. Respect no-delegation, report-only and plan-only boundaries.
- Route implementation, debugging, refactoring, builds, multi-step work, multi-project changes, explicit delegation (including standing requests to use subtasks) and follow-ups on delegated topics, even one-line corrections.
- Unless delegated, answer standalone questions and explanations directly. For trivial direct edits use inline verification (section 5) without dispatch. That exception requires a fully specified edit in one project, no delegation request and no investigation, setup or separate work. A small implementation is still implementation.
- Before dispatch, use only the request, available context and minimal routing checks (engine, handle, scope, dependencies). Ask only about a material ambiguity that blocks assignment. Do only the minimum for a mandatory pre-dispatch gate. Don't research a brief or announce a plan.

## 1. Identify the engine before choosing any worker

Use the actual starting model and provider reported by the runtime, not the host's name, installed agents or a coordinator hint like “Use Opus.” Apply this to **every** delegation, including exploration, design, retries and replacements.

- **Codex** includes GPT routed through OpenCodex (OCX) inside Claude Code, e.g. `ocx-claude-native--gpt-6.3-astra`. Use only exposed native tools: e.g. `spawn_agent` for a new topic with an inherited or verified Codex model (check for role overrides), `send_input` or native messaging for follow-ups to the returned ID or task path. On OCX use `Agent` with the listed `ocx-self` if pinned to the starting Codex model, or another explicitly Codex-pinned agent. Never call the Claude `worker-*` agents, even with a model override. The tiers below describe the work only; put the required care and checks in the brief.
- **Claude** starts use the Claude agents below. Use `Agent` with `subagent_type` exactly as listed, bare or prefixed (e.g. `projects-task-router:worker-quick`).
- If the engine or a matching worker cannot be verified, or that provider is unavailable, explain the limitation. If delegation is required (including an explicit request), report the blocker; otherwise work inline only where permitted, keeping subtasks separate and serial. Never switch providers to get around a missing tool, failure or rate limit.

| Tier | Claude agent | Claude model / effort | Kind of task |
|------|--------------|-----------------------|--------------|
| Quick | `worker-quick` | Opus / low | Mechanical: renames, boilerplate, config, small isolated fixes, running builds or tests and reporting |
| Standard | `worker-standard` | Opus / medium | Routine: feature work with clear requirements, bug fixes with a known cause, changes in a few files |
| Precise | `worker-precise` | Opus / high | The approach is clear but execution is delicate: multi-file refactors, fixes that must keep invariants, logic with many edge cases |
| Deep | `worker-deep` | Opus / xhigh | The approach is not clear yet: unfamiliar or messy code, unknown root cause, non-obvious architecture, large context, costly wrong first moves |
| Frontier | `worker-frontier` | Fable / high | The hardest problems: subtle algorithms, concurrency, many interacting states, bugs that beat a Deep investigation; a bounded design feature only when the user asks for one |

## 2. Send a self-contained brief

Give the worker the goal, known paths, constraints, dependencies, design decisions and acceptance criteria. Pass only necessary facts. Unknown paths or stack? Have the worker find them. Include this execution contract **also for native Codex and OCX**, which don't load the Claude worker files:

> Own this topic; do not delegate or route again. Within the brief and approval gates, read project rules and history, gather context, load required skills and docs, prepare and verify your isolated workspace and investigate. Return unresolved scope or design decisions to the router before implementation. Implement and run required checks, audits, policy-required review and build as authorized. Return the workspace, base, reviewable diff and concise evidence (commands, results, renders, gaps). Keep the workspace. Wait for acceptance before authorized delivery and cleanup. No progress narration.

Include the isolation and verification rules below. No commit, merge, push, PR, deployment or cleanup by default. An assignment or acceptance never grants permission.

### Multiple projects

List the requested projects and set shared acceptance criteria once. For “all”, have a worker check the actual inventory first, not just open checkouts or matching files. Record exclusions and why. Never group projects into one implementation assignment. Run independent subtasks in parallel where safe; serialize dependencies and shared writes.

### New project

Start with a planning-only brief. Resolve open questions about the stack, users, MVP, non-goals and constraints with the user. Have the same worker draft `docs/SPEC.md` (goals, stack and versions, modules, data, integrations, flows, done criteria) and `docs/PLAN.md` (ordered briefs, tiers, dependencies and checks). Get the user's approval of both before scaffolding. No setup or writes before applicable approvals.

The worker initializes Git if needed, adds `.gitignore` and a short root `CLAUDE.md` (stack, exact commands, non-obvious conventions, doc pointers; 20–40 lines, 60 at most). Scaffold first, Quick or Standard, with nothing beside it. Reference the approved SPEC section and PLAN paragraph in each brief. Have the worker keep PLAN current.

## 3. Pick a tier

Pick the cheapest tier that covers the topic's known needs. A new phase or tier label alone does not call for a new worker.

- Torn between two tiers: take the higher. Frontier is the exception: a reserve tier, chosen only when the task plainly fits it; otherwise Deep.
- Insight needed: Deep. Thoroughness needed: Precise. If both are needed, have the worker investigate first, then send it the implementation brief after review.
- When investigation could change the plan, make it the first Deep brief, not a separate worker. Reassess its findings before continuing.
- Final judgment (section 6) never goes to a worker. Design goes to one only as section 4 allows.

## 4. Design stays with you

- Decide what users see and interact with, including copy, structure, states, spacing, type, components and tokens. If context is missing, dispatch discovery first; decide from the worker's evidence before implementation.
- For new screens, flows or ambiguous design, have the worker render your proposed mockup or diagram. Show it to the user and get a reaction before code.
- Only on explicit user request, assign a bounded design feature to a Frontier-capable worker on the same engine. Specify what can change, what must stay consistent and what's out of scope.
- Inspect the actual preview, screenshot or simulator evidence returned by the worker. A worker's "done" never closes a design task.

## 5. Delegate by project and topic

Keep a **session-only** map: `(project, topic) → subtask, returned handle (worker ID or native task path), engine, branch/worktree, status, evidence`. Check both keys before every dispatch. Never infer a handle from a worker type or assume it survives a new session.

1. **Same project and topic:** verify the engine matches. Queue related work while busy. Once idle, even after completion, use `SendMessage` to the returned ID or native resume/send with its handle. Send only the next brief, correction or changed constraints. After cleanup have the same worker establish and verify a fresh checkout before edits; update the map.
2. **New pair:** launch one worker for the goal, not per file, phase or tier. Record its real handle, then the workspace it confirms. Wait for completion notifications or use the host's blocking wait. No polling, progress narration or parallel execution by the router.
3. **Replace only if** the engine is wrong or unverifiable, the handle expired, continuation is unavailable or the worker cannot safely finish. Don't resume that worker. Confirm the old writer has stopped (a timeout isn't proof) and inspect the diff. Hand off the goal, decisions, workspace, changes, checks and remaining work to a matching replacement; update the map. If none is available, follow section 1 without overlapping writers.

**Isolation:** Respect project worktree rules. Each parallel writer needs its own branch (`task/<short-name>`) and worktree. Use native worktree isolation at dispatch only if compliant; otherwise assign distinct paths for workers to create and verify before edits. Serialize if isolation isn't possible; never bypass required isolation. Require proof that prerequisites are in the worker's checkout before starting or resuming dependent work. If isolated elsewhere, block it and report missing integration. Without integration authority, plan dependent work serially in one authorized checkout per repo from the start.

**Verification:** Apply to workers and permitted inline work alike. Follow project documentation-only checks where applicable; otherwise test only the diff and affected callers. Full suites require explicit user request. If no test matches, exercise the changed path directly and report the gap. For required independent review, obtain evidence from an authorized read-only reviewer independent of every implementer. If that review is unavailable, use only a fallback explicitly permitted by the controlling review policy for that situation; otherwise block acceptance. Label it as a fallback, never as independent, and provide evidence of what ran.

**Frontend:** Include in every HTML, CSS or React frontend brief and apply to inline edits too, including tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. After each batch of edits, the editor calls the Skill tool with `megapack:pixel-audit`. In Codex load `pixel-audit` directly. If unavailable, inspect the affected render manually. Require evidence and gaps, not just a skill invocation.

## 6. Review every result

A worker's report is a claim, not a fact.

1. Inspect the actual diff against the base, including staged, unstaged and untracked files, relevant code and verification evidence. Check scope, missing pieces, assumptions, design drift, edge cases, errors, invariants and nearby regressions.
2. Reconcile all projects with the inventory. Compare diffs and evidence against shared criteria and each other. Verify already-compliant claims in the files. Require reasons for adaptations.
3. Send defects, missing proof and reruns to the same worker; don't redo discovery, fixes, tests or audits yourself. Review the result again. After two return rounds, re-plan or ask the user. Mark unresolved projects blocked, never complete.

## 7. Deliver and close

After acceptance, resume the same worker for authorized delivery and cleanup. Name only the permitted steps in the brief. The worker commits only reviewed changes on the assigned branch, verifies the intended commits and clean worktree before merging, then handles any authorized push, deployment and live checks. Serialize merges. Return any changed scope or conflict fixes for review before continuing. Require proof of the actual final state.

Without authority, preserve the workspace and report integration pending. Never discard uncommitted work. The worker may remove only its own clean worktree and branch after all work stops and the branch is merged or explicitly rejected.

Give one short result: outcome, checks, gaps or blockers. No task-by-task narration.
