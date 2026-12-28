---
name: skill-catalog-build
description: Generate or refresh the skill-suggest catalog from the installed skills. Entries you locked are kept.
disable-model-invocation: true
---

# Build the skill catalog

skill-suggest suggests skills from a catalog of rich descriptions in `~/.config/skill-catalog/catalog/*.toml` (or `$SKILL_CATALOG_DIR`), one file per source: `skillshare.toml`, `omc.toml`, `plugins.toml` and optionally `builtin.toml`. The generator reads the installed skills and writes those files.

The scripts are in `${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/`. If that variable is empty, use the `skill-suggest/scripts/` folder two levels above this `SKILL.md`.

## Run it

**Before building**, tell the user that drafting catalog entries sends installed skill descriptions and excerpts to Haiku through the Claude Code CLI (`claude -p --model haiku`) and may incur charges. Run the build only with explicit authorization for that sharing and cost. For a local preview without model calls or writes, use `--dry-run`.

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/generate.py"
```

New and changed skills are drafted in batches, several skills per call.

Flags:

- `--only <source>`: regenerate one source: `skillshare`, `omc`, `plugins` or `plugin:<name>`.
- `--force`: redraft every unlocked entry, even when its skill file hasn't changed (`source_hash` matches).
- `--dry-run`: print the work list and counts, and write nothing.
- `--limit N`: draft at most N skills this run, to try it out on a few first.
- `--jobs N`: parallel Haiku calls (default 6).

## What it keeps

- An entry with `locked = true` is left exactly as written, even if its skill is no longer installed. Lock every entry you've tuned by hand (see `skill-catalog-tune`).
- An unlocked entry whose skill file is unchanged keeps its description fields, so small hand edits survive. Only mechanical fields such as `visible` and `invoke` are refreshed. `--force` redrafts it.
- An unlocked entry whose skill is gone is dropped.

## After a run

1. Review the diff in the catalog repo: `git -C ~/.config/skill-catalog diff`.
2. Commit what you want to keep: `git -C ~/.config/skill-catalog commit -am "Refresh catalog"`.
3. Check the entries are valid: `python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/build_index.py"`. It prints a warning for each bad entry. The hook also rebuilds `index.json` by itself when a catalog file changes.
4. Try a few prompts: `python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/tune.py" --test "<prompt>"`.
