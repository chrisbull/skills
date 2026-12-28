# Checking MegaPack replacements

Start with the [scope](megapack-scope.md), [current trial record](../plugins/mega-pack/benchmarks/README.md) and [operational checks](../plugins/mega-pack/OPERATIONS.md). The original pre-build scan counted duplicate installations, translations and other harnesses. Its weighted estimates are not coverage percentages for the plugin. The original planning snapshot remains in Git history.

## How to compare a workflow

1. **Inventory the original.** Record the immutable source revision, primary instructions, nested references, scripts, templates, agents, hooks, defaults and optional integrations. Identify all callers, sibling skills and shared files before judging any one package.
2. **Find the replacement.** Follow the same route the host will use. Check each authorized exact section, including references sharing a body. Confirm that disabled entries stay unavailable and that the result includes every required support file. Search results alone do not establish coverage.
3. **Compare the work.** Exercise the original and replacement on the same safe fixture where possible. Record the expected output, limits, negative controls and unsupported host actions. Separate a command name difference from a lost operation. Never copy unsafe behavior just to satisfy an old assertion.
4. **Keep the measurements distinct.** The historical set has 414 scenarios and 1,536 assertions. The separate direct set has 14 scenarios and 42 assertions. They measure guidance. Registration checks, actual exports, saved evidence and side-by-side comparisons answer different questions. Do not combine them into a single parity percentage.
5. **Record regressions.** When a section changes, reassess all affected inputs, including prior passes. Use independent responses and judges without a new word limit. Preserve prompts, assertions and unchanged grades. Keep incomplete cases visible and their original sources on hold.

## Check the installed files

From a trusted checkout of the release, run `node scripts/check-installed.js` with trusted `git` and `claude` on `PATH`. This checks the default macOS user installation, not a custom cache or a project override. It asks Claude for the enabled user record and compares the installed files to **committed** `HEAD:plugins/mega-pack`, not the working directory. Don't update the cache or switch branches during the check.

A successful result gives the Git tree ID, version, file and executable counts. Python scripts invoked through an interpreter count as files, not necessarily executables. A missing planner, stale file, extra payload, link or mode change fails the check. Numeric regular files in Claude's `.in_use/` are host bookkeeping. No plugin code runs. `otherEnabledRecords` counts other enabled listings with the same plugin name; it does not determine which commands the host loaded. Check those in a fresh session. Never repair the cache by hand.

### Verified release: 0.32.0 · 2026-12-27

Plugin tree `9f3afe38a94ae7dab0602a4b3c43ae6c66c217e6` at `7e024bb`: 685 files matched, seven executable. Fresh Claude startup without a plugin override showed 62 skills, two explicit commands and three agents. A second listing had no installed manifest. The host also exposed a separately synced copy of `frontend-design` with identical instructions and skill licence, not a Skillshare link.

- **Execution:** The source and installed [workflow runner](../plugins/mega-pack/benchmarks/README.md) produced byte-identical reports from separate empty homes. All 150 local probes passed. Of the 54 historical misses, 12 have scoped equivalents, 25 alternatives and 17 still require host checks. This did not change the historical grades. The normal installed `--run` JSON on this release had SHA-256 `a0e73b672a161d6cc944cf2ec8bdc1b5d7a22cec55c6093dbf3e736b803e3791`.
- **Negative controls:** A missing button and a CSV leaking April both failed. A fresh reviewer independently parsed the corrected March file. New Chrome downloads at 390 and 1440 CSS px on the reviewed revision matched the two expected March rows, quoting and suggested filename. This closed only the synthetic proof. A separate swipe test rejected mouse input on a phone layout and touch on a desktop layout. Browser input cannot establish physical feel.
- **Isolation:** A separate macOS profile denied reads of 53 roots including managed sources, alternate caches, synced plugins and checkout plugins. All 53 access probes were denied. The API, CLI and MCP agreed on all 307 procedures and 85 unique references. Under this extra profile only 120 of 150 execution probes passed. The control profile with no path denials produced the same 30 failures and identical JSON; a browser reproduction failed at `browser.newPage: Target crashed` under both profiles. Those 30 remain unverified under read denial, not additional passes.
- **Removal:** The six craft and eleven build cases marked `host-required` in the [craft](../plugins/mega-pack/benchmarks/acceptance-craft.json) and [build](../plugins/mega-pack/benchmarks/acceptance-hundredx.json) records need separate evidence. The [media inventory](../plugins/mega-pack/benchmarks/media-source-audit.md) still has five retained originals without direct skill links. No new source was cleared by this release.

### Verified release: 0.33.0 · 2026-12-27

Plugin tree `ff59cd3ce26bfa6d8b68b5eb627a385521c3b68b` at `14a09cf`: 688 files matched, seven executable. A fresh Claude startup registered all 62 skills, two commands and three agents once each. Source and installed execution reports matched (SHA-256 `6e89dd74bf89e246267e52fa9d8a2ae686a00fc8a2723cbe21739e8995ef94ba`): 151 passing local probes for the 54 historical misses, covering 12 scoped equivalents, 26 alternatives and 16 host-required cases. A separate read-denial exercise covered lookup and inventory, not the full browser suite. Neither result establishes that every upstream script shipped.

### Build companion comparison · 2026-12-27

All six `skills/100x/assets/` blobs match between `37253f2` and `37ee2d6`. The [build companions](../plugins/mega-pack/toolkit/hundredx/USAGE.md#build-companions) replace four missing programs and cover two additional operations without installing the older package. Compare the pinned and bundled tools in separate private fixtures with network denied:

- **Assets:** one real 40×32 PNG passes. Another frame with identical bytes fails. A 36×32 second frame fails the size check.
- **Economy:** compare the default report, a dead start (`TAPS=0`) and a late stall (`GROWTH=2`). The last two must fail.
- **Money:** run the sample unchanged, then remove the allocation of remainder cents. Both checks caught that defect on input zero, seed `20260101`, total `8738438040`, 44 parts.
- **State model:** compare the complete order example with `MAX_STATES=1`. A cutoff must leave progress undecided, not proven.

Two deliberate differences: the [response check](../plugins/mega-pack/toolkit/hundredx/USAGE.md#response-freshness) keeps retrieval separate. On a loopback server the two versions agreed on current, stale, empty, malformed and HTTP 503 responses. Only the bundled tool rejected a timestamp 24 hours in the future. Browser replay accepts synthetic JSON, not arbitrary initialization code or real user saves. With the original example’s synthetic save shape and a count derived from its gem total, the first page script saw the correct count in two viewports. A one-unit error failed the same assertion and produced no success receipt.

Run `node --test plugins/mega-pack/tests/*companion*.test.js plugins/mega-pack/tests/state-shots.test.js` with the trusted browser prerequisites and `python3 -IB -m unittest discover -s plugins/mega-pack/runtime -p test_build_snapshot.py`. These checks don't change the original guidance grades or release any source hold.

### Verified release: 0.34.0 · 2026-12-28

At `3f3b9c4`, `node scripts/check-installed.js` matched all 696 files and seven executable modes to plugin tree `0ccfb7742cb8273299340aee5a7f474599a277e2`, including after the tests. A fresh Claude initialization with no model turn and no plugin override registered all 62 skills, two commands and three agents exactly once. The separate synced frontend skill remains outside Skillshare. All 26 selected additions have their own instructions and agent metadata plus 66 supporting files between them.

- **Actual use:** 605 runtime, 12 catalog, 407 plugin Node and 19 repository Node tests passed in the checkout. Portable installed reruns passed 529 runtime, 12 catalog and 347 Node tests. Don't add reruns to the source total. The normal installed and source workflow reports again matched the 0.33 digest, with 151 local probes passing. The history fixture for the citation test was the release checkout, not an original skill package.
- **Without the originals:** With network and original checkout reads denied, the installed build companions passed 41 tests and all six search → exact read paths returned the correct tools over MCP. Under read denial covering 31 roots, the installed reader returned all 307 approved procedures and 85 distinct handbook topics (121 reads including aliases), withheld content and tools on 27 excluded map rows, and routed all 38 standalone names. Separate offline exercises ran the six scripts from the selected additions: contrast CLI and MCP, two inventory scanners, the planning workspace initializer and the one-turn planner. Wrong contrast, a session mismatch and an attempted overwrite failed as expected. No reminder was created. With no catalog in a private home, synthetic `SessionStart`, `Stop` and neutral `UserPromptSubmit` calls to the installed hook commands exited zero with no output.
- **Limit:** The full Chrome suite passed normally, not inside a second macOS sandbox. A blank page without plugin code reproduced `browser.newPage: Target crashed` with an additional allow-default profile and with read denials, but opened normally without the outer profile. Do not disable the browser sandbox to get a green run.
- **External evidence:** The five [media cases](../plugins/mega-pack/benchmarks/acceptance-craft.json) require verification in Adobe authoring/encoding tools, a native player or an authorized music workflow. The eleven [build cases](../plugins/mega-pack/benchmarks/acceptance-hundredx.json) cover actual scheduling, host configuration, model and cost approvals, independent project acceptance and physical gesture evaluation. Selecting just those 16 cases with the installed workflow runner passed all 43 associated local checks. None involved activating a live service. These are not 16 missing scripts. A local test cannot grant access or stand in for the operator.

**Independent review in practice (`hundredx-40`).** The first route probe counted an entrance as evidence of an exit. A separate reviewer flagged it, the builder fixed it and a fresh review checked the diff and the rerun. With entrance enabled but forward exit removed, the corrected probe failed with `no in-flight exit observed for Trail guide`. On the installed example it passed Link and Back at both widths. The installed `check.py review` accepted that round and rejected three controls: the builder reviewing their own work, no decision and a failed recheck. This demonstrates the review step for this feature, not a way to establish independence from session names alone. It does not change the historical grade or validate other host actions.

### Source decisions on the release machine · 2026-12-28

All six checkouts were clean and unlinked in Claude, Cursor, the universal skill directory and Codex. After the 0.34.1 checks the manager removed the two browser packages. The other four remain unlinked. See the [media inventory](../plugins/mega-pack/benchmarks/media-source-audit.md) for the full media pins. No collection grade has been changed.

| Source | Git pin | Manager decision and scope |
| --- | --- | --- |
| Generative illustration | `0663e9c` | Local drawing and importing an asset do not establish arbitrary remote generation. |
| JavaScript animation | `096fc18` | Timed callbacks and local rendering are not the upstream arrangements or live audio generation. |
| Motion design | `1af5229` | Real native playback, editing and encoding are separate from Chrome and host doubles. |
| Web animation | `4aeef54` | Removed. For cases 2, 6 and 22 accept useful reduced-motion feedback, a persistent layout with immutable banner data, and measured compositing. Not a promise of arbitrary page exits or a universal rendering cost. |
| WebGL animation | `e4430a8` | Removed. For cases 15 and 17 accept verified spatial links and compiler, linker and pixel checks. No fixed particle cutoff or diagnosis from black pixels alone. |
| Build toolkit | `37253f2` | Compared with `37ee2d6`, the six assets and launcher match, but 13 primary guides, 16 references and 38 library files differ. Keep the checkout for the open host checks. |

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

### Task search check · 0.34.2

Knowing the exact ID hid a discovery problem. On the 0.34.1 installation only the Android query below found its target in the first three results. With the fix, all seven returned the right first result both with and without the listed domain. Separate tests cover independent feature review and generic terms such as “sprite” that must not switch to illustration.

Repeat with `playbook_search` on each topic, then `playbook_read` on the first returned ID. Check the actual instructions, not just the title:

| Search topics (one at a time) | Domain | Expected guide and content |
| --- | --- | --- |
| `generate an illustrated sprite`, `bouquet poppy sprite`, `narrated portrait` | design | `craft:generative-illustration`: sprite generator, poppy motif and narrated 12.5-second portrait |
| `render queue Media Encoder` | media | `craft:after-effects`: queue and encoding instructions |
| `Lottie iOS playback`, `Lottie Android playback` | frontend | `webmotion:lottie-animation`: native player controls and frame checks |
| `set up 100x` | agents | `hundredx:100x-setup`: model, effort and judge choices |

Exact reads for all 307 procedures kept the same content and tool descriptors as 0.34.1. Finding a procedure does not run the native software, authorize a provider or lift any of the four remaining source holds.

## Before turning an original off

- Verify the installed version, all linked files and the host’s active binding, not just the repository checkout. Use synthetic data, private output directories and local tools for repeatable checks. Do not buy provider calls or deploy for verification.
- Check the whole source, not just one matching name. Reject incomplete, modified, shared or unaccounted-for sources. A passing trial does not clear an independent hold. Verify the recovery path and authorization before previewing removal.
- Use the owning manager to remove only the reviewed binding. Confirm other targets and unrelated files are unchanged. Recheck the installed workflows after removal. Flag any separate host-managed overlap rather than editing a cache by hand.
