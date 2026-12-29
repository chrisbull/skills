# Checking MegaPack replacements

Start with the [scope](megapack-scope.md), [current trial record](../plugins/mega-pack/benchmarks/README.md) and [operational checks](../plugins/mega-pack/OPERATIONS.md). The original pre-build scan counted duplicate installations, translations and other harnesses. Its weighted estimates are not coverage percentages for the plugin. The original planning snapshot remains in Git history.

## How to compare a workflow

1. **Inventory the original.** Record the immutable source revision, primary instructions, nested references, scripts, templates, agents, hooks, defaults and optional integrations. Identify all callers, sibling skills and shared files before judging any one package.
2. **Find the replacement.** Follow the same route the host will use. Check each authorized exact section, including references sharing a body. Confirm that disabled entries stay unavailable and that the result includes every required support file. Search results alone do not establish coverage.
3. **Compare the work.** Exercise the original and replacement on the same safe fixture where possible. Record the expected output, limits, negative controls and unsupported host actions. Separate a command name difference from a lost operation. Never copy unsafe behavior just to satisfy an old assertion.
4. **Keep the measurements distinct.** The retained set has 253 scenarios and 868 assertions. The separate direct set has 13 scenarios and 39 assertions. They measure guidance. Registration checks, actual exports, saved evidence and side-by-side comparisons answer different questions. Do not combine them into a single parity percentage.
5. **Record regressions.** When a section changes, reassess all affected inputs, including prior passes. Use independent responses and judges without a new word limit. Preserve prompts, assertions and unchanged grades. Keep incomplete cases visible and their original sources on hold.

## Check the installed files

From a trusted checkout of the release, run `node scripts/check-installed.js` with trusted `git` and `claude` on `PATH`. This checks the default macOS user installation, not a custom cache or a project override. It asks Claude for the enabled user record and compares the installed files to **committed** `HEAD:plugins/mega-pack`, not the working directory. Don't update the cache or switch branches during the check.

A successful result gives the Git tree ID, version, file and executable counts. Python scripts invoked through an interpreter count as files, not necessarily executables. A missing planner, stale file, extra payload, link or mode change fails the check. Numeric regular files in Claude's `.in_use/` are host bookkeeping. No plugin code runs. `otherEnabledRecords` counts other enabled listings with the same plugin name; it does not determine which commands the host loaded. Check those in a fresh session. Never repair the cache by hand.

### Scope change · 0.35.0

Four integrations left the distribution. The previous release at `04b88cf` records the full 414 scenarios and 14 direct cases, including those no longer in scope. Excluding a case does not turn it into a pass. The four separately managed originals stay inactive; this release neither removes them nor resumes their integration.

Check the distribution itself: `node --test scripts/collection-scope.test.js` checks missing payloads, unavailable reads and the shared visual helpers. Check the remaining [trials and limitations](../plugins/mega-pack/benchmarks/README.md) separately from the installed file comparison. Existing custom activation policies that refer to removed IDs can fail closed; review those entries without relaxing any other exclusions.

### Source decisions on the release machine · 2026-12-28

The two browser packages were retired after the 0.34.1 checks. Their replacements remain included. See the [media inventory](../plugins/mega-pack/benchmarks/media-source-audit.md) for the source pins.

| Source | Git pin | Manager decision and scope |
| --- | --- | --- |
| Web animation | `4aeef54` | Removed. For cases 2, 6 and 22 accept useful reduced-motion feedback, a persistent layout with immutable banner data, and measured compositing. Not a promise of arbitrary page exits or a universal rendering cost. |
| WebGL animation | `e4430a8` | Removed. For cases 15 and 17 accept verified spatial links and compiler, linker and pixel checks. No fixed particle cutoff or diagnosis from black pixels alone. |

The browser sources contain 42 and 20 tracked files respectively. At the pinned revisions all 12 primary guide and 15 reference blob IDs matched their delivered handbook records. The installed reader returned all 27 exact topics. The five disputed [browser cases](../plugins/mega-pack/benchmarks/webmotion-boundaries.md) passed their 18 operational probes. Those results describe behavior, not a retroactive pass on the original instructions.

## Browser host checks

Run these optional repository checks only on **reviewed** examples, with trusted, already installed local libraries. They execute code from the selected guide. Verify the installation first and use a clean test environment with no secrets. They are separate from the portable tests: no dependency downloads or changes to the installed plugin are required. A missing prerequisite is not a passing result.

Set `MEGAPACK_TEST_PLUGIN` to the absolute path of the verified plugin root and `MEGAPACK_TEST_PLAYWRIGHT` to the absolute path of a local `playwright-core` or `playwright` package. The checks use Chrome. For the graphics check, set `MEGAPACK_TEST_THREE` to the `three` package root, including its `build/three.module.js` and `build/three.core.js` files. Run `node scripts/probe-webgl-host.js` from this repository.

On 0.34.0 with Chrome 159, Playwright Core 1.64.1 and Three.js 0.185.1, the real renderer exercised the bundled field and 50,000 snow points in one draw per scene. At 320 and 1280 CSS px with device pixel ratios 1 and 3 (rendering capped at 2), the field changed over time, replay matched byte for byte, and disposal released the resources. At 320 px and ratio 1 the center was `[224,148,44,255]`; dropping the output conversion produced `[190,76,6,255]` and failed. Freezing time failed the motion check. A linked black frame was distinct from a broken fragment shader. These are automated framebuffer checks, not a visual assessment or a guarantee of frame rate on another device.

For the route check set `MEGAPACK_TEST_NEXT_MODULES` to an absolute `node_modules` directory with compatible `next`, its native `@next/swc` binary, `motion`, `react`, `react-dom`, `typescript`, `@types/node` and `@types/react`. Run `node scripts/probe-route-host.js` from a writable checkout. The probe builds an isolated fixture from the three TSX examples, listens temporarily on loopback and removes the fixture on exit. It does not start your own application.

On Next 16.4.6, React 19.3.1 and Motion 15.0.3 the layout kept the banner through a real Link navigation, the streamed loading state and browser Back at 320 and 1280 CSS px. The old title stayed visible for 8–9 exit frames before the new title settled. Putting the same component inside a template lost the original banner on all four transitions. This checks app-owned banner data, not arbitrary outgoing server content. Inspection covered Chrome at default zoom and the fixture theme, not other browsers or themes.

Separately, on a five-band RGB PNG (120×60), the pinned Sharp converter and installed FFmpeg converter returned identical text for defaults, inversion, a ten-digit ramp and a two-character ramp at 40 columns. Both rejected a corrupt PNG. The installed run had no read access to the pinned script or Sharp. Different resampling kernels need not agree on other images.

### Browser acceptance · 0.34.1

An independent comparison of the two pins covered all twelve workflows, including their shared helpers. It identified two issues that name-only checks and server-based screenshots missed:

- **Discovery:** Seven everyday requests, including `layout thrashing FLIP` and `backdrop-filter`, missed the intended first result in at least one search scope. The regression in `runtime/test_collections.py` checks the work description and guide name for all twelve, both without a domain and within the owning domain. Disabled, excluded and unrelated searches are separate controls.
- **File capture:** An adjacent ES module loaded through an import map failed on a local file in Chrome (`Failed resource: script`). No frames were published. The [offline capture recipe](../plugins/mega-pack/runtime/media.md#capture-a-local-threejs-module) uses an existing esbuild 0.25.12 and Three.js 0.180.0 in this trial. At 0, 0.5 and 1 seconds the three inspected 1280×720 PNGs showed a moving ridge, with center RGB values `[223,148,44]`, `[177,134,48]` and `[146,126,55]`. Recheck the decoded pixels, not just filenames. The layout also fit 320×540 and 1280×540 under reduced motion. The renderer probe passed all four width/ratio pairs with this second Three.js release. No browser security exception or network dependency was needed for capture.

### Installed and rechecked · 0.34.1

Release `54c8f86` matched the installed 696 files and seven executable modes. Fresh Claude startup registered 62 skills, two commands and three agents once each. The source suites passed 607 runtime, 12 catalog, 407 plugin Node and 19 repository tests. An earlier visual test timed out under load; it passed in isolation and the full plugin suite passed serially without skipping tests.

The decision above applies only to these two pinned browser packages on this machine. It follows a separate review of every sibling and helper, the five case decisions, real host runs and the installation checks, not a change to the original grading rules. Before removal both public recovery pins matched, with no local-only work or incoming bindings. Skillshare moved both checkouts to its recovery trash. Sync changed no unrelated bindings or other skill records. For recovery during retention, use `skillshare trash restore <name>` with `_iart-ai-web-animation-skills` or `_iart-ai-webgl-animation-skills`, verify the pin and preview sync before applying it.

After removal, the installed MCP returned all 48 first hits and all 27 exact topics with network, source and recovery store reads blocked. The digest of the delivered content, reference and tool descriptors matched the pre-removal reader. All 25 referenced files were present. Separately, the four Next transitions, four Three.js cases and 83 installed browser tests passed. The installed 151-check report matched the release checkout byte for byte. These reruns are not additional source tests.

## Superpowers on Claude Code for macOS

The comparison target is [obra/superpowers v7.1.0](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195). The release machine's disabled, account-synced installation matched the 239 Git blobs at this revision, excluding host usage markers. The public tag resolves to that commit and the complete tree is recoverable there. This is not a Skillshare checkout. The local decision concerns only that disabled registration, not other clients of the account, project-local guides or the separate design plugin.

- Of the 81 files under `skills/`, 15 are primary guides. The [comparison](../plugins/mega-pack/benchmarks/README.md#superpowers-710) accounts for the other 66 and links their local checks. No separate Claude agent, command or MCP installation is required by the original. Its four hook files cover the Claude and Cursor registrations, launcher and startup script. On this Mac the relevant event is synchronous Claude SessionStart. Leave the replacement off by default, as the original is already disabled. Test `start` independently of the opt-in Stop warning.
- The other 154 files are distribution metadata, non-Claude integrations, tests, documentation, artwork and contributor tools. They are not 154 additional workflow steps. Do not claim to replace another host's installer, a live preview service or a host's native `/superpowers:` namespace. Older plans naming methods can pass those names to [local lookup](../plugins/mega-pack/OPERATIONS.md#workflow-lookup). Do not edit a historical plan, project-local skill or unrelated plugin to remove this account binding.
- Before removal, recheck the version, tree, recovery tag and all bindings. Verify fresh Claude startup, the actual registered command with synthetic events, the installed MCP and workflow helpers with original access denied, and disabled lookup controls. A missing or changed source, an enabled dependent client, a private modification, or an incomplete new trial reopens the decision. If approved, use only the account owner's supported controls and repeat the checks after removal. Do not delete a synced cache directory.

## Before turning an original off

- Verify the installed version, all linked files and the host’s active binding, not just the repository checkout. Use synthetic data, private output directories and local tools for repeatable checks. Do not buy provider calls or deploy for verification.
- Check the whole source, not just one matching name. Reject incomplete, modified, shared or unaccounted-for sources. A passing trial does not clear an independent hold. Verify the recovery path and authorization before previewing removal.
- Use the owning manager to remove only the reviewed binding. Confirm other targets and unrelated files are unchanged. Recheck the installed workflows after removal. Flag any separate host-managed overlap rather than editing a cache by hand.
