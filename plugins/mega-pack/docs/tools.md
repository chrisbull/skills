# Tools Mega Pack uses

The guides are text: they load and read without any of these tools. You need the tools to **do** the work a guide describes, such as opening a page or rendering a diagram. The projects Mega Pack draws from (called the originals below) relied on the same ones.

Commands are for macOS with [Homebrew](https://brew.sh). Nothing here is installed for you. From a checkout of [chrisbull/skills](https://github.com/chrisbull/skills), check what you have:

```sh
sh scripts/check-tools.sh
```

[The script](https://github.com/chrisbull/skills/blob/main/scripts/check-tools.sh) prints each tool with its version or `missing`. It exits 0 when every required tool is there and 1 when one is not. Missing optional tools don't change the exit code. It only looks for the tools; the "Check it works" commands below really use them.

## Required

| Tool | Why Mega Pack needs it | Install | Check it works |
| --- | --- | --- | --- |
| Git | Diffs, branches and worktrees | `xcode-select --install` | `git --version` |
| Node 18+ | The [guards](../OPERATIONS.md#guards), and `npx` in the commands | `brew install node` | `node --version` |
| Python 3.9+ | The lookup, router and Doctor in `runtime/pack.py`. The inventory needs 3.10+ | `brew install python` | `python3 --version` |
| Graphviz | Turns a text graph into SVG or PNG | `brew install graphviz` | `echo 'digraph{a->b}' \| dot -Tsvg` |
| Bun | Runs Bun projects. gstack's own browser and setup need 1.4.2+ | `brew install bun` | `bun -e 'console.log(1+1)'` |
| Playwright | Drives a real browser for QA, screenshots and page checks | `npm install -g playwright` | `playwright --version` |
| Chromium for Playwright | The browser Playwright opens | `playwright install chromium` | `playwright screenshot --browser chromium 'data:text/html,ok' /tmp/ok.png` |
| tmux | Keeps long jobs and side-by-side agents running in terminal panes | `brew install tmux` | `tmux -V` |

**Playwright without a global install:** if you once ran `npx playwright@latest`, npm kept a copy. The script counts it and prints `(npx cache)`. Use it as `npx playwright@latest`; plain `playwright` won't be found. Clearing the npm cache removes it. After a Playwright update, install Chromium again, because each version needs its own build.

### What uses them

| Tool | Originals | Mega Pack guide and section |
| --- | --- | --- |
| Graphviz | Superpowers (`writing-skills` renders its flowcharts), ECC (code map images) | **agents**: [Author and test reusable guidance](../collections/methods/guides.md). **design**: [Deliver an editable diagram and consistent renders](../collections/delivery/studio.md) |
| Bun | gstack (setup, browser and most of its tools), ECC (`bun-runtime`) | **backend**: [Compose Node and Nest services](../collections/stacks/services.md) |
| Playwright and Chromium | gstack (`browse`, `qa`, `scrape`), ECC (`e2e-testing`, `browser-qa`, `ui-demo`), mattpocock (`diagnosing-bugs` suggests it). Taste drives Chrome, Edge or Chromium directly | **tools** and **automation**: [Browser operations](../collections/delivery/browser.md). **testing**: [Reproduce a broken browser or desktop journey](../collections/stacks/testing.md), [Verification and recovery](../collections/delivery/verification.md). **frontend**: [Tell a page regression from noise](../collections/delivery/verification.md). **design**: [Audit the rendered journey](../collections/delivery/studio.md) |
| tmux | oh-my-claudecode (`omc team` workers), ECC (`dmux-workflows`) | **agents**: [Partition work by evidence and write ownership](../collections/stacks/agents.md) |

## Optional

Install one only when you want what it adds. Vendor tools also need your own account and sign-in.

### Vendor command-line tools

| Tool | Originals | Mega Pack guide or command | Install | Check it works | Without it |
| --- | --- | --- | --- | --- | --- |
| GitHub `gh` | gstack, ECC, Superpowers, oh-my-claudecode, mattpocock | [`review-pr`](../commands/review-pr.md); **infrastructure**: [Release controls](../collections/delivery/release.md) | `brew install gh` | `gh auth status` | `review-pr` reviews the local diff. Pull requests and CI checks need the website |
| Codex `codex` | gstack (`codex`), oh-my-claudecode (`ask`, `team`), ECC | **review**: [Get an independent second opinion](../collections/delivery/reviews.md) | `brew install --cask codex` | `codex login status` | Everything except a second opinion from Codex |
| Antigravity `agy` | oh-my-claudecode, gstack. It replaces the Gemini CLI that both also call; Homebrew disabled `gemini-cli` on 2026-12-18 | Same section as Codex | `brew install --cask antigravity-cli` | `agy --version` | Same as Codex |
| Cursor `cursor-agent` | oh-my-claudecode (`team`) | Same section as Codex | `brew install --cask cursor-cli` | `cursor-agent --version` | Same as Codex |
| Vercel `vercel` | Vercel agent skills, gstack (`setup-deploy`), ECC (`deployment-patterns`) | **infrastructure**: [Define the deployment contract](../collections/delivery/release.md) | `brew install --cask vercel` | `vercel whoami` | Only projects hosted on Vercel lose anything |
| Fly.io `flyctl` | gstack (`setup-deploy`) | Same section as Vercel | `brew install flyctl` | `flyctl auth whoami` | Only projects hosted on Fly.io lose anything |

### Other tools

| Tool | Originals | Mega Pack guide or command | Install | Check it works | Without it |
| --- | --- | --- | --- | --- | --- |
| Docker with Colima | ECC (`docker-patterns`) | **infrastructure**: [Build a reproducible package](../collections/stacks/operations.md) | `brew install docker docker-compose colima` | `docker info` (after `colima start`) | Everything except container builds and runs |
| FFmpeg | ECC (`video-editing`), gstack (`design-motion`), Taste, iart-ai video skills | **media**: [Produce a timed demonstration and inspect the export](../collections/stacks/creative.md), [Animate from a verified still](../collections/delivery/studio.md) | `brew install ffmpeg` | `ffmpeg -version` | Planning and storyboards work; making or checking video files doesn't |
| Manim | ECC (`manim-video`), iart-ai Manim skills | Same **media** section as ECC's video editing | `brew install manim` | `manim --version` | Everything except Manim animations |
| Poppler `pdftotext` | gstack (`make-pdf`) | **writing**: [Preflight a print-ready export](../collections/delivery/evidence.md) | `brew install poppler` | `pdftotext -v` | You check PDF text by eye |
| ShellCheck | gstack (`health`), Superpowers, mattpocock (`wizard`) | **review**: [Report code health without treating gaps as passes](../collections/delivery/reviews.md) | `brew install shellcheck` | `shellcheck --version` | The report marks shell checks as skipped |
| Vulture | ECC (`refactor-clean`) | [`refactor-clean`](../commands/refactor-clean.md) | `brew install vulture` | `vulture --version` | Unused Python code isn't found by a tool |
| jq | gstack, ECC, oh-my-claudecode, mattpocock (hooks and scripts) | None directly | Included in recent macOS, or `brew install jq` | `jq --version` | All of Mega Pack works; some originals' scripts don't |
| ripgrep `rg` | ECC, oh-my-claudecode | None directly | `brew install ripgrep` | `rg --version` | All of Mega Pack works; `grep` is slower |
| uv | ECC (`skill-comply`), oh-my-claudecode (Python language server) | None directly | `brew install uv` | `uv --version` | All of Mega Pack works |

## Installed per project, not here

These belong in a project's own `package.json` or Python environment, so the script doesn't check them. The Mega Pack commands use `npx --no-install`, which never downloads a missing one.

- **Build and tests:** TypeScript, Jest, Vitest, pytest, mypy, used by [`build-fix`](../commands/build-fix.md) and [`test-coverage`](../commands/test-coverage.md).
- **Unused code:** knip, depcheck, ts-prune, used by [`refactor-clean`](../commands/refactor-clean.md).
- **Video:** Remotion, named in the **media** section above.

## Used by the originals, not by Mega Pack

No guide, section or command here needs these. Install them only if you keep the original.

- **Agents and browsers:** `omc` (oh-my-claudecode), dmux and `agent-browser` (ECC), Grok (oh-my-claudecode), ngrok (gstack's remote pairing).
- **Security scanners:** Semgrep, Gitleaks, TruffleHog and AgentShield (ECC). The ECC skills that run them are excluded from Mega Pack.
- **Code search and docs:** ast-grep (oh-my-claudecode), `ctx7` (Context7), Lighthouse (ECC, addyosmani).
- **Hosting and Git services:** GitLab `glab` (gstack, mattpocock).
- **Media:** whisper.cpp (iart-ai B-roll).
- **Gemini CLI:** replaced by Antigravity, above.
