# Repo rules

This repo holds my agent skills and ships them as Claude Code plugins under `plugins/`. My own skills are part of MegaPack.

## Where development happens
- Do all development locally on your own `task/<short-name>` branch from `main`. Before editing, create a dedicated git worktree at `.worktrees/<topic>` inside this repo. Never edit the main checkout.
- Edit the plugin source under `plugins/`, never an installed copy. [Run dev locally](./README.md#run-dev-locally) to preview a plugin from the worktree without installing it.

## Coding agent memory

If MemPalace is available, search wing `skills`, room `decisions` before answering about past work. Save lasting decisions and lessons there, not in repo memory files. Keep secrets and private machine details out of both.

## Branches

This repo has one long-lived branch, `main`. There is no `dev`.

- If the entire diff from `main` is Markdown documentation, use only the global documentation checks. Changes to skill, command or prompt behavior are functional, even in `.md` files.
- Otherwise use the [focused checks](#focused-checks) below, including for mixed changes.
- When the applicable checks pass, merge into `main` and push `main`. Never force-push.
- Remove the worktree and its branch once the work is merged or dropped.

## Focused checks

- From the diff, select only the cases or files covering the change and affected callers. Prove behavior changes red then green. Run a full suite only when explicitly requested, never as a fallback. If no test matches, smoke-test the changed path directly or check it manually and report the coverage gap.
- Run `scripts/check.sh` for changes to plugin structure, manifests, marketplace, skill state, invocation metadata, agents, commands, README indexes or the validator itself. It checks packaging, not behavior. Validate the affected plugin too, for example `claude plugin validate --strict plugins/megapack`. For a routing change, also check a sample request and a nearby non-match.
- Examples from the repo root (choose what applies, not a checklist):
  - Script: `node --test --test-name-pattern='a plugin missing from the marketplace' scripts/repo-scripts.test.js`
  - MegaPack manifest: `node --test --test-name-pattern='the manifest lists' plugins/megapack/tests/packaging.test.js`
  - Runtime: `(cd plugins/megapack/runtime && python3 -B -m unittest test_task_brief.TaskBrief.test_exact_id_preserves_nested_steps_not_siblings)`

## Standalone plugins

Everything ships as a plugin under `plugins/<plugin-name>/`, so each one can be installed or enabled (for example in a Claude Project) without the others. There is no plugin at the repo root, and no root `skills/` folder.

- Layout: `.claude-plugin/plugin.json`, a `README.md`, `agents/<agent-name>.md` for subagents, `commands/<command-name>.md` for slash commands, `hooks/` (`hooks.json` and its scripts), `mcp/` for a bundled MCP server (registered inline in the manifest's `mcpServers`, not in a `.mcp.json`), and skills. A plugin with one skill keeps it at the plugin root (`SKILL.md`, `agents/openai.yaml`, manifest `"skills": ["./"]`), with the skill name matching the plugin folder. A plugin with several skills uses `skills/<skill-name>/SKILL.md`; MegaPack's guides are the one exception (below). Each skill is a folder with a `SKILL.md` and an `agents/openai.yaml`.
- The manifest's `name` matches the folder. Its `skills` and `agents` arrays list every enabled skill folder and agent file in the plugin.
- Add the plugin to `.claude-plugin/marketplace.json` with `source: "./plugins/<plugin-name>"`, and list it under **Plugins** in the top-level `README.md`, linked to its `README.md`.
- Each plugin keeps its own `version`; bump it when it changes behaviour.

**`plugins/megapack/`** follows the rules above, plus these:

- **Layout exception:** the 24 guides stay flat at `megapack-*/`, not in `skills/<skill-name>/`. Their relative links and the runtime depend on that path. Keeping guides outside `skills/` also lets the manifest disable them individually. Don't move them. Only these flat guide folders use the short domain as their frontmatter and eval name: `megapack-build/` exposes `/megapack:build`. Keep these names unique across skills and commands. Standalone skills go in `skills/<skill-name>/`. Community integrations extend the current owner in place. All of them are listed in its `README.md`, not the top-level one.
- **Skills in `skills/` have no off switch of their own.** Claude Code loads that whole folder, so `skill-state.sh` refuses them. To stop one loading, remove it, or move it out to `plugins/megapack/<skill-name>/`, list it there in the manifest, then disable it.
- **Commands** are `commands/<command-name>.md` with a `description`, listed in the manifest's `commands` array. A command that starts agents or changes code is user-invoked (`disable-model-invocation: true`). Name agents in full, such as `megapack:code-reviewer`.
- **Copied files** come from Git at a pinned commit, never from a synced or installed copy, which may have been altered. List each one in `CREDITS.md` with its source, licence and whether it changed, and put a `Changed from <repo>@<commit> (<licence>)` comment in each changed file. Record each copied file's upstream Git blob ID in `tests/upstream-blobs.json`; a test uses it to check the "changed" column.
- **Guards** in `hooks/` stay off unless `MEGAPACK_GUARDS` is set, and print nothing when they allow a call.
- What is covered and what is deferred is in [docs/megapack-scope.md](./docs/megapack-scope.md#deferred). Don't add a deferred item without a decision to do so.

## Integrating a community skill

Read the [integration playbook](./docs/community-skill-integration.md) before importing or updating community material. Improve the existing owner for each capability, not the number of skills. Prove the improvement and check for competing triggers without relying on the original. If no owner fits, defer that part until a new standalone skill is explicitly approved. An explicit request for a distinct standalone skill is that approval. Do not use the creation checklist as the default import path.

## Creating a standalone skill

1. Put a new skill in MegaPack, at `plugins/megapack/skills/<skill-name>/SKILL.md`, unless it belongs to another plugin. The folder name must match the `name` in the frontmatter.
2. Add `agents/openai.yaml` beside it with `interface.display_name` and `interface.short_description`.
3. Add the skill path to the `skills` array in that plugin's `.claude-plugin/plugin.json`, and list it in the plugin's `README.md`, with the name linked to its `SKILL.md`.
4. For MegaPack, record where the skill came from in `CREDITS.md`: a table row for each copied file, or the "Own work" line. Add my own skills to `OWN_SKILLS` in `tests/packaging.test.js`.
5. Select [focused checks](#focused-checks) for the skill and any scripts changed with it.
6. **Make it routable.** A skill that is not in the router is invisible to `megapack:router`. Add it to the category list the router uses for its domain (the `collections` maps, or the router's own table, whichever decides routing for that domain) and add a routing check: the router must return the new skill for a sample request. If no existing category fits, create one and add it to the README. Never finish a skill with it missing from routing.
7. Run the selected checks, the routing check and `scripts/check.sh`. All must pass before committing.

## Disabling a skill

To keep a skill in the repo and its README but stop it loading, disable it. For example, to disable the mobile guide:

```bash
scripts/skill-state.sh disable mobile   # reverse with: scripts/skill-state.sh enable mobile
scripts/skill-state.sh list             # every skill with its state
```

- For a guide pass `mobile` or `megapack:mobile`. Disabling adds the folder name (`megapack-mobile`) to `.skillignore` and removes its path from the owning plugin's `.claude-plugin/plugin.json`. Enabling reverses both changes. The script refuses skills under `skills/` because Claude Code always scans that folder.
- Move the README entry under **Disabled** by hand, or back to its invocation group on enable. Follow [versioning](#versioning) and run the [focused checks](#focused-checks), including `scripts/check.sh` to catch mismatches between `.skillignore` and the manifest.
- The script changes only the checkout. After release, [update the plugin](#local-install) and verify the skill's presence or absence in a fresh session.

## Invocation

Every skill is one of two kinds. Keep the two harness settings in sync.

- **Model-invoked** (default): the model or the user can fire it. The `description` is written for the model, with trigger phrasing ("Use when...").
- **User-invoked**: only the user can fire it, by typing its name. Set `disable-model-invocation: true` in the `SKILL.md` frontmatter and `policy.allow_implicit_invocation: false` in `agents/openai.yaml`. The `description` is a one-line human summary.

READMEs group skills under **User-invoked** and **Model-invoked**.

When one skill depends on another, write an explicit instruction to call the Skill tool with the named skill. A user-invoked skill can't be called that way; tell the user to run it instead.

## Versioning

`version` in each plugin's `.claude-plugin/plugin.json` follows semver. Bump it when a shipped skill is added, removed, enabled, disabled or changes behaviour. Record user-visible MegaPack changes in its [changelog](./plugins/megapack/CHANGELOG.md).

## Local install

Use the [Claude Code marketplace](./README.md#install-in-30-seconds), not Skillshare or manual symlinks. Skillshare is only for separately managed third-party skills.

A merge does not update installed plugins. After release, update each installation (for example `claude plugin update megapack@chrisbull`), check the version with `claude plugin list --json`, then restart Claude Code and check the actual skill list. For a default macOS MegaPack install, run [`node scripts/check-installed.js`](./docs/megapack-coverage-plan.md#check-the-installed-files) from the committed release checkout to compare files. For repo-only work, report installed verification as pending.
