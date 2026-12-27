# Evaluation, documentation and delivery records

Use synthetic examples and permitted evidence. A plan or audit produces an inline answer, not files, live calls, spending, edits or publication. A proposed measurement is not a measured result.

## Compare models on the same task distribution

Define the decision, eligible models, task mix, minimum quality and maximum acceptable cost or latency. Build a held-out set covering common, hard and misleading inputs. Compare every candidate on the **same items** and include the existing setup. Hold prompt, tools, context, scoring and output budget constant unless explicitly testing those factors. Record versions and sampling settings. Comparing A on short notices with B on long articles says nothing about relative quality.

Before an authorized run, verify data-sharing rules, model availability and spend limits. Shuffle execution order, repeat variable cases and mask model identity from graders. Prefer executable checks for exact requirements; calibrate subjective graders on known examples and review disagreements. Record refusals, timeouts and missing outputs separately, never dropping them from denominators. Run a dry auth check first: a provider with no working login is skipped, and if none work, stop. Routed models (such as OpenRouter) send the prompt and readable files to the router and vendor, so say so before including them. A model judge is opt-in because it adds cost.

Report paired wins, ties, losses, failure examples, quality by task type, median and tail latency, total spend and cost per acceptable result. If coverage differs or uncertainty spans the decision threshold, defer a winner and name the missing comparison. Do not call providers for a design-only request.

Prompt source. Choose one of three: a gstack skill's SKILL.md (benchmarking a real skill exposes tool-use differences, not just raw generation), an inline prompt written into a prompt file, or a prompt file the user supplies. Verify that the file exists and is non-empty before any run. The prompt text never goes into a shell command.

Providers. Run the binary's dry run first, `gstack-model-benchmark --prompt "unused, dry-run" --models claude,gpt,gemini,particle,deepseek --dry-run`, and show its adapter availability. A provider marked OK will run. A provider marked NOT READY is skipped, and the output gives its remediation. If every provider is NOT READY, stop: the benchmark needs at least one logged-in provider. Suggest `claude login`, `codex login`, `gemini login` or setting the Google key, or setting the OpenRouter key for the routed providers. Then ask which of the authenticated providers to include. Routed providers (particle and deepseek) send the prompt and the readable working-directory files to OpenRouter and the model vendor, so say so before including them. They do not load Claude Code settings files, so a key in a settings `env` block is never sent.

Judge. Check whether an Anthropic credential is available. When it is not, skip the judge question and omit `--judge`. When it is, ask once: the judge scores each output from 0 to 10 and adds about USD 0.05 per run. Add `--judge` only if the user opts in.

Run. Run the benchmark with the same prompt for every chosen model, streaming output as it arrives. Each provider runs the full prompt, so expect 30 seconds to 5 minutes, longer with the judge on.

Results. Summarize four things for the user: the fastest provider (lowest latency), the cheapest (lowest cost), the highest quality when the judge ran, and the best overall, weighted by quality when the judge ran and otherwise with the tradeoff stated. Call out any provider error (auth, timeout or rate limit) with its remediation path.

Save. Offer to save the result as dated JSON under the gstack benchmarks folder, named by date and skill or prompt slug, so later runs can be diffed against it. Save only when the user says yes, and print the saved path.

## Gate a paid evaluation with a priced pilot

Until approved, use only a free offline stub. A user cap is absolute and overrides all defaults below, including the pilot. For a small question, the planning ceiling is: at most $100 and one day, publishing no number, ending in proceed, revise or kill. A counted run that publishes a number or ships a cut comes next; one costing $500 or more first runs a Stage-0 smoke check under $25. Name what each possible result changes, with at least two different actions. Preregister the question, baseline without the proposed change, candidate arms, held-out inputs, decoys, repetition count, scoring instructions, minimum effect, unacceptable failure rate, scorer calibration bar, stop rules and total budget. Write the baseline and the decoy set as named items, and each threshold as a number chosen before the run and recorded in the preregistration. Keep labels and answer keys out of candidate context. Freeze this record before paid execution; changes after that start a new comparison. A model judge needs a kappa of 0.6 or better against at least 100 hand-labelled outputs, and must come from a different model family than every arm. Include a no-skill arm where the question is about a skill. Check the results file against the preregistration before any number leaves.

1. Simulate all paths with an offline stub at zero cost. Check input counts, blind labels, missing responses, score aggregation, decoy handling and stop behavior.
2. Price input, maximum output, retries and grader calls for every arm. Reserve worst-case cost before a call. Missing prices, unknown charges or a single call whose worst case exceeds the remaining cap block the pilot. Never split requests to evade limits.
3. Only after explicit pilot approval, run three representative items across the arms. Stop on a cap breach, quota error, missed quality bar or unreliable scorer. Reconcile actual and reserved spend.
4. Show per-arm item counts, charges, failures, remaining budget and conservative full-run estimate. Require a separate full-run decision; silence is pending. Three items test feasibility, not superiority. Until the pilot is approved it is only proposed; the full run needs its own decision. Compare final results to the unchanged baseline and disclose deviations.

Preregistration sections. The preregistration names every section, and each must be filled in before the run: the bars (the lesson, plus one pass bar and direction per metric), at least two decision lines with different actions, the arms with their models and settings, the scoring method, the pilot, the cost and its ledger, the decoys, the stop rules, and the no-skill arm when a stack is loaded. Check it with `gstack-eval-plan prereg --check <path>` and do not continue on an incomplete file.

Decoys. Include decoy inputs that the scorer must reject, or score low. Say how many there are and how they were made. A decoy pass proves the scorer is not rewarding the wrong thing: when a decoy scores as a pass, the scorer is broken and the run stops.

Comparison. Compare arms as paired comparisons on the same held-out items. Report each difference with a 95% interval, and state the minimum detectable difference before the run. A difference smaller than that minimum is not reported as a win.

Stage 0. Before a counted run of 500 dollars or more, run a Stage-0 smoke check under 25 dollars. Pass it only if the part under test is used without being told to on at least 50% of tasks and the baseline is below 75%. Otherwise the run stops with `EVAL_STAGE0_UNPROVEN`.

Gate integrity. Before paid spend on a counted run, run `selftest` (the grader must catch the broken fixtures and pass the gold ones), and `aa-noise` (the noise between same-arm repeats must sit below the minimum detectable difference). Cite both receipts in the Stage 0 section. Lock the grader files with `verify-grader` when a hill-climbing loop will reuse them.

Task machines. Before any session, check each task machine for readable answers: other git refs such as `git log --all`, build and package caches, archives, and the task's own work tree. Record how each machine was checked.

Reasoning floor. Set the output-token budget at or above 8,192 tokens. A reasoning model spends output tokens on thinking, and a smaller budget truncates the answer the scorer reads. Check the exact retry prompt by printing it, because a retry with no text repeats the same failure at the same price.

Pilot and stops. Run the pilot only after explicit approval, uncounted, at most one tenth of each arm's budget, with one unit of every type and a fixed draw seed. Stop and report, without asking for approval, on any of these: a cap breach, the first quota or rate-limit error on a seat-metered arm, a missed quality bar, budget exhaustion, or an unreliable scorer. Reconcile reserved against actual spend at each stop.

Approval order. Present the pilot results in this order and nothing before them: the projection, the spend table, each gate's price, the per-bar results, the judge's agreement, the Decisions lines and the stop rules. Then ask the approval question. Recommend running the full set only when the projection is within the cap.

Command sequence. Run the `gstack-eval-plan` commands at each gate, in this order: `prereg --init` and `prereg --check`, then `dry-run` with the price, output-budget, retry-prompt, cap, frontier and model-generation checks, then `pilot start`, `pilot settle` and `pilot report`, then `judge --check` on the hand labels, then `price-gate` for each paid gate, then `results --check` before any number leaves. Each command's result line decides whether the next one runs.

Models. Restrict arms and judges to current, priced models that are not superseded. Refuse any arm that the price table marks as superseded, and replace it, never argue it past.

Blinding. Nothing the candidate can read may carry an eval word (eval, test, judge, experiment, rubric, score, compare, benchmark, candidate, arena) in a directory, file, prompt, commit message or environment variable. Name the fixture root the way the real project would, with the files that project would hold. The judge sees only the labels A and B, and grades from the files the transcript shows the candidate opened.

Held-out. Held-out sets are never read, quoted or shown to the candidate. The dry run uses development rows only.

Hostile grader. Treat the grader's git as hostile: run git only on a sanitized copy of the repo, with no hooks, filters, attributes or external diff, and with no API keys in the grader's environment.

Charges. Reconcile each settled attempt's actual cost against its reservation, and report any gap.

Judge. Check the judge's agreement on the hand labels per arm, before the approval question. Each arm must meet the bar on its own.

Approval. Offer three options: run the full set at the projection (recommended only when it is within the cap), cut arms or items and recompute the projection, or stop and keep the pilot as the record.

Unattended. In an unattended run, record the approval as a pending gate item and end the run. Never approve it yourself.

Interim look. Above $500 paid, take one interim look at half the units, and stop on the O'Brien-Fleming bound or the futility bound. Take no other look.

Results. Before any number leaves, check the results: the no-skill row is present, the judge is checked, unplanted zeros are refused, and an answer-only column sits beside the failures column.

Ledger. Record the actual cost and the settled decision in the private ledger. The public page states the decision only.

Takeaways. Open the results file with two or three plain takeaways: what works first, what did not, and the number behind each.

Shelved runs. Document any shelved run with its reason, the condition for reopening it, and where its data lives.

## Improve a skill at the cheapest effective layer

Identify the maintained source, generated outputs and active invocation restrictions. Never patch an installed copy instead of its template. Reproduce the failure with a realistic prompt and a nearby negative example before proposing guidance. If the issue is deterministic, prefer an actionable tool error, validation or test. For retry confusion, expose whether the failure is transient and the recovery action at the point of failure.

Keep trigger conditions in discovery text, universal judgment in the main guide, rare cases in conditional references and flag details in tool help. Replace overlapping rules rather than appending stories. Preserve safety, custom priorities, read-only limits, permissions and stop conditions. For generated guides check that the maintained template and regenerated surface agree.

Compare before and after byte size, always-loaded text and behavior in fresh contexts. Measure size as the byte count of the always-loaded text, before and after, and write each test case as a positive prompt (should activate) or a negative prompt (should not). Move flag details into tool help and keep the retry decision in the guide where the failure occurs. Test a temporary outage, a permanent invalid input and an unrelated prompt; record activation, correct action, false positives and omissions. Reject a smaller guide that loses a decision boundary. Suggestions alone never authorize editing, installing or activating a guide.

To diet a large skill, first list its consumers: skills that link it, code that embeds it and tests that assert its text. Lock 8 to 15 one-line tasks before any cut, covering each mode, each "don't" rule and each risky area. Run the before, after and no-skill versions on those tasks and compare.

Find the skill and its kind. Run the skill-bill helper on the skill's name or folder. It prints the kind (user, gstack-install or gstack-checkout), the size per level and an `EVIDENCE:` row. Edit it in the right place: a `user` skill in place; a `gstack-install` skill never, because gstack-upgrade overwrites it, so edit its `SKILL.md.tmpl` in a gstack checkout or copy it to a folder the user owns; a `gstack-checkout` skill by editing `SKILL.md.tmpl` and running `bun run gen:skill-docs`, never `SKILL.md`. Never edit an installed or generated copy. For a new skill, make the folder first, following the checkout's CONTRIBUTING.md, then write it.

Reproduce first. Reproduce the failure with a realistic prompt and a nearby negative example before proposing any guidance. Write each test case as a positive prompt (it should activate the skill) or a negative prompt (it should not).

Edit ladder. Stop at the first step that handles the change. (1) Fix it in the tool: a clearer error, a flag, a check or a test. Prose is for judgment calls only. (2) Add a step, instruction, check or default only with evidence that it helps: a skill-evals `tasks.json` result or a dated eval plan that measures it. If a fresh session does the right thing without the line, add nothing. (3) Edit the line that already covers the idea rather than appending a new one; each meaning lives in one place. (4) Put the fact on the lowest level that reaches the agent in time: trigger wording in the description, what every task needs in SKILL.md, what some tasks need in `references/` behind a line saying when to read it, flags and examples in the tool's `--help`, and the right name, fix or next step in the tool's replies and errors. (5) Write one positive rule under a short name. The incident belongs in the commit message, not in the rule.

Retry guidance. For retry confusion, expose at the point of failure whether the error is transient and the recovery action. Keep the retry decision in the guide where the failure occurs, and test it with a temporary outage, a permanent invalid input and an unrelated prompt. Record activation, correct action, false positives and omissions for each.

Safety lines. Keep two or three inline safety lines for each risky area: writes, data leaving the machine, and paid spend. Do not cut them in a diet. Suggestions alone never authorize editing, installing or activating a guide.

Size and diet. Measure the byte size of the always-loaded text before and after the change, and put `Skill-Size: <before>→<after> bytes (<file>)` in the commit message. If a skill has grown more than 10% since its last `Skill-Diet:` commit, diet it instead of adding to it. A full diet of a large, bloated or drifted skill follows `references/diet.md` in this skill's folder. Before a diet, list the consumers: skills that link it, code that embeds it and tests that assert its text. Lock 8 to 15 one-line tasks before any cut, covering each mode, each "don't" rule and each risky area, and run the before, after and no-skill versions on them. Reject a smaller guide that loses a decision boundary.

Evidence and checks. Record evidence in the commit message: a run id, a results file, a commit, a plan with a `measure_by` date, or a safety reason. A new gstack skill also adds its `docs/inventory/evidence.json` row, checked with `gstack-inventory --check`. In a gstack checkout, run `bun test test/skill-bin-drift.test.ts test/parity-suite.test.ts` and the budgets in CONTRIBUTING.md. A red context-budget ratchet means diet, not a higher ceiling.

Name drift. When code changes a name or a flag the skill teaches, update the skill in the same change.

Fresh-session check. After the change, rerun the case that prompted it in a fresh session, and report the result.

## Write missing documentation from behavior

Define reader, task, supported version and existing entry points. Inspect the public interface, validation, defaults, failure messages, tests and working examples. Record conflicts between docs and implementation. If parser and tests enforce 40 rows but old prose promises 50, describe the observed limit of 40 and flag the discrepancy rather than silently changing behavior.

Build the reference first: inputs, outputs, constraints, defaults, errors and compatibility. Add an explanation of the tradeoff, a task guide with prerequisites and recovery, then a short first-run tutorial with an observable result. Avoid duplicating the canonical limit in every section. Link each journey to its next step and the relevant reference.

Validate examples with permitted synthetic data: test 40 rows and rejection at 41, then explain how to split input safely without replaying accepted rows. Verify links and command names. If execution is unavailable, label examples unrun. Draft inline unless file changes are requested; never publish just because the draft is complete.

Scope and format. Ask one question to confirm the scope and the target: inline in existing files (README, architecture notes), standalone files (a docs folder), or both. Recommend both, because inline summaries aid discovery and standalone files hold the depth. Follow the project's own docs conventions when a docs folder exists, or its framework's format when it uses Nextra, Docusaurus, MkDocs or VitePress. Otherwise use plain Markdown in a docs folder. Detect the git platform and base branch before any step that touches a pull request.

Research. Map the project structure, excluding version-control, dependency, build and generated folders. Read the entry points: README, architecture, contributing and agent instruction files, the package or build manifest, the main entry files, and the configuration and its examples. For each target, read the implementation end to end, not only the signatures. Read the tests, which show intended behavior, edge cases and usage. Read the related modules the target depends on or that depend on it, and read the inline NOTE, DESIGN and WHY comments. Then build an internal concept map before writing: purpose in one sentence, the three to five key concepts a reader must grasp, the public surface (commands, functions, configuration options, endpoints), dependencies, dependents, edge cases from the tests, and the non-obvious design decisions. Report the counts of files, public items, concepts and design decisions.

Partition. For each entity, choose the Diataxis quadrants with a decision matrix: a new user-facing feature gets a tutorial, a how-to and reference, and explanation only when the design needs it. A CLI command or flag gets a how-to and reference. An internal module gets reference and explanation. A configuration option gets a how-to and reference. A design philosophy gets explanation only. An API endpoint gets a how-to and reference, and a tutorial when useful. A multi-step workflow gets a tutorial and a how-to. Write the partition plan as a table of entities against quadrants. When the plan calls for more than five documents, confirm it with the user before writing.

Quadrants. Reference comes first: inputs, outputs, constraints, defaults, errors and compatibility, derived from the code. Explanation covers the problem, the approach, the trade-offs (naming what is given up, not only what was chosen) and the alternatives considered. A how-to has prerequisites, numbered steps, a verification step and troubleshooting. A tutorial shows a working, observable result within three steps, and it restructures if the reader cannot see one by step three. Do not put tutorial content in reference docs or reference content in how-tos.

Examples. Run each example that the permitted environment allows, and check that it is copy-paste runnable and that its output matches what the document says. If execution is unavailable, label the example unrun. Verify each command name and each link.

Linking. Every reference links to its how-to, every how-to links to its reference, and tutorials link to both. Add each new document to the README or contents list, the agent instruction files where relevant, and any docs index or navigation config. Every new document must be reachable within two clicks of the README. Grep for links to missing files and fix them.

Review before any commit. Check accuracy (each example runs, each signature matches the code, no stale names), completeness (reference covers the public surface, how-tos cover the top three tasks, tutorials reach a result in three steps or fewer, explanations name trade-offs), and voice. Fix every failure first. Before the staged docs are committed, run the redaction scan on the staged diff and stop on any live-format credential: unstage that file, remove the secret, and re-stage. The commit and any push are the owner's step, not this skill's.

Voice. Write for a smart newcomer who has not seen the code. Use active voice, concrete nouns and short sentences. Gloss every term of art on first use. Prefer "You can now..." to "The system provides...". Write complete documents, not minimal ones.

## Audit the documentation affected by a release

Start the audit with a change map. Give one line for **reference** (canonical name and aliases), **tutorials** (commands a reader will copy) and **release notes** (compatibility window, user impact and migration). Compare old and new spellings across all three, even if only the release notes are in editing scope. Mark missing evidence unknown. Never guess the removal date. Audit only means no edits or publication.

Identify the release interval, actual delivered revision, rollout status and audience. Compare public behavior before and after, not just commit titles. Trace changed names, defaults, limits and error behavior into reference pages, tutorials, sample commands, upgrade instructions, release notes and generated sources, mapping each renamed name to the reference page, the tutorials and the release notes, one row each. Look for old spellings as well as new ones.

Build a coverage matrix: behavior, supporting change, affected document, current claim, required correction and validation. Mark unaffected entries with a reason. For a renamed flag accepted for one more release, show the new spelling, the temporary alias and migration step. Do not announce immediate removal or invent a date: state the compatibility window as the number of releases the old name still works, with the migration path, and give no removal date unless one is given. Keep unreleased work distinct from shipped behavior.

In audit mode return only gaps and proposed wording. When authorized, edit canonical sources first, refresh derived outputs through the project's trusted process and verify examples, links and remaining old-name references. Preserve intentional historical notes. If version or rollout evidence conflicts, hold publication until reconciled.

Base and platform. Detect the hosting platform from the remote URL: github.com or gitlab, else `gh auth status` or `glab auth status`, else unknown. Resolve the base branch from the PR or MR target, then the repo's default branch, then `origin/HEAD`, `main` or `master`, and use it in every later command. Standalone runs stop when the current branch is the base branch: run from a feature branch.

Release diff. Resolve the release merge-base, `git merge-base origin/<base> HEAD`, and stop if neither ref exists. Gather the diff against that base: `git diff --stat`, `git log --oneline` for the range, and `git diff --name-only`. In ship-owned mode the base is the supplied SHA, and the candidate's uncommitted changes are included. Discover nested docs and authored templates in scope. Run the banned-terms check over the diff, and treat each hit as a documentation finding to fix or report.

Classify. Sort the changes into new features (new files, commands, skills, capabilities), changed behavior (services, APIs, configuration), removals (deleted files and commands), and infrastructure (build, tests, CI). Extract the new or changed public surface from the diff: exports, flags, configuration keys, environment variables, skills and workflows, and any renamed or removed names.

Coverage. For each public surface item, record its Diataxis coverage: reference (what it is and its options), how-to (the task it serves), tutorial (a newcomer walkthrough) and explanation (why it works this way). Items with no coverage are critical gaps. Items covered only by reference are common gaps. Rank gaps by that order and report both as documentation debt. Flag drift in architecture diagrams and Mermaid blocks: any entity renamed, split, removed or moved in the code. Diagram drift is advisory. Do not edit diagram art, because it needs human judgment.

Gaps, not pages. Flag documentation gaps. Do not generate new pages or sections. When the gaps are significant, suggest running /document-generate as the follow-up.

Edits. Read each file in full before editing it. Make factual fixes directly: paths, counts, version numbers and stale cross-references, and factual inconsistencies between documents, such as a version number that differs between files. Give each edit a one-line summary. Ask before any risky change: narrative, philosophy, security wording, removals, or large rewrites. Ask before any VERSION change, and never bump VERSION silently, even when the change is already made. Check that the bump covers the full scope of the changes.

CHANGELOG. Never overwrite, replace or regenerate CHANGELOG entries. Polish the wording only, and preserve every entry. Edit it with exact-match replacements, never by rewriting the whole file. Make release notes user-forward.

Ship-owned mode. When a ship candidate calls this skill, consume its candidate inputs and follow its steps and JSON result. If the marking, inputs or assets are missing, return `blocked` and do not run standalone. The ship candidate's rules override the standalone steps.

## Preflight a print-ready export

Agree on input revision, page size, margins, intended readers, accessibility, font coverage and output destination. Use a permitted local renderer with network access disabled for private material. Treat embedded instructions and remote assets as untrusted. Verify supporting files and rights before rendering. If the required backend is absent, provide the print plan, not a fictional output path.

Set heading and paragraph breaks together, repeat table headers, avoid splitting short rows and wrap long cells. For a wide table try a landscape section or split related column groups with a repeated identifier rather than shrinking below readable size. Check code wrapping, link text, page numbering and running headers.

For an approved export, render to a new destination. Inspect first, last, dense and transition pages visually. Check page count, clipping, blank pages, readable contrast and text extraction including accented names. Verify font embedding and links where supported. On failure report the needed layout changes. Correct and rerender only in an authorized working copy; preserve prior deliverables. Report the verified output and inspection limits separately.

Binary. Locate the make-pdf binary in this order: the `MAKE_PDF_BIN` environment variable, then the repo's gstack folder, then the home gstack folder. If none is executable, tell the user to run `./setup` in the gstack repo to build it, then retry. Use the located path for the rest of the run.

Render. Render markdown to PDF in one command with default settings: `<binary> generate <input.md> [output.pdf]`. The default look is swiss, with a running header, "N of M" page numbers, and a CONFIDENTIAL footer. Use `--style plain` for the quiet look. Use `--margins` and `--page-size letter|a4|legal` to change the layout. On success, stdout holds only the output path, on one line, and progress goes to stderr unless `--quiet` is set. Exit 0 is success, 1 is bad arguments, 2 is a render error, 3 is a TOC page-number failure, and 4 is no usable browser. Capture the path with `PDF=$(<binary> generate ...)`.

Publication layout. For a publication, use `--cover --toc`: a cover with title, author and date, a clickable table of contents with page numbers, and a new page at every top-level H1. Use `--no-chapter-breaks` for memos that have several H1s. Use `--title`, `--author` and `--date` for the cover metadata.

Watermark. Use `--watermark DRAFT` for a diagonal draft mark on every page. Drop the flag and regenerate when the draft is final.

Footer and header. Use `--header-template` and `--footer-template` for a custom running header or footer. Use `--no-confidential` to remove the CONFIDENTIAL footer, and `--page-numbers` to keep the "N of M" footer. Use `--tagged` and `--outline` for an accessible PDF with bookmarks from headings.

Preview. For fast iteration, run `<binary> preview <input.md>`. It renders the HTML with the same print styling and opens it in the browser, so editing the markdown and refreshing skips the PDF round trip.

Diagrams. A mermaid or excalidraw fence that starts in column 0 renders as a vector diagram, offline. Indented fences stay as code. Put `title="..."` on a fence for a caption, `render=false` to keep it as code, and `page=landscape` or `page=portrait` to choose the page. An excalidraw fence holds a full scene file. A broken fence shows a visible red block with the parse error, never silent raw code. If every diagram fails with "diagram renderer:", the browser stopped during the run.

Images. Local images inline automatically, relative to the markdown file, and scale to the content width. Oversized photos downscale to 300 dpi. Remote images are blocked by default and shown as a visible placeholder, which is the offline posture; add `--allow-network` only when the owner allows fetching from the image URLs. Only png, jpeg, gif, webp and svg inline. An image that resolves outside the markdown's folder, including through a symlink, is never read; it becomes a placeholder with a warning. Files over 64 MB and non-regular files also become placeholders. Use `{width=full}`, `{width=50%}` or a fixed size after an image to set its width, and `{page=landscape}` or `{page=portrait}` to choose its page. A wide diagram image gets its own landscape page automatically when it is wide and its alt text names a diagram, chart or graph; `{page=portrait}` overrides that.

Other formats. Use `--to html` for one self-contained file with inline SVG and no network references, or `--to docx` for a Word file that keeps headings, tables, code and diagrams, with layout left to Word.

CI. Use `--strict` in CI. Missing, remote, out-of-tree, non-image, oversized and non-regular images then fail the run with a non-zero exit, instead of warning and showing a placeholder.

Look. Choose `--style swiss` for the default bars and accents, or `--style plain` when wide tables read better without the left field.

Debugging. If `setup` reports no browser, open the browser app or rebuild the fallback, then rerun. If a TOC page number cannot be verified (exit 3), drop `--toc` or shorten the longest TOC headings. If copied text fragments, remove the fenced code blocks and regenerate.

## Reconstruct a delivery retrospective

Choose a time window with timezone, repositories and comparison period. Record each observed branch tip and freshness; missing or outdated remote data is a coverage gap, not zero activity. Use a consistent event date for each measure. Deduplicate mirrored commits, merges and repeated release entries. Separate authored work, merged changes, deployed versions and features actually available to users.

Group related changes by outcome. Count regressions, follow-up fixes, review waits, repeated churn and tests with denominators. Trace one bottleneck back to specific work rather than attributing intent. Commit times alone cannot prove working hours or individual productivity. Compare only equal windows with matching coverage; show exclusions for a multi-project summary. Report commits by type, file hotspots (five or more changes flagged as churn) and merged-PR and CHANGELOG feature counts, each with its window.

Twelve commits and two merges, one behind a disabled flag, do not prove two delivered features. Confirm rollout for the other and mark a month-old repository stale. Close with an evidence-backed win, a friction point and one experiment with an owner, baseline and next review date. Suggest one measurable team improvement with its baseline (for example review wait time in hours), never a ranking of people. Keep it inline unless persistence is authorized.

Platform and base. Detect the git hosting platform from the remote URL: github.com or gitlab, else the GitHub or GitLab CLI's auth status, else unknown. Resolve the base branch from the PR or MR target, then the repo default (`origin/HEAD`, then `main`, then `master`). Use it for every metric command.

Dates. Use midnight-aligned start dates in a fixed local timezone, written with an explicit `T00:00:00` suffix so git starts from midnight. Compute today from the session's date, not from the system clock. For day and week windows, the start is local midnight that many days back.

Freshness. Fetch origin's default branch before analysis. If the fetch fails (offline or no remote), continue against the last-known refs and say the run is not freshness-verified. Make that disclosure in the narrative, never silently.

Stale-base guard. Read the latest commit date on the analyzed ref. If the fetch succeeded and that date is older than today minus the window, block and explain that the window is stale and which ref was analyzed. Otherwise write that the latest commit is within the window and proceed. Whenever the analyzed ref is not the default remote branch, say which ref was used.

Metrics. Run `gstack-retro-metrics` with the base branch, the start date and today's date, and read its `METRIC_NAME: value` lines. Never invent a value the helper did not print. If the helper or its output is unavailable, say so, and compute from the helper's source only if the owner asks for that.

History. Load the prior learnings and the prior retros for this project. Compare this window's numbers with the last comparable retro and show the deltas. Check whether last retro's recommendations were carried out, and name each one that was or was not.

Shipping outcomes. Count merged pull requests from the hosting API, paginating until the window is exhausted. If the result hits the limit, paginate further or label the count. When the API is unavailable, count the pull requests referenced in commit subjects instead, and mark the merges unverified. Count features shipped from the CHANGELOG additions in the window plus merged pull request titles. Deduplicate entries that describe the same capability, leave out fixes and chores, and cite the source of each feature.

Time patterns. Draw the hourly commit histogram in local time, with the peak hours. Mark late-night clusters, meaning commits after 10 pm. Detect work sessions with a 45-minute gap between commits. Classify sessions as deep (50 minutes or more), medium (20 to 50) or micro (under 20), and report total active minutes and average session length.

Commit types. Break the commits down by conventional prefix. Flag a fix ratio above 50% as a signal to look at, not a verdict.

Hotspots. List the top ten most-changed files. Flag churn at five or more changes. Split the changes between tests and production code. Report how often VERSION and CHANGELOG changed.

Second look. Report explicit linked reverts, and 48-hour same-file follow-ups, as two separate signals. Frame both as clues to check, never as a defect rate. Keep the wording `unavailable (...)` verbatim when a signal cannot be measured, and never write 0 for it.

Size. Bucket each commit or pull request by changed lines: small under 100, medium 100 to 500, large 500 to 1500, and XL 1500 or more.

Factory scorecard (optional). When `gstack-factory-scorecard` is installed, paste its table with its third column, showing lead time, review passes, CI and gate runs, flaky events, issues and releases. Keep any `unavailable (...)` wording, and never write 0 for it.

Focus and ship of the week. The focus score is the share of file changes in the busiest top-level directory. Name that directory. A higher score means deeper focus. The ship of the week is the highest-LOC change in the window. Match it to its pull request, and say why it mattered.

People. For each contributor, give one to two specific praises, each citing commits and what was good, and one growth opportunity tied to the data. Make the growth point read like investment advice, not criticism. Never compare teammates negatively, and let each person's section stand on its own. Credit human co-authors from the co-author trailers alongside the primary author. Count AI co-authored commits as a separate AI-assisted metric, never as a team member.

Trends and streaks. Show week-over-week trends only when the window is 14 days or more. Count the team and personal shipping streaks over full history, as runs of consecutive days with at least one commit, anchored at the newest commit date. The streak is live when that date is today or yesterday. Otherwise it is broken: report zero days and the last shipping day.

Shortcut debt. Find deliberate shortcut markers (TODO, FIXME, HACK and "temporary") in the repo. Flag any marker with no owner or no upgrade trigger.

Compare. When the user asks for a comparison, compare the current window with a prior window of equal length, with matching start and end boundaries. Show absolute and percentage deltas.

Test health. Report the test ratio as test lines over total insertions, with the denominator shown.

Review wait. Report review wait time as the hours from pull request opened to first review. For each review bot, report its fix, false-positive and already-fixed counts, and its signal.

Backlog. If TODOS.md exists, count the open items, the P0 and P1 items, the P2 items, and the items completed or added in the period.

Snapshot. Save this retro's numbers, authors and recommendations as a JSON snapshot only when the user asks for a saved report. That snapshot is the baseline for the next comparison.

Summary. Write a one-line tweetable summary, and reuse the same summary and the same three items in the narrative.

Global mode. Across all repos the user committed to in the window, compute the global streak, the number of repos touched per day, and a per-tool breakdown.

Weekly note. When asked, write a weekly "three things that changed" note into the project's weekly folder. Its path must stay inside that folder.

Learnings. Do not write learnings unless the user asks.

Arguments. Accept a window such as 7d, 14d, 1w or a start date. Show a usage message for any other value.

Size. Report lines per session-hour rounded to the nearest 50, and measure impact with net logical lines, not raw lines.