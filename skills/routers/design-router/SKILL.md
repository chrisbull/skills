---
name: design-router
description: Use when requested by name, for a design specialist gap, or for design without Mega Pack.
---

# Design router

Mega Pack is primary when available. Use this directory only if the user names it, a specific gap needs an exact specialist, or Mega Pack is absent (including plugin-only installs). Otherwise stop here. Never route back to Mega Pack or repeat a handoff.

1. Match one row to the missing expertise. The defaults below are tie-breakers, not automatic steps. Keep the caller’s scope and required project workflows. For read-only QA, report findings only: no fixes, file writes, baseline updates or other side effects.
2. Never use excluded or disabled skills or plugins, even by file path. Respect explicit exclusions from the user, project and host. For a manual-only skill (`disable-model-invocation: true` or `allow_implicit_invocation: false`), tell the user how to invoke it; never load it yourself. A hidden file, cache path or table entry is not permission to bypass a restriction.
3. For an enabled, model-invocable match, call the Skill tool with its exact listed name (or use the host’s native equivalent). Only consult a trusted, eligible file as a reference with explicit permission for this target; verify the active install for `*`, not merely the newest cache. Resolve relative references from its directory. If eligibility is uncertain or no match is available, note the gap and continue within scope without it. Do not install or enable anything.

Follow project Context7 rules for current library and API docs. For a pixel audit or after each batch of HTML, CSS, React frontend or UI component changes, call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` or `chrisbull-skills:pixel-audit` as listed (Codex: `pixel-audit`). Include tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. If unavailable, inspect the affected render within scope and report evidence and gaps.

## Direction & taste

Default for a new page or site: hallmark. For a full company website: taste-skill. For a guided process from scratch: design-wizard.

| Skill | Use when | Path |
|---|---|---|
| Hallmark (`hallmark`) | Building a new website or page that should look designed, not generated | `~/.config/skillshare/skills/hallmark/SKILL.md` |
| Taste (`taste-skill`) | Building a professional company website with one coherent visual system | `~/.config/skillshare/skills/taste-skill/SKILL.md` |
| Frontend design (`frontend-design:frontend-design`) | Distinctive production frontend from a brief; plugin skill | Skill tool: `frontend-design:frontend-design` |
| Design direction (`ecc:frontend-design-direction`) | Setting a strong visual direction for dashboards, apps or components | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/frontend-design-direction/SKILL.md` |
| Design wizard (`design-wizard`) | Guided discovery, aesthetic choice and build for a new frontend | `~/.config/skillshare/skills/design-wizard/SKILL.md` |
| UI/UX Pro Max (`ui-ux-pro-max`) | Picking styles, palettes and patterns from a large design database | `~/.config/skillshare/skills/ui-ux-pro-max/SKILL.md` |
| Minimalist (`minimalist-skill`) | Only when asked by name: warm monochrome editorial product UI | `~/.config/skillshare/skills/minimalist-skill/SKILL.md` |
| Emil design eng (`emil-design-eng`) | Design-engineering judgment on polish, components and animation choices | `~/.config/skillshare/skills/_emilkowalski-skills/skills/emil-design-eng/SKILL.md` |
| Prototype variants (`prototype`) | Build several different versions of a UI piece behind a picker | `~/.config/skillshare/skills/_emilkowalski-skills/skills/prototype/SKILL.md` |
| Learn taste (`learn-taste`) | Turn this session's design corrections into lasting rules | `~/.config/skillshare/skills/_emilkowalski-skills/skills/learn-taste/SKILL.md` |
| Ask Emil (`ask-emil`) | Unsure which Emil Kowalski skill fits; his own router | `~/.config/skillshare/skills/_emilkowalski-skills/skills/ask-emil/SKILL.md` |
| Inspiration analyzer (`inspiration-analyzer`) | Extract colors, type and layout patterns from reference websites | `~/.config/skillshare/skills/inspiration-analyzer/SKILL.md` |
| Moodboard (`moodboard-creator`) | Assemble collected inspiration into a moodboard and refine it | `~/.config/skillshare/skills/moodboard-creator/SKILL.md` |
| Onboarding UX (`onboarding-ux`) | Onboarding flows, empty states, tooltips, feature tours | `~/.config/skillshare/skills/onboarding-ux/SKILL.md` |

## Visual polish, review & anti-slop

Default for "make it look better" on existing UI: ecc:make-interfaces-feel-better. For AI-looking UI that needs a rethink: antislop-ui. For a standards review: web-design-guidelines.

| Skill | Use when | Path |
|---|---|---|
| Feel better (`ecc:make-interfaces-feel-better`) | Polishing spacing, borders, shadows, hit areas and details on existing UI | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/make-interfaces-feel-better/SKILL.md` |
| Antislop (`antislop`) | General anti-slop rules for any UI, page or user-facing text task | `~/.config/skillshare/skills/_anti-slop/skills/antislop/SKILL.md` |
| Antislop UI (`antislop-ui`) | Color, layout, components and motion choices that avoid generic AI looks | `~/.config/skillshare/skills/_anti-slop/skills/antislop-ui/SKILL.md` |
| Unslop UI (`unslop`) | Turn AI-looking UI into a designed interface with character | `~/.config/skillshare/skills/unslop/SKILL.md` |
| Antislop human (`antislop-human`) | Contrast, keyboard, focus and interaction states for humans | `~/.config/skillshare/skills/_anti-slop/skills/antislop-human/SKILL.md` |
| Antislop pixel (`antislop-pixel`) | Reproduce a web UI 1:1 from screenshots or extract a measured spec | `~/.config/skillshare/skills/_anti-slop/skills/antislop-pixel/SKILL.md` |
| Antislop code (`antislop-code`) | Remove generic AI comments from code, keep useful ones | `~/.config/skillshare/skills/_anti-slop/skills/antislop-code/SKILL.md` |
| Web design guidelines (`web-design-guidelines`) | "Review my UI" against Vercel's Web Interface Guidelines | `~/.config/skillshare/skills/_vercel-agent-skills/skills/web-design-guidelines/SKILL.md` |
| Frontend UI engineering (`frontend-ui-engineering`) | Building production-quality, responsive UI components | `~/.config/skillshare/skills/_addyosmani/skills/frontend-ui-engineering/SKILL.md` |
| UI styling (`ui-styling`) | shadcn/ui, Radix and Tailwind component styling | `~/.config/skillshare/skills/_nextlevelbuilder-ui-ux-pro-max-skill/cli/assets/skills/ui-styling/SKILL.md` |
| Pick UI library (`pick-ui-library`) | Choosing a library for toasts, drawers, command menus, primitives | `~/.config/skillshare/skills/_emilkowalski-skills/skills/pick-ui-library/SKILL.md` |
| Sonner (`ask-sonner`) | Setting up or using Sonner toasts in React | `~/.config/skillshare/skills/_emilkowalski-skills/skills/ask-sonner/SKILL.md` |
| Break UI (`break-ui`) | Stress-test UI with worst-case data: long names, empty, huge counts | `~/.config/skillshare/skills/_emilkowalski-skills/skills/break-ui/SKILL.md` |
| Fix layout shift (`fix-layout-shift`) | Content jumps when fonts, images or data load | `~/.config/skillshare/skills/_emilkowalski-skills/skills/fix-layout-shift/SKILL.md` |
| Visual verdict (`omc:visual-verdict`) | Compare a screenshot against a reference and give a QA verdict | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/visual-verdict/SKILL.md` |

## Motion & animation

Default for building one animation: animate. For React/Next with motion/react: ecc:motion-foundations first, then motion-patterns or motion-advanced. For auditing existing motion: improve-animations.

| Skill | Use when | Path |
|---|---|---|
| Animate (`animate`) | Building a web animation from scratch so it feels right | `~/.config/skillshare/skills/_emilkowalski-skills/skills/animate/SKILL.md` |
| Choreograph (`choreograph`) | Several elements animating together: order, overlap, timing | `~/.config/skillshare/skills/_emilkowalski-skills/skills/choreograph/SKILL.md` |
| Animation vocabulary (`animation-vocabulary`) | Turn a vague motion description into the exact term | `~/.config/skillshare/skills/_emilkowalski-skills/skills/animation-vocabulary/SKILL.md` |
| Animation performance (`animation-performance`) | Janky animations; keep motion inside the frame budget | `~/.config/skillshare/skills/_emilkowalski-skills/skills/animation-performance/SKILL.md` |
| Find animation opportunities (`find-animation-opportunities`) | Find places that should animate and reject the rest | `~/.config/skillshare/skills/_emilkowalski-skills/skills/find-animation-opportunities/SKILL.md` |
| Improve animations (`improve-animations`) | Prioritized audit of a codebase's existing motion | `~/.config/skillshare/skills/_emilkowalski-skills/skills/improve-animations/SKILL.md` |
| Review animations (`review-animations`) | Review animation code against a high craft bar | `~/.config/skillshare/skills/_emilkowalski-skills/skills/review-animations/SKILL.md` |
| Remove animations (`remove-animations`) | Strip motion an interface doesn't need | `~/.config/skillshare/skills/_emilkowalski-skills/skills/remove-animations/SKILL.md` |
| Motion foundations (`ecc:motion-foundations`) | motion/react tokens, springs, reduced motion, SSR safety | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/motion-foundations/SKILL.md` |
| Motion patterns (`ecc:motion-patterns`) | motion/react recipes: modal, toast, stagger, page transitions | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/motion-patterns/SKILL.md` |
| Motion advanced (`ecc:motion-advanced`) | motion/react drag, gestures, SVG drawing, useAnimate sequences | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/motion-advanced/SKILL.md` |

## Color, type & accessibility

| Skill | Use when | Path |
|---|---|---|
| Color curator (`color-curator`) | Choosing a color palette | `~/.config/skillshare/skills/color-curator/SKILL.md` |
| Typography selector (`typography-selector`) | Choosing fonts or font pairings | `~/.config/skillshare/skills/typography-selector/SKILL.md` |
| Accessibility audit (`accessibility-engineering`) | Auditing existing UI for WCAG 2.2 AA and fixing violations; default | `~/.config/skillshare/skills/_addyosmani/skills/accessibility-engineering/SKILL.md` |
| Accessibility cross-platform (`ecc:accessibility`) | Accessible UI across web, iOS and Android | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/accessibility/SKILL.md` |
| Frontend a11y (`ecc:frontend-a11y`) | ARIA, focus and keyboard patterns in React/Next components | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/frontend-a11y/SKILL.md` |

## Design systems, brand & assets

Default for tokens from an existing codebase: ecc:design-system. For a new token architecture: design-system.

| Skill | Use when | Path |
|---|---|---|
| Design system from code (`ecc:design-system`) | Extract or audit tokens from an existing codebase | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/design-system/SKILL.md` |
| Design system (`design-system`) | Three-layer token architecture and component specs | `~/.config/skillshare/skills/_nextlevelbuilder-ui-ux-pro-max-skill/cli/assets/skills/design-system/SKILL.md` |
| Design (`design`) | Brand identity, logos, icons, CIP and design tokens in one skill | `~/.config/skillshare/skills/_nextlevelbuilder-ui-ux-pro-max-skill/cli/assets/skills/design/SKILL.md` |
| Brand (`brand`) | Brand voice, visual identity and consistency for branded content | `~/.config/skillshare/skills/_nextlevelbuilder-ui-ux-pro-max-skill/cli/assets/skills/brand/SKILL.md` |
| Brand discovery (`ecc:brand-discovery`) | Multi-session interview to define a brand identity | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/brand-discovery/SKILL.md` |
| Banner design (`banner-design`) | Social, ad, hero or print banners | `~/.config/skillshare/skills/_nextlevelbuilder-ui-ux-pro-max-skill/cli/assets/skills/banner-design/SKILL.md` |
| Slides (`slides`) | Strategic HTML presentations with charts and tokens; default for decks | `~/.config/skillshare/skills/_nextlevelbuilder-ui-ux-pro-max-skill/cli/assets/skills/slides/SKILL.md` |
| Frontend slides (`ecc:frontend-slides`) | Animation-rich HTML slides, or converting PPTX to web | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/frontend-slides/SKILL.md` |

## Diagrams

Default for architecture or flow diagrams: archify. For cloud-style stack pictures: stack-diagram. For a quick inline visual in an answer: omc:diagram.

| Skill | Use when | Path |
|---|---|---|
| Archify (`archify`) | Architecture, sequence, data-flow, ERD, state or timeline diagrams | `~/.config/skillshare/skills/archify/SKILL.md` |
| Stack diagram (`stack-diagram`) | Cloud-architecture-style pictures of a tech stack or infra | `~/.config/skillshare/skills/stack-diagram/SKILL.md` |
| Inline diagram (`omc:diagram`) | Smallest visual (tree, Mermaid, call graph) to explain structure | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/diagram/SKILL.md` |
