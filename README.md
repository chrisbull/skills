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

Install [MegaPack](./plugins/megapack/README.md) through Claude Code.

```text
/plugin marketplace add chrisbull/skills
/plugin install megapack@chrisbull
```

Switching from the previous plugin ID? Install `megapack@chrisbull` first, then uninstall the previous local copy with `--keep-data`. For later updates use `claude plugin update megapack@chrisbull`, then restart Claude Code. Skills are namespaced, for example `/megapack:build` and `/megapack:crawl4ai-setup`. Do not link this repository into Skillshare.

To [verify the installed files](./docs/megapack-coverage-plan.md#check-the-installed-files) against the release checked out here, run `node scripts/check-installed.js` on macOS. This checks scripts and assets too, not just the version number. The optional [browser host checks](./docs/megapack-coverage-plan.md#browser-host-checks) exercise the installed examples with local dependencies.

## Why these exist

### 1. Your agent forgets everything it figured out

It spends forty minutes cracking a misleading error, then the next session hits the same wall.

**[continuous-learning](./plugins/megapack/skills/continuous-learning/SKILL.md)** proposes a verified lesson when a workaround is hard to rediscover. Ask to save it and the agent uses the managed skills repository, not a private copy in a harness folder.

### 2. Your agent guesses at things it doesn't know

Unfamiliar API, niche domain, obscure tool. The agent improvises and sounds confident doing it.

**[skill-finder](./plugins/megapack/skills/skill-finder/SKILL.md)** runs when you ask to find a skill. It checks installed guides first, verifies public sources and installs only an approved match through Skillshare. From [ckorhonen/claude-skills](https://github.com/ckorhonen/claude-skills) (MIT).

### 3. Your agent's prompts get tuned by vibes

You tweak the role card, it feels better, and you have no idea whether it is.

**[agent-harness-tuner](./plugins/megapack/skills/agent-harness-tuner/SKILL.md)** tunes an agent's role card and skills against its eval suite: reflect, edit, probe, compose. Then it checks the result once on a held-out set so the score means something. Follows Google Research's [Harness²](https://github.com/google-research/harness2).

### 4. Your agent can't read the web properly

Half the pages it fetches come back as boilerplate, cookie banners and nav menus.

**[crawl4ai-setup](./plugins/megapack/skills/crawl4ai-setup/SKILL.md)** stands up a local [Crawl4AI](https://github.com/unclecode/crawl4ai) Docker server and wires it into Claude Code over MCP, so pages come back as clean markdown. Run `/megapack:crawl4ai-setup --update` to move to the latest image.

### 5. Your agent throws the same effort at every task

Max effort on a rename. Low effort on a race condition. Either way you pay for it.

**[projects-task-router](./plugins/projects-task-router/README.md)** hands off eligible work before exploration. One worker per project and topic handles discovery, setup, changes, checks and, after review, authorized delivery. Codex sessions use Codex workers, including under Claude Code. Claude sessions use these five tiers:

```
                         ┌──────────────────────────┐
   your request  ──────▶ │  router: dispatch first  │ ──────▶  reviewed, verified result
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

[MegaPack](./plugins/megapack/README.md) is the primary set of domain guides. The Claude Code plugin includes commands, agents, the catalog, its suggestion hook, optional session hints and an MCP server. The [MegaPack README](./plugins/megapack/README.md#model-invoked) lists every guide and skill.

### Plugins

Standalone, so you can install or enable one without the rest (`/plugin install <plugin-name>@chrisbull`, after `/plugin marketplace add chrisbull/skills`).

- **[MegaPack](./plugins/megapack/README.md)**: 24 domain guides plus specialist skills, commands, agents and local tools. The skill suggestion hook defaults on; session hints default off.
- **[projects-task-router](./plugins/projects-task-router/README.md)**: Dispatch before exploration. Keep execution with one worker per project and topic on the starting engine, and review the evidence.

## Run dev locally

This repo ships plugins, not a web app. From the checkout root, validate MegaPack and preview it in one Claude Code session without installing it:

```sh
claude plugin validate --strict plugins/megapack
claude --plugin-dir "$PWD/plugins/megapack"
```

Check that `/megapack:router` appears in the skill list. For a local routing check without Claude Code, use the [Python examples](./plugins/megapack/OPERATIONS.md#try-it-without-installing).

## Contributing

For community skills, [improve an existing MegaPack skill](./docs/community-skill-integration.md) rather than adding a competing one. Follow [AGENTS.md](./AGENTS.md#focused-checks) for the checks that apply to your change.

## License

[MIT](./LICENSE). Take what's useful. MegaPack also includes files from other projects under Apache-2.0 and MIT, listed in its [credits](./plugins/megapack/CREDITS.md).
