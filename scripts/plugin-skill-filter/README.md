# plugin-skill-filter

Hides most skills and commands of the `ecc` and `oh-my-claudecode` plugins from the model's skill listing, while keeping both plugins enabled.

## Why

These plugins ship hundreds of skills, and every one costs context in each session. Claude Code has no per-skill switch for plugin skills: `skillOverrides` and `permissions.deny` don't remove them from the listing. The frontmatter key `disable-model-invocation: true` does. It removes a skill or command from the model's context, and you can still run it by typing `/ecc:<name>` or `/oh-my-claudecode:<name>`.

## How it works

`filter.sh` reads `keep.json` and `~/.claude/plugins/installed_plugins.json`, then edits only the active install of each plugin in `~/.claude/plugins/cache`. Every `skills/*/SKILL.md` and `commands/*.md` that isn't on the keep list gets two lines at the top of its frontmatter:

```yaml
disable-model-invocation: true
# hidden-by: plugin-skill-filter
```

A file that already sets `disable-model-invocation` itself is left alone. A file with no frontmatter gets one. After a run, each install folder holds `.plugin-skill-filter.stamp`, a hash of `keep.json` and the script. While the hash matches, later runs do nothing.

A plugin update replaces the cache folder, and the stamp goes with it. A skillshare-managed SessionStart hook (`plugin-skill-filter` in `~/.config/skillshare/config.yaml`, for `startup|clear|compact`) runs `filter.sh --quiet` at the start of each session, so the filter comes back on its own. The change shows up from the next session on.

## Keep or unhide a skill

Add its folder name to `keep_skills` (or a command's file name, without `.md`, to `keep_commands`) in `keep.json`. The next run removes our two lines from it. With `keep_commands_matching_skills: true`, a command whose name matches a kept skill is kept too. To run it now:

```bash
bash scripts/plugin-skill-filter/filter.sh
```

## Options

- `--dry-run`: list what would change, write nothing.
- `--restore`: remove every line this script added, in all active installs, and delete the stamps. The next normal run, or the next session, hides them again. To stop it for good, disable the hook: `skillshare hooks disable plugin-skill-filter -g --sync`.
- `--quiet`: print nothing and always exit 0 (used by the hook).
