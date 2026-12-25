---
name: skill-catalog-tune
description: Tune skill-suggest. See which skills it suggests, test prompts against the catalog, fix entries and move the thresholds.
disable-model-invocation: true
---

# Tune skill-suggest

skill-suggest's prompt hook scores each prompt against the catalog in `~/.config/skill-catalog/` (or `$SKILL_CATALOG_DIR`). This skill is the tuning loop: measure, edit, test again.

The scripts are in `${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/`. If that variable is empty, use the `skill-suggest/scripts/` folder two levels above this `SKILL.md`. Run them with `python3 -I`.

## 1. Read the report

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/tune.py"            # last 30 days
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/tune.py" --days 7
```

It reads `log.jsonl` and shows:

- **(a) most suggested skills**, split into single and choice. A skill suggested far too often has triggers that are too broad.
- **(b) skills never suggested** in the window. Either nobody needed them, or their triggers miss the words people actually type.
- **(c) choice prompts with near-tie scores.** These prompts made the user pick between two close skills. Sharpen one entry's triggers, or add a `not_for` to the other.

## 2. Test prompts

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/tune.py" --test "why does this component re-render so much" "squash my last commits"
```

For each prompt it prints the top 8 entries with their normalized score (0-1), raw BM25 score and matched terms, and then the decision: `skip`, `none`, `single` or `choice`. Nothing is logged. Add `--haiku` to also run the Haiku filter on a choice (needs `ANTHROPIC_API_KEY`).

## 2b. Replay your past prompts

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/tune.py" --history            # every prompt you typed, all sessions
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/tune.py" --history --days 14 --show all
```

Reads only your own prompts from `~/.claude/projects/**/*.jsonl` (no subagents, tool output or injected text), runs each through the matcher without logging, and prints how often it would suggest, the most suggested skills, and each prompt with its suggestion. Use it after every catalog or threshold change: a good catalog suggests on a small share of prompts, and the suggestions read as obviously right.

Matched terms are stemmed (`rendering` shows as `render`, `make` as `mak`). A term like `land_pag` is a bigram from a trigger phrase ("landing page"), and a bigram match counts extra.

## 3. Fix an entry

Entries live in `catalog/*.toml`, one `[[skill]]` table each. What each field does for matching:

| Field | Weight | Use it for |
|---|---|---|
| `triggers` | 3 | Words and short phrases a user would type. Multi-word phrases also match as bigrams. |
| `name` | 2.5 | Short label. Also shown to the user. |
| `examples` | 2 | 2-4 realistic prompts. |
| `use_when` | 2 | Concrete situations. Haiku also reads these. |
| `summary` | 1.5 | One line, 120 characters at most. Shown to Claude and the user. |
| `tags` | 1 | Domain words. |
| `not_for` | penalty | A prompt that contains most of a `not_for` phrase scores lower for this entry. Words the entry also claims elsewhere are ignored. |

After you hand-edit an entry, set `locked = true` on it. The generator (`skill-catalog-build`) then keeps your version instead of regenerating it.

The index rebuilds by itself the next time the hook runs. To see validation warnings (missing fields, duplicate ids, bad `invoke_type`), run:

```bash
python3 -I "${CLAUDE_PLUGIN_ROOT}/skill-suggest/scripts/build_index.py"
```

The catalog folder is its own git repo. Commit your edits there, so a bad change is easy to undo.

## 4. Move the thresholds

Put overrides in `config.toml` in the catalog folder. Defaults are at the top of `skill-suggest/scripts/suggest.py`.

```toml
[suggest]
low = 0.45            # skills below this score are ignored
high = 0.62           # a top skill at or above this, and `gap` clear of the next one, is a single suggestion
gap = 0.15
max_candidates = 4    # pool for a choice; Claude shows at most 3 plus "None"
norm_k = 6.0          # score = raw / (raw + norm_k)
```

- Too many suggestions on prompts that need none: raise `low`.
- Too many choice questions where one skill was obvious: lower `high` or `gap`.
- Wrong single picks: raise `high` or `gap`.

Re-run step 2 on a handful of real prompts after each change.

## Turn it off

`SKILL_SUGGEST=off` in the environment turns the hook off everywhere. A `.skill-suggest-off` file in a project folder turns it off for that project.
