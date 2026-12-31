---
name: darkmatter-ui
description: Use when creating or laying out a page in an app that uses Darkmatter UI, or when choosing, previewing, installing, composing or upgrading Darkmatter UI controls or editable shadcn blocks, including work in apps that already use @darkmatter-ui/react or the @darkmatter-ui registry.
---

# Darkmatter UI

## Find the smallest fit

Use the local `darkmatter-ui` stdio MCP when available. Call `search_components({query: "inbox"})` (or `{}` to browse). Pass the returned lower-kebab-case guide slug to `get_component({id: "inbox"})` and, for setup, `get_installation({id: "inbox"})`. These tools only read the catalog. Review instructions, dependencies and file targets before running anything.

Without MCP, use the local Docs app or the sibling `darkmatter-ui` checkout: `README.md`, `apps/docs/app/docs/catalog.ts`, `apps/docs/content/docs` and `apps/docs/examples`. Use the guide's live preview and TSX source to confirm behavior, exports and props against the installed version. For a preview request, return the guide and trade-offs without editing. If no trusted local source confirms an API or install target, report the gap instead of guessing or using a public substitute.

## Integrate in the consumer

Check the app's existing imports, lockfile, aliases and theme first.

### Page container

Put every new page's content in exactly one `Container` from `@darkmatter-ui/react` (guide slug `container`) or apply `dm-container` to the page's `main`. Prefer the shared layout so pages inherit it. Never nest containers. In existing apps, reuse the container on the page you touch. Leave unrelated pages alone unless asked.

The container centers content at up to 1240px (`--dm-page-width`) with `clamp(20px, 4vw, 60px)` on each side (`--dm-page-gutter`). Don't set per-page max-widths, side padding or centering. Limit long text to about 760px and align it to the container's left edge. Each page sets its own vertical spacing.

Keep full-window shells (Workspace, sidebar shells and window-filling boards) full width. Ordinary pages inside the shell's content area still use the container. Blocks fill the available space. Their host page supplies the container.

Check the installed package's exports. Published 0.1.0 lacks `Container`. If missing, use the class and add this rule once to the app's global CSS. Remove the fallback after upgrading to a version that provides it.

```css
.dm-container { box-sizing: border-box; width: min(1240px, 100% - 2 * clamp(20px, 4vw, 60px)); margin-inline: auto; }
```

### Controls and blocks

- **Shared control** (e.g. the `date-range-picker` guide): install a compatible version of `@darkmatter-ui/react` from public npm (0.1.0). Use its public exports. Import `@darkmatter-ui/react/styles.css` once in the root layout. Follow the guide's `ThemeProvider` and client boundaries for interactive controls and portals.
- **Editable block** (e.g. `Inbox`): check the documented Next App Router, React, TypeScript, Tailwind and pnpm prerequisites and initialized `components.json`. Install blocks from the local app. Get its loopback origin from the manifest and docs. If the block guide requires a local npm source, scope it to `@darkmatter-ui:registry` in the project’s `.npmrc` and preserve other settings. Use the pinned shadcn CLI with the versioned local item URL, or merge the separate `@darkmatter-ui` registry alias pointing to `/r/<version>/{name}.json` on that origin. The npm scope alone doesn't register it. Inspect transitive files for collisions first. Import the copied block from the configured components alias under `darkmatter/`; it doesn't create a page. Load the same shared stylesheet once.

Wire real app data and callbacks instead of demo fixtures. For `Inbox`, pass `messages` with stable IDs and connect `onRead` and `onArchive` to host actions. Keep persistence and authorization in the app.

## Upgrade and verify

Check the local compatibility table and preserve pending edits. Update only the package within the supported range; copied blocks don't update with it. For source changes, preview the target version with shadcn `add <item> --diff <actual-file-path>` per affected file. Decline overwrite prompts and merge selected changes by hand. Review source and lockfile diffs.

For every new, composed or changed component or block, audit the rendered result before sign-off. Call the Skill tool with `mega-pack:pixel-audit`.

On phone and desktop, check that the new page's left and right content edges match a sibling page.

Run the consumer's typecheck, relevant tests and build. Exercise the actual screen with pointer and keyboard, including focus return, narrow layout and applicable loading/error states. Check System on first paint and live changes, plus Light and Dark overrides. Report what changed, what passed and what couldn't be verified.
