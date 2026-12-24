<h1 align="center">Chris Bull's Skills</h1>

<p align="center">
  <em>Small skills. Sharp agents. No ceremony.</em>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Claude%20Code-plugin-111111?style=flat-square" alt="Claude Code plugin">
  <img src="https://img.shields.io/badge/works%20with-Codex%20%C2%B7%20Cursor%20%C2%B7%20more-111111?style=flat-square" alt="Works with Codex, Cursor and more">
  <img src="https://img.shields.io/github/license/chrisbull/skills?style=flat-square&color=111111" alt="MIT license">
</p>

---

These are the agent skills I run every day. Each one fixes a specific way coding agents let me down: they forget what they learned, they guess at niche domains, they burn Opus on a rename, and they get tuned by vibes instead of evals.

No framework owns your process. Every skill is one folder you can read in a few minutes, and nothing breaks when you change it. Fork them, bend them, make them yours.

## Install in 30 seconds

Pick one route per agent. Installing two routes gives you every skill twice. That includes [Mega Pack](./plugins/mega-pack/README.md): on Claude Code, use its plugin or its Skillshare links, not both.

<details open>
<summary><strong>Claude Code</strong></summary>

```text
/plugin marketplace add chrisbull/skills
/plugin install chrisbull-skills@chrisbull
```

The plugin keeps itself up to date. Skills show up namespaced, like `/chrisbull-skills:crawl4ai-setup`.

</details>

<details>
<summary><strong>skillshare</strong> (one source, every agent, every machine)</summary>

```bash
skillshare install chrisbull/skills --track --name chrisbull -g
skillshare sync
```

Pull new commits later with `skillshare update _chrisbull`.

</details>

## Why these exist

### 1. Your agent forgets everything it figured out

It spends forty minutes cracking a misleading error, then the next session hits the same wall.

**[continuous-learning](./skills/engineering/continuous-learning/SKILL.md)** proposes a verified lesson when a workaround is hard to rediscover. Ask to save it and the agent uses the managed skills repository, not a private copy in a harness folder.

### 2. Your agent guesses at things it doesn't know

Unfamiliar API, niche domain, obscure tool. The agent improvises and sounds confident doing it.

**[skill-finder](./skills/engineering/skill-finder/SKILL.md)** runs when you ask to find a skill. It checks installed guides first, verifies public sources and installs only an approved match through Skillshare. From [ckorhonen/claude-skills](https://github.com/ckorhonen/claude-skills) (MIT).

### 3. Your agent's prompts get tuned by vibes

You tweak the role card, it feels better, and you have no idea whether it is.

**[agent-harness-tuner](./skills/engineering/agent-harness-tuner/SKILL.md)** tunes an agent's role card and skills against its eval suite: reflect, edit, probe, compose. Then it checks the result once on a held-out set so the score means something. Follows Google Research's [Harness²](https://github.com/google-research/harness2).

### 4. Your agent can't read the web properly

Half the pages it fetches come back as boilerplate, cookie banners and nav menus.

**[crawl4ai-setup](./skills/engineering/crawl4ai-setup/SKILL.md)** stands up a local [Crawl4AI](https://github.com/unclecode/crawl4ai) Docker server and wires it into Claude Code over MCP, so pages come back as clean markdown. Run `/crawl4ai-setup --update` to move to the latest image.

### 5. Your agent throws the same effort at every task

Max effort on a rename. Low effort on a race condition. Either way you pay for it.

**[projects-task-router](./plugins/projects-task-router/README.md)** reuses a worker for follow-ups on the same topic. Codex sessions use Codex workers, including under Claude Code. Claude sessions use these five tiers:

```
                         ┌──────────────────────────┐
   your request  ──────▶ │  router: plan · design   │ ──────▶  reviewed, verified result
                         │  · review every result   │
                         └────────────┬─────────────┘
          ┌──────────────┬────────────┼──────────────┬──────────────┐
          ▼              ▼            ▼              ▼              ▼
       quick         standard      precise         deep          frontier
      Opus·low     Opus·medium    Opus·high      Opus·xhigh     Fable·high
     mechanical      routine      delicate      unfamiliar      hardest
```

Design calls and the final say never leave the router, and every worker report gets checked against the diff. It's built for [Claude Projects](https://code.claude.com/docs/en/claude-projects), where every thread otherwise runs on one project-wide model and effort. It also ships a block for the coordinator's project instructions, so new threads start on the right model too.

```text
/plugin marketplace add chrisbull/skills
/plugin install projects-task-router@chrisbull
```

## The full list

[Mega Pack](./plugins/mega-pack/README.md) is the primary set of domain guides. Get it through Skillshare, or in Claude Code as its own `mega-pack` plugin, which adds commands, agents and opt-in guards. The default `chrisbull-skills` plugin does not include it. The six [specialist directories](./skills/routers/README.md) remain available by name, for an exact handoff when a guide has a gap, or without Mega Pack. They don’t replace project workflows such as pixel-audit or grant access to disabled or manual-only skills.

### Skills

Everything in [skills/engineering](./skills/engineering/README.md), [skills/productivity](./skills/productivity/README.md) and [skills/routers](./skills/routers/README.md), included in the `chrisbull-skills` plugin.

**User-invoked** (you type the name):

- **[crawl4ai-setup](./skills/engineering/crawl4ai-setup/SKILL.md)**: Run a local Crawl4AI Docker server and connect it to Claude Code over MCP.

**Model-invoked** (the agent reaches for them on its own):

- **[agent-harness-tuner](./skills/engineering/agent-harness-tuner/SKILL.md)**: Tune an agent's role card and skills against its eval suite, then validate once on a held-out set.
- **[continuous-learning](./skills/engineering/continuous-learning/SKILL.md)**: Propose verified lessons and save them through the managed repository on request.
- **[darkmatter-ui](./skills/engineering/darkmatter-ui/SKILL.md)**: Preview, install and upgrade private React controls and editable shadcn blocks without losing local edits.
- **[pixel-audit](./skills/engineering/pixel-audit/SKILL.md)**: Check rendered pages and states after every HTML, CSS, React frontend or UI component change and guard against regressions.
- **[skill-finder](./skills/engineering/skill-finder/SKILL.md)**: Find skills on request, check installed guides first and verify public sources before an approved Skillshare install.
- **[one-at-a-time-questions](./skills/productivity/one-at-a-time-questions/SKILL.md)**: Ask several questions one by one with lettered options and a recommended pick, then recap.
- **[prompt-rewriter](./skills/productivity/prompt-rewriter/SKILL.md)**: Rewrite a prompt the way a prompt engineer and an expert in its field would, without inventing facts.
- **[design-router](./skills/routers/design-router/SKILL.md)**: Fallback directory for UI, motion, color, type, branding and diagrams.
- **[engineering-router](./skills/routers/engineering-router/SKILL.md)**: Fallback directory for planning, debugging, review, architecture, Git and agent workflows.
- **[mobile-router](./skills/routers/mobile-router/SKILL.md)**: Fallback directory for iOS, Swift, Expo, React Native and native interactions.
- **[research-router](./skills/routers/research-router/SKILL.md)**: Fallback directory for web, market and video research, scraping and forecasting.
- **[web-stack-router](./skills/routers/web-stack-router/SKILL.md)**: Fallback directory for TypeScript, React, APIs, databases, deployment, performance and security.
- **[writing-router](./skills/routers/writing-router/SKILL.md)**: Fallback directory for technical docs, articles, copy, posts, prompts and notes.

### Plugins

Standalone, so you can install or enable one without the rest (`/plugin install <plugin-name>@chrisbull`, after `/plugin marketplace add chrisbull/skills`).

- **[mega-pack](./plugins/mega-pack/README.md)**: The 24 domain guides plus 6 commands, 10 agents and 2 skills ported from Anthropic's feature-dev, frontend-design and claude-md-management plugins and from ECC, and 2 guards that are off by default. Most of ECC is [deferred](./docs/megapack-scope.md#deferred), and matching behaviour is not yet proven in a live session.
- **[projects-task-router](./plugins/projects-task-router/README.md)**: Reuse one worker per topic, keep Codex sessions on Codex and Claude sessions on Claude, and review each result.
- **[skill-suggest](./plugins/skill-suggest/README.md)**: Make hidden skills discoverable. A prompt hook checks each request against a tunable skill catalog, tells Claude to use the one that fits, or asks you to pick when several do.
- **[megapack-hooks](./plugins/megapack-hooks/README.md)**: Opt in to package manager hints at session start and unfinished Git operation warnings at turn end in Claude Code or Codex.

## Contributing

House rules for humans and agents live in [AGENTS.md](./AGENTS.md). Run `scripts/check.sh` before you open a PR.

## License

[MIT](./LICENSE). Take what's useful. Mega Pack also includes files from other projects under Apache-2.0 and MIT, listed in its [credits](./plugins/mega-pack/CREDITS.md).
