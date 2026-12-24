# Credits

Most of Mega Pack is original. The files below are copied or adapted from two projects, pinned to one commit each. Changed Markdown files say so in their frontmatter, and changed scripts say so in their header comment.

| Source | Version | Commit | Licence |
| --- | --- | --- | --- |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) (feature-dev, frontend-design, claude-md-management) | 1.0.1, 1.1.1, 1.0.0 | `6690391` | [Apache-2.0](licenses/claude-plugins-official-Apache-2.0.txt), no NOTICE file |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | 2.2.3 | `4adeee6` | [MIT](licenses/ECC-MIT.txt) |

"No" under **Changed** means byte for byte the same as upstream.

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `agents/code-explorer.md` | claude-plugins-official | `plugins/feature-dev/agents/code-explorer.md` | Yes: retired tool names removed |
| `agents/code-architect.md` | claude-plugins-official | `plugins/feature-dev/agents/code-architect.md` | Yes: retired tool names removed |
| `agents/code-reviewer.md` | claude-plugins-official | `plugins/feature-dev/agents/code-reviewer.md` | Yes: retired tool names removed |
| `agents/comment-analyzer.md` | ECC | `agents/comment-analyzer.md` | No |
| `agents/pr-test-analyzer.md` | ECC | `agents/pr-test-analyzer.md` | No |
| `agents/silent-failure-hunter.md` | ECC | `agents/silent-failure-hunter.md` | No |
| `agents/type-design-analyzer.md` | ECC | `agents/type-design-analyzer.md` | No |
| `agents/code-simplifier.md` | ECC | `agents/code-simplifier.md` | No |
| `agents/planner.md` | ECC | `agents/planner.md` | Yes: automatic-use wording removed from the description |
| `agents/a11y-architect.md` | ECC | `agents/a11y-architect.md` | No |
