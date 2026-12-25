# Credits

Most of MegaPack is original. The files below are copied or adapted from three projects, pinned to one commit each. Changed Markdown files say so in their frontmatter, and changed scripts say so in their header comment.

| Source | Version | Commit | Licence |
| --- | --- | --- | --- |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) (feature-dev, frontend-design, claude-md-management) | 1.0.1, 1.1.1, 1.0.0 | `6690391` | [Apache-2.0](licenses/claude-plugins-official-Apache-2.0.txt), no NOTICE file |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | 2.2.3 | `4adeee6` | [MIT](licenses/ECC-MIT.txt) |
| [ckorhonen/claude-skills](https://github.com/ckorhonen/claude-skills) | None | `947001b` | [MIT](skills/skill-finder/CREDITS.md) |

Own work, nothing copied: `skills/agent-harness-tuner/`, `skills/continuous-learning/`, `skills/crawl4ai-setup/`, `skills/darkmatter-ui/`, `skills/one-at-a-time-questions/`, `skills/pixel-audit/`, `skills/prompt-rewriter/`, `skills/skill-catalog-build/`, `skills/skill-catalog-tune/`, `hooks/session/`, `skill-suggest/`, and in `skills/skill-finder/` everything but its `SKILL.md`.

Written from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) at `57d90c8` (MIT, © 2025 Addy Osmani). Nothing is copied; the `collections/lifecycle/` sections are rewritten in MegaPack's own words, and the upstream licence is [licenses/addyosmani-MIT.txt](licenses/addyosmani-MIT.txt).

"No" under **Changed** means byte for byte the same as upstream. `tests/packaging.test.js` checks this against the upstream Git blob IDs in `tests/upstream-blobs.json`.

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `agents/code-explorer.md` | claude-plugins-official | `plugins/feature-dev/agents/code-explorer.md` | Yes: retired tool names removed |
| `agents/code-architect.md` | claude-plugins-official | `plugins/feature-dev/agents/code-architect.md` | Yes: retired tool names removed |
| `agents/code-reviewer.md` | claude-plugins-official | `plugins/feature-dev/agents/code-reviewer.md` | Yes: retired tool names removed, `review_diff` tool added |
| `agents/comment-analyzer.md` | ECC | `agents/comment-analyzer.md` | Yes: `review_diff` tool added |
| `agents/pr-test-analyzer.md` | ECC | `agents/pr-test-analyzer.md` | No |
| `agents/silent-failure-hunter.md` | ECC | `agents/silent-failure-hunter.md` | No |
| `agents/type-design-analyzer.md` | ECC | `agents/type-design-analyzer.md` | Yes: `review_diff` tool added |
| `agents/code-simplifier.md` | ECC | `agents/code-simplifier.md` | No |
| `agents/planner.md` | ECC | `agents/planner.md` | Yes: automatic-use wording removed from the description |
| `agents/a11y-architect.md` | ECC | `agents/a11y-architect.md` | Yes: automatic-use wording and both references to the missing `accessibility` skill removed |
| `commands/feature-dev.md` | claude-plugins-official | `plugins/feature-dev/commands/feature-dev.md` | Yes: scoped agent names, one-controller, question-style and project-check rules, diff or where to read it passed to reviewers, user-invoked |
| `commands/revise-claude-md.md` | claude-plugins-official | `plugins/claude-md-management/commands/revise-claude-md.md` | Yes: `CLAUDE.local.md`, Glob search, `AGENTS.md` imports, Edit no longer pre-approved |
| `commands/review-pr.md` | ECC | `commands/review-pr.md` | Yes: scoped agent names, report-only rules, local diff without `gh`, agents read a checked-out branch themselves, user-invoked |
| `commands/build-fix.md` | ECC | `commands/build-fix.md` | Yes: user-invoked, `npx` downloads nothing |
| `commands/refactor-clean.md` | ECC | `commands/refactor-clean.md` | Yes: undo keeps uncommitted work, no unasked downloads, user-invoked |
| `commands/test-coverage.md` | ECC | `commands/test-coverage.md` | Yes: user-invoked, `npx` downloads nothing |
| `skills/claude-md-improver/SKILL.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/SKILL.md` | Yes: `CLAUDE.local.md`, `#` key tip and `tools:` field removed |
| `skills/claude-md-improver/references/quality-criteria.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/references/quality-criteria.md` | No |
| `skills/claude-md-improver/references/templates.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/references/templates.md` | No |
| `skills/claude-md-improver/references/update-guidelines.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/references/update-guidelines.md` | No |
| `skills/frontend-design/SKILL.md` | claude-plugins-official | `plugins/frontend-design/skills/frontend-design/SKILL.md` | No |
| `skills/frontend-design/LICENSE.txt` | claude-plugins-official | `plugins/frontend-design/skills/frontend-design/LICENSE.txt` | No |
| `skills/skill-finder/SKILL.md` | claude-skills | `skills/skill-finder/SKILL.md` | Yes: explicit discovery, source review and approved Skillshare installs |
| `hooks/guards/block-no-verify.js` | ECC | `scripts/hooks/block-no-verify.js` | Yes: prints nothing when a call is allowed, blocks oversized input, blocks a `git config` change to `core.hooksPath` in the same command, reads `rg`, `egrep` and `fgrep` arguments as text, runs without ECC's launcher |
| `hooks/guards/shell-scan.js` | ECC | `scripts/hooks/lib/shell-scan.js` | No |
| `hooks/guards/config-protection.js` | ECC | `scripts/hooks/config-protection.js` | Yes: prints nothing when a call is allowed, eight more config files, runs without ECC's launcher or its variables |
| `hooks/guards/recovery-hints.js` | ECC | `scripts/lib/hooks/recovery-hints.js` | Yes: renamed variable |
