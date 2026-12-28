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

## Before turning an original off

- Verify the installed version, all linked files and the host’s active binding, not just the repository checkout. Use synthetic data, private output directories and local tools for repeatable checks. Do not buy provider calls or deploy for verification.
- Check the whole source, not just one matching name. Reject incomplete, modified, shared or unaccounted-for sources. A passing trial does not clear an independent hold. Verify the recovery path and authorization before previewing removal.
- Use the owning manager to remove only the reviewed binding. Confirm other targets and unrelated files are unchanged. Recheck the installed workflows after removal. Flag any separate host-managed overlap rather than editing a cache by hand.
