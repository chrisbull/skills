---
name: continuous-learning
description: Use when asked for a retrospective or to save a lesson as a skill, or after verifying a non-obvious workaround, recurring correction or misleading skill instruction.
allowed-tools:
  - Read
  - Write
  - Edit
  - Bash(ls:*)
  - Bash(grep:*)
  - WebSearch
  - WebFetch
---

# Continuous Learning

Finish the task with the relevant domain guide first. Spot durable lessons, not every failed attempt. By default, propose a lesson in one line without writing it. Routine work ends silently.

## 1. Spot the lesson

Name what this session taught you that you did not know at the start, as one sentence: "When <recognisable situation>, <what to do>, because <cause>." If nothing qualifies, end here unless the user asked for an assessment.

## 2. Judge it

The lesson earns a skill only if all four hold:

- **Recurring**: it applies to future work beyond this exact task.
- **Costly to rediscover**: starting from the symptom, docs, `--help` or a quick search would not have led straight to the answer. Separately documented facts that had to be connected through investigation count.
- **Recognisable**: a future agent could spot the situation from an error message, symptom or request.
- **Verified**: you saw it work in this session, through a passing test, a command's output or the user's confirmation.

Drop failed candidates. A **record** of a decision and its reason belongs in project notes, not a skill. Follow the project’s memory rules; without authorization, propose the note. A rule that changes future actions can still qualify, even if project-specific.

See [the worked example](references/example.md) for calibration.

Credentials, personal data, private URLs and internal endpoints stay out of proposals, searches and saved material. Replace them with placeholders, or drop the lesson if it means nothing without them. If a live-looking credential appeared in the session, tell the user so they can rotate it.

## 3. Find its home

Check the available skills, local specialist references and managed skills repository for the symptom and key terms. Read only relevant skill files. Do not follow arbitrary symlinks or send session text to a registry. A shared topic alone is not coverage.

| What you find | Next step |
|---|---|
| No coverage | Propose a new skill with its trigger and scope. |
| Owned source marked `metadata.created-by: continuous-learning` | Propose an update to that source, not another skill. |
| Another guide covers it, or ownership is unclear | Suggest the exact correction to its owner. Do not edit or duplicate it. |

Metadata is not permission. Never write through a symlink, edit an installed copy or create files in harness folders. A retrospective or a correction is not consent to change skills.

## 4. Check the facts

For library, tool or API behavior, check official documentation for the version used. Use only public terms. Link the sources and distinguish observed results from documented behavior, especially if they disagree. Codebase-only lessons need no external research.

## 5. Save only on request

For an explicit creation request, call the Skill tool with `skill-creator:skill-creator`. Follow the project's managed skills workflow for both new skills and approved updates:

- Use a feature worktree of the designated skills repository, under `plugins/mega-pack/skills/<name>/`. Scope project-specific triggers narrowly. If the required creator, repository or instructions are unavailable, offer a draft and stop.
- Use [the template](references/skill-template.md). Match folder and frontmatter names. For updates, integrate the lesson where it belongs and refresh `metadata.verified`. Check the saved file, test the trigger and fix, and run repository checks.
- Follow repository rules for metadata, review, merge and publishing. Use `skillshare sync -g` and verify the link resolves into the managed repository. Never install a local copy. Follow the project's `skillshare push` and other-machine update instructions. Respect any narrower user limits.

## 6. Report it

Close with one line per actual outcome. Distinguish a proposal from a saved or synced skill:

- `Proposed for <name>: <trigger and correction, and why>.`
- `Learned/Updated: <name> (<source path>): <lesson and verification>.`
- `Noted: <path>: <decision and reason>.`

## Retrospectives

When asked “what did we learn?”, run the checks across the whole session. Present up to three qualifying lessons, strongest first. List rejected candidates with the criterion each failed. If none passed, say so.

## When a skill misled you

A wrong, stale or incomplete skill needs only the Verified criterion for a correction: it will keep costing time. Continue at step 3. Propose retirement if its cause no longer exists; do not silently remove it.
