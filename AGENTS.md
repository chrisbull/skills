# Repo rules

This repo holds my agent skills and ships them as a Claude Code plugin (`chrisbull-skills`), plus standalone plugins under `plugins/`.

## Branches

This repo has one long-lived branch, `main`. There is no `dev`.

- Work on a `task/<short-name>` branch in its own git worktree, branched from `main`.
- When checks pass (`scripts/check.sh`, plus `node --test` and the Python runtime tests for Mega Pack), merge into `main` and push `main`. Never force-push.
- Remove the worktree and its branch after merging.

## Layout

Skills live in bucket folders under `skills/`. Each skill is a folder with a `SKILL.md` and an `agents/openai.yaml`.

- `engineering/`: code and agent work
- `productivity/`: non-code workflow tools
- `routers/`: model-invocable fallback directories for specific specialist gaps, explicit requests or installs without Mega Pack
- `in-progress/`: drafts, not shipped in the plugin
- `deprecated/`: retired, not shipped in the plugin

Create a bucket folder (with its own `README.md`) the first time a skill goes in it.

## Standalone plugins

Work that needs more than skills (subagent definitions, hooks) ships as its own plugin under `plugins/<plugin-name>/`, so it can be installed or enabled (for example in a Claude Project) without the rest of `chrisbull-skills`.

- Layout: `.claude-plugin/plugin.json`, a `README.md`, `agents/<agent-name>.md` for subagents, `commands/<command-name>.md` for slash commands, `hooks/` (`hooks.json` and its scripts), `mcp/` for a bundled MCP server (registered inline in the manifest's `mcpServers`, not in a `.mcp.json`), and skills. A plugin with one skill keeps it at the plugin root (`SKILL.md`, `agents/openai.yaml`, manifest `"skills": ["./"]`), so its skill name matches the plugin folder and skillshare can link the whole plugin as one skill folder, which Claude Code loads as `<name>@skills-dir`. A plugin with several skills uses `skills/<skill-name>/SKILL.md`; Mega Pack's guides are the one exception (below). Each skill follows the same rules as above.
- The manifest's `name` matches the folder. Its `skills` and `agents` arrays list every skill folder and agent file in the plugin.
- Add the plugin to `.claude-plugin/marketplace.json` with `source: "./plugins/<plugin-name>"`, and list it under **Plugins** in the top-level `README.md`, linked to its `README.md`.
- Each plugin keeps its own `version`; bump it when it changes behaviour.

**`plugins/mega-pack/`** follows the rules above, plus these:

- **Layout exception:** the 24 guides stay flat at `megapack-*/`, not in `skills/<skill-name>/`. Their relative links, the runtime and Skillshare's link names depend on that path, and a guide outside `skills/` can be disabled. Don't move them. Skills taken from other projects go in `skills/<skill-name>/`. Both are listed in its `README.md`, not the top-level one.
- **Commands** are `commands/<command-name>.md` with a `description`, listed in the manifest's `commands` array. A command that starts agents or changes code is user-invoked (`disable-model-invocation: true`). Name agents in full, such as `mega-pack:code-reviewer`.
- **Copied files** come from Git at a pinned commit, never from a synced or installed copy, which may have been altered. List each one in `CREDITS.md` with its source, licence and whether it changed, and put a `Changed from <repo>@<commit> (<licence>)` comment in each changed file. Record each copied file's upstream Git blob ID in `tests/upstream-blobs.json`; a test uses it to check the "changed" column.
- **Guards** in `hooks/` stay off unless `MEGAPACK_GUARDS` is set, and print nothing when they allow a call.
- What is covered and what is deferred is in [docs/megapack-scope.md](./docs/megapack-scope.md#deferred). Don't add a deferred item without a decision to do so.
- After a change, also run `node --test plugins/mega-pack/tests/*.test.js`.

## Adding or changing a skill

1. Put the skill at `skills/<bucket>/<skill-name>/SKILL.md`. The folder name must match the `name` in the frontmatter.
2. Add `agents/openai.yaml` beside it with `interface.display_name` and `interface.short_description`.
3. For a shipped bucket (`engineering/`, `productivity/`, `routers/`), add the skill path to the `skills` array in `.claude-plugin/plugin.json`, and list it in both the bucket `README.md` and the top-level `README.md`, with the name linked to its `SKILL.md`.
4. Skills in `in-progress/` and `deprecated/` appear in neither the plugin manifest nor the top-level `README.md`.
5. Run `scripts/check.sh`. It must pass before committing. After changing a script in `scripts/`, also run `node --test scripts/*.test.js`.

## Disabling a skill

To keep a skill in the repo and its READMEs but stop it loading, disable it instead of moving it to `deprecated/`:

```bash
scripts/skill-state.sh disable <skill-name>   # or: enable <skill-name>
scripts/skill-state.sh list                   # every skill with its state
```

- The skill folder name goes in `.skillignore` at the repo root. skillshare reads that file: `skillshare sync` links the skill into no target, and `skillshare list` still shows it, marked disabled. It travels with the repo, so other machines pick it up on `skillshare pull`.
- The script also drops the skill from the manifest that ships it (and puts it back on enable), so plugin installs don't load it either. That is `.claude-plugin/plugin.json`, or `plugins/<plugin-name>/.claude-plugin/plugin.json` for a plugin's skill.
- It refuses a skill in a plugin's `skills/` folder, because Claude Code loads that whole folder whatever the manifest says.
- Move its README lines by hand. For a plugin's skill, that is the plugin's `README.md`. Otherwise: under `## Disabled` in the bucket `README.md`, and under `**Disabled**` in the top-level `README.md`, in the list section. `scripts/check.sh` fails until the READMEs, `plugin.json` and `.skillignore` agree.
- Disabling a shipped skill changes the plugin, so bump that plugin's `version`.
- This is for skills in this repo. Skills from other sources are turned off with `skillshare disable <name>` or a target `exclude` in skillshare's config.

## Invocation

Every skill is one of two kinds. Keep the two harness settings in sync.

- **Model-invoked** (default): the model or the user can fire it. The `description` is written for the model, with trigger phrasing ("Use when...").
- **User-invoked**: only the user can fire it, by typing its name. Set `disable-model-invocation: true` in the `SKILL.md` frontmatter and `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. The `description` is a one-line human summary.

READMEs group skills under **User-invoked** and **Model-invoked**.

When one skill depends on another, write an explicit instruction to call the Skill tool with the named skill. A user-invoked skill can't be called that way; tell the user to run it instead.

## Versioning

`version` in `.claude-plugin/plugin.json` follows semver. Bump it when a shipped skill is added, removed, or changes behaviour.

## Local install

Install through skillshare, which shares skills with the other Mac. This checkout lives on the Mac mini at `~/BullsOS/projects/skills`, and skillshare's source there holds `_chrisbull` as a symlink to it (`skillshare link ~/BullsOS/projects/skills --name _chrisbull --enable`), so uncommitted edits load in the next session without a commit. Its tracked-repo record in skillshare's `.metadata.json` makes other machines, such as the MacBook, clone `chrisbull/skills` instead (`skillshare pull`, then `skillshare install`); they pick up pushed changes with `skillshare update _chrisbull && skillshare sync`. Run `skillshare sync` after adding, removing, or renaming a skill. Don't write symlinks into `~/.claude/skills` or `~/.agents/skills` by hand, and don't use `npx skills`: skillshare treats both as unmanaged.
