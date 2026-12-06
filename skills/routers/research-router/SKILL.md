---
name: research-router
description: 'Use when the task is to find things out: web research, deep research with citations, market research, competitors, company intel, trends, Exa search, scraping or crawling sites, YouTube videos and transcripts, X/Twitter data, forecasting or "will X happen" predictions, reverse engineering an app or binary, or looking up external docs. Picks the right specialised research skill.'
---

# Research router

Routes web, market, trend and video research, scraping, forecasting and reverse engineering to one specialised skill.

## How to use

1. Pick the row that best fits the task. Prefer one skill; take a second only when the task clearly spans two jobs.
2. These member skills are hidden from the skill list, so the Skill tool can't load them. Read the chosen SKILL.md with the Read tool and follow it as if it were loaded; resolve relative references (references/, scripts/) against that skill's folder.
3. Paths containing `*` are globs. Resolve them with `ls -d <path> | sort -V | tail -1` and use the newest version. The user can also type `/ecc:<name>` (ecc paths) or `/oh-my-claudecode:<name>` (omc paths) to run those directly.
4. If no row fits, say so and carry on without a member skill.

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

Default for clean page content locally: crawl4ai-setup (sets up the server). For a scheduled collector: ecc:data-scraper-agent.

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
