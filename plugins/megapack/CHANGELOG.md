# MegaPack changelog

## 0.38.0 — Check copy, comments and UI against the brief · 2027-01-01

- Use `antislop` for focused comment, voice, responsive layout and visual checks. Follow `antislop-human` for accessibility and the frontend guide for Web Vitals and production readiness.
- Use `pixel-audit` to measure screenshots, approved live references or recordings, produce a requested design spec and compare local renders. The [matching guide](skills/pixel-audit/references/matching.md) lists prerequisites and limits. No new commands or standalone skills.

## 0.37.0 — Short Claude Code names · 2027-01-01

- Install `megapack@chrisbull`. All guides and skills use `/megapack:<name>`, including `/megapack:router`, `/megapack:build` and `/megapack:pixel-audit`. Restart Claude Code and refresh the suggestion catalog after switching.

## 0.36.0 — Share signed-in layouts · 2026-12-31

- Route app layout and sidebar requests to Darkmatter UI. Cover the 0.2.0 starter, migration from local styles, page widths and the source check.

## 0.35.2 — Align Darkmatter UI pages · 2026-12-31

- Use one shared container per ordinary page and check both content edges against a sibling on phone and desktop. Include a CSS fallback for 0.1.0.
- Clarify that controls are public on npm and editable blocks install from the local app. Stop routing generic requests for private React controls to Darkmatter UI.

## 0.35.1 — Resolve Superpowers methods without the original · 2026-12-29

- Route all 15 method names to their bundled procedures, including titles and old slash-prefixed labels passed to lookup. A read still needs the exact returned ID. No new slash commands or automatic skill calls.
- Restore the skill-selection reminder in the optional Claude session hint. It respects exclusions and assigned work, emits one bounded message and stays off by default.
- Review the methods against 7.1.0, including design choices, diagnostic evidence, task handoffs, review ranges, test isolation and guide authoring. See [the comparison](benchmarks/README.md#superpowers-710). No change to host installations or settings on upgrade.

## 0.35.0 — Remove four bundled integrations · 2026-12-28

- Remove 95 procedure IDs, their dedicated tools, handbooks and lookup routes. The nine remaining collections provide 212 procedures. All 62 registered skills, two commands and three agents stay in place.
- Use `toolkit/visual/shots.mjs` for page and slide screenshots. Keep lower thirds, kinetic typography, browser animation and WebGL available without the removed packages.
- Keep separately managed originals unchanged. Earlier entries below describe their respective releases, not the current inventory.

## 0.34.2 — Find procedures by task · 2026-12-28

- Match related search terms together.
- Find mobile Lottie playback without knowing the procedure ID. This changed search, not host support.

## 0.34.1 — Find browser techniques and capture local modules · 2026-12-28

- Find browser procedures by the work involved, including layout thrashing, backdrop filters, image conversion and shader diagnosis. Test these searches alongside the original guide names.
- Show how to capture the Three.js field from a local file when Chrome blocks module imports. The example uses an existing bundler, not a download or a browser security exception.

## 0.34.0 — Ship the build checks beside the instructions · 2026-12-27

- Bundle runnable checks for asset folders, game economies, money calculations and explicit state models. Exact build lookups now return the scripts, the doctor checks their presence, and packaging checks their upstream Git blobs and change notices.
- `check.py snapshot` checks one timestamp and a separate array, including nested keys, with optional transfer status from a trusted caller. `fresh` still checks every row. These and synthetic browser seeding cover the other two helper jobs without fetching arbitrary URLs or importing personal saves.
- Tests use local fixtures and deliberate failures. No host or source-removal status changes.

## 0.33.0 — Route standalone skills and keep prompt matching local · 2026-12-27

- A standalone match now yields a plan even without a domain. The router and MCP identify user-only commands separately. The suggestion hook no longer calls a provider because a key exists, or directs Claude to read around a manual-only restriction. New decision logs omit prompt text and working directories. Existing logs are untouched.
- Skip conflicting invocation names even when one copy is hidden. Refreshing a single plugin’s catalog now preserves other plugins’ unlocked entries in the shared file.
- Inventory this installation's registered skills and flat guides with `rules-distill`. Skip links unless an exact direct skill-folder target was approved. Avoid counting the same physical skill twice.
- Use the bundled contrast checker and motion advisor. Restore the two antislop modes, keep pivot edits self-contained and verify staged, unstaged and untracked work before building PR slices outside the source checkout.
- Verify a narrated portrait and a 40-second score with local instruments, decoded audio and unchanged video packets. The portrait now has a tested offline alternative. Live AI music generation still requires an authorized provider. Historical scores and source holds are unchanged.

## 0.32.0 — Exercise the local workflows · 2026-12-27

- Replay left and right gestures on marked local cards. Check Chromium touch input and desktop drags separately, then verify the resulting state. This does not assess how a gesture feels on a device.
- Record an expired review as unreviewed only after the operator confirms cancellation. Check the deadline and both IDs under the journal lock. Never signal a process or change findings.
- Test a loopback endpoint across four commits, download and parse a monthly CSV in Chrome, and verify a clean offline install, build, start and wrapup captures from a detached checkout.
- Render a two-week Git recap and verify the pictures and spoken audio of a narrated MP4 against the finished slides and local voice clips. No changes to historical grades or source holds.

## 0.31.0 — Check the replacement, not just the answer · 2026-12-27

- Resolve several open asks in one stage update, export the three state lines, and check handoff packets against the run and decision journals.
- Start a solo run explicitly and record suspicions, probes, findings, triage and rechecks in order. Cooperating local tools refuse new dispatches in that directory. Self-review never counts as independent review.
- Export a private dated comparison report from matched scores or an explicit stop record. No automatic stop, publication or commit.
- The particle recipe redraws a still after resize and responds to live motion preferences. Inspect clock and resolution uniforms in a WebGL 2 field without assuming a black pixel means compilation failed.
- Measure contrast and chroma from rendered frames. Preview exactly what a proposed SVG cut removes and bind the selection to the reviewed drawing.
- `deck --storyboard` maps each supplied decision and citation to its slide before rendering. Missing or unknown items block delivery. Single-choice comparisons reject conflicting recommendations.
- Attach scoped verification notes to exact reads with incomplete scenarios. Show the local result to check, the historical differences and any host requirements. Preserve the original warning and grade.
- Run the local checks for an individual case or all 54 from one command. Missing tests, skipped checks and failed controls cannot count as a verified run. The doctor reports stale mappings.

## 0.30.0 — Screen replay and canvas clipping · 2026-12-27

- Record a mockup verdict with the hashes of both inspected final screenshots. Keep it separate from production decisions and reject changed evidence.
- Check the button’s label against its reviewed ID before clicking. Save both in the JSON and Markdown replay records. Plain ID-only steps still work.
- Check whether a canvas fits after a live rotation. A stale portrait canvas can now fail the run even when its wrapper hides the overflow. This checks geometry, not the artwork inside the canvas.

## 0.29.0 — One-shot Cursor reviews and workflow checks · 2026-12-27

- Supply the other end of the local review channel. The optional Node adapter calls the operator’s Cursor SDK for one approved, text-only review. Reject substituted profiles, repeat sessions and incomplete results. No provider runs on startup or during verification.
- Trace every incomplete 0.28 workflow to its operational check, existing limit or safer replacement. Preserve the original trials and their independent source holds.

## 0.28.0 — Review handoffs and production checks · 2026-12-27

- Preview a priced comparison job without issuing it. Hand off a single approved task through a connected Python host, with replay checks and a separate review binding. No global changes, automatic starts or new provider client. Transfer mode-bearing briefs as inert JSON via the compatibility CLI.
- Generate two seekable portrait films offline. Duck a locally composed bed under timecoded narration. Add complete Canvas studies, player controls, loader and gradient examples, native motion preflights, and repeatable browser and WebGL diagnostics.
- Trace decisions from evidence to recovery. Validate a recap, revised plan, presentation or movie against the supplied sources and the actual output. Preserve failed trials and keep the [comparison](benchmarks/README.md) separate from source clearance.

## 0.27.0 — Portable tools and working examples · 2026-12-27

- Diagnose missing tools, templates and imports in an installation. Deliver the permitted parent kit on Canvas and After Effects companion reads. Include the shared files needed to run exported screenshot and media commands.
- Draw seeded SVG parts and a textured wash offline, then animate them. Add three complete Canvas pages, a shot and sound review, and working browser motion, particle and shader examples.
- Import cleared local audio from one complete stream. Reject ambiguous records, malformed UTF-8, duplicate keys, linked files and truncated media. Use bare filenames in a private working directory. No network requests or provider setup.
- Work through build decisions, proof, review and handoff with local receipts. Trace visual claims to source and slide, keep revisions separate, and check what was actually exported.
- See the [workflow trials](benchmarks/README.md) for incomplete cases and regressions. A passing document comparison does not authorize removal of an entire source.

## 0.26.0 — Local role checks and blind comparisons · 2026-12-27

- Prepare a private three-brief pilot or twenty-brief comparison from reviewed inputs. Check cost arithmetic and Git revision, issue one anonymous job at a time, verify reported model and job details, and quarantine compromised judgments. The caller still controls the host, isolation and budget.
- Check five local job roles against a supplied inventory. Preview presets, preserve individual overrides, and keep an exact quoted brief separate from executable prompt exports. No global settings changes.
- Resolve quoted script paths when returning local command guidance. Exercise real decision, receipt and recovery examples, and distinguish host-only actions from what the kit can do.
- Improve media production, visual comparison, recap and export instructions. Check shot timing, transparent blending, private evidence and real browser output. Record whole-package coverage separately from guide-only answers.

## 0.25.0 — Reference handbooks and local build commands · 2026-12-27

- Expose 85 detailed topics on request for 29 media procedures and six related specialist entries, including ready-to-fill briefs, quotes and approval templates. Index them on an authorized read only. Keep the current workflow separate from historical excerpts.
- Add a frame-accurate cut-list generator for constant and variable tempo, a cancellable scoped hero entrance for an existing GSAP host, deterministic particle effects, a seekable illustrated film, a local original instrumental renderer, validated HTML on stdout and a deterministic PNG still export.
- Add a local command for journal, decision and proof records. Label real captures without renaming or overwriting them.
- Verify handoff packets against live pending state and clean Git commits. Capture intermediate UI states, replay Escape and pilot at one phone size before a full matrix.
- Replay awkward layout states with synthetic localStorage values before page scripts, checked steps and hash-only seed receipts. No imported browser profiles or user-supplied init scripts.
- Plan named review loops locally, check approved extensions against review history and the remaining clock, and bind exact expected output across proof attempts. Add read-only triage and review history replay, with explicit stop conditions and no automatic launch.
- Rework the remaining motion, web, visual delivery and build handoffs. See [workflow results](benchmarks/README.md) for independently graded outcomes and limitations; an executable check and a model answer measure different things.

## 0.24.0 — Local media tools, visual handoffs and build recovery · 2026-12-27

- Return specialist commands, templates, worked inputs and presenter support files on permitted exact reads. Looking up a recipe does not install dependencies or run it.
- Replace the missing image dependency with local FFmpeg conversion. Prepare reviewed SVG and PNG artwork, capture asynchronous canvas frames and import authorised audio captures offline. Treat missing cue audio as inconclusive.
- Validate presenter consent, measured timing, saved requests and retry state before resuming paid stages. Preserve the shared media helper when preparing a separate workspace.
- Add concrete motion, browser and WebGL recipes, client approval forms, usage pricing and delivery checks. Check the actual host, device or station before promising compatibility.
- Save fresh visual source files, compare two diagrams, record plan revisions and build responsive statement and split slides. Include HTML fallbacks for missing exporters.
- Recover interrupted builds with open requests, verification counts, review IDs and stage boundaries. Block prompt exports with unresolved mode words, guard fill deadlines, and distinguish overnight reservations from confirmed starts. The plugin does not schedule or launch host jobs.
- Capture a mockup at phone 3× and desktop 1×. Use native decision records and plain-language requests instead of sending owners to an unavailable launcher.
- Keep the [workflow trials](benchmarks/README.md) separate from operational tests. Failed historical checks remain visible, including requests for the original tools or behaviour that would require additional permission.

## 0.23.2 — Countdown and presentation checks · 2026-12-27

- Fix the long-audio example: use the current windowed hook signature, call hooks before the loading check and pass the window offset once.
- Specify which digits move at a minute boundary, how rolling and split-flap transitions settle on the correct frame, and how to check them after seeking backwards.
- Start a visual plan with the behaviours a reader can check, before research or implementation detail. Keep passive choices distinct from live redraws.
- Measure diagram type after scaling, including when the window height limits the drawing. Explain which live features stay in the HTML rather than the PowerPoint export.

## 0.23.1 — Video exports and workflow corrections · 2026-12-27

- Fix video exports, including lower thirds and B-roll, on FFmpeg versions that interpret a bare stdin marker as a file descriptor. Select `pipe:0` explicitly without widening protocol access. Test all three renderers by decoding actual output frames.
- Separate ad deliverables from controlled experiments, protect whole subjects in vertical crops, and give speaker labels a dedicated handoff with inclusive frame numbers. Calculate each templated film’s length from its own record and distinguish local scene time from the full timeline.
- Distinguish closing a run from delivering its result, preserve unfinished edits during recovery and report inconclusive comparisons without inventing a winner. Clarify how to revise a plan and what the bundled slide and video exporters preserve.

## 0.23.0 — Local source starters and evidence receipts · 2026-12-27

- Turn reviewed JSON into passive page, comparison, plan or slide source without a separate template installation. Check the result with the existing renderer and editable figure exporter. Mark one suggested option on a single-choice decision without preselecting it or recording a reply.
- Add private decision and proof receipts, including optional before/after screen counts and reviewed probe imports. Score paired blind ballots locally and record terminal clock stops without cancelling host work. These tools neither launch workers nor authenticate observations.
- Let an installed media helper use a reviewed local Playwright package via `MEGAPACK_PLAYWRIGHT`, without copying dependencies into the plugin cache. Point motion, craft and web animation guides to the bundled helpers.
- Require explicit presenter permission before local frame and audio extraction. Restrict decoding to supported local recordings and validate the files before publishing the manifest. Respect delayed tracks and movie-relative times, and keep recorded source paths relative to the manifest. No provider calls are needed for preparation.
- Require a known native scheduling contract and exact next-fire reporting before a one-turn proposal or activation. Preserve cancellation of matching older receipts. No recurring task or startup guard is enabled.
- Add a separate direct case for each of the 14 aliases missing from the original scenario inventory. Keep historical criteria separate and re-evaluate every changed section without an answer length limit.

## 0.22.0 — Reproducible interaction and slide checks · 2026-12-27

- Replay reviewed local button interactions with explicit assertions in the existing viewport matrix. Record the source and plan digests so a reviewer can compare the same steps before and after a change.
- Capture every expected HTML slide at each selected size. Record slide fit and retain the PNGs on overflow. This is not a PowerPoint layout check.
- Return offline rendering and inspection alternatives on permitted exact visual reads, not searches. Keep the guide-only benchmark results and warnings separate from the new execution checks.

## 0.21.0 — Local build controls and editable figures · 2026-12-27

- Return local alternatives to historical build commands on permitted exact reads. Document real build, delivery, review and recovery steps, including jobs only an authorized host can perform.
- Record per-run settings, time limits, review budgets, matching reminder IDs and single-use handoffs. Check the supplied handoff note against a clean Git revision. These helpers neither start nor cancel host jobs.
- Compare a failing fixture with the fix and challenge a passing suite with independent in-memory mutations. Detect cycles and terminals that can avoid a declared goal in a finite model.
- Export short flows, arrows and proportional bars as editable PowerPoint shapes using `deck.py --figures`. Keep the ordinary text export unchanged.
- Expand the motion and visual review examples. Regrade changed sections without a word cap and keep warnings for incomplete or untested procedures. See the [results and limits](benchmarks/README.md).

## 0.20.0 — Local media tools and build checks

- Show bundled helpers and usage notes on permitted playbook reads. Add motion templates, frame and sync checks, offline browser capture and a presenter dry run. Require approval for paid work and stop on ambiguous job history.
- Make a 30 fps MP4 from reviewed PNGs or a trusted, self-contained HTML animation with a seek function. Both support optional local WAV audio and refuse overwrites. Ordinary HTML exports remain script-free.
- Check local pages in Chrome across 15 viewport sizes and a live resize. Keep diagrams readable on narrow screens and measure overflow against available width.
- Map build promises to files and reopen checks after a reported change. Validate review records and track overnight reservations, handoffs and retries across restarts. These tools do not run submitted commands or launch workers.
- Record the seven remaining collections’ uncapped trials. Flag aliases with incomplete scenarios or no direct scenario in playbook results; these scores do not establish full replacement.

## 0.19.0 — Run the tools from the installed plugin

- Add task extraction, review receipts, test isolation, an offline accessibility adapter and quality checks. Validate Git ranges, CI results, stage order and simulator selection without publishing or changing a device.
- Provide the studio CLI, responsive starters, asset and SVG checks, plus offline HTML, state navigation, explicit replies, text-only PPTX and a local build journal.
- Refresh all 15 Superpowers and 21 Taste short-response trials. Require current evidence for those two collections and all 77 delivery cases. The tests check responses, not production automation.

## 0.18.1 — Standalone skill fixes

- Ship a no-overwrite planning initializer with `whats-next`, use the packaged rule scanners and replace references to unavailable agents, animation guides and installer paths.
- Provide an original minimalist layout guide. Separate drafts and read-only audits from edits, publication and paid work.
- Install and update this repository through Claude Code. Test helpers in isolated local fixtures.

## 0.18.0 — Cursor project rules and a bounded cache ping

- Add `create-rule`, an original guide to writing and checking scoped `.cursor/rules/*.mdc` files. Cursor rule requests now return the skill and the agents guide. No installed or unlicensed skill text was used.
- Make `keep-warm` user-invoked only. Replace the missing fleet scripts with a bundled, read-only Python planner and Claude Code's native session tools. `status` never repairs jobs. `on` requires a confirmed one-hour cache and consent for one potentially billable turn, not an ongoing timer; `off` checks the original receipt. Cache-warming requests route to automation without authorizing execution. No hooks, configuration changes, automatic startup, recovery or renewal.
- Save the original ID and schedule for cancellation as soon as the job is created. The 60-second deadline limits creation only; verify the exact host fire time, including the year, until that time arrives. Test swapped jobs, delayed verification, stale proposals and CSS cursor near misses with isolated fixtures and no live timers or model calls.

## 0.17.3 — Refresh delivery checks

- Complete all 77 delivery trials and require a current fingerprint for every scenario. The original prompts and assertions are unchanged.
- Clarify review evidence, QA targets, reversible releases and evaluation costs. Use isolated sign-in rather than copying authentication data.

## 0.17.2 — Two blocked skills added: split-to-prs and productivity-review
- Add `split-to-prs` (from saski/arnesto at `b073e42`, Unlicense, copied unchanged) and `productivity-review` (from todoist/todoist-mcp at `82d761d`, MIT). Its SKILL.md is the template string in `src/skills/productivity-review.ts`, taken from git, not from the installed copy; the file says so in a changed-from comment. `productivity-review` needs the Todoist MCP.
- Both are listed in the README, `CREDITS.md`, `tests/upstream-blobs.json` and the router (`own_skills`), with a routing check each. The catalog already files `split-to-prs` under review and `productivity-review` under productivity.

## 0.17.1 — Gstack sections re-scored on a clean judge

- Rewrite the `delivery` (gstack) sections so all 61 scored keys reach 0.80 or above on one judge, scored with the user's global CLAUDE.md turned off, the mean of two runs each. Lowest: `browse` at 0.81.
- Sections whose text changed since their trials are marked "Unverified, text new" and their trial records are moved to the tail. The `review.data-migration` section now uses the `megapack:data` guide.

## 0.17.0 — 23 selected skills

- Register the selected guides, including release notes, planning, design, animation, inbox triage and handoff. Ten guides came from a previously retired upstream collection. The original minimalist guide lacked confirmed license information; that text is no longer distributed in current versions. See the release commit for the historical source list and `CREDITS.md` for current pins. This release did not yet include `split-to-prs`, `productivity-review` or `create-rule`.

## 0.16.2 — Re-score build and visual sections on a clean judge

- Re-score 71 keys across two collections. Each reached 0.80 or above on that judge with global instructions turned off.
- Earlier scores in this family came from a judge that loaded the global CLAUDE.md and could add items from outside the original. Those scores are replaced.
- One key was scored on the mean of three clean runs (0.83), not two.

## 0.16.1 — Superpowers sections re-scored on one judge

- Rewrite the `methods` sections from obra/superpowers so every scored skill covers its original's capabilities on one judge. Changed files: `branches`, `debug`, `design`, `guides`, `handoffs`, `plan` (writing-plans, scored 0.95 on an independent 33-item list from the original), `proof`, `review`, `session`. Their `map.json` entries are updated to match.
- Grade records for changed sections are removed, so trials are rerun before they count as verified.

## 0.16.0 — Taste re-scored; stale-trial check restored

- Rewrite the `studio` taste-skill section (now 894 words) so it covers the original's capabilities. It scores 0.92 on the judge; the two lowest sections, brand-mark and mascot, score 0.81. The kit files the original names (style, look, button, sign, rates and gate scripts, the sequence, body, font and menu templates, and `references/*.md`) are marked as not shipped, so no section points at a missing file.
- Restore the strict stale-trial check. The earlier allowance in `benchmarks/README.md` is removed. Taste trials are now 12/21 cases, 53/64 assertions, rerun on the shortened section.

## 0.15.0 — Mattpocock shaping sections re-scored; addyosmani and iart-family fixes

- Rewrite the `shaping` sections from mattpocock/skills so every scored skill covers its original's capabilities on one judge (13 skills, all at or above 0.82). Changed: `people`, `decisions`, `drafts`, `intake`, `model`, `trials`.
- Earlier merges without an entry, now recorded: the `lifecycle` (addyosmani) fixes and the `motion`, `craft` and `webmotion` fixes from the iart-ai pack. Their behaviour changed, so they belong in this version.
- Stale grade records for the changed sections are removed, so trials are rerun before they count as verified.

## 0.14.0 — Remove a redundant collection

- Remove the collection, its command and agent integrations, runtime aliases and benchmark rows. Retain legal notices for any remaining adapted material.

## 0.13.0 — Five new collections

- Add five collections covering video, motion, browser graphics, engineering and visual explanations. The current collection list is in the [README](README.md).
- Each collection has a map, a regression scenario file and section files condensed from MIT-licensed repositories pinned to one commit each. Their sources, licence texts in `licenses/` and blob IDs are in `CREDITS.md` and `tests/upstream-blobs.json`.
- Mark the five collections as not yet tested in this release and allow per-collection exclusions.
- Add routing checks for one or more realistic requests per family. Each must route to its domain and return its section first.
- Visual-explainer keys with a path or colon (`references/kit.md`, `visual-explainer:deliver`) are renamed to dotted keys (`references.kit.md`, `visual-explainer.deliver`), because a playbook ID allows only lowercase letters, digits, dots, dashes and underscores.

## 0.12.1 — Audit fixes

- Fix the `pixel-audit` name in the `direction.md` guide. It now says `megapack:pixel-audit` (the old `_chrisbull__skills__…` and `chrisbull-skills:` names no longer exist).
- Fix the dead hook-plugin link in `OPERATIONS.md`. The session hints and guards are hooks in this plugin, switched by `MEGAPACK_HOOKS` and `MEGAPACK_GUARDS`.
- Remove the `skills/routers/` skip from the skill-suggest inventory; that folder no longer exists.
- Credit `addyosmani/agent-skills` in `CREDITS.md` for the lifecycle sections, pinned to `57d90c8`.
- Mark the scope doc as a historical design record.

## 0.12.0 — Router finds your own skills

- The router now returns your own skills in `own_skills` in its output, not only the domain guides. Eleven skills are covered: pixel-audit, prompt-rewriter, one-at-a-time-questions, continuous-learning, agent-harness-tuner, crawl4ai-setup, darkmatter-ui, skill-finder, claude-md-improver, frontend-design, and the two skill-catalog skills.
- Add `test_routing_coverage.py` cases for each own skill, so a missed own skill fails the build.

## 0.11.1 — Router finds realistic requests

- Widen the router's keyword lists so realistic requests reach their domain. Before this, 32 of 52 sample requests were routed correctly; now 52 of 52, and the existing holdout set still matches 32 of 32.
- A request that starts with "define" is only treated as a definition question when it asks what a term means. "Define MVP scope" now routes to product.
- Add `plugins/megapack/runtime/test_routing_coverage.py`, which fails when a listed request stops reaching its domain.

## 0.11.0 — Skill suggestions and session hints move in

- Move the separate `skill-suggest` plugin into MegaPack. Its two skills are now `skill-catalog-build` and `skill-catalog-tune`, invoked as `/megapack:skill-catalog-build` and `/megapack:skill-catalog-tune`. Its scripts moved to `skill-suggest/scripts/` and its prompt hook is registered in `hooks/hooks.json`. The hook is still on by default and behaves the same: one clear match suggests a skill, several close matches ask you to choose, and no match stays silent.
- Move the separate `megapack-hooks` plugin into MegaPack. Its SessionStart and Stop hooks are now in `hooks/hooks.json`, under the existing `MEGAPACK_HOOKS` switch (`start`, `stop` or `all`), so they are still off by default and print nothing when the switch is off. The script moved to `hooks/session/session.py`, and its tests run from `node --test plugins/megapack/tests/*.test.js`.
- Remove the `skill-suggest` and `megapack-hooks` plugins from the repo and the marketplace. If you installed them, uninstall them and install `megapack@chrisbull`.
- Remove the Codex manifests and `hooks/codex-hooks.json` from `megapack-hooks`. MegaPack has no Codex plugin, so the session hints are Claude Code only.
- Remove the `--check` diagnostic from the session script. MegaPack's doctor now checks its two session hook entries instead.
- MegaPack's guards still use only `MEGAPACK_GUARDS`. `MEGAPACK_HOOKS` never turns them on.
- The MegaPack README used to say it had no SessionStart hooks. That was wrong for the session hints, which are off unless you set `MEGAPACK_HOOKS`.

## 0.10.0 — Chris's own skills

- Move eight skills into `skills/`: `agent-harness-tuner`, `continuous-learning`, `crawl4ai-setup`, `darkmatter-ui`, `one-at-a-time-questions`, `pixel-audit`, `prompt-rewriter` and `skill-finder`. What they do is unchanged.
- Remove the separate `chrisbull-skills` plugin, which is now empty. If you installed it, uninstall it and install `megapack@chrisbull`.
- Plugin names change from `chrisbull-skills:<name>` to `megapack:<name>`, such as `/megapack:crawl4ai-setup`. Skillshare link names change from `_chrisbull__skills__engineering__<name>` and `_chrisbull__skills__productivity__<name>` to `_chrisbull__plugins__megapack__skills__<name>`, so run `skillshare sync` and update any filters that use the old names.
- These skills can't be turned off one by one with `scripts/skill-state.sh`, because Claude Code loads a plugin's whole `skills/` folder.

## 0.9.0 — MCP server

- Add a small MCP server to the plugin, with four read-only tools: `playbook_search`, `playbook_read`, `route` and `review_diff`. It is on with the plugin; turn it off in `/mcp`. It has no packages, writes no files and doesn't use the network. See the [README](README.md#mcp-server).
- The router and the 22 domain guides use the lookup tools when they are listed. Otherwise they run the same command as before, so Skillshare links and Codex work as they did. `megapack:doctor` is unchanged.
- `review-pr` and `feature-dev` no longer paste the whole diff into every prompt when the branch is checked out. They tell the agents where it is, and the agents read it. They still paste it for any other pull request, when the tool is missing or fails, and in `feature-dev` when you had uncommitted changes before the feature started.
- **Not yet checked:** no live session has called the server or run these commands with it.
- `playbook` now finds a Taste section by the original skill's own name, such as `design-taste-frontend`, `taste-mascot` or `taste-style-index`. Results for other searches are unchanged.

## 0.5.0 — Superpowers gaps

- Extend seven Superpowers sections: six that still sent readers to the original for a script or template, plus `writing-plans`. All text is our own, and there are no new skills, scripts or hooks.
- `systematic-debugging`: a search for the test that leaves a file behind, for any test runner, and a typed wait with a limit. `executing-plans`: commands to pull out one task and record it only when its test command succeeds. `subagent-driven-development`: a review file built from a checked commit range, and re-review verdicts.
- `diagnosing-superpowers`: case record, reader, issue, export, scrub and audit cards. `writing-skills`: wording choice, pressure scenarios and diagram rules, with Graphviz optional. `brainstorming`: visual choices without a server.
- `writing-plans`: ask for a `Task 3:` heading on each card, so one task can be pulled out.
- Still missing: the live preview server for `brainstorming`, with its page template and click capture.
- Six of the seven stay at `retain: true`, because none has been compared with its original. The seventh, `writing-plans`, is also marked "Unverified, text new", but its flag stays `retain: false`: its earlier comparison covered the text before the heading sentence was added.
- `playbook` shows a `note` of "Unverified, text new" on each of the seven changed sections. The earlier Superpowers trial scores describe the old text, so Doctor reports them as stale. The map marks the seven changed sections "Unverified, text new", and `runtime/test_collections.py` exempts only those from needing fresh trials.

## 0.6.0 — mattpocock workflows (unverified)

- Add a fifth collection, `mattpocock`, in `collections/shaping/`: ten sections in our own words, reached through the existing guides. The version number is set at merge.
- Product: `triage`, `to-tickets`, `wayfinder`. Architecture: `domain-modeling`, plus one section for `codebase-design` and `improve-codebase-architecture`. Build: `prototype`. Productivity: `to-questionnaire`, `teach`. Tools: `wizard`. Writing: one section for `writing-fragments`, `writing-shape` and `writing-beats`.
- Keep the other 27 of the 40 source skills as `excluded` in the map. Fifteen overlap a section or guide we already have: `tdd`, `diagnosing-bugs`, `code-review`, `to-spec`, `implement`, `implement-spec`, `grilling`, `grill-me`, `grill-with-docs`, `handoff`, `research`, `retro`, `pr`, `writing-for-agents` and `perfect-docs`. `loop-me` overlaps the automation guide. None was compared line by line.
- Skip the rest: `chief-of-staff`, `claude-handoff` and `software-factory` would be a second controller; `setup-pre-commit` and `setup-ts-deep-modules` install packages per project; `git-guardrails-claude-code` is a hook; `migrate-to-shoehorn`, `scaffold-exercises`, `setup-matt-pocock-skills` and `ask-matt` serve the author's own setup; `wait-what` is a one-line prompt.
- Unverified: no section has a model trial or a live comparison, so every row stays at `retain: true`, starts with "Unverified, text new" and Doctor reports `stale_trials` for this collection. `runtime/test_collections.py` allows only that warning. No original was turned off.
## 0.7.0 — addyosmani gaps (unverified)

- Add a sixth collection, `addyosmani`, with 12 sections for what those skills do and no other section covered. All text is our own, and there are no new skills, agents, commands, scripts or hooks.
- **Infrastructure:** choosing signals, alerts and runbooks; the life of a feature flag. **Architecture:** retiring a system. **Build:** checking a library call against its own documentation; keeping or undoing a speed-up.
- **Review:** a written quality bar and a search for changes that lower it; trying to break a decision before building on it. **Product:** finding out what a request is for. **Tools:** splitting mixed work and choosing a version number.
- **Security:** guarding fetched addresses, deleted paths and installed packages. **Frontend:** auditing a finished page. **Writing:** finding stale documents.
- Leave 14 of the 26 skills without a section of their own; the [README](README.md#covered-and-deferred) says why. Its 5 agents are not ported.
- **Unverified:** no section has model trials or a comparison with its original, so every map row stays at `retain: true` and starts "Unverified, text new". Doctor reports stale trials for this collection, and `runtime/test_collections.py` exempts only that.

## 0.8.0 — gstack gaps

**Unverified text.** None of the new sections has been compared with its original or run in a model trial.

- Add 19 sections to the gstack collection, in our own words. No new skills, scripts, agents or hooks, and the 58 earlier gstack sections are unchanged.
- QA: `qa.exploratory`, `qa.functional`, `qa.worst-case` and `qa.severity`.
- Review lenses: `review.api-contract`, `review.data-migration`, `review.security`, `review.targeted` (spending limits and release gates), `review.performance`, `review.state-machines`, `review.testing`, `review.simplification`, `review.maintainability` and `review.cross-cutting`.
- iOS: `ios-qa`, `ios-fix`, `ios-design-review` and `ios-clean`, using Xcode's own commands instead of gstack's device bridge. They need Xcode, which has no entry in a tools doc yet.
- Agents: `runaway-stopper`, without the original's usage scan.
- An ID with a dot, such as `qa.severity`, is one procedure from inside an original skill.
- Skipped: `ios-sync` (only updates gstack's own bridge), `ubicloud` (needs an account), `setup-gbrain` and `sync-gbrain` (need the gbrain service), and the OpenClaw, Capy and `gstack-plan` copies (already covered).
- All 19 stay at `retain: true`, so keep gstack installed. The map marks them "Unverified, text new", Doctor reports gstack trials as stale, and `runtime/test_collections.py` still requires fresh trials for the earlier 58.
- The release test allows stale-trial warnings for the superpowers, mattpocock, addyosmani and gstack families. Per-section tests still check the Superpowers and gstack sections.

## 0.4.0 — Claude Code plugin

- Make this folder an installable plugin, `megapack@chrisbull`. The 24 guides are unchanged and still work through Skillshare. Use one route on Claude Code.
- Move the folder from `skills/megapack/` to `plugins/megapack/`. Skillshare link names change from `_chrisbull__skills__megapack__*` to `_chrisbull__plugins__megapack__*`, so run `skillshare sync` and update any filters that use the old names.
- Add six commands: `feature-dev`, `review-pr`, `build-fix`, `refactor-clean`, `test-coverage` and `revise-claude-md`. Only the last can be started by the model.
- Add ten agents, and the `claude-md-improver` and `frontend-design` skills.
- Add two guards, off unless `MEGAPACK_GUARDS` is `git`, `config` or `all`: one blocks commits, pushes, merges, rebases, cherry-picks and `git am` calls that skip Git hooks, the other blocks edits to the existing linter and formatter configs [listed in operations](OPERATIONS.md#protected-config-files).
- Change the ported parts where the originals had problems: `refactor-clean` no longer discards uncommitted work when it undoes a deletion, the `CLAUDE.md` tools use `CLAUDE.local.md`, `review-pr` only reports, and the guards print nothing when they allow a call.
- Recognise an installed plugin in `discover` and Doctor, which used to give 48 false stale-link warnings there.
- Credit every copied file in [CREDITS.md](CREDITS.md). The manifest licence is `MIT AND Apache-2.0`.

## 0.3.0 — bundled procedures

- Add four on-demand collections to the existing domain guides. A search lists up to three sections; exact IDs retrieve one. No new automatic host entries.
- Add per-collection and per-section opt-outs. Check maps, section resolution and scenario coverage in Doctor. Keep upstream integrations and unique assets separate.
- Treat earlier guide behavior scores as historical. The collection fixtures test different inputs; compare release fingerprints before reusing results.

## 0.2.0 — primary domain routing

- Shorten the 24 model-invocable triggers. Use direct domain ownership for clear tasks and the router for mixed or ambiguous requests. Reserve specialist routers for concrete gaps.
- Distinguish execution from guide selection, report-only checks from repairs and pure refactors from behavior changes. Require pixel audit after browser and native UI edits.
- Add offline guide contract checks and direct-entry review scenarios. The planner ranking is unchanged. Earlier benchmark scores describe the recorded fingerprints, not this revision. Native selection across all tasks remains unverified.

## 0.1.0 — initial evaluation release

- Add 22 independent domain guides plus a router and doctor. Keep the main plugin manifest unchanged; managed visibility depends on Skillshare target filters.
- Add a local source inventory, conservative hash-checked reference lookup, offline routing tests and opt-in standalone lifecycle hints. No migration of activation states.
- Default to read-only diagnostics. Preview or explicitly create missing Codex metadata only. Local policy is optional; no configuration migration required.
- Treat upstream parity and native trigger quality as unverified until measured. Keep original skills and review [operations](OPERATIONS.md) before refreshing local snapshots.
