# skill-suggest

**Make hidden skills discoverable again.** With hundreds of skills installed, most are kept out of Claude's skill listing to keep it small, so Claude never reaches for them. skill-suggest keeps a hand-tunable catalog of rich skill descriptions and checks every prompt against it:

- **One clear match:** Claude is told to use that skill.
- **Several close matches:** Claude asks you which to use, with a multiple-choice question (or none).
- **No match:** nothing happens.

You see a one-line `💡 skill-suggest: <names>` note whenever it suggests something.

## Requirements

Python 3.11 or newer (for `tomllib`). macOS ships 3.9: install one with `brew install python`. The hook finds it on its own; without one it stays silent.

## How it works

```
 prompt ──▶ UserPromptSubmit hook ──▶ BM25 over index.json ──▶ none · single · choice
                                         ▲                         │
          catalog/*.toml ──build_index───┘                         └─▶ (choice) optional Haiku filter
```

- **Catalog:** `~/.config/skill-catalog/catalog/*.toml` (override with `SKILL_CATALOG_DIR`), one `[[skill]]` table per skill, with `summary`, `triggers`, `use_when`, `examples`, `not_for` and `tags`. It is your data, in its own local git repo, not in this plugin.
- **Index:** `scripts/build_index.py` compiles the catalog into `index.json` with precomputed BM25 weights. Field weights: triggers ×3, name ×2.5, examples ×2, use_when ×2, summary ×1.5, tags ×1. `not_for` lowers the score. The hook rebuilds the index by itself when a catalog file or `config.toml` changes.
- **Hook:** `scripts/suggest.py` scores the prompt and turns the best scores into a decision with three thresholds (`low`, `high`, `gap`). When several skills fit and `ANTHROPIC_API_KEY` is set, it asks Claude Haiku which of them really fit (2.5 s timeout). On any error it keeps them all. It finishes in about 25 ms without the Haiku call.
- **Log:** every scored prompt goes to `log.jsonl` in the catalog folder, which feeds the tuning report.

The hook skips prompts that start with `/` or `!`, prompts under 4 words, and plain confirmations ("yes", "ok, go ahead", "2").

## Set it up

```text
/plugin marketplace add chrisbull/skills
/plugin install skill-suggest@chrisbull
```

Then build the catalog with `/skill-suggest:skill-catalog-build`, which runs `scripts/generate.py` over your installed skills.

## Skills

**User-invoked** (you type the name):

- **[skill-catalog-build](./skills/skill-catalog-build/SKILL.md)**: Generate or refresh the catalog from the installed skills. Locked entries are kept.
- **[skill-catalog-tune](./skills/skill-catalog-tune/SKILL.md)**: Report on suggestions, test prompts, fix catalog entries and move the thresholds.

## Tune it

```bash
python3 -I scripts/tune.py                     # most / never suggested skills, near-tie choices
python3 -I scripts/tune.py --test "make this React page faster"   # ranked top 8 and the decision
python3 -I scripts/tune.py --history           # replay every prompt you typed in past sessions
```

Thresholds go in `~/.config/skill-catalog/config.toml`:

```toml
[suggest]
low = 0.45
high = 0.62
gap = 0.15
max_candidates = 4
norm_k = 6.0
```

## Turn it off

- Everywhere: `SKILL_SUGGEST=off` in the environment.
- In one project: create a `.skill-suggest-off` file in its folder.

## Requirements

`python3` 3.11 or newer (for `tomllib`). The hook and scripts use the standard library only.
