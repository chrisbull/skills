---
name: engineering-router
description: Use when requested by name, for an engineering specialist gap, or for engineering without Mega Pack.
---

# Engineering router

Mega Pack is primary when available. Use this directory only if the user names it, a specific gap needs an exact specialist, or Mega Pack is absent (including plugin-only installs). Otherwise stop here. Never route back to Mega Pack or repeat a handoff.

1. Match one row to the missing expertise. The defaults below are tie-breakers, not automatic steps. Keep the caller’s scope and required project workflows. For read-only QA, report findings only: no fixes, file writes, baseline updates or other side effects.
2. Never use excluded or disabled skills or plugins, even by file path. Respect explicit exclusions from the user, project and host. For a manual-only skill (`disable-model-invocation: true` or `allow_implicit_invocation: false`), tell the user how to invoke it; never load it yourself. A hidden file, cache path or table entry is not permission to bypass a restriction.
3. For an enabled, model-invocable match, call the Skill tool with its exact listed name (or use the host’s native equivalent). Only consult a trusted, eligible file as a reference with explicit permission for this target; verify the active install for `*`, not merely the newest cache. Resolve relative references from its directory. If eligibility is uncertain or no match is available, note the gap and continue within scope without it. Do not install or enable anything.

Follow project Context7 rules for current library and API docs. For a pixel audit or after each batch of HTML, CSS, React frontend or UI component changes, call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` or `chrisbull-skills:pixel-audit` as listed (Codex: `pixel-audit`). Include tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. If unavailable, inspect the affected render within scope and report evidence and gaps.

For a choice among Matt Pocock’s workflows, see the `ask-matt` entry below.

## Plan & specify

Default to sharpen a plan: grill-with-docs. To turn a conversation into a spec: to-spec, then to-tickets. For work bigger than one session: wayfinder or ecc:blueprint.

| Skill | Use when | Path |
|---|---|---|
| Grill with docs (`grill-with-docs`) | Interview to sharpen a plan, writing ADRs and glossary as you go | `~/.config/skillshare/skills/_mattpocock/skills/engineering/grill-with-docs/SKILL.md` |
| To spec (`to-spec`) | Turn the conversation into a spec on the issue tracker | `~/.config/skillshare/skills/_mattpocock/skills/engineering/to-spec/SKILL.md` |
| To tickets (`to-tickets`) | Break a plan or spec into tracer-bullet tickets with blockers | `~/.config/skillshare/skills/_mattpocock/skills/engineering/to-tickets/SKILL.md` |
| Wayfinder (`wayfinder`) | Plan huge multi-session work as a map of decision tickets | `~/.config/skillshare/skills/_mattpocock/skills/engineering/wayfinder/SKILL.md` |
| Blueprint (`ecc:blueprint`) | One-line goal to step-by-step multi-agent, PR-sized plan | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/blueprint/SKILL.md` |
| Spec-driven dev (`omc:sdd`) | Interview, spec with acceptance criteria, plan, test-first build | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/sdd/SKILL.md` |
| Council (`ecc:council`) | Ambiguous trade-off or go/no-go call; four-voice debate | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/council/SKILL.md` |
| Questionnaire (`to-questionnaire`) | Turn an open decision into questions for someone else | `~/.config/skillshare/skills/_mattpocock/skills/productivity/to-questionnaire/SKILL.md` |
| Constraints (`constraint-driven-development`) | Write the project's quality bar as a contract agents can't lower | `~/.config/skillshare/skills/_addyosmani/skills/constraint-driven-development/SKILL.md` |
| Loop me (`loop-me`) | Get grilled on specs for workflows to build in this workspace | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/loop-me/SKILL.md` |
| What's next (`whats-next`) | Assess a startup project's state and pick the next focus | `~/.config/skillshare/skills/whats-next/SKILL.md` |
| Figure it out (`omc:figure-it-out`) | No skill fits; design a checked playbook for the task | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/figure-it-out/SKILL.md` |

## Build

Default for implementing from tickets: implement (implement-spec when the input came from to-spec/to-tickets). For any multi-file change: incremental-implementation. For smallest-change discipline: ponytail.

| Skill | Use when | Path |
|---|---|---|
| Implement (`implement`) | Build a piece of work from a spec or tickets | `~/.config/skillshare/skills/_mattpocock/skills/engineering/implement/SKILL.md` |
| Implement spec (`implement-spec`) | Build the output of to-spec and to-tickets | `~/.config/skillshare/skills/_mattpocock/skills/engineering/implement-spec/SKILL.md` |
| Incremental (`incremental-implementation`) | Deliver a change in thin, verifiable slices | `~/.config/skillshare/skills/_addyosmani/skills/incremental-implementation/SKILL.md` |
| Ponytail (`ponytail`) | Smallest change that solves it; "be lazy", "yagni", anti-bloat | `~/.config/skillshare/skills/_ponytail/skills/ponytail/SKILL.md` |
| Ponytail help (`ponytail-help`) | Quick reference for ponytail levels and commands | `~/.config/skillshare/skills/_ponytail/skills/ponytail-help/SKILL.md` |
| Ponytail gain (`ponytail-gain`) | Show ponytail's measured savings | `~/.config/skillshare/skills/_ponytail/skills/ponytail-gain/SKILL.md` |
| Minimal code (`omc:minimal-code-discipline`) | YAGNI ladder: reuse first, shortest correct diff | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/minimal-code-discipline/SKILL.md` |
| Source-driven (`source-driven-development`) | Ground each decision in official documentation | `~/.config/skillshare/skills/_addyosmani/skills/source-driven-development/SKILL.md` |
| Doubt-driven (`doubt-driven-development`) | Adversarial fresh-context review of each non-trivial decision | `~/.config/skillshare/skills/_addyosmani/skills/doubt-driven-development/SKILL.md` |
| Prototype (`prototype`) | Throwaway prototype to answer a design question | `~/.config/skillshare/skills/_mattpocock/skills/engineering/prototype/SKILL.md` |
| Error handling (`ecc:error-handling`) | Typed errors, retries, circuit breakers, user-facing messages | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/error-handling/SKILL.md` |
| Eval harness (`ecc:eval-harness`) | Define evals before coding AI features; pass@k tracking | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/eval-harness/SKILL.md` |
| Hillclimb (`omc:hillclimb`) | Improve one metric over many measured rounds | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/hillclimb/SKILL.md` |
| Statechart (`omc:statechart`) | Model-check a state machine in TLA+ and draw it | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/statechart/SKILL.md` |
| Wizard (`wizard`) | Bash wizard walking a human through manual setup steps | `~/.config/skillshare/skills/_mattpocock/skills/engineering/wizard/SKILL.md` |

## Debug & understand code

Default for a bug with unknown cause: omc:trace. For "how does X work": omc:how. For "why is it like this": omc:why.

| Skill | Use when | Path |
|---|---|---|
| Trace (`omc:trace`) | Evidence-driven root cause with competing hypotheses | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/trace/SKILL.md` |
| Debug session (`omc:debug`) | Diagnose OMC session or repo state from logs and state | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/debug/SKILL.md` |
| Agent self-debug (`ecc:agent-introspection-debugging`) | An agent run failed; capture, diagnose, recover | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/agent-introspection-debugging/SKILL.md` |
| How (`omc:how`) | Layered walkthrough of how a subsystem works | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/how/SKILL.md` |
| Why (`omc:why`) | Why code is the way it is, from git history and issues | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/why/SKILL.md` |
| Onboarding (`ecc:codebase-onboarding`) | Joining an unfamiliar repo; architecture map and starter CLAUDE.md | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/codebase-onboarding/SKILL.md` |
| Code tour (`ecc:code-tour`) | Write CodeTour .tour walkthroughs anchored to files and lines | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/code-tour/SKILL.md` |
| Repo scan (`ecc:repo-scan`) | Install and run the external repo-scan asset audit | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/repo-scan/SKILL.md` |

## Review, refactor & architecture

Default for reviewing a change: ponytail-review; whole repo: ponytail-audit. Before a risky change: omc:blast-radius (ecc:change-impact for a written plan-vs-diff report). For module design: codebase-design.

| Skill | Use when | Path |
|---|---|---|
| Ponytail review (`ponytail-review`) | Review a change or PR for logic, safety, load, tests, bloat | `~/.config/skillshare/skills/_ponytail/skills/ponytail-review/SKILL.md` |
| Ponytail audit (`ponytail-audit`) | One-shot quality audit of a whole repo | `~/.config/skillshare/skills/_ponytail/skills/ponytail-audit/SKILL.md` |
| Ponytail debt (`ponytail-debt`) | List deferred `shortcut:` comments as a debt ledger | `~/.config/skillshare/skills/_ponytail/skills/ponytail-debt/SKILL.md` |
| Blast radius (`omc:blast-radius`) | Map and prove what a change could break beyond the diff | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/blast-radius/SKILL.md` |
| Change impact (`ecc:change-impact`) | Impact analysis before a change, compared with the diff after | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/change-impact/SKILL.md` |
| Simplify (`code-simplification`) | Refactor for clarity without changing behavior | `~/.config/skillshare/skills/_addyosmani/skills/code-simplification/SKILL.md` |
| Codebase design (`codebase-design`) | Designing a module's interface as a deep module | `~/.config/skillshare/skills/_mattpocock/skills/engineering/codebase-design/SKILL.md` |
| Improve architecture (`improve-codebase-architecture`) | Scan for deepening opportunities, then grill through them | `~/.config/skillshare/skills/_mattpocock/skills/engineering/improve-codebase-architecture/SKILL.md` |
| Deep modules setup (`setup-ts-deep-modules`) | Enforce package boundaries in TS with dependency-cruiser | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/setup-ts-deep-modules/SKILL.md` |
| Domain modeling (`domain-modeling`) | Terminology, glossary, sharpening the domain model | `~/.config/skillshare/skills/_mattpocock/skills/engineering/domain-modeling/SKILL.md` |
| Hexagonal (`ecc:hexagonal-architecture`) | Ports and adapters, dependency inversion, use-case boundaries | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/hexagonal-architecture/SKILL.md` |
| ADRs (`ecc:architecture-decision-records`) | Record an architecture decision as a numbered ADR | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/architecture-decision-records/SKILL.md` |
| Deprecation (`deprecation-and-migration`) | Removing old systems or migrating users off an API | `~/.config/skillshare/skills/_addyosmani/skills/deprecation-and-migration/SKILL.md` |
| Principles (`omc:principles`) | Engineering principles for design, debugging and verification | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/principles/SKILL.md` |
| Software factory (`software-factory`) | Vocabulary for designing a software factory's tasks and services | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/software-factory/SKILL.md` |
| AI slop cleaner (`omc:ai-slop-cleaner`) | Clean AI-generated code slop, deletion first, regression-safe | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/ai-slop-cleaner/SKILL.md` |

## Git, PRs & CI

Default for a PR body: pr. Red CI: omc:fix-ci. Conflicts: omc:fix-merge-conflicts.

| Skill | Use when | Path |
|---|---|---|
| PR body (`pr`) | Writing a pull request description | `~/.config/skillshare/skills/_mattpocock/skills/engineering/pr/SKILL.md` |
| Fix CI (`omc:fix-ci`) | CI is red on the current PR; fix and rerun to green | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/fix-ci/SKILL.md` |
| Merge conflicts (`omc:fix-merge-conflicts`) | Resolve conflicts preserving both sides' intent | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/fix-merge-conflicts/SKILL.md` |
| PR comments (`omc:get-pr-comments`) | Fetch and triage PR review threads before addressing them | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/get-pr-comments/SKILL.md` |
| Stacked PRs (`omc:stacked-delivery`) | Deliver changes as a linear stacked PR chain | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/stacked-delivery/SKILL.md` |
| Git workflow (`ecc:git-workflow`) | Branching, commit conventions, rebase vs merge, tidy history | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/git-workflow/SKILL.md` |
| GitHub ops (`ecc:github-ops`) | Issue triage, PRs, releases and CI via gh CLI | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/github-ops/SKILL.md` |
| Triage (`triage`) | Move issues and external PRs through triage states | `~/.config/skillshare/skills/_mattpocock/skills/engineering/triage/SKILL.md` |
| Git guardrails (`git-guardrails-claude-code`) | Hooks that block dangerous git commands in Claude Code | `~/.config/skillshare/skills/_mattpocock/skills/misc/git-guardrails-claude-code/SKILL.md` |
| Pre-commit (`setup-pre-commit`) | Husky, lint-staged, typecheck and tests on commit | `~/.config/skillshare/skills/_mattpocock/skills/misc/setup-pre-commit/SKILL.md` |
| What did I get done (`omc:what-did-i-get-done`) | Summarize my commits over a period for a standup | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/what-did-i-get-done/SKILL.md` |

## Context, handoff & memory

Default for a handoff doc: handoff; to hand off to a live background agent: claude-handoff. Resuming after a break: omc:recall.

| Skill | Use when | Path |
|---|---|---|
| Handoff (`handoff`) | Compact the conversation into a handoff document | `~/.config/skillshare/skills/_mattpocock/skills/productivity/handoff/SKILL.md` |
| Claude handoff (`claude-handoff`) | Hand the conversation to a fresh background agent now | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/claude-handoff/SKILL.md` |
| Recall (`omc:recall`) | Rebuild where work stands after a break or crash | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/recall/SKILL.md` |
| Remember (`omc:remember`) | Decide what knowledge goes to memory, notepad or docs | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/remember/SKILL.md` |
| Wiki (`omc:wiki`) | Persistent markdown knowledge base across sessions | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/wiki/SKILL.md` |
| Context engineering (`context-engineering`) | Set up agent context; output quality is degrading | `~/.config/skillshare/skills/_addyosmani/skills/context-engineering/SKILL.md` |
| Context budget (`ecc:context-budget`) | Check how much context is used or audit its components | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/context-budget/SKILL.md` |
| Strategic compact (`ecc:strategic-compact`) | Near the context limit; compact at a logical break | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/strategic-compact/SKILL.md` |
| Retro (`retro`) | Retrospective on a coding session | `~/.config/skillshare/skills/_mattpocock/skills/engineering/retro/SKILL.md` |
| Teach (`teach`) | Teach the user a new skill or concept | `~/.config/skillshare/skills/_mattpocock/skills/productivity/teach/SKILL.md` |
| Wait, what (`wait-what`) | The last message didn't land; re-pitch it | `~/.config/skillshare/skills/_mattpocock/skills/productivity/wait-what/SKILL.md` |

## Agents, loops & tooling

Default for splitting work across Orca workers: orchestration. For other Orca CLI tasks: orca-cli. The Orca skills live in `~/.agents/skills` and exist only where Orca is installed.

| Skill | Use when | Path |
|---|---|---|
| Orchestration (`orchestration`) | Fan out work to Orca worker agents and collect results | `~/.agents/skills/orchestration/SKILL.md` |
| Orca CLI (`orca-cli`) | Orca worktrees, terminals, handoffs, messaging other agents | `~/.agents/skills/orca-cli/SKILL.md` |
| Orca Linear (`orca-linear`) | Linear ticket work through Orca's CLI | `~/.agents/skills/orca-linear/SKILL.md` |
| Orca computer use (`orca-computer-use`) | Drive a local app's GUI in the background via Orca | `~/.agents/skills/orca-computer-use/SKILL.md` |
| Claudex loop (`claudex-loop`) | Harden a plan with Claude/Codex cross-review, then build | `~/.config/skillshare/skills/claudex-loop/SKILL.md` |
| Agent development (`agent-development`) | Create or write a Claude Code subagent | `~/.config/skillshare/skills/anthropic/agent-development/SKILL.md` |
| Automation recommender (`claude-automation-recommender`) | Recommend hooks, subagents, skills, MCP for a codebase | `~/.config/skillshare/skills/anthropic/claude-automation-recommender/SKILL.md` |
| Ask Matt (`ask-matt`) | Unsure which Matt Pocock skill or flow fits | `~/.config/skillshare/skills/_mattpocock/skills/engineering/ask-matt/SKILL.md` |
