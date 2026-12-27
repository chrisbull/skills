---
name: doc-maintenance
description: >
  Audit README and PRODUCT docs against recent git history for drift and
  make minimal PR-ready edits. Use when asked to review docs for accuracy, after
  major feature merges, or on a schedule.
---
<!-- Changed from paperclipai/paperclip@c2a74d9 (MIT): make workflow portable and respect the requested scope. -->

# Doc Maintenance Skill

Use the project’s documentation paths and branching policy. The paths below are examples. For an audit, report findings without writing files, advancing a cursor or opening a PR.

## When to Use

- Periodic doc review (e.g. weekly or after releases)
- After major feature merges
- When asked "are our docs up to date?"
- When asked to audit README / PRODUCT accuracy

## Target Documents

| Document | Path | What matters |
|----------|------|-------------|
| README | `README.md` | Features table, roadmap, quickstart, "what is" accuracy, "works with" table |
| PRODUCT | `doc/PRODUCT.md` | Core concepts, feature list, principles accuracy |

Out of scope: DEVELOPING.md, DATABASE.md, CLI.md, doc/plans/, skill files,
release notes. These are dev-facing or ephemeral — lower risk of user-facing
confusion.

## Workflow

### Step 1 — Detect what changed

Record the audited HEAD before making changes. If the project uses `.doc-review-cursor`, validate its value as a full commit ID and verify it is an ancestor of HEAD. Review `git log <verified-id>..HEAD --oneline --no-merges`. If the marker is absent or invalid, review `git log --since="60 days ago" --oneline --no-merges` including the oldest result, and state the limitation. If there are no changes, report that rather than inferring an empty range covers all history.

### Step 2 — Classify changes

Scan commit messages and changed files. Categorize into:

- **Feature** — new capabilities (keywords: `feat`, `add`, `implement`, `support`)
- **Breaking** — removed/renamed things (keywords: `remove`, `breaking`, `drop`, `rename`)
- **Structural** — new directories, config changes, new adapters, new CLI commands

**Ignore:** refactors, test-only changes, CI config, dependency bumps, doc-only
changes, style/formatting commits. These don't affect doc accuracy.

For borderline cases, check the actual diff — a commit titled "refactor: X"
that adds a new public API is a feature.

### Step 3 — Build a change summary

Produce a concise list like:

```
Since last review (<sha>, <date>):
- FEATURE: Plugin system merged (runtime, SDK, CLI, slots, event bridge)
- FEATURE: Project archiving added
- BREAKING: Removed legacy webhook adapter
- STRUCTURAL: New .agents/skills/ directory convention
```

If there are no notable changes, skip to Step 7 (update cursor and exit).

### Step 4 — Audit each target doc

For each target document, read it fully and cross-reference against the change
summary. Check for:

1. **False negatives** — major shipped features not mentioned at all
2. **False positives** — features listed as "coming soon" / "roadmap" / "planned"
   / "not supported" / "TBD" that already shipped
3. **Quickstart accuracy** — install commands, prereqs, and startup instructions
   still correct (README only)
4. **Feature table accuracy** — does the features section reflect current
   capabilities? (README only)
5. **Works-with accuracy** — are supported adapters/integrations listed correctly?

Use `references/audit-checklist.md` as the structured checklist.
Use `references/section-map.md` to know where to look for each feature area.

### Step 5 — Create branch and apply minimal edits

For authorized edits work on an isolated task branch in the repository’s worktree area. Never switch a shared checkout or disturb unrelated work.

Apply **only** the edits needed to fix drift. Rules:

- **Minimal patches only.** Fix inaccuracies, don't rewrite sections.
- **Preserve voice and style.** Match the existing tone of each document.
- **No cosmetic changes.** Don't fix typos, reformat tables, or reorganize
  sections unless they're part of a factual fix.
- **No new sections.** If a feature needs a whole new section, note it in the
  PR description as a follow-up — don't add it in a maintenance pass.
- **Roadmap items:** Move shipped features out of Roadmap. Add a brief mention
  in the appropriate existing section if there isn't one already. Don't add
  long descriptions.

### Step 6 — Verify and hand off

Test edited commands against disposable fixtures when appropriate and verify links, version references and the final diff. If the project tracks a review cursor and writing is authorized, advance it to the audited commit only after a successful pass. Include it in the same patch, not in a later unrelated commit. Do not introduce a cursor just for this run.

Report each discrepancy, its code evidence, the smallest proposed change, checks and larger follow-ups. Only with authority to commit, push or open a PR, follow the repository's workflow for those steps. Stage only the reviewed files; never invent co-authorship. Check for an existing PR before creating another.

## Change Classification Rules

| Signal | Category | Doc update needed? |
|--------|----------|-------------------|
| `feat:`, `add`, `implement`, `support` in message | Feature | Yes if user-facing |
| `remove`, `drop`, `breaking`, `!:` in message | Breaking | Yes |
| New top-level directory or config file | Structural | Maybe |
| `fix:`, `bugfix` | Fix | No (unless it changes behavior described in docs) |
| `refactor:`, `chore:`, `ci:`, `test:` | Maintenance | No |
| `docs:` | Doc change | No (already handled) |
| Dependency bumps only | Maintenance | No |

## Patch Style Guide

- Fix the fact, not the prose
- If removing a roadmap item, don't leave a gap — remove the bullet cleanly
- If adding a feature mention, match the format of surrounding entries
  (e.g. if features are in a table, add a table row)
- Keep README changes especially minimal — it shouldn't churn often
- For PRODUCT, prefer updating existing statements over adding new ones
  (e.g. change "not supported in V1" to "supported via X" rather than adding
  a new section)

## Output

When the skill completes, report:

- How many commits were scanned
- How many notable changes were found
- How many doc edits were made (and to which files)
- PR link (if edits were made)
- Any follow-up items that need larger doc work
