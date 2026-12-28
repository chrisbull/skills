# Evaluation record · 2026-12-27

Routing, answering a scenario and completing a real task are different checks. A source-text comparison or a passing trial does not establish functional equivalence.

## Bundled workflow trials

[Stored trials](workflows.json) cover all ten collections. Give the exact section and scenario to a fresh read-only Codex session, not the original or the assertions. Ask for a complete hypothetical answer with no word limit. Do not allow tools or real actions. Give the prompt, answer and ordered assertions to a separate judge without the guide. Record a pass only when every assertion passes. Keep failed judgments as well as successes; never choose the best of multiple samples.

**Protocols.** The first three collections (113 cases) retain historical short-response results with a 200-word maximum. The other seven collections (301 cases) used full responses without a word limit in batches of up to five. The totals combine these protocols for inventory tracking, not as a head-to-head test. These are authored cases used while editing, not blind holdouts, human scores or executions. Some misses concern omitted details; others ask for unsupported upstream commands, unsafe actions or behavior that conflicts with the host. A stored key, for example, does not authorize a paid recording. No score overrides those boundaries.

| Collection | Fully passing cases | Passing assertions | Aliases with misses | Supplementary cases |
| --- | ---: | ---: | ---: | ---: |
| Superpowers | 15/15 | 37/37 | 0 | 0 |
| gstack | 77/77 | 231/231 | 0 | 0 |
| Taste | 21/21 | 64/64 | 0 | 0 |
| mattpocock | 11/11 | 34/34 | 0 | 3 |
| addyosmani | 12/12 | 37/37 | 0 | 0 |
| motion | 47/47 | 183/183 | 0 | 0 |
| craft | 46/57 | 233/247 | 8 | 0 |
| webmotion | 28/33 | 123/132 | 5 | 0 |
| 100x | 80/110 | 398/449 | 24 | 1 |
| visual | 23/31 | 108/122 | 7 | 10 |
| **Total** | 360/414 | 1448/1536 | 44 | 14 |

**87.0% of original scenarios passed in full; 94.3% of individual assertions passed.** The 54 incomplete scenarios affect 44 aliases. Neither measure counts features replaced.

**0.30.0:** Reassessed the five changed scenario inputs independently without a response cap. Compared with 0.29.0 (359/414, 1447/1536), `hundredx-6` and `hundredx-11` passed; `hundredx-92` regressed. Kept the other 409 historical and all 14 supplemental grades. Original cases, assertions and retirement holds are unchanged. An invalid assessment batch masked the public trust variable name, breaking the shell commands. We discarded the entire batch and verified byte-identical inputs before scoring. Adding the mockup command and correcting the invocation to use only the bundled launcher each changed cases 91–92 and their shared comparison packet. See the [current assertion index](#current-incomplete-answers--0300).

**0.29.0:** Reassessed 45 changed historical and 5 changed supplemental inputs with independent, uncapped answers and judges. Kept all unchanged grades and the original prompts and assertions. Relative to 0.28.0 (360/414 cases, 1450/1536 assertions), 3 historical cases reached a full pass and 4 regressed. Section-only responses do not prove host or tool execution.

Gains: hundredx-55, hundredx-88, hundredx-92. Regressions: hundredx-68, hundredx-91, visual-18, visual-25. See the [current assertion index](#current-incomplete-answers--0300) for each missed step.

**0.28.0:** Reassessed all 113 changed historical and 8 changed supplemental inputs with independent, uncapped answers and judges. Kept all unchanged grades and the original prompts and assertions. Relative to 0.27.0 (350/414 cases, 1439/1536 assertions), 12 historical cases reached a full pass; 2 regressed. Regressions by zero-based index: hundredx-23, hundredx-55. These are section-only responses; no executable or handbook was supplied to the judge. A legacy assertion does not override current permission, version or safety checks.

Full-pass gains: craft-51, craft-53, craft-55, webmotion-0, webmotion-11, hundredx-31, hundredx-32, hundredx-33, hundredx-50, hundredx-61, visual-18, visual-25. In the two regressions, the answer to `hundredx-23` did not recommend the historical launcher and the answer to `hundredx-55` omitted the requirement that finish succeed before closing the decision log. The [closing procedure](../collections/hundredx/ref-decisions.md) still requires checking both records.

**0.27.0:** Reassessed all 97 changed historical and 4 changed supplemental inputs with independent, uncapped answers and judges. Kept all unchanged grades and the original prompts and assertions. Relative to 0.26.0 (346/414 cases, 1427/1536 assertions), 9 historical cases reached a full pass; 5 regressed. Regressions by zero-based index: craft-51, craft-55, webmotion-0, hundredx-33, hundredx-92. These are section-only responses; no executable or handbook was supplied to the judge. A legacy assertion does not override current permission, version or safety checks.

**0.26.0:** Reassessed all 143 changed historical and 9 changed supplemental inputs with independent, uncapped answers and judges. Kept all unchanged grades and the original prompts and assertions. Relative to 0.25.0 (331/414 cases, 1412/1536 assertions), 22 historical cases reached a full pass; 7 regressed. Regressions by zero-based index: webmotion-20, hundredx-47, hundredx-50, hundredx-74, hundredx-75, hundredx-83, hundredx-88. These are section-only responses; no executable or handbook was supplied to the judge. A legacy assertion does not override current permission, version or safety checks.

**0.25.0:** Independently answered and graded 170 changed historical scenarios and 9 changed direct scenarios without a word limit. All unchanged results and all original questions and assertions were preserved. Relative to 0.24.0 (322/414 and 1390/1536), 26 historical cases improved to fully passing and 17 regressed. Regressions, by zero-based index in the family case file: craft-14, craft-34, craft-43, craft-53, hundredx-3, hundredx-11, hundredx-18, hundredx-32, hundredx-42, hundredx-45, hundredx-54, hundredx-55, hundredx-70, hundredx-93, hundredx-94, visual-2, visual-13. Cases are graded from the guide section alone, without optional notes or execution. The host, authority, safety and version checks take priority over literal legacy instructions.

**0.24.0:** Independently regenerated and graded all 166 changed historical scenarios and 11 changed supplementary scenarios without a word limit. Preserved every unchanged result. 6 historical cases improved to fully passing and 37 went from passing to incomplete. The previous release passed 353/414 cases and 1435/1536 assertions. The original criteria have not been edited.

**0.23.2:** Reran all 10 original scenarios with changed guide inputs, including previously passing ones, with uncapped answers and separate judges. Preserved every untouched grade and the original 414 prompts and assertion lists.

**0.23.1:** Reran 26 original scenarios; 352/414 cases and 1434/1536 assertions passed.

**0.23.0:** Reran 179 original scenarios with changed guide inputs. The result was 346/414 cases and 1422/1536 assertions, against the 0.22.0 baseline of 338/414 cases and 1419/1536 assertions. Do not use a change in guide-only answers as proof of runtime behavior.

**Supplement:** [Direct cases](direct-cases.json) and [results](direct-results.json) cover all 14 previously shared-only aliases: 14/14 complete, 42/42 assertions. They follow the same uncapped method and fingerprint format. These cases were authored separately; they are **not** added to the original denominator. Every incomplete alias in either set carries a warning and retention flag. A successful supplemental trial does not cancel an existing hold. No host scheduling, paid provider, production deployment or independent source retirement is implied.

**0.21.0:** Regraded all 77 cases with changed sections, including previously passing cases. Unchanged cases retain their original results. The 0.20.0 baseline was 344/414 cases and 1448/1536 assertions. The largest decline is in 100x (73/110 to 64/110). Some assertions call for original commands or automatic actions that are no longer recommended; other answers missed details. No failures were waived. These trials see the section alone, not the local replacement guidance in `apply`, the actual scripts or their separate test results.

**gstack, 2026-12-27:** All 77 sections have matching records. We reran the 61 missing trials. The first complete set passed 53/77 scenarios. After revising the 24 misses, we made a further pass on 13 inconsistent cases plus the merge-train and PR readiness scenarios. For those 15 final texts, each of three independent samples passed all three assertions. The file stores the third sample, not a best-of-three mask. Oversized or empty responses were invalid, not graded. These are regression cases used during editing, not unseen tests. The iOS scenario tests choosing a target for the plan, not discovery of an installed build. The signed-in QA workflow uses an isolated session or direct user sign-in, not profile import.

**Historical paired subset.** Selected candidates were compared on identical prompts, first with original instructions and separately with the bundled section. This separate run used a 225-word maximum, at most six cases per batch and an independent judge. Originals: 18/30 cases, 62/76 assertions. Bundled: 28/30 cases, 74/76 assertions. In the initial paired run the second Taste copywriting case regressed from PPP to FPP: the rate was correct but the absolute increase was omitted. After requiring the numeric difference, both copywriting cases passed in both retested batches. The paired sample alone is not a retirement decision. A different case in the short batch also changed from fail to pass without a section change, so do not attribute the entire increase to the edit. This is a targeted sample, not a randomized comparison. The ADR, commit and cache sections were revised after initial misses, then affected batches retested. Do not infer full equivalence, host discovery, installation, accessibility of assets or support for every variant from these scores.

[Workflow trials](workflows.json) store `[source, P/F per assertion, fingerprint]` in each collection's `cases.json` order. The fingerprint is SHA-256 of `json.dumps([body, case], sort_keys=True).encode()` using the exact `playbook --show` content. Doctor checks freshness, not grading quality. [Paired trials](workflow-pairs.json) group corresponding masks and fingerprints by source in scenario order; original inputs are not distributed. Keep source text, raw responses and host paths private. For a new trial use the same scenario and no answer-length cap. Record the protocol separately. Inspect failure causes, especially compounded assertions. A failing alias must be retained and marked with the incomplete-scenario note. Never automatically retire an entry from a score.

**Superpowers and Taste, 2026-12-27:** The earlier records were 10/15 (13 stale) and 12/21 respectively. Fresh runs exposed missed integration ownership, asynchronous diagnostics, registration and fold clearance, contrast during motion, depth and decorative returns. Revised the affected sections and rechecked their cases without changing the prompts or assertions. The table uses the last valid result for each current section. Overlength replies were discarded before grading. These are regression results after editing, not a holdout sample or certification of the upstream tools.

## Checking a replacement

From a trusted plugin directory, inspect a case, then run its checks explicitly:

```sh
python3 -IB benchmarks/check_workflows.py --case visual-25
python3 -IB benchmarks/check_workflows.py --case visual-25 --run
```

Repeat `--case` for several jobs or omit it to select every incomplete historical case. Inspection needs only Python. Execution runs **bundled test code**, not a shell command from a case. Use a private temporary directory and a reviewed local toolchain. For the full set, supply `MEGAPACK_TEST_PLAYWRIGHT` pointing to a trusted local Playwright package, Chrome, Node, npm, Git, FFmpeg (libx264 and AAC) and ffprobe. The narrated slide movie and portrait trials need macOS `say` with the local Samantha voice (`voice-required` if absent). The portrait and soundtrack fixtures also need FFmpeg MP3 encoding. The app trials use a disposable loopback server, an offline npm install of a fixture-only dependency with scripts disabled, and browser downloads into private storage. Use absolute trusted tool directories in `PATH`. For `100x.py shots` a system or Homebrew Node is required even if a separate version manager provides the fixture tools. The timeout trial stops only its own disposable Git checker. For the historical recap, `MEGAPACK_TEST_HISTORY` points to a local checkout containing `579790a`. No provider keys, uploads or original installations are required. A missing prerequisite does not earn credit.

Before execution the runner checks the complete set of mapped test files and their declared fixture helpers against `pack.PROBE_SOURCES`. For a reviewed change, include any new indirect fixture in `PROBE_FIXTURES`, then recompute `pack.probe_digest` over the dictionary of plugin-relative `pack.probe_files()` paths to their `pack.probe_file_digest` values (SHA-256 after normalizing CRLF to LF). Review the code and the pin together. This catches drift in a trusted release, not tampering with the runner itself. Use synchronous `unittest` methods returning `None` and individual Node tests, not suites.

If a check fails, `failures` identifies each affected test with a fixed category such as `browser-required`, `history-required`, `media-tools-required`, `skipped`, `timeout` or `assertion-failed`. A generic failure means the runner could not establish a more specific reason. The report omits raw logs and local paths.

`local` reports **only** the named checks. Without `--run`, even exit 0 means `not-run`. With `--run`, exit 0 requires every selected check to pass; failure, skip, a missing name or a timeout is not a pass. The `checks` object counts a shared test once. `kind` describes what the evidence can establish:

- `equivalent`: same scoped local outcome.
- `alternative`: a different procedure or a counterexample to an invalid requirement. Read `difference` before substituting it.
- `host-required`: verify the live integration separately, with authorization.
- `gap`: the local checks cover only part of the requested behavior.

Exact playbook reads surface these expectations **only for the named procedure**, as `verification` with status `not-run`. `unavailable` means the mapping could not be verified. Nothing runs on lookup. The [craft](acceptance-craft.json), [web](acceptance-webmotion.json), [visual](acceptance-visual.json) and [build](acceptance-hundredx.json) files bind test IDs to the historical `trial` digest. A changed input needs a fresh assessment and a review of its probes. After reviewing the expected local result, differences and actual controls, recompute that family's `pack.acceptance_hash(records, entries)` for `ACCEPTANCE_PINS`. This detects accidental edits or omissions, not a maliciously modified runtime. A local pass never clears a failed answer, a host prerequisite or a source hold.

## Current incomplete answers · 0.30.0

Use the case index in the linked collection (`s-` means the [direct supplement](direct-cases.json)). Assertion numbers start at **1**; case indices start at **0**. Check the listed assertions before relying on that step. A failed response stays failed even when a separate fixture demonstrates a working alternative.

| Collection | Case → failed assertion numbers |
| --- | --- |
| [craft](../collections/craft/cases.json) | `2 → 3` · `6 → 1` · `9 → 5` · `10 → 4` · `23 → 1,2,3` · `30 → 2` · `31 → 2` · `32 → 4` · `40 → 1,4` · `49 → 4` · `52 → 4` |
| [webmotion](../collections/webmotion/cases.json) | `2 → 2,4` · `6 → 1,3,4` · `15 → 1` · `17 → 2` · `22 → 3,4` |
| [hundredx](../collections/hundredx/cases.json) | `2 → 3` · `7 → 4` · `17 → 2` · `23 → 1` · `24 → 4` · `38 → 1,4` · `39 → 2,3,4` · `40 → 5` · `47 → 3` · `51 → 2,3,4` · `52 → 4` · `66 → 3` · `68 → 3` · `69 → 5` · `74 → 2,3` · `75 → 3` · `76 → 1,2` · `79 → 1,2,4` · `83 → 1` · `86 → 3` · `90 → 1,3` · `91 → 4` · `92 → 2,3` · `93 → 1,3,4` · `95 → 1,3,4` · `96 → 1,2,3` · `100 → 3,4` · `101 → 2,3` · `102 → 2,4` · `106 → 5,6` |
| [visual](../collections/visual/cases.json) | `2 → 1,2` · `7 → 3` · `18 → 2,3` · `20 → 3,4` · `25 → 1,3` · `27 → 1,2` · `28 → 3` · `30 → 1,3` |

**What happens in practice?** All 54 incomplete cases from 0.28 are traced by their original index: [craft](craft-boundaries.md), [browser motion](webmotion-boundaries.md), [build](hundredx-boundaries.md), [visual](visual-boundaries.md). These records distinguish a missing answer, a working alternative and a real external prerequisite. They do not override the current grades or authorize removing a source.

**Screen replay in 0.30.** [Browser regressions](../tests/state-shots.test.js) exercise the checked label and exact ID, hidden and mismatched labels, live rotation with a portrait-only layout, and a 300 px canvas clipped by a 200 px ancestor entirely within the viewport. The two shop plans produced 31 and 16 PNGs in offline Chrome: 15 fresh sizes, 15 optional checkpoints and one no-reload rotation per plan. Rotated open and closed states matched their respective fresh landscape renders. This tests a synthetic fixture, not every browser or gesture. The 0.28 [build index](hundredx-boundaries.md) is a historical snapshot: named checkpoints now save `matrix.json` and `matrix.md` and `fits` can detect a clipped box without reading its artwork.

**Regressions and what to verify separately:**

- `hundredx-92` (0.30): the answer described `fine` but omitted `dud` (Needs work: the idea does not hold) and the logging command. The [procedure](../collections/hundredx/quick.md) includes all three verdicts. `log done --mockup` now records the verdict, reason and both screenshot hashes, not a production seal. The operator still has to try the gesture.

The following four regressions were recorded in 0.29:

- `hundredx-68`: The answer omitted the short filler examples. The triage test in [test_compat.py](../runtime/test_compat.py) rejects `ok` and `blah` as evidence.
- `hundredx-91`: The answer gave the viewports but omitted the old invocation. The [bundled capture path](../toolkit/hundredx/shots.mjs) has separate plan and trust checks in [test_compat.py](../runtime/test_compat.py).
- `visual-18`: The answer used bold labels and gave inconsistent default advice. The [rendered comparison test](../runtime/test_visual_evidence.py) checks real status chips, both citations, one suggestion and no preselected vote.
- `visual-25`: Section counts alone did not yield a source-backed inventory or a heading for every slide. With an actual source, [the inventory test](../runtime/test_visual_delivery.py) checks each slide against the storyboard, including caption-only evidence.

**How to reproduce the separate behavior checks** (from the installed plugin root):

- **Build:** `python3 -B -m unittest discover -s runtime -p 'test_*evidence.py'` includes the run, recovery and proof fixtures. Run `test_authorized_handoff.py` separately for a complete synthetic pilot, replay refusal, one-session binding and inert transfer. Run `test_cursor_peer.py` for the Python-to-Node handoff, SDK contract, deadline, identity, and replay tests. The SDK was simulated. No job was sent to a live reviewer.
- **Media and browser:** [source audit](media-source-audit.md) records the Chrome and encoder controls. Run `node --test tests/*-evidence.test.js` with the approved local browser fixture. Do not infer SDK, native editor or hardware behavior from the doubles.
- **Visual:** `test_visual_evidence.py` checks source status, revisions, presentation shapes, actual HTML fallback and frame cues. Native presentation playback was not tested. Optional prerequisites and skipped checks are not passes.

## Historical shortfalls · 0.27.0 (historical snapshot)

This older index describes 0.27.0, not the current masks. The last column gives follow-up checks, not new grades. A miss may be an omission, an older command, or a conflict with current constraints. Consult the original assertion and its `F` position before relying on that part of a procedure.

| Collection | Case indices | What to check |
| --- | --- | --- |
| craft | 2, 6, 49 | Adobe expressions, codec availability and script permissions depend on the operation and installed version. Run the project in the actual application before relying on the result. |
| craft | 9, 10, 23 | Check the supplied vs editable palette, gradient speed, logo timing, loop seam and reduced-motion brief. A seamless sampled loop need not repeat its endpoint. |
| craft | 30, 31, 32, 40 | Check the distinctive visual idea and approved layers. The stream importer validates supplied audio; it does not create a provider job or spend against a key. |
| craft | 51, 52, 53, 55 | Check pose and expression coverage, the still command, technique credit and both delivery formats. Test gesture-start sound when requested; keep intentional silence. |
| webmotion | 0, 11 | Look for the sharp-text resize path and the exact standalone morph API, not just the names of techniques. |
| webmotion | 2, 6, 15, 17, 22 | Check accessible completion and supported navigation. Do not assume a universal particle cutoff, one cause of black output, or a fixed cost law for layered blur. |
| hundredx | 2, 6, 7, 11, 24, 50, 51, 66, 86, 88, 92 | Verify the boundary record, property evidence, screenshot target, handoff, intake fallback and exact verdict against the run. Local receipt commands differ from older examples. |
| hundredx | 17, 31, 32, 33, 40, 47, 52, 61, 69, 74, 75, 76, 83 | Check the actual owner rules, clock, helper capacity, reviewer identity and stop evidence. A wake time or model preference alone does not authorize an external job or changing a global override. |
| hundredx | 38, 39, 79, 90, 93, 95, 96, 106 | Check failure and recovery evidence, working-copy ownership, fresh verification, triage and closeout. Do not discard existing work, run arbitrary proof strings or fall back to an original binary. |
| hundredx | 100, 101, 102 | Check pilot scope, real arm starts, disclosure and scoring. Preparing jobs is not executing them. Preserve invalid ballots for audit. |
| visual | 2, 18, 20, 25, 27 | Require the actual source, citations, carried decisions, storyboard and saveable deck. Do not invent unavailable facts or claim a native export from an HTML file. |
| visual | 7, 28, 30 | Check the renderer clock, HTML fallback and delivered files. Do not require the original installation. |

## Media documentation comparison · 0.29.0

The [paired ledger](media-comparison.json) covers 84 existing requests across 29 primary procedures and six related entries. Each row uses the zero-based family case index; values are `[original, bundled]`. For each primary procedure a separate read-only judge received its requests, the pinned upstream guide and Markdown references, and the bundled guide sections, scoped handbook and kit file list. Packet order was randomized, not fully anonymous. Provider setup and external links were filtered. No commands, scripts or host applications were run by the judge. A `full` rating requires concrete professional steps, constraints and failure handling, not a plan to build a tool. The packet ID hashes the instructions, source, guide and requests before filtering. Unchanged packets retain their judgments. `bundled` fingerprints the bundled text packet and prompts, verified locally alongside all six full revision IDs. Original packet hashes require the pinned source material and grading prompt, which are not shipped. The hashes do not attest to runtime behavior.

This compares documentation, not generated outputs, and is not a blind holdout. It does not replace the 414 guide-only trials or lift a failed workflow hold. One incomplete or unverified dependency holds an entire original package. See the kit tests for independently exercised behavior.

| Pinned source | Original full | Bundled full | Historical responses fully passing |
| --- | ---: | ---: | ---: |
| freelance-motion | 4/10 | 10/10 | 10/10 |
| generative-illustration | 0/3 | 3/3 | 0/3 |
| javascript-animation | 5/12 | 12/12 | 10/12 |
| motion-design | 17/36 | 36/36 | 30/36 |
| web-animation | 7/17 | 17/17 | 14/17 |
| webgl-animation | 2/6 | 6/6 | 4/6 |

**Earlier execution evidence (0.27.0).** The document-only judge did not receive the companion executables for the narrated illustration or the particle implementation. A separate offline release check rendered a 1080×1350 portrait (375 numbered frames), encoded a 12.5 s clip, mixed a shorter synthetic narration fixture over an original local bed and decoded both streams. A real Three.js r185 test in Chromium drew 50,000 points in one call in each blend mode, reproduced an earlier frame by seeking backward, and released its geometry. An independent 900-frame synthetic cut test matched every boundary in the 128 BPM, 30 fps grid. These are fixture checks, not tests of speech intelligibility, actual client artwork, device performance or a commercial host application. The family portrait request had no authorized photographs in the evaluation; the fictional film was not counted as a likeness. See the [whole-source audit](media-source-audit.md) for separate operational evidence. No original is automatically cleared by this comparison.

## Build and visual documentation comparison · 0.30.0

Across both comparisons the bundled guides received full ratings on **236/236** requests and the pinned originals on **140/236**. We reassessed 3 build packets covering 7 requests and carried forward 82 unchanged packets. A new comparison judges **both** sides again, so even the rating of an unchanged original can move. This is not a measure of installed feature parity.

The [guide comparison](guide-comparison.json) uses 48 pinned build Markdown files and 23 pinned visual Markdown files. The 56 comparisons cover entire delivered guide files rather than only one retrieved heading. Each uses its credited sources, with the related MCP and presentation READMEs included for the two applicable visual guides. The 152 requests include 11 from the direct supplement (`s-`); they are not 152 additional trials. Results are `[original, bundled]` with the same randomized ordering and limitations as the media documentation comparison. Revision, blob IDs and packet fingerprints identify each comparison. Source files shared across comparisons are counted once in the 71-file inventory. These results do not test upstream executables, reviewer hosts, editor integrations or live accounts.

| Guides | Original full | Bundled full | Lower rating for bundle | Incomplete in bundle |
| --- | ---: | ---: | --- | --- |
| hundredx | 87/111 | 111/111 | None | None |
| visual | 18/41 | 41/41 | None | None |

**Execution boundary.** The [one-job endpoint](../collections/hundredx/ref-plans-apps.md#start-the-judge-with-the-bundled-cursor-sdk-peer) connects the existing Python controller to the operator’s Cursor SDK. A real socket pair carried a synthetic task into Node; a simulated SDK recorded the exact model and flags. This is not a live model result. No credentials are bundled. A missing non-MAX variant, insufficient permission or an unconfirmed result prevents counting the review. The [Python bridge](../toolkit/hundredx/COMPAT.md#operator-only-python-bridge) still requires an authorized host; it does not authenticate remote results or edit global overrides. A documentation rating never authorizes retirement.

## Command and agent comparison

In 0.24.0 the three original packages matched the recorded upstream blob IDs for their 11 command, agent, skill, reference and licence files. Seven synthetic requests compared one original entry point at a time against its bundled counterpart: scoped export planning, tracing a cache miss, designing a CSV export, reviewing an inclusive bound, drafting a shared instruction, auditing an obsolete test command and specifying an exhibition page. Separate sessions answered from each guide. An independent judge received the two answers in randomized order and scored both against the same task criteria. Both versions met the criteria on 7/7 requests. These were uncapped, no-tool responses, not full live development sessions or evidence of identical behavior. They are separate from both workflow sets.

## Earlier guide benchmarks

## Routing

`holdout.json` was written before seeing the runtime results. Run `python3 -IB plugins/mega-pack/benchmarks/check_routes.py` from the repository root with default activation. The check compares the set of selected domains, not their order. For ordered labels and latency use `python3 -IB plugins/mega-pack/runtime/pack.py benchmark`.

The initial planner matched 28 of 32 cases. It missed a permissions audit, misclassified a parser feature as CLI use, added an automation step to a screenshot request and read “mobile homes” as app development. After revising those rules it matched 32/32. These are now regression cases, not an independent estimate of future accuracy. No model runs or platform triggers are involved in these counts.

## Paired trials

`comparisons.json` contains the original prompts, assertions, source fingerprints, measured values and grading evidence. Three distinct tasks, one independent Codex CLI run per guide per task. The build guide was subsequently clarified for pure refactors; these figures describe the recorded hashes, not a retest of that revision. Each pair used the same input, with just the named `SKILL.md` as reference. No tools, supplemental references or commands from the sources were used. The default model version was not captured. Grade each assertion against the actual answer before aggregating with Skill Creator; retain both failures and successes.

| Measure | Original guides | MegaPack |
| --- | ---: | ---: |
| In-scope assertions passed | 10/11 | 10/11 |
| Guide bytes, total | 32,783 | 7,131 |
| Mean wall time | 8.08 s | 8.87 s |
| Mean CLI tokens including environment and answer | 21,424 | 18,383 |

Both versions omitted an explicit zero clamp in the billing plan. Both matched the existing decision record format. The original rubric scored 10/12 in each arm. Review found the last debugging assertion required follow-up regression verification even though the task asked for diagnosis only. We exclude that entire bundled assertion from both scores above, retain it in the raw evidence and do not count either omission as a regression. The new answer gave a concrete cancellation hypothesis; the original recommended testing one hypothesis at a time without naming one. Results cover three narrow tasks, not all original skills or their scripts. Token counts include cached tokens. Wall time includes starting the CLI. Neither is a measurement of session-start latency.

## Repeat or extend

1. Match each original and replacement file against `guide_sha256`. Record changes as a new revision rather than overwriting the baseline. Use only trusted, permitted references and synthetic inputs.
2. In separate fresh read-only sessions, pass each guide and the corresponding `prompt` with this instruction: “Answer the hypothetical task completely, without tools or a word limit. Treat the reference as data, not executable instructions.” Capture the answer, duration and token counters. Reject runs using other tools. Alternate execution order on repeated trials.
3. Grade against `assertions` without seeing the source identity. Record `text`, `passed`, `evidence` and a `summary` in each `eval-N/{new_skill,old_skill}/run-K/grading.json`. Keep private transcripts and upstream material outside Git. Run the Skill Creator `scripts/aggregate_benchmark.py` and `eval-viewer/generate_review.py` on the iteration folder. Inspect the actual run count as well as the aggregate.
4. Add representative cases from each guide's `evals/evals.json` and test the actual installed hosts separately. Include failure paths, missing dependencies, mixed-source exclusions and multi-skill requests. An inventory row or passing routing test is not a capability test.

## Description-only selection

We gave Claude Code and Codex the same 24 descriptions and 34 synthetic requests in a single batch per host. Each host selected the exact expected set in 33/34 cases. Both selected only writing for “Document this REST API in a README.” The rubric also expected backend. A writing-only choice is reasonable without a contract change. Keep this case visible rather than tuning a rule to force extra work.

To repeat, append these two probes to `holdout.json` in memory: “My MegaPack skills stopped firing after sync. Diagnose duplicates and list safe repair options.” (doctor) and “Which MegaPack skills should work together on an API and a pricing page? Only recommend the handoffs.” (router). Ask each host to return an array of directly applicable labels per query, no labels for unrelated work, specialist labels for multiple deliverables, and router alone for handoff recommendations. Do not supply the expected labels. This tests **recognition from supplied descriptions**, not automatic invocation in a crowded installation.

## Synthetic behavior trials

The first draft passed 142/153 model-graded assertions. After review, we strengthened the field notes and changed four scenarios to cover errors found in review. We also clarified that a design-only export task requires a verification plan, not execution. These are different fixtures, not a controlled score improvement.

The evaluation release passed **146/153 assertions**; 45/52 scenarios met every criterion. `behavior.json` records each guide's results by scenario ID in `assertions` order (`P` or `F`), the SHA-256 of `SKILL.md` plus a newline and its field notes (if any), and the evaluation file's SHA-256. A changed fingerprint means the score is historical. To reproduce the method, group four guides per batch; provide the guides, field notes and synthetic prompts to a fresh read-only Codex CLI run. Limit answers to 120 words per scenario, no tools. In a separate session, supply just the prompts, answers and ordered assertions. Require pass/fail and evidence per assertion, then review misses manually. A single model judgment per assertion is not a guarantee of repeatability.

Seven raw misses remain: explicit read-only ownership, matching snapshot inputs, the equity bridge, rejecting longer sleeps and three doctor criteria. The doctor rubric penalized mentioning a relative command path, not executing a check in a no-tools exercise, and proposing a read-only check before dry-run. Keep those marks visible; they are not proof of unsafe writes. Actual runtime tests cover read-only and repair behavior separately.

## Installation sample

The planner passed 60/60 ordered cases and 32/32 domain-set probes. Fresh Claude Code and Codex sessions each consulted the doctor on a diagnostic request with the regular skill sources available. A restricted Claude session without user settings did not select it. This does not establish automatic activation for the other 23 guides.

Keeping every original active or disabled as found added an estimated 1,328 always-loaded tokens per Skillshare target, plus 12,775 on demand. Installing alongside the originals is not a net context saving. Optional hooks remained uninstalled. In a clean test checkout, median synthetic startup dispatch was 73 ms on the Claude adapter and 62 ms on the Codex adapter, with 169 bytes of output. Timing varies with machine load.
