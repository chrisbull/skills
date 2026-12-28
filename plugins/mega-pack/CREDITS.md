# Credits

Most of MegaPack is original. The files below are copied or adapted from two projects, pinned to one commit each. Changed Markdown files say so in their frontmatter, and changed scripts say so in their header comment.

| Source | Version | Commit | Licence |
| --- | --- | --- | --- |
| [anthropics/claude-plugins-official](https://github.com/anthropics/claude-plugins-official) (feature-dev, frontend-design, claude-md-management) | 1.0.1, 1.1.1, 1.0.0 | `6690391` | [Apache-2.0](licenses/claude-plugins-official-Apache-2.0.txt), no NOTICE file |
| [ckorhonen/claude-skills](https://github.com/ckorhonen/claude-skills) | None | `947001b` | [MIT](skills/skill-finder/CREDITS.md) |

Own work, nothing copied: `toolkit/hundredx/` except `companions/`, `toolkit/visual/`, `runtime/media/illustration/sprite.py`, `runtime/media/soundtrack/scripts/import-audio.mjs`, `skills/agent-harness-tuner/`, `skills/continuous-learning/`, `skills/crawl4ai-setup/`, `skills/create-rule/`, `skills/darkmatter-ui/`, `skills/keep-warm/scripts/plan.py`, `skills/minimalist-skill/`, `skills/one-at-a-time-questions/`, `skills/pixel-audit/`, `skills/prompt-rewriter/`, `skills/skill-catalog-build/`, `skills/skill-catalog-tune/`, `hooks/session/`, `skill-suggest/`, `skills/whats-next/`, and in `skills/skill-finder/` everything but its `SKILL.md`.

Written from [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills) at `57d90c8` (MIT, © 2025 Addy Osmani). Nothing is copied; the `collections/lifecycle/` sections are rewritten in MegaPack's own words, and the upstream licence is [licenses/addyosmani-MIT.txt](licenses/addyosmani-MIT.txt).

Five collections added in 0.13.0 (`motion`, `craft`, `webmotion`, `hundredx` and `visual`) are condensed from the repositories below, each pinned to one commit. Every source is MIT-licensed, and each licence text is in `licenses/`. The per-file table at the end lists each section file, its upstream file or files, and their Git blob IDs in `tests/upstream-blobs.json`; a file with several sources has several blob IDs. Thirteen `hundredx` sections split out of sibling sections are fully traced to the files listed. Five more are partly traced: their traced parts are copied, and the untraced parts are written for MegaPack, not copied, as the Changed column says.

| Repository | Commit | Licence |
| --- | --- | --- |
| [DeadInternetStudios/100x-engineer-skill](https://github.com/DeadInternetStudios/100x-engineer-skill) | `37ee2d6` | [MIT](licenses/100x-engineer-skill-MIT.txt) |
| [nicobailon/visual-explainer](https://github.com/nicobailon/visual-explainer) | `916b212` | [MIT](licenses/visual-explainer-MIT.txt) |
| [iart-ai/ad-video-skills](https://github.com/iart-ai/ad-video-skills) | `b4375b4` | [MIT](licenses/ad-video-skills-MIT.txt) |
| [iart-ai/b-roll-skills](https://github.com/iart-ai/b-roll-skills) | `bcd5674` | [MIT](licenses/b-roll-skills-MIT.txt) |
| [iart-ai/data-animation-skills](https://github.com/iart-ai/data-animation-skills) | `49b0d47` | [MIT](licenses/data-animation-skills-MIT.txt) |
| [iart-ai/ecommerce-video-skills](https://github.com/iart-ai/ecommerce-video-skills) | `18bdc66` | [MIT](licenses/ecommerce-video-skills-MIT.txt) |
| [iart-ai/explainer-video-skills](https://github.com/iart-ai/explainer-video-skills) | `9daaea4` | [MIT](licenses/explainer-video-skills-MIT.txt) |
| [iart-ai/freelance-motion-skills](https://github.com/iart-ai/freelance-motion-skills) | `fbee875` | [MIT](licenses/freelance-motion-skills-MIT.txt) |
| [iart-ai/generative-illustration-skills](https://github.com/iart-ai/generative-illustration-skills) | `0663e9c` | [MIT](licenses/generative-illustration-skills-MIT.txt) |
| [iart-ai/javascript-animation-skills](https://github.com/iart-ai/javascript-animation-skills) | `096fc18` | [MIT](licenses/javascript-animation-skills-MIT.txt) |
| [iart-ai/kinetic-typography-skills](https://github.com/iart-ai/kinetic-typography-skills) | `d87bc83` | [MIT](licenses/kinetic-typography-skills-MIT.txt) |
| [iart-ai/lower-thirds-skills](https://github.com/iart-ai/lower-thirds-skills) | `58d3623` | [MIT](licenses/lower-thirds-skills-MIT.txt) |
| [iart-ai/manim-skills](https://github.com/iart-ai/manim-skills) | `94205f2` | [MIT](licenses/manim-skills-MIT.txt) |
| [iart-ai/map-animation-skills](https://github.com/iart-ai/map-animation-skills) | `b612231` | [MIT](licenses/map-animation-skills-MIT.txt) |
| [iart-ai/motion-design-skills](https://github.com/iart-ai/motion-design-skills) | `1af5229` | [MIT](licenses/motion-design-skills-MIT.txt) |
| [iart-ai/talking-head-skills](https://github.com/iart-ai/talking-head-skills) | `eac1f6b` | [MIT](licenses/talking-head-skills-MIT.txt) |
| [iart-ai/text-message-video-skills](https://github.com/iart-ai/text-message-video-skills) | `f19d6d8` | [MIT](licenses/text-message-video-skills-MIT.txt) |
| [iart-ai/tiktok-video-skills](https://github.com/iart-ai/tiktok-video-skills) | `51e1a78` | [MIT](licenses/tiktok-video-skills-MIT.txt) |
| [iart-ai/web-animation-skills](https://github.com/iart-ai/web-animation-skills) | `4aeef54` | [MIT](licenses/web-animation-skills-MIT.txt) |
| [iart-ai/webgl-animation-skills](https://github.com/iart-ai/webgl-animation-skills) | `e4430a8` | [MIT](licenses/webgl-animation-skills-MIT.txt) |
| [iart-ai/youtube-video-skills](https://github.com/iart-ai/youtube-video-skills) | `56115b5` | [MIT](licenses/youtube-video-skills-MIT.txt) |

"No" under **Changed** means byte for byte the same as upstream. `tests/packaging.test.js` checks this against the upstream Git blob IDs in `tests/upstream-blobs.json`.

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `agents/code-explorer.md` | claude-plugins-official | `plugins/feature-dev/agents/code-explorer.md` | Yes: retired tool names removed |
| `agents/code-architect.md` | claude-plugins-official | `plugins/feature-dev/agents/code-architect.md` | Yes: retired tool names removed |
| `agents/code-reviewer.md` | claude-plugins-official | `plugins/feature-dev/agents/code-reviewer.md` | Yes: retired tool names removed, `review_diff` tool added |
| `commands/feature-dev.md` | claude-plugins-official | `plugins/feature-dev/commands/feature-dev.md` | Yes: scoped agent names, one-controller, question-style and project-check rules, diff or where to read it passed to reviewers, user-invoked |
| `commands/revise-claude-md.md` | claude-plugins-official | `plugins/claude-md-management/commands/revise-claude-md.md` | Yes: `CLAUDE.local.md`, Glob search, `AGENTS.md` imports, Edit no longer pre-approved |
| `skills/claude-md-improver/SKILL.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/SKILL.md` | Yes: `CLAUDE.local.md`, `#` key tip and `tools:` field removed |
| `skills/claude-md-improver/references/quality-criteria.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/references/quality-criteria.md` | No |
| `skills/claude-md-improver/references/templates.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/references/templates.md` | No |
| `skills/claude-md-improver/references/update-guidelines.md` | claude-plugins-official | `plugins/claude-md-management/skills/claude-md-improver/references/update-guidelines.md` | No |
| `skills/frontend-design/SKILL.md` | claude-plugins-official | `plugins/frontend-design/skills/frontend-design/SKILL.md` | No |
| `skills/frontend-design/LICENSE.txt` | claude-plugins-official | `plugins/frontend-design/skills/frontend-design/LICENSE.txt` | No |
| `skills/skill-finder/SKILL.md` | claude-skills | `skills/skill-finder/SKILL.md` | Yes: explicit discovery, source review and approved Skillshare installs |
| `collections/motion/ads.md` | iart-ai/ad-video-skills@b4375b4 (MIT) | skills/ad-creative-video/SKILL.md, skills/testimonial-video/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/captions.md` | iart-ai/text-message-video-skills@f19d6d8 (MIT), iart-ai/tiktok-video-skills@51e1a78 (MIT), iart-ai/youtube-video-skills@56115b5 (MIT) | iart-ai/text-message-video-skills: skills/text-message-animation/SKILL.md, iart-ai/tiktok-video-skills: skills/caption-animation/SKILL.md, iart-ai/youtube-video-skills: skills/audiogram/SKILL.md, iart-ai/youtube-video-skills: skills/youtube-intro-outro/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/data.md` | iart-ai/data-animation-skills@49b0d47 (MIT), iart-ai/ecommerce-video-skills@18bdc66 (MIT), iart-ai/explainer-video-skills@9daaea4 (MIT) | iart-ai/data-animation-skills: skills/animated-infographic/SKILL.md, iart-ai/data-animation-skills: skills/chart-animation/SKILL.md, iart-ai/ecommerce-video-skills: skills/photo-slideshow/SKILL.md, iart-ai/explainer-video-skills: skills/wrapped-video/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/explainers.md` | iart-ai/data-animation-skills@49b0d47 (MIT), iart-ai/explainer-video-skills@9daaea4 (MIT) | iart-ai/data-animation-skills: skills/presentation-video/SKILL.md, iart-ai/explainer-video-skills: skills/diagram-animation/SKILL.md, iart-ai/explainer-video-skills: skills/explainer-video/SKILL.md, iart-ai/explainer-video-skills: skills/isometric-animation/SKILL.md, iart-ai/explainer-video-skills: skills/whiteboard-animation/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/manim.md` | iart-ai/manim-skills@94205f2 (MIT) | skills/manim/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/maps.md` | iart-ai/map-animation-skills@b612231 (MIT) | skills/map-animation/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/product.md` | iart-ai/ad-video-skills@b4375b4 (MIT), iart-ai/ecommerce-video-skills@18bdc66 (MIT), iart-ai/explainer-video-skills@9daaea4 (MIT) | iart-ai/ad-video-skills: skills/launch-video/SKILL.md, iart-ai/ecommerce-video-skills: skills/product-demo-video/SKILL.md, iart-ai/ecommerce-video-skills: skills/promo-video/SKILL.md, iart-ai/explainer-video-skills: skills/repo-launch-video/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/short.md` | iart-ai/tiktok-video-skills@51e1a78 (MIT) | skills/countdown-video/SKILL.md, skills/short-form-video/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/motion/talking.md` | iart-ai/b-roll-skills@bcd5674 (MIT), iart-ai/talking-head-skills@eac1f6b (MIT) | iart-ai/b-roll-skills: skills/talking-head-b-roll/SKILL.md, iart-ai/talking-head-skills: skills/talking-head/SKILL.md, iart-ai/talking-head-skills: skills/talking-head/references/workflow.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/after-effects-performance.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/SKILL.md, skills/after-effects/references/performance-triage.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/after-effects-project.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/SKILL.md, skills/after-effects/references/project-hygiene.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/after-effects-rigging.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/SKILL.md, skills/after-effects/references/expression-library.md, skills/after-effects/references/expressions.md, skills/animation-principles/references/easing-graph-editor.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/after-effects.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/SKILL.md, skills/after-effects/references/export-recipes.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/background.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/motion-background/SKILL.md, skills/motion-background/references/background-recipes.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/beats.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/beat-sync-editing/SKILL.md, skills/beat-sync-editing/references/editing-techniques.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/canvas-characters.md` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/SKILL.md, skills/javascript-animation/references/character.md, skills/javascript-animation/references/forms.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/canvas-review.md` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/SKILL.md, skills/javascript-animation/references/qc.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/canvas-techniques.md` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/SKILL.md, skills/javascript-animation/references/techniques.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/code.md` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/SKILL.md, skills/javascript-animation/references/storyboard.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/color.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/color-motion/SKILL.md, skills/color-motion/references/color-management.md, skills/color-motion/references/palettes-and-interpolation.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/direction.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/motion-art-direction/SKILL.md, skills/motion-art-direction/references/direction-playbook.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/illustration.md` | iart-ai/generative-illustration-skills@0663e9c (MIT) | skills/generative-illustration/SKILL.md, skills/generative-illustration/references/asset-pipeline.md, skills/generative-illustration/references/craft.md, skills/generative-illustration/references/render-harness.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/kinetic.md` | iart-ai/kinetic-typography-skills@d87bc83 (MIT) | skills/kinetic-typography/SKILL.md, skills/kinetic-typography/references/reveal-recipes.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/logo.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/logo-animation/SKILL.md, skills/logo-animation/references/logo-patterns.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/lower-third.md` | iart-ai/lower-thirds-skills@58d3623 (MIT), iart-ai/tiktok-video-skills@51e1a78 (MIT) | iart-ai/lower-thirds-skills: skills/lower-thirds/SKILL.md, skills/lower-thirds/references/delivery.md; iart-ai/tiktok-video-skills: skills/lower-thirds/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/remotion.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/remotion-video/SKILL.md, skills/remotion-video/references/api-and-patterns.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/shot.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/shot-composition/SKILL.md, skills/shot-composition/references/camera-and-grids.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/soundtrack.md` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/soundtrack/SKILL.md, skills/soundtrack/references/ai-music.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/craft/timing.md` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/animation-principles/SKILL.md, skills/animation-principles/references/easing-curves.md, skills/animation-principles/references/twelve-principles.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/webmotion/business.md` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/client-revisions/SKILL.md, skills/client-revisions/references/email-templates.md, skills/client-revisions/references/feedback-translator.md, skills/client-revisions/references/sow-clauses.md, skills/creative-brief/SKILL.md, skills/creative-brief/references/clarifying-questions.md, skills/creative-brief/references/vague-translator.md, skills/creative-brief/references/worked-example.md, skills/motion-pricing/SKILL.md, skills/motion-pricing/references/quote-template.md, skills/motion-pricing/references/rate-card.md, skills/motion-pricing/references/worked-example.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/webmotion/delivery.md` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/video-delivery-specs/SKILL.md, skills/video-delivery-specs/references/platform-specs.md, skills/video-delivery-specs/references/qc-checklist.md, skills/video-delivery-specs/references/repurposing-matrix.md, skills/video-delivery-specs/references/safe-areas.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/webmotion/design.md` | iart-ai/freelance-motion-skills@fbee875 (MIT), iart-ai/web-animation-skills@4aeef54 (MIT) | iart-ai/freelance-motion-skills: skills/brand-motion-guidelines/SKILL.md, skills/brand-motion-guidelines/references/dos-and-donts.md, skills/brand-motion-guidelines/references/full-template.md, skills/brand-motion-guidelines/references/token-reference.md, iart-ai/web-animation-skills: skills/glassmorphism/SKILL.md, skills/glassmorphism/references/glass-recipes.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/webmotion/dom-motion.md` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/60fps-animation/SKILL.md, skills/60fps-animation/references/patterns-and-profiling.md, skills/accessible-animation/SKILL.md, skills/accessible-animation/references/patterns.md, skills/gsap-web/SKILL.md, skills/gsap-web/examples/hero-timeline.js, skills/gsap-web/references/scrolltrigger-cookbook.md, skills/gsap-web/references/scrolltrigger-lenis.md, skills/micro-interaction/SKILL.md, skills/micro-interaction/references/css-recipes.md, skills/micro-interaction/references/framer-motion-recipes.md, skills/page-transition-animation/SKILL.md, skills/page-transition-animation/references/full-examples.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/webmotion/vector-and-text.md` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/ascii-animation/SKILL.md, skills/ascii-animation/references/rendering.md, skills/lottie-animation/SKILL.md, skills/lottie-animation/references/integration-and-export.md, skills/svg-animation/SKILL.md, skills/svg-animation/references/svg-techniques.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/webmotion/webgl.md` | iart-ai/webgl-animation-skills@e4430a8 (MIT) | skills/particle-system/SKILL.md, skills/particle-system/references/particle-recipes.md, skills/shader-glsl/SKILL.md, skills/shader-glsl/references/glsl-cookbook.md, skills/threejs-animation/SKILL.md, skills/threejs-animation/references/r3f-and-perf.md, skills/threejs-animation/references/resource-disposal.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/adhd.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-adhd/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/bakeoff.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-bakeoff/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/build-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/SKILL.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/build-rules.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | copied: skills/100x-judge/SKILL.md, skills/100x/SKILL.md | Yes: partly copied. The untraced part is written for MegaPack, not copied. Reason: MegaPack rewrite: the source sentence named the `100x ref <name>` command, which this collection does not ship. The pointer that replaces it is not in the source. |
| `collections/hundredx/build.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/cook-wrapup.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-cook/SKILL.md, skills/100x-wrapup/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/grind.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-grind/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/judge-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-judge/SKILL.md, skills/100x/SKILL.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/judge.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-judge/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/overnight-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-overnight/SKILL.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/overnight.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-overnight/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/quick.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-mockup/SKILL.md, skills/100x-solo/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-app-facts.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/apps.md, skills/100x/references/plans.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-build-kinds.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | copied: skills/100x/references/principles.md, skills/100x/references/product.md | Yes: partly copied. The untraced part is written for MegaPack, not copied. Reason: Collection navigation added for MegaPack. The source has no such sentence. |
| `collections/hundredx/ref-clock.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/fill.md, skills/100x/references/variants.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-context.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/apps.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-decisions.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/decisions.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-feature-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/feature.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-fix-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/fix.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-handoff.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/handoff.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-helper-limits.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/apps.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-looks.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/looks.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-modes.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/feature.md, skills/100x/references/fix.md, skills/100x/references/principles.md, skills/100x/references/product.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-must-not-break.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/kinds.md, skills/100x/references/must-not-break.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-plan-notes.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/plans.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-plans-apps.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/apps.md, skills/100x/references/plans.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-polish.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/polish-full.md, skills/100x/references/polish.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-principle-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/principles.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-product-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/product.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-prompt-dead-exports.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | copied: skills/100x/references/prompt-example.md | Yes: partly copied. The untraced part is written for MegaPack, not copied. Reason: Worker note added to the section. No source sentence says this. |
| `collections/hundredx/ref-prompt-examples.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/prompt-example.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-prompt-rules.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/profile.default.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-prompt.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/open.md, skills/100x/references/prompt.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-properties.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/properties.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-report-files.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-mockup/SKILL.md, skills/100x-report/SKILL.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-screens.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/mobile-web.md, skills/100x/references/shots.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-ship-finish.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/finish.md, skills/100x/references/ship.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-solo-challenges.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | copied: skills/100x/references/solo.md | Yes: partly copied. The untraced part is written for MegaPack, not copied. Reason: Pointer added to tie the challenge steps to the challenge files. No source sentence says this. |
| `collections/hundredx/ref-solo.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/solo.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-stages.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/build.md, skills/100x/references/core.md, skills/100x/references/depth.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-trust-rules.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/rules.md, skills/100x/references/trust.md, skills/100x/references/unattended.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-voice.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/voice.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-waits.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/apps.md | Yes: condensed from the listed files; every part is traced |
| `collections/hundredx/ref-watchdog.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/watchdog.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/ref-words.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/references/words.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/resume.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-continue/SKILL.md, skills/100x-report/SKILL.md, skills/100x-status/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/hundredx/setup-details.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | copied: skills/100x-setup/SKILL.md | Yes: partly copied. The untraced part is written for MegaPack, not copied. Reason: MegaPack pointer to the words section. The source sets no such link. The config command in the same sentence is traced to skills/100x-setup/SKILL.md, step 8. |
| `collections/hundredx/setup.md` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x-setup/SKILL.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/compare-and-plan.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/commands/compare.md, plugins/visual-explainer/commands/generate-visual-plan.md, plugins/visual-explainer/references/plans.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/decks-and-video.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/commands/generate-slides.md, plugins/visual-explainer/commands/generate-video.md, plugins/visual-explainer/references/slides.md, plugins/visual-explainer/references/video.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/figures.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/SKILL.md, plugins/visual-explainer/references/diagrams.md, plugins/visual-explainer/references/extras.md, plugins/visual-explainer/references/motion.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/look-and-words.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/SKILL.md, plugins/visual-explainer/references/style-guide.md, plugins/visual-explainer/references/themes.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/page-figures.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/SKILL.md, plugins/visual-explainer/commands/generate-web-diagram.md, plugins/visual-explainer/commands/project-recap.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/page-source-render.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/SKILL.md, plugins/visual-explainer/references/kit.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/review.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/commands/diff-review.md, plugins/visual-explainer/commands/fact-check.md, plugins/visual-explainer/commands/plan-review.md | Yes: condensed and rewritten into MegaPack sections |
| `collections/visual/state-machines.md` | nicobailon/visual-explainer@916b212 (MIT) | plugins/visual-explainer/commands/state-machine.md, plugins/visual-explainer/references/machines.md | Yes: condensed and rewritten into MegaPack sections |

## Sources for the ten individually selected guides

`project-guidelines-example` is taken from `2f0a40a`, the commit before the upstream move to `docs/` (`0f4f95b3`). The two planning guides specify Apache-2.0 in their own frontmatter.

| Repository | Commit | Licence |
| --- | --- | --- |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `2f0a40a` | [MIT](licenses/ECC-MIT.txt) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `a1e84ca` | [MIT](licenses/ECC-MIT.txt) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `c05b2d6` | [MIT](licenses/ECC-MIT.txt) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `d97367c` | [MIT](licenses/ECC-MIT.txt) |
| [affaan-m/ECC](https://github.com/affaan-m/ECC) | `e53dd0e` | [MIT](licenses/ECC-MIT.txt) |

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `skills/git-workflow/SKILL.md` | affaan-m/ECC@c05b2d6 | skills/git-workflow/SKILL.md | Yes: standalone instructions and metadata |
| `skills/brownfield-retrospective/SKILL.md` | affaan-m/ECC@e53dd0e | skills/brownfield-retrospective/SKILL.md | Yes: standalone instructions and metadata |
| `skills/rules-distill/SKILL.md` | affaan-m/ECC@c05b2d6 | skills/rules-distill/SKILL.md | Yes: standalone instructions, inventory scope and metadata |
| `skills/rules-distill/scripts/scan-rules.sh` | affaan-m/ECC@c05b2d6 | skills/rules-distill/scripts/scan-rules.sh | Yes: skip links and preserve literal paths |
| `skills/rules-distill/scripts/scan-skills.sh` | affaan-m/ECC@c05b2d6 | skills/rules-distill/scripts/scan-skills.sh | Yes: scoped MegaPack inventory and reviewed link targets |
| `skills/opensource-pipeline/SKILL.md` | affaan-m/ECC@a1e84ca | skills/opensource-pipeline/SKILL.md | Yes: standalone instructions and metadata |
| `skills/project-guidelines-example/SKILL.md` | affaan-m/ECC@2f0a40a | skills/project-guidelines-example/SKILL.md | Yes: standalone instructions and metadata |
| `skills/platform-factory/SKILL.md` | affaan-m/ECC@d97367c | skills/platform-factory/SKILL.md | Yes: standalone instructions and metadata |
| `skills/inventory-demand-planning/SKILL.md` | affaan-m/ECC@c05b2d6 | skills/inventory-demand-planning/SKILL.md | Yes: standalone instructions and metadata; file declares Apache-2.0 |
| `skills/production-scheduling/SKILL.md` | affaan-m/ECC@c05b2d6 | skills/production-scheduling/SKILL.md | Yes: standalone instructions and metadata; file declares Apache-2.0 |
| `skills/project-flow-ops/SKILL.md` | affaan-m/ECC@c05b2d6 | skills/project-flow-ops/SKILL.md | Yes: standalone instructions and metadata |
| `skills/recursive-decision-ledger/SKILL.md` | affaan-m/ECC@c05b2d6 | skills/recursive-decision-ledger/SKILL.md | Yes: standalone instructions and metadata |

## Added in 0.17.0: Hermes skills

The hermes-agent copies of `baoyu-infographic` are ports of JimLiu/baoyu-skills v1.56.1 (MIT); they keep the Hermes edits, so the pin is the Hermes commit.

| Repository | Commit | Licence |
| --- | --- | --- |
| [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) | `0a208b6` | [MIT](licenses/hermes-agent-MIT.txt) |
| [NousResearch/hermes-agent](https://github.com/NousResearch/hermes-agent) | `5eea878` | [MIT](licenses/hermes-agent-MIT.txt) |

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `skills/baoyu-infographic/PORT_NOTES.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/PORT_NOTES.md | No |
| `skills/baoyu-infographic/SKILL.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/SKILL.md | Yes: portable workflow and scope |
| `skills/baoyu-infographic/references/analysis-framework.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/analysis-framework.md | No |
| `skills/baoyu-infographic/references/base-prompt.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/base-prompt.md | No |
| `skills/baoyu-infographic/references/layouts/bento-grid.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/bento-grid.md | No |
| `skills/baoyu-infographic/references/layouts/binary-comparison.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/binary-comparison.md | No |
| `skills/baoyu-infographic/references/layouts/bridge.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/bridge.md | No |
| `skills/baoyu-infographic/references/layouts/circular-flow.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/circular-flow.md | No |
| `skills/baoyu-infographic/references/layouts/comic-strip.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/comic-strip.md | No |
| `skills/baoyu-infographic/references/layouts/comparison-matrix.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/comparison-matrix.md | No |
| `skills/baoyu-infographic/references/layouts/dashboard.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/dashboard.md | No |
| `skills/baoyu-infographic/references/layouts/dense-modules.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/dense-modules.md | No |
| `skills/baoyu-infographic/references/layouts/funnel.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/funnel.md | No |
| `skills/baoyu-infographic/references/layouts/hierarchical-layers.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/hierarchical-layers.md | No |
| `skills/baoyu-infographic/references/layouts/hub-spoke.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/hub-spoke.md | No |
| `skills/baoyu-infographic/references/layouts/iceberg.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/iceberg.md | No |
| `skills/baoyu-infographic/references/layouts/isometric-map.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/isometric-map.md | No |
| `skills/baoyu-infographic/references/layouts/jigsaw.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/jigsaw.md | No |
| `skills/baoyu-infographic/references/layouts/linear-progression.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/linear-progression.md | No |
| `skills/baoyu-infographic/references/layouts/periodic-table.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/periodic-table.md | No |
| `skills/baoyu-infographic/references/layouts/story-mountain.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/story-mountain.md | No |
| `skills/baoyu-infographic/references/layouts/structural-breakdown.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/structural-breakdown.md | No |
| `skills/baoyu-infographic/references/layouts/tree-branching.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/tree-branching.md | No |
| `skills/baoyu-infographic/references/layouts/venn-diagram.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/venn-diagram.md | No |
| `skills/baoyu-infographic/references/layouts/winding-roadmap.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/layouts/winding-roadmap.md | No |
| `skills/baoyu-infographic/references/structured-content-template.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/structured-content-template.md | No |
| `skills/baoyu-infographic/references/styles/aged-academia.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/aged-academia.md | No |
| `skills/baoyu-infographic/references/styles/bold-graphic.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/bold-graphic.md | No |
| `skills/baoyu-infographic/references/styles/chalkboard.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/chalkboard.md | No |
| `skills/baoyu-infographic/references/styles/claymation.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/claymation.md | No |
| `skills/baoyu-infographic/references/styles/corporate-memphis.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/corporate-memphis.md | No |
| `skills/baoyu-infographic/references/styles/craft-handmade.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/craft-handmade.md | No |
| `skills/baoyu-infographic/references/styles/cyberpunk-neon.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/cyberpunk-neon.md | No |
| `skills/baoyu-infographic/references/styles/hand-drawn-edu.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/hand-drawn-edu.md | No |
| `skills/baoyu-infographic/references/styles/ikea-manual.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/ikea-manual.md | No |
| `skills/baoyu-infographic/references/styles/kawaii.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/kawaii.md | No |
| `skills/baoyu-infographic/references/styles/knolling.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/knolling.md | No |
| `skills/baoyu-infographic/references/styles/lego-brick.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/lego-brick.md | No |
| `skills/baoyu-infographic/references/styles/morandi-journal.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/morandi-journal.md | No |
| `skills/baoyu-infographic/references/styles/origami.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/origami.md | No |
| `skills/baoyu-infographic/references/styles/pixel-art.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/pixel-art.md | No |
| `skills/baoyu-infographic/references/styles/pop-laboratory.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/pop-laboratory.md | No |
| `skills/baoyu-infographic/references/styles/retro-pop-grid.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/retro-pop-grid.md | No |
| `skills/baoyu-infographic/references/styles/storybook-watercolor.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/storybook-watercolor.md | No |
| `skills/baoyu-infographic/references/styles/subway-map.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/subway-map.md | No |
| `skills/baoyu-infographic/references/styles/technical-schematic.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/technical-schematic.md | No |
| `skills/baoyu-infographic/references/styles/ui-wireframe.md` | NousResearch/hermes-agent@5eea878 | skills/creative/baoyu-infographic/references/styles/ui-wireframe.md | No |
| `skills/email-inbox-triage/SKILL.md` | NousResearch/hermes-agent@0a208b6 | skills/email/email-inbox-triage/SKILL.md | Yes: portable workflow and scope |

## Added in 0.17.0: Paperclip, anti-slop and animation skills

| Repository | Commit | Licence |
| --- | --- | --- |
| [paperclipai/paperclip](https://github.com/paperclipai/paperclip) | `c2a74d9` | [MIT](licenses/paperclip-MIT.txt) |
| [miqdadbadjuber/anti-slop](https://github.com/miqdadbadjuber/anti-slop) | `aff9f88` | [MIT](licenses/anti-slop-MIT.txt) |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | `8191efe` | [MIT](licenses/emilkowalski-skills-MIT.txt) |

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `skills/doc-maintenance/SKILL.md` | paperclipai/paperclip@c2a74d9 | .agents/skills/doc-maintenance/SKILL.md | Yes: portable workflow and scope |
| `skills/doc-maintenance/references/audit-checklist.md` | paperclipai/paperclip@c2a74d9 | .agents/skills/doc-maintenance/references/audit-checklist.md | No |
| `skills/doc-maintenance/references/section-map.md` | paperclipai/paperclip@c2a74d9 | .agents/skills/doc-maintenance/references/section-map.md | No |
| `skills/release-changelog/SKILL.md` | paperclipai/paperclip@c2a74d9 | .agents/skills/release-changelog/SKILL.md | Yes: portable workflow and scope |
| `skills/release-announcement/SKILL.md` | paperclipai/paperclip@c2a74d9 | packages/skills-catalog/catalog/optional/content/release-announcement/SKILL.md | Yes: portable workflow and scope |
| `skills/simplified-english/SKILL.md` | paperclipai/paperclip@c2a74d9 | packages/skills-catalog/catalog/optional/content/simplified-english/SKILL.md | No |
| `skills/antislop/SKILL.md` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop/SKILL.md | Yes: portable workflow and scope |
| `skills/antislop/VERSION` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop/VERSION | No |
| `skills/antislop-human/LICENSE-web-quality-skills` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop-human/LICENSE-web-quality-skills | No |
| `skills/antislop-human/SKILL.md` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop-human/SKILL.md | Yes: portable workflow and scope |
| `skills/antislop-human/contrast-check.py` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop-human/contrast-check.py | No |
| `skills/antislop-human/contrast-mcp.py` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop-human/contrast-mcp.py | No |
| `skills/antislop-human/references/A11Y-PATTERNS.md` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop-human/references/A11Y-PATTERNS.md | No |
| `skills/antislop-human/references/WCAG.md` | miqdadbadjuber/anti-slop@aff9f88 | skills/antislop-human/references/WCAG.md | No |
| `skills/improve-animations/AUDIT.md` | emilkowalski/skills@8191efe | skills/improve-animations/AUDIT.md | Yes: remove sibling dependency |
| `skills/improve-animations/PLAN-TEMPLATE.md` | emilkowalski/skills@8191efe | skills/improve-animations/PLAN-TEMPLATE.md | No |
| `skills/improve-animations/SKILL.md` | emilkowalski/skills@8191efe | skills/improve-animations/SKILL.md | Yes: remove sibling dependency |
| `skills/remove-animations/SKILL.md` | emilkowalski/skills@8191efe | skills/remove-animations/SKILL.md | Yes: use the bundled motion advisor on request |

## Added in 0.17.0: anja skill

| Repository | Commit | Licence |
| --- | --- | --- |
| [brkomir/anja](https://github.com/brkomir/anja) | `e72b1c9` | [Apache-2.0](licenses/anja-Apache-2.0.txt) |

| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `skills/keep-warm/SKILL.md` | brkomir/anja@e72b1c9 | .claude/skills/keep-warm/SKILL.md | Yes: user-only one-shot workflow with an original planner instead of upstream hooks |

## Added in 0.17.2: split-to-prs and productivity-review
| Repository | Commit | Licence |
| --- | --- | --- |
| [saski/arnesto](https://github.com/saski/arnesto) | `b073e42` | [Unlicense](licenses/arnesto-Unlicense.txt) |
| [todoist/todoist-mcp](https://github.com/todoist/todoist-mcp) | `82d761d` | [MIT](licenses/todoist-mcp-MIT.txt) |
| File | From | Upstream path | Changed |
| --- | --- | --- | --- |
| `skills/split-to-prs/SKILL.md` | saski/arnesto@b073e42 | .cursor/skills-cursor/split-to-prs/SKILL.md | Yes: verify source work and isolate approved slices before publication |
| `skills/productivity-review/SKILL.md` | todoist/todoist-mcp@82d761d | src/skills/productivity-review.ts (SKILL.md template string) | Yes: taken from a TypeScript template, not a SKILL.md file; comment added in the frontmatter |

## Build companions

The four Node programs below come from `DeadInternetStudios/100x-engineer-skill` at `37ee2d690fa77baa732ebc6daa8e8fe3b3090eea` ([MIT](licenses/100x-engineer-skill-MIT.txt)). Keep the licence with any project copies. Snapshot checking and synthetic browser seeds use the pack's own Python and browser tools instead.

| File | Source | Upstream file | Changed |
| --- | --- | --- | --- |
| `toolkit/hundredx/companions/asset-check.mjs` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/assets/asset-check.mjs | Yes: restrict traversal, bound reads and strengthen header checks |
| `toolkit/hundredx/companions/economy-simulator.mjs` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/assets/economy-simulator.mjs | Yes: validate settings, elapsed time, purchase limits and resets |
| `toolkit/hundredx/companions/money-checks.test.mjs` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/assets/money-checks.test.mjs | Yes: test whole cents and half-even ties |
| `toolkit/hundredx/companions/property-checker.mjs` | DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) | skills/100x/assets/property-checker.mjs | Yes: export a quiet, reusable checker and distinguish project models from examples |

## Motion runtime files

The MIT notices and pins above also cover these optional, local helpers. The three shared verification scripts have identical upstream blobs across 14 source repositories; the table cites one canonical copy. Local I/O and verification (`local.mjs`), browser setup (`browser.mjs`), seek orchestration (`seek.mjs`) and both timing scaffolds (`soundtrack/templates/score.js` and `soundtrack/templates/groove.js`) are original MegaPack code. No upstream musical passages are included.

| File | Source | Original path | Changed |
|---|---|---|---|
| `runtime/media/scripts/contact-sheet.sh` | iart-ai/ad-video-skills@b4375b4 (MIT) | scripts/contact-sheet.sh | Yes: require fresh, local output and local inputs |
| `runtime/media/scripts/probe-mp4.sh` | iart-ai/ad-video-skills@b4375b4 (MIT) | scripts/probe-mp4.sh | Yes: require a local video stream and reject invalid measurements |
| `runtime/media/scripts/seek-shot.sh` | iart-ai/ad-video-skills@b4375b4 (MIT) | scripts/seek-shot.sh | Yes: validate timestamps and use the local offline browser instead of downloading a CLI |
| `runtime/media/talking-head-b-roll/scripts/render.mjs` | iart-ai/b-roll-skills@bcd5674 (MIT) | skills/talking-head-b-roll/scripts/render.mjs | Yes: guard offline pages, stage local outputs and require word timings for speech checks; select FFmpeg stdin explicitly with `pipe:0` |
| `runtime/media/talking-head-b-roll/scripts/transcribe.mjs` | iart-ai/b-roll-skills@bcd5674 (MIT) | skills/talking-head-b-roll/scripts/transcribe.mjs | Yes: reserve a fresh output exclusively; local files and Whisper by default; gate paid uploads and hide response bodies |
| `runtime/media/talking-head-b-roll/scripts/compare-timing.py` | iart-ai/b-roll-skills@bcd5674 (MIT) | skills/talking-head-b-roll/scripts/compare-timing.py | Yes: restrict FFmpeg protocols and require a fresh output directory |
| `runtime/media/talking-head-b-roll/templates/b-roll.html` | iart-ai/b-roll-skills@bcd5674 (MIT) | skills/talking-head-b-roll/templates/b-roll.html | Yes: use local font faces; six-frame lead, separate clocks and gated reveals are unchanged from the pin |
| `runtime/media/lower-thirds/scripts/render.mjs` | iart-ai/lower-thirds-skills@58d3623 (MIT) | skills/lower-thirds/scripts/render.mjs | Yes: guard offline pages, stage local outputs, verify hold ink and decoded alpha size; select FFmpeg stdin explicitly with `pipe:0` |
| `runtime/media/lower-thirds/templates/lower-third.html` | iart-ai/lower-thirds-skills@58d3623 (MIT) | skills/lower-thirds/templates/lower-third.html | Yes: use local fonts; omit empty role tabs and support single-line titles |
| `runtime/media/javascript-animation/scripts/asset-audit.mjs` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/scripts/asset-audit.mjs | Yes: guard offline pages; draw representative frames and reject errors or extra requests |
| `runtime/media/javascript-animation/scripts/layout-check.mjs` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/scripts/layout-check.mjs | Yes: guard offline pages and validate frame rates, intervals and sample counts; await each draw and reject empty or malformed layout claims |
| `runtime/media/javascript-animation/scripts/render.mjs` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/scripts/render.mjs | Yes: guard offline page execution, bound sampling and stage local outputs without replacement; select FFmpeg stdin explicitly with `pipe:0`; await frames and export numbered PNGs |
| `runtime/media/javascript-animation/templates/starter.html` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/templates/starter.html | Yes: point to the optional local timing helper and leave music layers to the project; add reusable drawing tools and cue timing |
| `runtime/media/soundtrack/scripts/sync-check.mjs` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/soundtrack/scripts/sync-check.mjs | Yes: restrict inputs to local files, bound decoding and reject inconclusive checks including missing samples around a cue |
| `runtime/media/after-effects/scripts/apply-effect-to-layers.jsx` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/scripts/apply-effect-to-layers.jsx | No |
| `runtime/media/after-effects/scripts/batch-rename.jsx` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/scripts/batch-rename.jsx | No |
| `runtime/media/after-effects/scripts/sequential-offset.jsx` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/scripts/sequential-offset.jsx | No |
| `runtime/media/ascii-animation/scripts/img-to-ascii.mjs` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/ascii-animation/scripts/img-to-ascii.mjs | Yes: replace Sharp with bounded local FFmpeg image decoding, validate inputs and support Unicode ramps |
| `runtime/media/gsap-web/examples/standalone-template.html` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/gsap-web/examples/standalone-template.html | Yes: use the project’s local GSAP build and non-promotional, wrapping placeholder text |
| `runtime/media/talking-head/package.json` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/package.json | No |
| `runtime/media/talking-head/pnpm-lock.yaml` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/pnpm-lock.yaml | No |
| `runtime/media/talking-head/templates/visuals.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/templates/visuals.mjs | No |
| `runtime/media/talking-head/scripts/core.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/scripts/core.mjs | Yes: protect state writes, validate local files and reserve the film export name; validate alignment and escape caption text |
| `runtime/media/talking-head/scripts/pipeline.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/scripts/pipeline.mjs | Yes: check audio-only consent, limits and run-owned file digests; isolate job keys and protect paid recovery with strict consent, verified requests and retry checks |
| `runtime/media/talking-head/scripts/prepare-person.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/scripts/prepare-person.mjs | Yes: restrict probes and extraction to local files |
| `runtime/media/talking-head/scripts/providers.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/scripts/providers.mjs | Yes: use verified upload bytes and reject redirects in direct fetch calls only; fal SDK storage redirects not verified |
| `runtime/media/talking-head/scripts/render.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/scripts/render.mjs | Yes: use restricted file and pipe inputs, fresh outputs and separate frame-adjusted captions |
| `runtime/media/talking-head/scripts/talking-head.mjs` | iart-ai/talking-head-skills@eac1f6b (MIT) | skills/talking-head/scripts/talking-head.mjs | Yes: require deliberate consent for billable commands and project code |
| `runtime/media/particle-system/references/particle-recipes.md` | iart-ai/webgl-animation-skills@e4430a8 (MIT) | skills/particle-system/references/particle-recipes.md | Yes: explain local dependencies and reproducible sampling; order particle fade edges; avoid duplicate neighbour pairs and qualify cost estimates; measure link counts, redraw stills after resize and respect live motion changes |
| `runtime/media/shader-glsl/references/glsl-cookbook.md` | iart-ai/webgl-animation-skills@e4430a8 (MIT) | skills/shader-glsl/references/glsl-cookbook.md | Yes: original simplex noise, ordered edges and initialized vertex and fragment shaders; distinguish texture types and WebGL version limits; inspect a clock-driven field in WebGL 2 |

### Media reference handbooks

| File | Source | Original paths | Changed |
| --- | --- | --- | --- |
| `runtime/media/handbook/60fps-animation.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/60fps-animation/SKILL.md, skills/60fps-animation/references/patterns-and-profiling.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/accessible-animation.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/accessible-animation/SKILL.md, skills/accessible-animation/references/patterns.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/after-effects.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/after-effects/SKILL.md, skills/after-effects/references/export-recipes.md, skills/after-effects/references/expression-library.md, skills/after-effects/references/expressions.md, skills/after-effects/references/performance-triage.md, skills/after-effects/references/project-hygiene.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/animation-principles.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/animation-principles/SKILL.md, skills/animation-principles/references/easing-curves.md, skills/animation-principles/references/easing-graph-editor.md, skills/animation-principles/references/twelve-principles.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/ascii-animation.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/ascii-animation/SKILL.md, skills/ascii-animation/references/rendering.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/beat-sync-editing.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/beat-sync-editing/SKILL.md, skills/beat-sync-editing/references/editing-techniques.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/brand-motion-guidelines.json` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/brand-motion-guidelines/SKILL.md, skills/brand-motion-guidelines/references/dos-and-donts.md, skills/brand-motion-guidelines/references/full-template.md, skills/brand-motion-guidelines/references/token-reference.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/client-revisions.json` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/client-revisions/SKILL.md, skills/client-revisions/references/email-templates.md, skills/client-revisions/references/feedback-translator.md, skills/client-revisions/references/sow-clauses.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/color-motion.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/color-motion/SKILL.md, skills/color-motion/references/color-management.md, skills/color-motion/references/palettes-and-interpolation.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/creative-brief.json` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/creative-brief/SKILL.md, skills/creative-brief/references/clarifying-questions.md, skills/creative-brief/references/vague-translator.md, skills/creative-brief/references/worked-example.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/generative-illustration.json` | iart-ai/generative-illustration-skills@0663e9c (MIT) | skills/generative-illustration/SKILL.md, skills/generative-illustration/references/asset-pipeline.md, skills/generative-illustration/references/craft.md, skills/generative-illustration/references/render-harness.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/glassmorphism.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/glassmorphism/SKILL.md, skills/glassmorphism/references/glass-recipes.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/gsap-web.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/gsap-web/SKILL.md, skills/gsap-web/references/scrolltrigger-cookbook.md, skills/gsap-web/references/scrolltrigger-lenis.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/javascript-animation.json` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/javascript-animation/SKILL.md, skills/javascript-animation/references/character.md, skills/javascript-animation/references/forms.md, skills/javascript-animation/references/qc.md, skills/javascript-animation/references/storyboard.md, skills/javascript-animation/references/techniques.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/logo-animation.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/logo-animation/SKILL.md, skills/logo-animation/references/logo-patterns.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/lottie-animation.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/lottie-animation/SKILL.md, skills/lottie-animation/references/integration-and-export.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/micro-interaction.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/micro-interaction/SKILL.md, skills/micro-interaction/references/css-recipes.md, skills/micro-interaction/references/framer-motion-recipes.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/motion-art-direction.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/motion-art-direction/SKILL.md, skills/motion-art-direction/references/direction-playbook.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/motion-background.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/motion-background/SKILL.md, skills/motion-background/references/background-recipes.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/motion-pricing.json` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/motion-pricing/SKILL.md, skills/motion-pricing/references/quote-template.md, skills/motion-pricing/references/rate-card.md, skills/motion-pricing/references/worked-example.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/page-transition-animation.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/page-transition-animation/SKILL.md, skills/page-transition-animation/references/full-examples.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/particle-system.json` | iart-ai/webgl-animation-skills@e4430a8 (MIT) | skills/particle-system/SKILL.md, skills/particle-system/references/particle-recipes.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/remotion-video.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/remotion-video/SKILL.md, skills/remotion-video/references/api-and-patterns.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/shader-glsl.json` | iart-ai/webgl-animation-skills@e4430a8 (MIT) | skills/shader-glsl/SKILL.md, skills/shader-glsl/references/glsl-cookbook.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/shot-composition.json` | iart-ai/motion-design-skills@1af5229 (MIT) | skills/shot-composition/SKILL.md, skills/shot-composition/references/camera-and-grids.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/soundtrack.json` | iart-ai/javascript-animation-skills@096fc18 (MIT) | skills/soundtrack/SKILL.md, skills/soundtrack/references/ai-music.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/svg-animation.json` | iart-ai/web-animation-skills@4aeef54 (MIT) | skills/svg-animation/SKILL.md, skills/svg-animation/references/svg-techniques.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/threejs-animation.json` | iart-ai/webgl-animation-skills@e4430a8 (MIT) | skills/threejs-animation/SKILL.md, skills/threejs-animation/references/r3f-and-perf.md, skills/threejs-animation/references/resource-disposal.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
| `runtime/media/handbook/video-delivery-specs.json` | iart-ai/freelance-motion-skills@fbee875 (MIT) | skills/video-delivery-specs/SKILL.md, skills/video-delivery-specs/references/platform-specs.md, skills/video-delivery-specs/references/qc-checklist.md, skills/video-delivery-specs/references/repurposing-matrix.md, skills/video-delivery-specs/references/safe-areas.md | Yes: scoped reference excerpts; setup, provider and command material omitted or replaced with local procedures |
