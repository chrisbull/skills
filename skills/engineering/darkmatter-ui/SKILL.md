---
name: darkmatter-ui
description: Use when choosing, previewing, installing, composing or upgrading Darkmatter UI controls or editable shadcn blocks, including work in apps that already use @darkmatter-ui/react or the @darkmatter-ui registry.
---

# Darkmatter UI

## Find the smallest fit

Use the local `darkmatter-ui` stdio MCP when available. Call `search_components({query: "inbox"})` (or `{}` to browse). Pass the returned lower-kebab-case guide slug to `get_component({id: "inbox"})` and, for setup, `get_installation({id: "inbox"})`. These tools only read the catalog. Review instructions, dependencies and file targets before running anything.

Without MCP, use the local Docs app or the sibling `darkmatter-ui` checkout: `README.md`, `apps/docs/app/docs/catalog.ts`, `apps/docs/content/docs` and `apps/docs/examples`. Use the guide's live preview and TSX source to confirm behavior, exports and props against the installed version. For a preview request, return the guide and trade-offs without editing. If no trusted local source confirms an API or install target, report the gap instead of guessing or using a public substitute.

## Integrate in the consumer

Check the app's existing imports, lockfile, aliases and theme first. Keep distribution private: derive the loopback origin from the local app manifest and docs. Route only `@darkmatter-ui:registry` to its `/local-npm/` in the project's `.npmrc`. Preserve other settings and the default registry. Never publish or distribute local artifacts or loopback lockfiles.

- **Shared control** (e.g. the `date-range-picker` guide): use the compatible `@darkmatter-ui/react` package and its public exports, not copied internals. Import `@darkmatter-ui/react/styles.css` once in the root layout. Follow the guide's `ThemeProvider` and client boundaries for interactive controls and portals.
- **Editable block** (e.g. `Inbox`): check the documented Next App Router, React, TypeScript, Tailwind and pnpm prerequisites and initialized `components.json`. Use the pinned shadcn CLI with the versioned local item URL, or merge the separate `@darkmatter-ui` registry alias pointing to `/r/<version>/{name}.json` on that origin. The npm scope alone doesn't register it. Inspect transitive files for collisions first. Import the copied block from the configured components alias under `darkmatter/`; it doesn't create a page. Load the same shared stylesheet once.

Wire real app data and callbacks instead of demo fixtures. For `Inbox`, pass `messages` with stable IDs and connect `onRead` and `onArchive` to host actions. Keep persistence and authorization in the app.

## Upgrade and verify

Check the local compatibility table and preserve pending edits. Update only the package within the supported range; copied blocks don't update with it. For source changes, preview the target version with shadcn `add <item> --diff <actual-file-path>` per affected file. Decline overwrite prompts and merge selected changes by hand. Review source and lockfile diffs.

For every new, composed or changed component or block, audit the rendered result before sign-off. Call the Skill tool with `_chrisbull__skills__engineering__pixel-audit` (skillshare) or the listed plugin equivalent, e.g. `chrisbull-skills:pixel-audit`.

Run the consumer's typecheck, relevant tests and build. Exercise the actual screen with pointer and keyboard, including focus return, narrow layout and applicable loading/error states. Check System on first paint and live changes, plus Light and Dark overrides. Report what changed, what passed and what couldn't be verified.
