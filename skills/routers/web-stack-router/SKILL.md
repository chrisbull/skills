---
name: web-stack-router
description: Use when requested by name, for a web stack specialist gap, or for web stack without Mega Pack.
---

# Web-stack router

Mega Pack is primary when available. Use this directory only if the user names it, a specific gap needs an exact specialist, or Mega Pack is absent (including plugin-only installs). Otherwise stop here. Never route back to Mega Pack or repeat a handoff.

1. Match one row to the missing expertise. The defaults below are tie-breakers, not automatic steps. Keep the caller’s scope and required project workflows. For read-only QA, report findings only: no fixes, file writes, baseline updates or other side effects.
2. Never use excluded or disabled skills or plugins, even by file path. Respect explicit exclusions from the user, project and host. For a manual-only skill (`disable-model-invocation: true` or `allow_implicit_invocation: false`), tell the user how to invoke it; never load it yourself. A hidden file, cache path or table entry is not permission to bypass a restriction.
3. For an enabled, model-invocable match, call the Skill tool with its exact listed name (or use the host’s native equivalent). Only consult a trusted, eligible file as a reference with explicit permission for this target; verify the active install for `*`, not merely the newest cache. Resolve relative references from its directory. If eligibility is uncertain or no match is available, note the gap and continue within scope without it. Do not install or enable anything.

Follow project Context7 rules for current library and API docs. For a pixel audit or after each batch of HTML, CSS, React frontend or UI component changes, call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` or `chrisbull-skills:pixel-audit` as listed (Codex: `pixel-audit`). Include tiny fixes, existing pages, states, styles, hooks, JSX/TSX and React JS/TS. If unavailable, inspect the affected render within scope and report evidence and gaps.

## TypeScript & React

Default for React components and hooks: ecc:react-patterns. For TypeScript types: omc:typescript-best-practices; ecc:typescript-patterns for compiler config and broader patterns.

| Skill | Use when | Path |
|---|---|---|
| React patterns (`ecc:react-patterns`) | Hooks, server/client boundaries, Suspense, forms, state choices | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/react-patterns/SKILL.md` |
| Composition patterns (`composition-patterns`) | Too many boolean props; compound components, reusable component APIs | `~/.config/skillshare/skills/_vercel-agent-skills/skills/composition-patterns/SKILL.md` |
| Frontend patterns (`ecc:frontend-patterns`) | General React/Next.js component, state and render review | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/frontend-patterns/SKILL.md` |
| View transitions (`react-view-transitions`) | Animating route or state changes with React's ViewTransition | `~/.config/skillshare/skills/_vercel-agent-skills/skills/react-view-transitions/SKILL.md` |
| TS best practices (`omc:typescript-best-practices`) | Type discipline: discriminated unions, satisfies, parse at boundaries | `~/.claude/plugins/cache/omc/oh-my-claudecode/*/skills/typescript-best-practices/SKILL.md` |
| TS patterns (`ecc:typescript-patterns`) | Strict tsconfig, generics, narrowing, async error typing | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/typescript-patterns/SKILL.md` |
| Next.js Turbopack (`ecc:nextjs-turbopack`) | Next.js 16+, Turbopack builds, dev speed, proxy.ts change | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/nextjs-turbopack/SKILL.md` |
| Vite (`ecc:vite-patterns`) | vite.config, plugins, HMR, env vars, library mode | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/vite-patterns/SKILL.md` |
| Bun (`ecc:bun-runtime`) | Bun as runtime, package manager or test runner; Bun vs Node | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/bun-runtime/SKILL.md` |
| TypeSafe AI (`typesafe-ai`) | Code calling TypeSafe decision models instead of prompt-and-parse | `~/.config/skillshare/skills/typesafe-ai/SKILL.md` |

## Backend, APIs & data

Default for REST endpoints: ecc:api-design. For module or public interface design beyond HTTP: api-and-interface-design.

| Skill | Use when | Path |
|---|---|---|
| REST API design (`ecc:api-design`) | Resource names, status codes, pagination, errors, versioning | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/api-design/SKILL.md` |
| Interface design (`api-and-interface-design`) | Stable public interfaces and module boundaries | `~/.config/skillshare/skills/_addyosmani/skills/api-and-interface-design/SKILL.md` |
| Backend patterns (`ecc:backend-patterns`) | Node, Express or Next.js API routes and server architecture | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/backend-patterns/SKILL.md` |
| Postgres (`ecc:postgres-patterns`) | Schema, indexes, RLS, or a slow Postgres query | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/postgres-patterns/SKILL.md` |
| Prisma (`ecc:prisma-patterns`) | Prisma schema, queries, transactions and its traps | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/prisma-patterns/SKILL.md` |
| Migrations (`ecc:database-migrations`) | Safe, reversible, zero-downtime schema changes and backfills | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/database-migrations/SKILL.md` |
| MCP servers (`ecc:mcp-server-patterns`) | Building or debugging an MCP server in Node/TypeScript | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/mcp-server-patterns/SKILL.md` |

## Performance

Default for React/Next.js speed: react-best-practices. For non-React or full-stack bottlenecks: performance-optimization. For a deployed Vercel bill or speed: vercel-optimize.

| Skill | Use when | Path |
|---|---|---|
| React best practices (`react-best-practices`) | React/Next.js performance: waterfalls, bundles, re-renders | `~/.config/skillshare/skills/_vercel-agent-skills/skills/react-best-practices/SKILL.md` |
| React performance (`ecc:react-performance`) | Same rule set, ECC edition; use if the above is unavailable | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/react-performance/SKILL.md` |
| Performance optimization (`performance-optimization`) | Measured performance work across frontend, backend and queries | `~/.config/skillshare/skills/_addyosmani/skills/performance-optimization/SKILL.md` |
| Vercel optimize (`vercel-optimize`) | Cutting cost or latency on a deployed Vercel project | `~/.config/skillshare/skills/_vercel-agent-skills/skills/vercel-optimize/SKILL.md` |

## Testing

| Skill | Use when | Path |
|---|---|---|
| React testing (`ecc:react-testing`) | Component tests with Testing Library, Vitest/Jest, MSW | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/react-testing/SKILL.md` |
| E2E testing (`ecc:e2e-testing`) | Playwright tests, page objects, flaky E2E in CI | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/e2e-testing/SKILL.md` |

## Security

Default for hardening code: security-and-hardening. For a checklist before shipping auth, payments or endpoints: ecc:security-review.

| Skill | Use when | Path |
|---|---|---|
| Security hardening (`security-and-hardening`) | Auditing input handling, auth, secrets for vulnerabilities | `~/.config/skillshare/skills/_addyosmani/skills/security-and-hardening/SKILL.md` |
| Security review (`ecc:security-review`) | Checklist for auth, user input, secrets, payment features | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/security-review/SKILL.md` |

## Deploy, CI & operations

Default for deploying to Vercel: deploy-to-vercel; vercel-cli-with-tokens when auth is token-based (CI, no login). For general pipelines: ci-cd-and-automation.

| Skill | Use when | Path |
|---|---|---|
| Deploy to Vercel (`deploy-to-vercel`) | "Deploy my app" to Vercel | `~/.config/skillshare/skills/_vercel-agent-skills/skills/deploy-to-vercel/SKILL.md` |
| Vercel CLI tokens (`vercel-cli-with-tokens`) | Vercel CLI with token auth, no interactive login | `~/.config/skillshare/skills/_vercel-agent-skills/skills/vercel-cli-with-tokens/SKILL.md` |
| CI/CD (`ci-cd-and-automation`) | Setting up or changing build and deploy pipelines | `~/.config/skillshare/skills/_addyosmani/skills/ci-cd-and-automation/SKILL.md` |
| Deployment patterns (`ecc:deployment-patterns`) | Health checks, rollbacks, containerized deploy workflows | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/deployment-patterns/SKILL.md` |
| Docker (`ecc:docker-patterns`) | Writing or reviewing Dockerfiles and Compose services | `~/.claude/plugins/cache/skillshare-ecc-*/ecc/*/skills/docker-patterns/SKILL.md` |
| Observability (`observability-and-instrumentation`) | Adding logging, metrics, tracing, alerts | `~/.config/skillshare/skills/_addyosmani/skills/observability-and-instrumentation/SKILL.md` |
| Shipping & launch (`shipping-and-launch`) | Production launch readiness checklist | `~/.config/skillshare/skills/_addyosmani/skills/shipping-and-launch/SKILL.md` |
