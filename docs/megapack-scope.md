# MegaPack scope

Install [MegaPack](../plugins/mega-pack/README.md) through Claude Code, not as a second set of linked skills. This document supersedes the original planning inventory. Its counts and proposed dependencies were not an acceptance test. The [manifest](../plugins/mega-pack/.claude-plugin/plugin.json) defines the shipped components; the [coverage plan](megapack-coverage-plan.md) defines how to check them.

## Included

- 24 flat guides, including the router and doctor, and 38 standalone skills. Domain guides use nine local collections with 212 approved procedures. A playbook ID is a lookup key, not another installed skill or slash command.
- Two commands: `feature-dev` and `revise-claude-md`. Feature development is explicitly invoked. Use one controller per task. Exploration, architecture and review use the three bundled code agents. Proposed instruction changes need approval.
- A [read-only MCP server](mega-pack-mcp-design.md), local Python lookup, media tools and visual starters and exporters. Only a permitted exact lookup delivers the associated workflow and tool paths. Read the tool-specific instructions before acting.
- [Media reference handbooks](../plugins/mega-pack/runtime/media.md#look-up-a-reference): 48 optional topics for 17 web motion procedures. The current procedure overrides historical notes. Lower thirds and kinetic typography remain separate `craft` procedures. A lookup never installs libraries or grants permission to publish or spend.
- The [visual toolkit](../plugins/mega-pack/toolkit/visual/USAGE.md) includes local screenshots for reviewed pages and slide decks. It supports passive HTML on stdout and deterministic stills from reviewed film sources.
- Prompt suggestions and optional session hints. Leave optional checks off by default. Allowed operations must not be interrupted by diagnostics. See [operations](../plugins/mega-pack/OPERATIONS.md) for controls and recovery.

## Deferred

Do not add a deferred capability without an explicit decision. This includes additional orchestration loops, ambient background agents, global settings changes, automatic dependency installation, persistent monitoring, account or browser-profile imports, broad command-blocking hooks and automatic publication. A local queue, timer or review record does not schedule, launch or cancel anything in a host.

Host-only integrations, platform-specific scanners and licensed tools remain separate prerequisites where stated. Do not promise live provider, browser, native application or deployment behavior based on a written procedure. Use approved adapters only. A provider key or saved plan is not permission to spend, upload or publish. Where a step is not supported, state the gap; do not fall back to an original installation.

## Acceptance checks for the build

1. Match every component on disk to the manifest. Register, document and test the route for each new skill. Keep the two invocation settings consistent. Exercise both permitted and disabled lookups.
2. Start copied work from pinned Git objects. Preserve [credits](../plugins/mega-pack/CREDITS.md), licence notices, change markers and upstream blob IDs. Never source product files from a modified local installation.
3. Run repository, packaging, runtime and routing tests and strict plugin validation. Verify the actual installed contents and critical paths in fresh processes. A process started before an update can still serve old procedures.
4. For changed workflows, preserve failures and test the real local tools, including failure paths. Keep unverified, mixed or modified originals until their remaining work is accounted for. A coverage score alone never authorizes removal.
