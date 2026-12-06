---
name: writing-router
description: 'Use when writing or editing prose: docs, README, technical writing, RFC, ADR, blog post, article, newsletter, copy, headlines, CTAs, tone, brand voice, "sound less like AI", social posts, LinkedIn, X threads, crossposting, prompts and prompt templates, AGENTS.md/CLAUDE.md or skill files, Obsidian notes. Picks the right specialised writing skill.'
---

# Writing router

Routes docs, copy, articles, social posts, prompts, agent instructions and notes to one specialised skill.

## How to use

1. Pick the row that best fits the task. Prefer one skill; take a second only when the task clearly spans two jobs.
2. These member skills are hidden from the skill list, so the Skill tool can't load them. Read the chosen SKILL.md with the Read tool and follow it as if it were loaded; resolve relative references (references/, scripts/) against that skill's folder.
3. Paths containing `*` are globs. Resolve them with `ls -d <path> | sort -V | tail -1` and use the newest version. The user can also type `/ecc:<name>` (ecc paths) or `/oh-my-claudecode:<name>` (omc paths) to run those directly.
4. If no row fits, say so and carry on without a member skill.

## Technical docs

Default for docs, READMEs, RFCs, PR and commit text: omc:technical-writing. To review existing docs: writing-guidelines. For ADRs and doc drift: documentation-and-adrs.

| Skill | Use when | Path |
|---|---|---|
| Technical writing (`omc:technical-writing`) | Docs, RFCs, READMEs, PR descriptions, commit messages | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/technical-writing/SKILL.md` |
| Writing guidelines (`writing-guidelines`) | "Review my docs" against Vercel's writing guidelines | `~/.config/skillshare/skills/_vercel-agent-skills/skills/writing-guidelines/SKILL.md` |
| Docs and ADRs (`documentation-and-adrs`) | Record decisions; detect docs that drifted from code | `~/.config/skillshare/skills/_addyosmani/skills/documentation-and-adrs/SKILL.md` |
| Perfect docs (`perfect-docs`) | Structure a library's docs site: quick start, guides, reference | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/perfect-docs/SKILL.md` |
| Docs governance (`ecc:docs-governance`) | Read-only audit of doc roles, links and ADR indexes | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/docs-governance/SKILL.md` |
| Minimal prose (`omc:minimal-prose-discipline`) | Tighten replies and reports an agent writes to a human | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/minimal-prose-discipline/SKILL.md` |

## Articles & long form

Default for a finished article from examples or a brief: ecc:article-writing. Matt Pocock's three-step flow, in order: writing-fragments, writing-beats, writing-shape.

| Skill | Use when | Path |
|---|---|---|
| Article writing (`ecc:article-writing`) | Blog posts, guides, tutorials, newsletters in a given voice | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/article-writing/SKILL.md` |
| Fragments (`writing-fragments`) | Explore: mine raw fragments, no structure yet | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/writing-fragments/SKILL.md` |
| Beats (`writing-beats`) | Arrange raw material into a sequence of beats | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/writing-beats/SKILL.md` |
| Shape (`writing-shape`) | Shape material into an article paragraph by paragraph | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/writing-shape/SKILL.md` |

## Copy, voice & anti-slop

Default for headlines, CTAs and de-AI-ing prose: antislop-copywriting. For a reusable voice profile from real samples: ecc:brand-voice.

| Skill | Use when | Path |
|---|---|---|
| Antislop copy (`antislop-copywriting`) | Headlines, tone, CTAs; remove AI-sounding writing | `~/.config/skillshare/skills/_anti-slop/skills/antislop-copywriting/SKILL.md` |
| Brand voice (`ecc:brand-voice`) | Build a voice profile from real writing and reuse it | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/brand-voice/SKILL.md` |
| Antislop human (`antislop-human`) | Contrast, keyboard, focus and interaction states for humans | `~/.config/skillshare/skills/_anti-slop/skills/antislop-human/SKILL.md` |
| Unslop UI (`unslop`) | Turn AI-looking UI into a designed interface with character | `~/.config/skillshare/skills/unslop/SKILL.md` |
| AI slop cleaner (`omc:ai-slop-cleaner`) | Clean AI-generated code slop, deletion first, regression-safe | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/ai-slop-cleaner/SKILL.md` |

## Social & personal

Default for social posts and content calendars: ecc:content-engine. To adapt one piece across platforms: ecc:crosspost.

| Skill | Use when | Path |
|---|---|---|
| Content engine (`ecc:content-engine`) | Posts, threads, scripts, calendars for X, LinkedIn, YouTube | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/content-engine/SKILL.md` |
| Crosspost (`ecc:crosspost`) | Adapt content per platform: X, LinkedIn, Threads, Bluesky | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/crosspost/SKILL.md` |
| LinkedIn refresh (`linkedin-profile-refresh`) | Refresh a LinkedIn profile from a resume for a job search | `~/.config/skillshare/skills/linkedin-profile-refresh/SKILL.md` |

## Prompts & agent instructions

Default for writing or fixing a prompt: prompt-master; ecc:prompt-optimizer for an advisory diagnosis without rewriting. For skills, AGENTS.md or CLAUDE.md: writing-for-agents.

| Skill | Use when | Path |
|---|---|---|
| Prompt master (`prompt-master`) | User explicitly asks to write, fix or improve a prompt | `~/.config/skillshare/skills/prompt-master/SKILL.md` |
| Prompt optimizer (`ecc:prompt-optimizer`) | Diagnose a draft prompt and suggest an optimized version | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/prompt-optimizer/SKILL.md` |
| Writing for agents (`writing-for-agents`) | Creating or editing skills, AGENTS.md or CLAUDE.md | `~/.config/skillshare/skills/_mattpocock/skills/productivity/writing-for-agents/SKILL.md` |
| Prompt lookup (`prompt-lookup`) | Search prompts.chat for prompt templates | `~/.config/skillshare/skills/_prompts-chat/plugins/claude/prompts.chat/skills/prompt-lookup/SKILL.md` |
| Skill lookup (`skill-lookup`) | Search and install skills from the prompts.chat registry | `~/.config/skillshare/skills/_prompts-chat/plugins/claude/prompts.chat/skills/skill-lookup/SKILL.md` |
| Chief of staff (`chief-of-staff`) | Delegate to subagents and keep a dated wiki of lessons | `~/.config/skillshare/skills/_mattpocock/skills/in-progress/chief-of-staff/SKILL.md` |

## Notes (Obsidian)

| Skill | Use when | Path |
|---|---|---|
| Obsidian markdown (`obsidian-markdown`) | Wikilinks, embeds, callouts, properties in Obsidian notes | `~/.config/skillshare/skills/obsidian-markdown/SKILL.md` |
| Obsidian bases (`obsidian-bases`) | Creating or editing Obsidian .base files | `~/.config/skillshare/skills/obsidian-bases/SKILL.md` |
