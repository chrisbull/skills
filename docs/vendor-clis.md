# Vendor CLIs and services the originals use

**Goal:** help decide which outside tools Mega Pack should include. "Include" means a guide may call the tool when it is already installed and says so when it is missing. It does not mean shipping the tool. Nothing here has been added to Mega Pack.

## Recommendation

1. **GitHub CLI, jq and Playwright:** widely used, and they cover pull requests and CI, JSON in scripts, and real browser checks.
2. **ffmpeg:** used by 10 sources to make and check video and audio, with no account needed. It suits `megapack-media`.
3. **Codex CLI, optional:** the second-opinion tool named by most sources, though some only explain installing into it. It needs an account, so guides must work without it.

## Tools

**Originals** is the number of sources out of 74, then the number of skills in brackets. A source's shared files (README, hooks, commands, agents) count as one more "skill". Sorted by sources, then skills.

| Tool | Install | Originals | What for | Account or key | Mega Pack guide |
| --- | --- | ---: | --- | --- | --- |
| Claude Code (`claude`) | `brew install --cask claude-code` | 24 (51) | Installing the plugin itself; headless runs, evals and worker sessions | yes | `megapack-agents`, `megapack-automation` |
| Codex CLI (`codex`) | `brew install --cask codex` | 16 (34) | Second opinion on a diff or plan, model comparison; often only an install target | yes | `megapack-review`, `megapack-agents` |
| GitHub CLI (`gh`) | `brew install gh` | 15 (61) | Pull requests, issues, CI checks and logs, releases | yes | `megapack-review`, `megapack-infrastructure` |
| jq | `brew install jq` | 15 (41) | Reading JSON in hooks, scripts and API replies | no | `megapack-tools`, `megapack-automation` |
| skills (`npx skills`) | run with `npx skills` | 14 (23) | Installing the source's own skills | no | none (Skillshare does this job) |
| Playwright | `npm i -D @playwright/test`, then `npx playwright install` | 13 (52) | Browser tests, screenshots, rendering HTML frames to video | no | `megapack-testing`, `megapack-frontend`, `megapack-media` |
| GitHub API or MCP server | HTTP, or `npx @modelcontextprotocol/server-github` | 12 (15) | Version checks, repository and CI data without `gh` | yes for private data | `megapack-tools` |
| Gemini CLI (`gemini`) | `brew install gemini-cli` | 11 (17) | Another model's opinion; often only an install target | yes | `megapack-review`, `megapack-agents` |
| ffmpeg and ffprobe | `brew install ffmpeg` | 10 (32) | Encode, cut, join and check video and audio; pull frames | no | `megapack-media` |
| Anthropic API | `npm i @anthropic-ai/sdk` or HTTP | 10 (13) | Evals, model comparison, extraction | yes | `megapack-ai` |
| Bun | `brew install bun` | 9 (41) | Runs gstack's tools and some hooks; fast scripts and tests | no | `megapack-build`, `megapack-tools` |
| AWS CLI or SDK | `brew install awscli` | 9 (10) | Secrets, storage; also named in destructive-command guards | yes | `megapack-infrastructure` |
| OpenCode | `brew install opencode` | 8 (10) | Install target; worker model runs | yes | `megapack-agents` |
| Claude in Chrome | browser extension | 8 (8) | Browsing reference sites, checking pages while signed in | yes | `megapack-design`, `megapack-research` |
| GitHub Copilot CLI (`copilot`) | `brew install --cask copilot-cli` | 8 (8) | Mostly an install target | yes | `megapack-agents` |
| Docker | `brew install docker colima` | 7 (23) | Containers, local services, sandboxed test runs | no | `megapack-infrastructure`, `megapack-backend` |
| Antigravity CLI (`agy`) | `brew install --cask antigravity-cli` | 7 (13) | Install target; second opinion | yes | `megapack-agents` |
| Vitest | `npm i -D vitest` | 7 (11) | JavaScript and TypeScript tests | no | `megapack-testing` |
| Google Gemini API | `pip install google-genai` or HTTP | 7 (9) | Image generation, extraction, model comparison | yes | `megapack-ai`, `megapack-media` |
| pytest | `uv add --dev pytest` | 6 (19) | Python tests | no | `megapack-testing` |
| uv | `brew install uv` | 6 (14) | Running and installing Python tools without touching system Python | no | `megapack-tools`, `megapack-build` |
| OpenAI API | `npm i openai` or HTTP | 6 (12) | Images, speech, embeddings, model comparison | yes | `megapack-ai`, `megapack-media` |
| Vercel CLI, API or MCP | `npm i -g vercel` | 6 (10) | Preview and production deploys, logs, rollback | yes | `megapack-infrastructure` |
| Hermes Agent (`hermes`) | vendor installer | 6 (8) | Install target | yes | `megapack-agents` |
| TypeScript (`tsc`) | `npm i -D typescript` | 5 (12) | Type checks | no | `megapack-build` |
| Stripe CLI or API | `brew install stripe-cli` | 5 (10) | Test events and webhooks; payment code examples | yes | `megapack-backend` |
| ESLint | `npm i -D eslint` | 5 (8) | Linting | no | `megapack-build`, `megapack-review` |
| Grok CLI (`grok`) | vendor installer | 5 (8) | Install target; second opinion | yes | `megapack-agents` |
| Sentry | project SDK, such as `npm i @sentry/node` | 5 (5) | Error reporting; connector examples | yes | `megapack-infrastructure` |
| GitLab CLI (`glab`) | `brew install glab` | 4 (17) | The `gh` jobs, for GitLab repositories | yes | `megapack-review`, `megapack-infrastructure` |
| ripgrep (`rg`) | `brew install ripgrep` | 4 (14) | Code search | no | `megapack-tools` |
| ElevenLabs | HTTP API | 4 (8) | Voice-over and speech | yes | `megapack-media` |
| Jest | `npm i -D jest` | 4 (8) | JavaScript tests | no | `megapack-testing` |
| Prettier | `npm i -D prettier` | 4 (8) | Formatting | no | `megapack-build` |
| Prisma | `npm i -D prisma` | 4 (7) | Database schema and migrations | no | `megapack-data` |
| Supabase CLI, SDK or MCP | `brew install supabase` | 4 (6) | Hosted Postgres, sign-in, migrations | yes for hosted projects | `megapack-data`, `megapack-backend` |
| Biome | `npm i -D @biomejs/biome` | 4 (5) | Formatting and linting | no | `megapack-build` |
| Oh My Pi (`omp`) | vendor installer | 4 (5) | Install target | yes | `megapack-agents` |
| ShellCheck | `brew install shellcheck` | 4 (5) | Checking shell scripts | no | `megapack-build`, `megapack-automation` |
| Factory Droid (`droid`) | `brew install --cask droid` | 4 (4) | Install target | yes | `megapack-agents` |
| Qwen Code (`qwen`) | vendor installer | 4 (4) | Install target | yes | `megapack-agents` |
| fal.ai | HTTP API or MCP server | 3 (11) | Image, video and voice generation | yes | `megapack-media` |
| Ruff | `brew install ruff` | 3 (9) | Python linting and formatting | no | `megapack-build` |
| tmux | `brew install tmux` | 3 (9) | Parallel agent terminals | no | `megapack-agents` |
| Exa | HTTP API or MCP server | 3 (8) | Web and code search | yes | `megapack-research` |
| pip-audit | `uv tool install pip-audit` | 3 (8) | Known holes in Python packages | no | `megapack-security` |
| Context7 (`ctx7`) | run with `npx ctx7`, or its MCP server | 3 (7) | Current library docs | optional | `megapack-build`, `megapack-research` |
| OpenRouter | HTTP API | 3 (6) | Many models behind one key | yes | `megapack-ai` |
| kubectl | `brew install kubernetes-cli` | 3 (5) | Cluster state, logs, rollback | yes (cluster login) | `megapack-infrastructure` |
| Chrome DevTools MCP | run with `npx chrome-devtools-mcp` | 3 (4) | Console, network and performance traces | no | `megapack-frontend`, `megapack-testing` |
| Discord | webhook or bot | 3 (4) | Notifications | yes | `megapack-automation` |
| Jira CLI, API or MCP | `brew install jira-cli` | 3 (4) | Reading and updating tickets | yes | `megapack-product` |
| Knip | `npm i -D knip` | 3 (4) | Unused files, exports and packages | no | `megapack-build`, `megapack-review` |
| Beads (`bd`) | `brew install beads` | 3 (3) | Task graph for agents | no | `megapack-agents` |
| Google Cloud CLI or SDK | `brew install --cask gcloud-cli` | 3 (3) | Cluster logs, speech; also named in guards | yes | `megapack-infrastructure` |
| Notion | HTTP API or MCP server | 3 (3) | Saving and reading notes | yes | `megapack-productivity` |
| Puppeteer | `npm i puppeteer` | 3 (3) | Screenshots and PDF export | no | `megapack-testing` |
| Terraform | `brew install hashicorp/tap/terraform` | 3 (3) | Infrastructure plan and checks | no (its cloud does) | `megapack-infrastructure` |
| Remotion | `npx create-video@latest` | 2 (28) | Video made from React | no (companies may need a paid licence) | `megapack-media` |
| Cursor CLI (`cursor-agent`) | `brew install --cask cursor-cli` | 2 (8) | Worker model runs | yes | `megapack-agents` |
| Whisper | `brew install whisper.cpp` or `brew install openai-whisper` | 2 (7) | Transcripts and caption timing | no | `megapack-media` |
| Lighthouse | `brew install lighthouse` | 2 (6) | Page speed and accessibility scores | no | `megapack-frontend` |
| Blender | `brew install --cask blender` | 2 (4) | 3D scenes and renders | no | `megapack-media` |
| Cloudflare (`wrangler`, `cloudflared`) | `brew install wrangler`, `brew install cloudflared` | 2 (4) | Worker deploys, tunnels, private DNS | yes | `megapack-infrastructure` |
| Firecrawl | MCP server or HTTP API | 2 (4) | Web pages as clean text | yes | `megapack-research` |
| Flutter | vendor installer | 2 (4) | Flutter app builds and tests | no | `megapack-mobile` |
| Replicate | HTTP API | 2 (4) | Image and model runs | yes | `megapack-media` |
| SQLite (`sqlite3`) | comes with macOS | 2 (4) | Local usage and cost data | no | `megapack-data` |
| X (Twitter) API | HTTP API | 2 (4) | Reading and posting | yes | `megapack-business` |
| axe | `npm i -D @axe-core/cli` | 2 (3) | Accessibility checks | no | `megapack-frontend`, `megapack-testing` |
| Manim | `uv tool install manim` | 2 (3) | Maths and diagram animation | no | `megapack-media` |
| PM2 | `npm i -g pm2` | 2 (3) | Keeping Node processes running | no | `megapack-infrastructure` |
| PostgreSQL client (`psql`) | `brew install libpq` | 2 (3) | Queries and migrations | database login | `megapack-data` |
| Semgrep | `brew install semgrep` | 2 (3) | Finding insecure code patterns | no | `megapack-security`, `megapack-review` |
| Skillshare | vendor installer | 2 (3) | Syncing skills between tools | no | `megapack-doctor` |
| Slack | webhook or app | 2 (3) | Notifications | yes | `megapack-automation` |
| Telegram | bot API | 2 (3) | Notifications | yes | `megapack-automation` |
| agent-browser | `brew install agent-browser` | 2 (2) | Browser control for agents | no | `megapack-testing`, `megapack-tools` |
| Azure CLI (`az`) | vendor installer | 2 (2) | Reading cloud set-up; also named in guards | yes | `megapack-infrastructure` |
| context-mode | `npm i -g context-mode` | 2 (2) | Keeping large output out of context | no | `megapack-agents` |
| dependency-cruiser | `npm i -D dependency-cruiser` | 2 (2) | Enforcing import boundaries | no | `megapack-architecture` |
| fd | `brew install fd` | 2 (2) | File search | no | `megapack-tools` |
| Figma | HTTP API or MCP server | 2 (2) | Reading designs | yes | `megapack-design` |
| Firebase CLI | `brew install firebase-cli` | 2 (2) | Preview deploys, reading cloud set-up | yes | `megapack-infrastructure` |
| Gitleaks | `brew install gitleaks` | 2 (2) | Finding committed secrets | no | `megapack-security` |
| govulncheck | `go install golang.org/x/vuln/cmd/govulncheck@latest` | 2 (2) | Known holes in Go packages | no | `megapack-security` |
| Hugging Face | `pip install huggingface_hub` | 2 (2) | Downloading models | for private or gated models | `megapack-ai` |
| Neon | `npm i @neondatabase/serverless` | 2 (2) | Hosted Postgres driver | yes | `megapack-data` |
| Pandoc | `brew install pandoc` | 2 (2) | Converting documents | no | `megapack-writing` |
| PostHog | project SDK | 2 (2) | Product analytics | yes | `megapack-product` |
| xAI API | HTTP API | 2 (2) | Model calls, image or video generation | yes | `megapack-ai` |
| yt-dlp | `brew install yt-dlp` | 2 (2) | Downloading video, audio and captions | no | `megapack-media`, `megapack-research` |
| agent-desktop | `npm i -g agent-desktop` | 1 (6) | Controlling desktop apps | no | `megapack-tools` |
| Paperclip CLI (`paperclipai`) | run with `npx paperclipai` | 1 (6) | Running Paperclip companies | yes (own server) | `megapack-agents` |
| shadcn | run with `npx shadcn` | 1 (5) | Adding UI components | no | `megapack-frontend` |
| Bandit | `brew install bandit` | 1 (4) | Python security checks | no | `megapack-security` |
| MemPalace | `uv tool install mempalace` | 1 (4) | Shared agent memory | no | `megapack-agents` |
| Pa11y | `npm i -D pa11y` | 1 (4) | Accessibility checks | no | `megapack-frontend`, `megapack-testing` |
| n8n | self-hosted server, HTTP API | 1 (3) | Workflow automation | yes (own server) | `megapack-automation` |
| Novita | HTTP API | 1 (3) | Model calls | yes | `megapack-ai` |
| Ollama | `brew install ollama` | 1 (3) | Local models | no | `megapack-ai` |
| Tigris (`tigris`) | `npm i -g @tigrisdata/cli` | 1 (3) | Object storage | yes | `megapack-infrastructure` |
| Browserbase | MCP server | 1 (2) | Hosted browsers | yes | `megapack-testing` |
| draw.io | `brew install --cask drawio` | 1 (2) | Diagram export | no | `megapack-media` |
| Fly.io (`fly`) | `brew install flyctl` | 1 (2) | Deploys and status | yes | `megapack-infrastructure` |
| Foundry (`forge`, `cast`) | vendor installer | 1 (2) | Smart-contract tests and calls | no | `megapack-security` |
| Inkscape | `brew install --cask inkscape` | 1 (2) | SVG editing and export | no | `megapack-media` |
| PlantUML | `brew install plantuml` | 1 (2) | Diagrams from text | no | `megapack-writing` |
| Trivy | `brew install trivy` | 1 (2) | Container and infrastructure scans | no | `megapack-security` |
| Vulture | `uv tool install vulture` | 1 (2) | Unused Python code | no | `megapack-build` |
| AgentMail | HTTP API | 1 (1) | Email for agents | yes | `megapack-agents` |
| Argo CD CLI | `brew install argocd` | 1 (1) | Reading deployment set-up | yes (own server) | `megapack-infrastructure` |
| asciinema | `brew install asciinema` | 1 (1) | Terminal recordings | no | `megapack-media` |
| clangd | `brew install llvm` | 1 (1) | C and C++ code intelligence | no | `megapack-build` |
| Convex | `npm i convex` | 1 (1) | Only detected in a project check | yes | `megapack-backend` |
| D2 | `brew install d2` | 1 (1) | Diagrams from text | no | `megapack-writing` |
| Deepgram | HTTP API | 1 (1) | Transcripts | yes | `megapack-media` |
| depcheck | run with `npx depcheck` | 1 (1) | Unused packages | no | `megapack-build` |
| detekt | `brew install detekt` | 1 (1) | Kotlin checks | no | `megapack-mobile` |
| Drizzle Kit | `npm i -D drizzle-kit` | 1 (1) | Database migrations | no | `megapack-data` |
| Expo | run with `npx expo` | 1 (1) | React Native packages and builds | only for hosted builds | `megapack-mobile` |
| gog | `brew install gogcli` | 1 (1) | Google Workspace from the terminal | yes | `megapack-productivity` |
| Google Workspace | HTTP API | 1 (1) | Gmail, Drive and Calendar connector | yes | `megapack-productivity` |
| Graphify | `uv tool install graphifyy` | 1 (1) | Code and document graph | no | `megapack-architecture` |
| Heroku CLI | `brew install heroku` | 1 (1) | Deploys | yes | `megapack-infrastructure` |
| HyperFrames | run with `npx hyperframes` | 1 (1) | Video made from HTML | no | `megapack-media` |
| ImageMagick | `brew install imagemagick` | 1 (1) | Image conversion | no | `megapack-media` |
| k6 | `brew install k6` | 1 (1) | Load tests | no | `megapack-testing` |
| Kimi CLI (`kimi`) | vendor installer | 1 (1) | Install target | yes | `megapack-agents` |
| LibreOffice | `brew install --cask libreoffice` | 1 (1) | Office document conversion | no | `megapack-writing` |
| librsvg (`rsvg-convert`) | `brew install librsvg` | 1 (1) | SVG to PNG | no | `megapack-media` |
| Linear | MCP server | 1 (1) | Issue tracker connector | yes | `megapack-product` |
| LinkedIn API | HTTP API | 1 (1) | Profile and posting connector | yes | `megapack-business` |
| Netlify CLI | `brew install netlify-cli` | 1 (1) | Preview deploys | yes | `megapack-infrastructure` |
| ngrok | `brew install --cask ngrok` | 1 (1) | Sharing a local browser with a remote agent | yes | `megapack-tools` |
| OSV-Scanner | `brew install osv-scanner` | 1 (1) | Known holes in packages | no | `megapack-security` |
| Railway CLI | `brew install railway` | 1 (1) | Deploys and rollback | yes | `megapack-infrastructure` |
| Redis client (`redis-cli`) | `brew install redis` | 1 (1) | Queue checks | no | `megapack-backend` |
| Resend, SendGrid or Twilio | HTTP API | 1 (1) | Looked for in a set-up audit | yes | `megapack-backend` |
| Runway | HTTP API | 1 (1) | Video generation | yes | `megapack-media` |
| scc | `brew install scc` | 1 (1) | Counting lines of code | no | `megapack-tools` |
| Shopify | HTTP API | 1 (1) | Shop connector | yes | `megapack-business` |
| Slither | `brew install slither-analyzer` | 1 (1) | Smart-contract checks | no | `megapack-security` |
| SwiftLint | `brew install swiftlint` | 1 (1) | Swift linting | no | `megapack-mobile` |
| Tavily, Brave Search or Perplexity | HTTP API | 1 (1) | Web search | yes | `megapack-research` |
| Tesseract | `brew install tesseract` | 1 (1) | Text from images | no | `megapack-tools` |
| ts-prune | run with `npx ts-prune` | 1 (1) | Unused TypeScript exports | no | `megapack-build` |
| TypeScript language server | `brew install typescript-language-server` | 1 (1) | Code intelligence | no | `megapack-build` |
| VideoDB | `pip install videodb` | 1 (1) | Video search and editing | yes | `megapack-media` |

"Install target" means the source mostly explains how to install itself into that tool, so the count overstates real use. This affects the other agent CLIs, `claude` and `codex` most.

**Basic tools and language toolchains**, left out of the table (sources only): `git` 32, `npm` 29, `node` 28, `npx` 20, `python3` 15, `curl` 15, `cargo` 6, `go` 5, `swift` 3, `osascript` 3, `xcrun` 3, `xcodebuild` 2, `simctl` 2, `nvidia-smi` 1, `composer` 1, `bundle` 1, `mvn` 1, `php` 1, `ruby` 1, `lldb` 1, `dotnet` 1, `dart` 1.

**Desktop app wrappers:** CLI-Anything has about 70 `cli-anything-*` skills, each driving one app or service (Audacity, GIMP, OBS Studio, Mailchimp, Zotero and so on). Only apps that matched the search above have a row.

**Optional MCP servers:** ECC also ships a template listing about 35 servers, such as ClickHouse, Confluence and CodeScene. Those outside the search list have no row.

## How this was counted

- **Sources:** 74. The 19 iart-ai repositories count as one, and so do duplicate copies of ECC, oh-my-claudecode, Taste and UI UX Pro Max. For Anthropic's plugin repository, only the installed plugins' own folders were read. This repo's own skills were left out.
- **Files:** 5,665 `SKILL.md`, README, `package.json`, hook, script, command, agent and reference files. Tests, translations, build output and copies for other harnesses were skipped.
- **A CLI counts** when it appears as a command in a code sample or script, is started by a script, or is a listed package. **A service counts** when a file names its API address, SDK, MCP server or key variable. Matching was automatic, with samples checked by hand, so treat small counts as approximate.
- **A name in prose does not count.** Slack is named in 14 sources and Notion in 12, but only 2 and 3 show a real client.
- **Skipped unread:** 22 files whose names suggest credentials, such as `.env.example` and `.npmrc`. No key values were read or recorded.
- **Not tested:** no tool was installed or run. Homebrew names were checked against its package list; npm, pip and account needs come from the sources and general knowledge.
