---
name: darkmatter-ui
description: Use when building or migrating a signed-in app layout, sidebar or page, when asked to hand-write app navigation, or when previewing, installing or upgrading Darkmatter UI controls, templates or editable shadcn blocks.
---

# Darkmatter UI

## Check the source

Inspect the consumer's imports, lockfile, aliases, theme and installed exports. AppShell and Container require `@darkmatter-ui/react` 0.2.0 or a compatible later release. 0.1.0 has neither. Verify availability on npm or use the project's trusted local package. While pinned to 0.1.0, reuse an existing page wrapper and report the upgrade needed for the shell.

Use the local Darkmatter MCP. Call `search_components({query: "inbox"})` or browse with `{}`. Pass the returned guide slug to `get_component({id: "inbox"})` and `get_installation({id: "inbox"})`. Without MCP, check the local Docs preview, TSX examples and registry templates. Confirm props, dependencies and file targets. For previews, show the guide and trade-offs without editing. Report unverified APIs.

## Signed-in screens

Start from `app-starter` or reuse the existing `app-shell` layout and the matching overview, list, detail or settings template. Follow `darkmatter.md`.

- Put AppShell in the layout. Use AppSidebar with SidebarHeader, AppSwitcher, NavSearch, SidebarGroup and SidebarItem. In SidebarFooter put Settings left and ThemeToggle right on one row. Pass a single router link with `asChild`.
- Use AppHeader and HeaderAction for page actions, StatusBar with plain text StatusChip entries for status.
- Give each page one Container. AppShell sets its maximum from the scroll panel, `min(1216px + .65 * max(0px, 100cqi - 1200px), 1840px)`. Outside AppShell the maximum is 1240px. Never nest containers, add gutters or override spacing. Blocks fill their host.
- Use PageTitle for headings, OverviewGrid for a rail, StatGroup and Stat for metrics. Group Rows and ListRow in SectionCard with SectionLabel for subheadings. Use KeyValueRow for facts, MeterRow for progress and [Evil Charts](https://evilcharts.com) with `--dm-` tokens for charts.
- Import `@darkmatter-ui/react/styles.css` once at the root. Use one ThemeProvider, System by default. Render saved preferences on the server for first paint. Offer ThemeSwitch in settings.
- Never style a shell, sidebar, header, card or row locally. Add missing parts to the library and catalog first.

For migration, map the existing frame, navigation, titles, cards and rows to those parts. Preserve routes, permissions, data and actions. Delete replaced styles and obsolete fallbacks. Compare with a sibling app in light and dark at desktop and phone widths.

## Controls and editable blocks

Import shared controls from the package. For copied blocks, check Next App Router, React, TypeScript, Tailwind, pnpm and `components.json`. Use the documented local origin and pinned shadcn CLI with a versioned item URL or merge the `@darkmatter-ui` alias for `/r/<version>/{name}.json`. A scoped npm registry is separate. Inspect transitive paths for conflicts. Import Inbox under the configured components alias in `darkmatter/`. Supply stable message IDs and wire `onRead` and `onArchive` to authorized host actions.

Check compatibility before upgrading. Copied files stay independent. Preview each with shadcn `add <item> --diff <actual-file-path>`, merge selectively and review the lockfile.

## Verify

Run `darkmatter-ui check` in the app root. Explain deliberate exceptions inline with `// dm-ignore: reason`. Run typecheck, tests and build. Call the Skill tool with `mega-pack:pixel-audit`. Check sibling page alignment, keyboard focus, pointer actions, loading and error states, live System changes and saved overrides. Report gaps.
