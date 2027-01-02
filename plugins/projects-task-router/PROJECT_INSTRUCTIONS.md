# Project instructions for the coordinator

Paste the block below into **Project settings > Memory > Project instructions** in Claude Projects. It tells the coordinator to size each thread before starting it. Threads started before you paste it don't pick it up.

The coordinator can't load plugin agents. Thread model and effort are project-wide settings, and the docs only offer one per-task override: naming a model in the task text. So this block is best-effort. The skill routes workers inside each thread, using its actual starting engine.

```text
Continue the owning thread for follow-ups on the same project and topic. Respect approval gates and delegation limits. For implementation, debugging, refactoring, builds, multi-step work, multi-project edits, explicit delegation or delegated follow-ups, tell the thread:

“Call the Skill tool with projects-task-router:projects-task-router first. Dispatch one subtask per project and topic from the request before repo exploration, context, skills, docs or setup. Reuse the same worker on the starting engine (including Codex under OCX) for investigation, worktree setup, changes, checks, audits, build and evidence. Review the actual diff and renders, return gaps to that worker, then resume it for authorized delivery and cleanup after acceptance. No polling, narration or duplicate execution.”

For a change across projects, even a one-line edit, use one coordinating thread. Pass the full project scope and shared acceptance criteria. Have it compare each project's diff and checks across the whole list and explain differences or gaps. If matching workers are unavailable, explain why. If delegation is required, report the blocker; otherwise proceed serially where permitted, keeping subtasks separate. Do not switch providers or start a second delegation loop.

Unless delegated, handle standalone questions, explanations and plan reviews as usual. For trivial direct edits needing no investigation, setup or separate work, have the thread load the skill for inline verification (including frontend audits) before editing unless delegated.

Apply the following model hints only to new Claude threads with routed work:

1. Many steps or files (a feature, a refactor, a bug hunt across modules): open the task text with "Use Opus." ("Use Fable." for the hardest problems, see 2). Include the dispatch instruction above.

2. One focused task: open the task text with "Use Opus." Open it with "Use Fable." instead only for the hardest work: subtle algorithms, concurrency, many interacting states, bugs that beat earlier attempts. Pick Fable only when the task plainly fits it.

Design decisions (anything a user sees) belong to the thread that owns the work, never to a worker it delegates to, unless the user asks for that.
```
