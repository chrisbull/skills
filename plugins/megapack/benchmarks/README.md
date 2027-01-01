# Evaluation record

Routing, answering a scenario and completing a real task are different checks. A source-text comparison or a passing trial does not establish functional equivalence.

## Bundled workflow trials

[Stored trials](workflows.json) cover the nine retained collections. The 253 scenarios exercise 199 primary IDs; the [direct supplement](direct-cases.json) covers the other 13. Together they cover all 212 IDs.

**Scope change.** The full pre-removal baseline and its release-by-release notes are in Git at `04b88cf84e018aec0ea682be06deb6c75fe7048a`, in the plugin’s `benchmarks/` directory at that revision. That baseline had 360/414 full passes, 1448/1536 passing assertions and 14/14 complete supplemental cases. Dropping four integrations removes 161 main scenarios (including 41 misses) and one supplement. It does **not** turn a miss into a pass. Original craft indices 24–29 are now 0–5 in the same order. All other retained indices are unchanged. Before reassessment, that subset scored 240/253 and 845/868.

**0.35.0 reassessment.** A fresh answerer and a separate judge covered the ten main and five supplemental inputs affected by the four changed sections, without a word limit. The 53 assertions were unchanged. `visual-25` changed from `FPFP` to `PPPP`; `visual-27` changed from `FFP` to `PFP` and still missed the export loss warning. `visual-7` remained `PPFP`. All other reassessed masks stayed the same. These are new samples, not evidence that a path edit fixed an answer. The four storyboard tests for case 25 remain in [the full suite](../runtime/test_visual_acceptance.py).

**Protocol.** Give the exact section and scenario to a fresh read-only Codex session, not the original or the assertions. Ask for a complete hypothetical answer without tools or real actions. Give the prompt, answer and ordered assertions to a separate judge without the guide. Record a pass only when every assertion passes. Keep failed judgments as well as successes; never choose the best of multiple samples.

gstack and Taste (98 cases) retain historical short responses capped at 200 words. The other seven (155 cases) used uncapped responses. The totals combine these protocols for inventory tracking, not a head-to-head test. These authored regression cases are not blind holdouts, human scores or executions. No assertion overrides current permission, safety or host requirements.

| Collection | Fully passing cases | Passing assertions | Aliases with misses | Supplementary cases |
| --- | ---: | ---: | ---: | ---: |
| Superpowers | 15/15 | 37/37 | 0 | 0 |
| gstack | 77/77 | 231/231 | 0 | 0 |
| Taste | 21/21 | 64/64 | 0 | 0 |
| mattpocock | 11/11 | 34/34 | 0 | 3 |
| addyosmani | 12/12 | 37/37 | 0 | 0 |
| motion | 47/47 | 183/183 | 0 | 0 |
| craft | 6/6 | 28/28 | 0 | 0 |
| webmotion | 28/33 | 123/132 | 5 | 0 |
| visual | 24/31 | 111/122 | 6 | 10 |
| **Total** | **241/253** | **848/868** | **11** | **13** |

The 12 incomplete responses affect 11 aliases. See the [assertion index](#current-incomplete-answers--retained-scope). Neither measure counts features replaced.

**Supplement:** [Direct cases](direct-cases.json) and [results](direct-results.json) cover aliases previously tested only through a shared section: 13/13 complete, 39/39 assertions. They follow the same uncapped method and fingerprint format. They are **not** added to the main denominator. A successful supplemental trial does not cancel an existing hold.

**gstack, 2026-12-27:** All 77 sections have matching records. We reran the 61 missing trials. The first complete set passed 53/77 scenarios. After revising the 24 misses, we made a further pass on 13 inconsistent cases plus the merge-train and PR readiness scenarios. For those 15 final texts, each of three independent samples passed all three assertions. The file stores the third sample, not a best-of-three mask. Oversized or empty responses were invalid, not graded. These are regression cases used during editing, not unseen tests. The iOS scenario tests choosing a target for the plan, not discovery of an installed build. The signed-in QA workflow uses an isolated session or direct user sign-in, not profile import.

**Historical paired subset.** Selected candidates were compared on identical prompts, first with original instructions and separately with the bundled section. This separate run used a 225-word maximum, at most six cases per batch and an independent judge. Originals: 18/30 cases, 62/76 assertions. Bundled: 28/30 cases, 74/76 assertions. In the initial paired run the second Taste copywriting case regressed from PPP to FPP: the rate was correct but the absolute increase was omitted. After requiring the numeric difference, both copywriting cases passed in both retested batches. The paired sample alone is not a retirement decision. A different case in the short batch also changed from fail to pass without a section change, so do not attribute the entire increase to the edit. This is a targeted sample, not a randomized comparison. The ADR, commit and cache sections were revised after initial misses, then affected batches retested. Do not infer full equivalence, host discovery, installation, accessibility of assets or support for every variant from these scores.

**0.37.0 namespace change.** Seven historical results predate the new skill names or example citation: `review.data-migration`, both `taste-skill` cases, `deprecation-and-migration`, `accessibility-engineering` and both `project-recap` cases. The grades and original fingerprints are unchanged, not new model runs. `REVIEWED_HANDOFFS` in `runtime/pack.py` pins the exact replacement input for each. The `page-figures.md` comparison likewise keeps its historical rating and records the current input separately.

[Workflow trials](workflows.json) store `[source, P/F per assertion, fingerprint]` in each collection's `cases.json` order. The fingerprint is SHA-256 of `json.dumps([body, case], sort_keys=True).encode()` using the exact `playbook --show` content. Doctor checks freshness, not grading quality. [Paired trials](workflow-pairs.json) group corresponding masks and fingerprints by source in scenario order; original inputs are not distributed. Keep source text, raw responses and host paths private. For a new trial use the same scenario and no answer-length cap. Record the protocol separately. Inspect failure causes, especially compounded assertions. A failing alias must be retained and marked with the incomplete-scenario note. Never automatically retire an entry from a score.

**Superpowers and Taste, 2026-12-27:** The earlier records were 10/15 (13 stale) and 12/21 respectively. Fresh runs exposed missed integration ownership, asynchronous diagnostics, registration and fold clearance, contrast during motion, depth and decorative returns. Revised the affected sections and rechecked their cases without changing the prompts or assertions. The table uses the last valid result for each current section. Overlength replies were discarded before grading. These are regression results after editing, not a holdout sample or certification of the upstream tools.

## Superpowers 7.1.0

[Comparison record](method-comparison.json) · [source pin and host scope](https://github.com/obra/superpowers/tree/522986dabe61efd8bee711a6ffe30df679cf6195) · [local methods](../collections/methods/map.json)

Recheck all 15 original [scenarios](../collections/methods/cases.json) in order, then the six `additional` scenarios in record order. The latter test previously unresolved support needs; do not add them to the collection totals. Each pair records ordered assertion grades and the exact bundled trial fingerprint above. Compare the public Git guides and relevant supporting material as reference text only. Do not run the original, use private sessions or copy upstream scripts. Earlier paired samples are historical; see Git revision `57e9e9f` for the previous workflow inputs.

**2026-12-29, one paired sample.** Two independent answerers received the same synthetic prompts, one with the pinned reference and one with the exact local sections. Neither received grades or assertions, and neither had a response limit. A third reader judged the 42 shuffled, unlabeled replies against the ordered assertions without either guide. We checked the quoted evidence against the answers and the local inputs against the delivered sections. Twelve sections changed, and all 15 were resampled. The local sample met 37/37 original and 12/12 additional assertions. The reference sample met 34/37 and 11/12. It missed the unexplained gap in a timeline, integration ownership, whole-change verification and outstanding local work in a review package. These are misses in sampled answers, not proof that the original cannot do those things.

After review, three sections changed: requesting review, delegated implementation and debugging. A fresh answerer and independent judge reassessed all five affected local inputs with the same prompts and no length limit. All 12 assertions still passed. `before_review` preserves the initial fingerprints and grades by zero-based pair index. The reference answers and grades did not change.

A second review changed the rule for unclear design goals and the full-history checks for inline work, delegated tasks and review requests. A new answerer and separate judge covered all seven affected inputs, including the three additional design, inline and delegation cases. All 17 assertions passed. `before_range_review` records the earlier local inputs and grades by the same index. In both rounds the current record uses the latest sample, never the best sample.

Separate local checks covered stale and conflicting preview replies, keyboard and pointer selection at 320 and 1280 px in offline Chrome, task and receipt failures, a hidden out-of-scope Git change, an outdated branch tip, a transient path added and removed on a merged branch, test discovery and isolation, stale and terminal UI states, deadline and cancellation, and valid and malformed DOT. Review found the old shell fallback could flag a marker left by failed setup. It was removed. The isolation test now requires an inconclusive result on that input. Only the bundled tools and synthetic examples ran. The original stayed disabled.

The 66 support files outside the original 15 primary guides break down as follows. The decisions concern Claude Code on macOS, not identical commands or other hosts.

| Original support files | Replacement and limits |
| --- | --- |
| Design (7) | Builder review card plus matched, revisioned options. An explicit host reply or the optional offline `visual:kit` renderer replaces the live companion, page frame, start/stop scripts and click capture. A choice never approves implementation. |
| Run diagnosis (19) | Seven evidence checks, session matching, issue and report cards, scrub and independent audit. Recheck citations after redaction. Never infer cost from overlapping counters or publish automatically. No live issue or transcript was used. |
| Inline plans (2) and delegated work (15) | `task_brief.py` isolates a card. Compare with the full plan for the header, constraints and closing checks. `plan_ledger.py` rejects failed or empty results; a receipt proves neither history nor tests. The coordinator verifies workspace identity, ownership, ancestry, full range, uncommitted changes, reviewer verdicts and re-review. These are explicit steps, not a workspace daemon or a Git wrapper. |
| Review (1) and TDD (1) | Independent review brief, severity and recheck; real-boundary red and green tests. The working-tree diff tool is not a frozen range. |
| Debugging (5) | Trace upstream, test each guard, isolate polluters with `local_checks.py` and an approved nonempty runner. The bounded wait example rejects stale views, failed operations, cancellation and timeout. |
| Method selection (7) | Use the active host listing and its invocation rules. A short optional Claude hint replaces automatic injection. No Windows launcher, other host plugin or second dispatcher. |
| Guide authoring (9) | Test triggers, near misses and pressure cases before and after the revision. Render reviewed graphs individually with an existing Graphviz installation, or check paths manually and disclose the missing render. |

Run `python3 -IB -m unittest discover -s runtime -p 'test_method_delivery.py'` from the plugin root for the sampled inputs, explicit preview replies and checked task handoff. Also require `python3 -IB -m unittest discover -s runtime -p 'test_collections.py'` to pass for name discovery, exact reads and exclusion controls. Run `test_local_workflows.py` from a writable checkout for isolation and negative cases. Run `python3 -IB -m unittest discover -s hooks/session` for the registered shell entry. The [operating guide](../OPERATIONS.md#workflow-lookup) describes invocation and exclusions. These tests do not grade new answers or authorize uninstalling a plugin.

## Checking a replacement

From a trusted plugin directory, inspect a case, then run its checks explicitly:

```sh
python3 -IB benchmarks/check_workflows.py --case visual-27
python3 -IB benchmarks/check_workflows.py --case visual-27 --run
```

Repeat `--case` for several jobs or omit it to select every incomplete historical case. Inspection needs only Python. Execution runs **bundled test code**, not a shell command from a case. Use a private temporary directory and a reviewed local toolchain. For the full set, supply `MEGAPACK_TEST_PLAYWRIGHT` pointing to a trusted local Playwright package, Chrome, Node, Git, FFmpeg (libx264 and AAC), ffprobe and `cmp`. The narrated slide movie needs macOS `say` with the local Samantha voice (`voice-required` if absent). Use absolute trusted tool directories in `PATH`. No provider keys, uploads or original installations are required. A missing prerequisite does not earn credit.

Before execution the runner checks the complete set of mapped test files and their declared fixture helpers against `pack.PROBE_SOURCES`. For a reviewed change, include any new indirect fixture in `PROBE_FIXTURES`, then recompute `pack.probe_digest` over the dictionary of plugin-relative `pack.probe_files()` paths to their `pack.probe_file_digest` values (SHA-256 after normalizing CRLF to LF). Review the code and the pin together. This catches drift in a trusted release, not tampering with the runner itself. Use synchronous `unittest` methods returning `None` and individual Node tests, not suites.

If a check fails, `failures` identifies each affected test with a fixed category such as `browser-required`, `history-required`, `media-tools-required`, `skipped`, `timeout` or `assertion-failed`. A generic failure means the runner could not establish a more specific reason. The report omits raw logs and local paths.

`local` reports **only** the named checks. Without `--run`, even exit 0 means `not-run`. With `--run`, exit 0 requires every selected check to pass; failure, skip, a missing name or a timeout is not a pass. The `checks` object counts a shared test once. `kind` describes what the evidence can establish:

- `equivalent`: same scoped local outcome.
- `alternative`: a different procedure or a counterexample to an invalid requirement. Read `difference` before substituting it.
- `host-required`: verify the live integration separately, with authorization.
- `gap`: the local checks cover only part of the requested behavior.

The 12 incomplete cases use 34 distinct checks: five cases are marked `equivalent`, seven `alternative`. No case is currently classified `host-required` or `gap`; that does not waive host prerequisites.

Exact playbook reads surface expectations **only for the named procedure**, as `verification` with status `not-run`. `unavailable` means the mapping could not be verified. Nothing runs on lookup. The [web](acceptance-webmotion.json) and [visual](acceptance-visual.json) files bind test IDs to the historical `trial` digest. A changed input needs a fresh assessment and a review of its probes. After reviewing the expected local result, differences and actual controls, recompute that family's `pack.acceptance_hash(records, entries)` for `ACCEPTANCE_PINS`. This detects accidental edits or omissions, not a maliciously modified runtime. A local pass never clears a failed answer, a host prerequisite or a source hold.

## Current incomplete answers · retained scope

Use the case index in the linked collection (`s-` means the [direct supplement](direct-cases.json)). Assertion numbers start at **1**; case indices start at **0**. Check the listed assertions before relying on that step. A failed response stays failed even when a separate fixture demonstrates a working alternative.

| Collection | Case → failed assertion numbers |
| --- | --- |
| [webmotion](../collections/webmotion/cases.json) | `2 → 2,4` · `6 → 1,3,4` · `15 → 1` · `17 → 2` · `22 → 3,4` |
| [visual](../collections/visual/cases.json) | `2 → 1,2` · `7 → 3` · `18 → 2,3` · `20 → 3,4` · `27 → 2` · `28 → 3` · `30 → 1,3` |

**What happens in practice?** The [browser motion](webmotion-boundaries.md) and [visual](visual-boundaries.md) indexes describe the incomplete cases to local alternatives and limitations. They do not change grades or authorize removing a source.

Two historical regressions recorded in 0.29 illustrate the difference:

- `visual-18`: The answer used bold labels and gave inconsistent default advice. The [rendered comparison test](../runtime/test_visual_evidence.py) checks real status chips, both citations, one suggestion and no preselected vote.
- `visual-25`: Section counts alone did not yield a source-backed inventory or a heading for every slide. With an actual source, [the inventory test](../runtime/test_visual_delivery.py) checks each slide against the storyboard, including caption-only evidence.

**How to reproduce the separate behavior checks** (from the installed plugin root):

- **Media and browser:** [source audit](media-source-audit.md) records the Chrome and encoder controls. Run `node --test tests/*-evidence.test.js` with the approved local browser fixture. Do not infer SDK, native editor or hardware behavior from the doubles.
- **Visual:** `test_visual_evidence.py` checks source status, revisions, presentation shapes, actual HTML fallback and frame cues. Native presentation playback was not tested. Optional prerequisites and skipped checks are not passes.

## Media documentation comparison · retained 0.29.0 records

**Historical ratings only.** The four changed packets (`creative-brief`, `brand-motion-guidelines`, `page-source-render.md` and `decks-and-video.md`) cover 21 requests. Their `baseline_revision` identifies the release containing the old paired inputs and grades. `current_bundled` binds today's inputs separately; no new paired rating is claimed. The other 53 requests still match the original bundled fingerprints.

The [paired ledger](media-comparison.json) covers all 33 webmotion requests across 17 primary procedures from three sources. Each row uses the zero-based family case index; values are `[original, bundled]`. For each procedure a separate read-only judge received its requests, the pinned upstream guide and Markdown references, and the bundled guide sections, scoped handbook and kit file list. Packet order was randomized, not fully anonymous. Provider setup and external links were filtered. No commands, scripts or host applications were run by the judge. A `full` rating requires concrete professional steps, constraints and failure handling, not a plan to build a tool. The packet ID hashes the instructions, source, guide and requests before filtering. `bundled` fingerprints the bundled text packet and prompts. Original packet hashes require the pinned source material and grading prompt, which are not shipped.

This compares documentation, not generated outputs. It is not a blind holdout, does not replace guide-only trials and cannot lift a failed workflow hold. One incomplete or unverified dependency holds an entire original package. See the [source audit](media-source-audit.md) for separate operational evidence.

| Pinned source | Original full | Bundled full | Historical responses fully passing |
| --- | ---: | ---: | ---: |
| freelance-motion | 4/10 | 10/10 | 10/10 |
| web-animation | 7/17 | 17/17 | 14/17 |
| webgl-animation | 2/6 | 6/6 | 4/6 |
| **Total** | **13/33** | **33/33** | **28/33** |

**Earlier execution evidence (0.27.0).** A Three.js r185 test in Chromium drew 50,000 points in one call in each blend mode, reproduced an earlier frame by seeking backward and released its geometry. The document-only judge did not receive the particle implementation. The fixture did not measure device performance.

## Visual documentation comparison · retained 0.30.0 records

The [guide comparison](guide-comparison.json) covers eight entire delivered files, rather than only a retrieved heading. It uses 23 distinct pinned visual Markdown files, including the related MCP and presentation READMEs for two applicable guides. The 41 requests include ten from the direct supplement (`s-`); they are not additional trials. Results are `[original, bundled]` with the same randomized ordering and limitations as the media comparison. Revision, blob IDs and packet fingerprints identify each comparison.

| Guides | Original full | Bundled full | Lower rating for bundle | Incomplete in bundle |
| --- | ---: | ---: | --- | --- |
| visual | 18/41 | 41/41 | None | None |

Across the two retained documentation comparisons, the bundled guides received full ratings on 74/74 requests and the pinned originals on 31/74. These are historical judgments, not tests of installed features, host integrations or live accounts. The original, wider comparisons are preserved at Git revision `04b88cf`, not included in these totals.

## Command and agent comparison

In 0.24.0 the three original packages matched the recorded upstream blob IDs for their 11 command, agent, skill, reference and licence files. Seven synthetic requests compared one original entry point at a time against its bundled counterpart: scoped export planning, tracing a cache miss, designing a CSV export, reviewing an inclusive bound, drafting a shared instruction, auditing an obsolete test command and specifying an exhibition page. Separate sessions answered from each guide. An independent judge received the two answers in randomized order and scored both against the same task criteria. Both versions met the criteria on 7/7 requests. These were uncapped, no-tool responses, not full live development sessions or evidence of identical behavior. They are separate from both workflow sets.

## Earlier guide benchmarks

These are historical snapshots. In particular, changes to seven domain guides in 0.35.0 do not update their earlier behavior scores.

## Routing

`holdout.json` was written before seeing the runtime results. Run `python3 -IB plugins/megapack/benchmarks/check_routes.py` from the repository root with default activation. The check compares the set of selected domains, not their order. For ordered labels and latency use `python3 -IB plugins/megapack/runtime/pack.py benchmark`.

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
