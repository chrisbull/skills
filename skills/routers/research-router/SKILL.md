---
name: research-router
description: Use when requested by name, for a research specialist gap, or for research without Mega Pack.
---

# Research router

Mega Pack is primary when available. Use this directory only if the user names it, a specific gap needs an exact specialist, or Mega Pack is absent (including plugin-only installs). Otherwise stop here. Never route back to Mega Pack or repeat a handoff.

1. Match one row to the missing expertise. The defaults below are tie-breakers, not automatic steps. Keep the caller’s scope and required project workflows. For read-only QA, report findings only: no fixes, file writes, baseline updates or other side effects.
2. Never use excluded or disabled skills or plugins, even by file path. Respect explicit exclusions from the user, project and host. For a manual-only skill (`disable-model-invocation: true` or `allow_implicit_invocation: false`), tell the user how to invoke it; never load it yourself. A hidden file, cache path or table entry is not permission to bypass a restriction.
3. For an enabled, model-invocable match, call the Skill tool with its exact listed name (or use the host’s native equivalent). Only consult a trusted, eligible file as a reference with explicit permission for this target; verify the active install for `*`, not merely the newest cache. Resolve relative references from its directory. If eligibility is uncertain or no match is available, note the gap and continue within scope without it. Do not install or enable anything.

Follow project Context7 rules for current library and API docs. For a pixel audit or after each batch of HTML, CSS, React frontend or UI component changes, call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` or `chrisbull-skills:pixel-audit` as listed (Codex: `pixel-audit`). Include tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. If unavailable, inspect the affected render within scope and report evidence and gaps.

## General & deep research

Default for a cited multi-source report: ecc:deep-research. For a question answered from primary sources and saved in the repo: research. For a quick sourced answer: omc:research.

| Skill | Use when | Path |
|---|---|---|
| Deep research (`ecc:deep-research`) | Cited report from many web sources | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/deep-research/SKILL.md` |
| Research to file (`research`) | Investigate against primary sources; save findings as Markdown | `~/.config/skillshare/skills/_mattpocock/skills/engineering/research/SKILL.md` |
| Quick research (`omc:research`) | Grounded, sourced answer to one open question | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/research/SKILL.md` |
| Research ops (`ecc:research-ops`) | Current facts, comparisons or a recommendation from public evidence | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/research-ops/SKILL.md` |
| External context (`omc:external-context`) | Parallel web and documentation lookups | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/external-context/SKILL.md` |
| Exa search (`ecc:exa-search`) | Neural web, code, company or people search via Exa MCP | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/exa-search/SKILL.md` |
| Autoresearch (`omc:autoresearch`) | Stateful improvement loop with a strict evaluator and time cap | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/autoresearch/SKILL.md` |

## Market, competitors & trends

Default for market sizing or due diligence: ecc:market-research. To define the competitor set first: ecc:competitive-platform-analysis.

| Skill | Use when | Path |
|---|---|---|
| Market research (`ecc:market-research`) | Market sizing, competitive analysis, investor due diligence | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/market-research/SKILL.md` |
| Competitor set (`ecc:competitive-platform-analysis`) | Identify and score-filter competitors before benchmarking | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/competitive-platform-analysis/SKILL.md` |
| Trend researcher (`trend-researcher`) | Current UI/UX trends from Dribbble and design communities | `~/.config/skillshare/skills/trend-researcher/SKILL.md` |

## Scraping & social data

For a scheduled collector: ecc:data-scraper-agent. `crawl4ai-setup` is manual-only, not a page fetcher. For requested setup, point the user to `/chrisbull-skills:crawl4ai-setup` or their listed equivalent; do not load its file.

| Skill | Use when | Path |
|---|---|---|
| Crawl4AI setup (`crawl4ai-setup`) | Run a local Crawl4AI server and wire it into Claude Code | `~/.config/skillshare/skills/_chrisbull/skills/engineering/crawl4ai-setup/SKILL.md` |
| Data scraper agent (`ecc:data-scraper-agent`) | Build an automated, scheduled collector for a public source | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/data-scraper-agent/SKILL.md` |
| X/Twitter (`x-twitter-scraper`) | Tweet search, user lookup, followers, monitoring via Xquik | `~/.config/skillshare/skills/x-twitter-scraper/SKILL.md` |

## Video

Default when only a transcript is needed: youtube-transcript. For anything else on YouTube: youtube-full.

| Skill | Use when | Path |
|---|---|---|
| YouTube transcript (`youtube-transcript`) | Fetch, summarize or quote a YouTube video's transcript | `~/.config/skillshare/skills/YouTube/youtube-transcript/SKILL.md` |
| YouTube full (`youtube-full`) | Videos, channels, playlists, creators, search on YouTube | `~/.config/skillshare/skills/YouTube/youtube-full/SKILL.md` |

## Forecasting & reverse engineering

Default for a future question: soft-predict-future; hard-predict-future for high-stakes questions needing deep quantitative scenarios.

| Skill | Use when | Path |
|---|---|---|
| Soft predict (`soft-predict-future`) | "Will X happen?", forecasts, odds, scenario analysis | `~/.config/skillshare/skills/soft-predict-future/SKILL.md` |
| Hard predict (`hard-predict-future`) | High-stakes forecast with quantitative analysis and precedents | `~/.config/skillshare/skills/hard-predict-future/SKILL.md` |
| Reverse engineer (`reverse-engineer-anything`) | Reverse engineer native, Electron, firmware or browser targets | `~/.config/skillshare/skills/reverse-engineer-anything/SKILL.md` |
