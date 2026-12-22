---
name: writing-router
description: Fallback for writing if named by user, for an exact specialist gap, or without Mega Pack.
---

# Writing router

Mega Pack is primary when available. Use this directory only if the user names it, a specific gap needs an exact specialist, or Mega Pack is absent (including plugin-only installs). Otherwise stop here. Never route back to Mega Pack or repeat a handoff.

1. Match one row to the missing expertise. The defaults below are tie-breakers, not automatic steps. Keep the caller’s scope and required project workflows. For read-only QA, report findings only: no fixes, file writes, baseline updates or other side effects.
2. Never use excluded or disabled skills or plugins, even by file path. Respect explicit exclusions from the user, project and host. For a manual-only skill (`disable-model-invocation: true` or `allow_implicit_invocation: false`), tell the user how to invoke it; never load it yourself. A hidden file, cache path or table entry is not permission to bypass a restriction.
3. For an enabled, model-invocable match, call the Skill tool with its exact listed name (or use the host’s native equivalent). Only consult a trusted, eligible file as a reference with explicit permission for this target; verify the active install for `*`, not merely the newest cache. Resolve relative references from its directory. If eligibility is uncertain or no match is available, note the gap and continue within scope without it. Do not install or enable anything.

Follow project Context7 rules for current library and API docs. For a pixel audit or after each batch of HTML, CSS, React frontend or UI component changes, call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` or `chrisbull-skills:pixel-audit` as listed (Codex: `pixel-audit`). Include tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. If unavailable, inspect the affected render within scope and report evidence and gaps.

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

## Social & personal

Default for social posts and content calendars: ecc:content-engine. To adapt one piece across platforms: ecc:crosspost.

| Skill | Use when | Path |
|---|---|---|
| Content engine (`ecc:content-engine`) | Posts, threads, scripts, calendars for X, LinkedIn, YouTube | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/content-engine/SKILL.md` |
| Crosspost (`ecc:crosspost`) | Adapt content per platform: X, LinkedIn, Threads, Bluesky | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/crosspost/SKILL.md` |
| LinkedIn refresh (`linkedin-profile-refresh`) | Refresh a LinkedIn profile from a resume for a job search | `~/.config/skillshare/skills/linkedin-profile-refresh/SKILL.md` |

## Prompts & agent instructions

Default for writing or fixing a prompt: prompt-rewriter; prompt-master for tool-specific syntax and templates; ecc:prompt-optimizer for an advisory diagnosis without rewriting. For skills, AGENTS.md or CLAUDE.md: writing-for-agents.

| Skill | Use when | Path |
|---|---|---|
| Prompt rewriter (`prompt-rewriter`) | Rewrite a prompt as a prompt engineer and field expert would | `~/.config/skillshare/skills/_chrisbull/skills/productivity/prompt-rewriter/SKILL.md` |
| Prompt master (`prompt-master`) | Tool-specific prompt syntax and templates | `~/.config/skillshare/skills/prompt-master/SKILL.md` |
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
