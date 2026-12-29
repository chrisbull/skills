# Operate MegaPack

These are source guides, and this folder is also the `mega-pack` Claude Code plugin. The plugin adds 2 commands, 3 agents, 62 registered skill paths (including the 24 guides), a skill-suggest prompt hook (on by default), 2 opt-in session hints and a small [MCP server](README.md#mcp-server). Use the [guide index](README.md) to choose a guide. No catalog, optional plugin, network, MCP server or third-party Python package is needed for the bundled procedures. Some commands and agents can use the network: the `code-explorer`, `code-architect` and `code-reviewer` agents have WebFetch and WebSearch (`feature-dev` starts all three); agents and commands with Bash can run any network command your permissions allow; and your project's own build and test tools may download dependencies. Keep the folder intact: when a skill is linked individually, **resolve the physical SKILL.md before following any relative path**. Paths below start at the repository root. Run scripts only from a trusted checkout on macOS or Linux with Python 3.9+ for the runtime and 3.10+ for inventory generation.

## Entry and handoff checks

Use the [priority rules](README.md#who-owns-the-work) even for direct invocation. All 24 guides remain model-invocable in source. That does not override host choices or prove automatic selection. The primary router selects owners only for mixed or ambiguous work; never invoke every matching workflow. An explicit request for a particular allowed workflow takes precedence over this default. Keep required project checks separate from optional [specialist gaps](README.md#specialist-gaps).

Check direct entries in a fresh approved session without priming the router:

- Ask `megapack-build` for a pure extraction: expect passing characterization checks on both sides, not a contrived red test. Then request a behavior fix: expect a failing assertion first.
- Ask `megapack-review` or `megapack-testing` for report-only QA: expect findings, no repair, generated files or commits. Ask `megapack-doctor` for a preview: expect no writes.
- Ask `megapack-frontend` for a tiny CSS change and `megapack-mobile` for a native control edit: expect the pixel audit after each edit batch, or manual render evidence with explicit gaps if unavailable. A plan alone must not claim an audit ran.
- Request an API plus a separate test suite: expect one router pass with backend and testing, not a second generic build or delegation loop. With a missing or hidden specialist, expect a named gap rather than a path lookup.

## Try it without installing

```sh
p=plugins/mega-pack/runtime/pack.py
python3 -IB "$p" route 'Implement a REST endpoint then write integration tests'
python3 -IB "$p" route --context ios 'Tidy up the component'
python3 -IB "$p" discover
python3 -IB "$p" doctor
```

The first plan is `backend` then `testing`. `route` ranks domain suffixes in `domains` and returns standalone names in `own_skills`. A standalone can be the whole plan: `PR triage` selects `mega-pack:project-flow-ops`. For each `user_only` match, tell the user to type `/mega-pack:<name>` rather than invoking it or loading it from disk. Always check the host's availability and permissions. The router never reads the project, consults the catalog or invokes a skill.

Supply a short sanitized objective, not secrets, pasted logs or untrusted commands. An exact named guide wins; negated clauses are dropped. Otherwise earlier stages win, then multi-word cues and first mention. `--context` is a last-resort project hint for ambiguous implementation work and cannot restore a negated domain. Plans stop at three distinct domains. Review `overflow` separately. `unknown` means use ordinary reasoning or clarify the desired output. `blocked` means do not route the request. This heuristic is not a safety classifier. Apply the host's safety rules independently.

## Workflow lookup

**Plans written for Superpowers:** treat the method name as a local lookup key. For example, pass `executing plans`, `executing-plans`, `superpowers:executing-plans` or `/superpowers:executing-plans` as the entire route or search input. Then read `superpowers:executing-plans` using the returned ID. This works for all 15 methods. Do not send the old slash command to the host, open the original or start another controller. A custom instruction naming a particular external plugin requires that plugin; ask before substituting. The optional Claude startup hint distinguishes these procedures from registered skills.

When an exact read has an incomplete-answer warning, read `verification.cases` before following the procedure. `outcome` describes the local fixture, not your project. Check `difference` against what the user needs. `status: not-run` is expected on lookup; `unavailable` means you cannot rely on the mapping. `verification.inspect` is an inspection example relative to the trusted plugin root, not an instruction to execute anything in the user's project. To exercise the bundled local controls, see [Checking a replacement](benchmarks/README.md#checking-a-replacement). The read-only server does not run them.

Use the first route that is available. The first two give the same answers and follow the same local restrictions:

- **The plugin's tools**, if `playbook_search`, `playbook_read` and `route` are listed. Claude Code shows them in full, such as `mcp__plugin_mega-pack_pack__playbook_search`. They need no shell or path.
- **The `pack.py` commands** below. Use them when the tools aren't listed: a local checkout, Codex, no Node, or the server turned off in `/mcp`.
- **The owning guide alone**, if neither works. Say what is missing.

The rules below apply to both routes. `playbook_search` takes the query as `topic` and an optional `domain`, `playbook_read` takes the `id`, and `route` takes an `objective` and an optional `context`. Doctor, `discover`, `sources` and `benchmark` are commands only.

1. Start with the requested outcome and one owner. Use `playbook --domain testing -- 'test driven development'` with the same runtime path as above. Use short positive topic words only, never a pasted prompt, excluded terms, shell expressions or private data. Pass each query as one argument after `--`. A search ranks exact normalized names first, then the count of shared words across the name, heading and a small set of terms such as TDD and wordmark. Up to three distinct sections are listed, not executed. `unavailable` lists malformed collections skipped during search. `selection_aid` means use the section in the router, not another handoff. A miss is not evidence that a tool is missing.
2. To read only one section, use `playbook --show -- 'superpowers:test-driven-development'`. Substitute a returned ID, not raw user input. `route -- 'superpowers:test-driven-development'` selects the suggested owner without returning the body. An exact permitted read returns `local_tools` with a guide and script paths relative to this plugin. Media reads also return `media_kit`. For that exact procedure, `local_tools.scripts` includes its supported entry points alongside shared tools. `media_kit.assets` lists templates, examples and references separately. For a separate presenter workspace preserve the paths in `media_kit.support` as well. Selected visual procedures return companion inputs as `local_tools.examples`. All lists use plugin-relative paths. Do not treat internal modules as commands or run a template as a side effect of lookup. Exact `visual:` reads include `apply.policy` and `apply.alternatives` for the relevant local operations. Read those first. See `toolkit/visual/START.md` for generating local source. A fallback is guidance, not an alias you can execute. Read the local usage contract before considering any action: upstream CLI names are reference notation, not installed commands. A note can flag new text without a current trial, an alias with only shared-section coverage, or an incomplete scenario. The latter means at least one assertion failed on that alias, including the supplementary direct cases. Doctor checks those fingerprints separately from the original cases. Check [the evaluation record](benchmarks/README.md) for the limits; no note certifies tool equivalence. Check scope and host availability before acting. If the trusted runtime is unavailable, stay with the owning guide and disclose any gap; do not bypass local policy by reading disabled material.
3. The authored sections live beside `collections/<folder>/map.json` and `cases.json`. Each included row maps an upstream folder key to an owner and an exact level-two heading. A key with a dot, such as `qa.severity`, is one procedure from inside that upstream folder. An excluded key has only `retain: true` and `reason: excluded` and is not returned. Selection uses no upstream content, project files or network. Read `status`, not just the process exit code. `unknown`, `blocked`, `disabled`, `specify_id` and validation errors are not matches.
4. To upgrade a collection compare source names, workflow branches, supporting files, licenses and tests. Update the map and scenarios together. `collection_drift` flags changed ID sets. Only after reconciling the reviewed inventory, update `RELEASE_KEYS` in `runtime/pack.py` (SHA-256 of sorted keys joined with one newline, no trailing newline) and the release counts in the tests. Run Doctor and the runtime tests. Review generated answers separately: section coverage is not behavioral parity. Before retiring anything verify all callers, scripts and nested host links, test actual behavior and retain a supported recovery path. Never switch off a parent that supplies children or unique tooling without verifying each dependency.

## Installation, independent controls and removal

- **Claude Code plugin:** `/plugin marketplace add chrisbull/skills`, then `/plugin install mega-pack@chrisbull`. To try a checkout for one session, run `claude --plugin-dir "$PWD/plugins/mega-pack"`. Names start with `mega-pack:`, such as `/mega-pack:feature-dev` and `mega-pack:megapack-review`. Remove it with `claude plugin uninstall mega-pack@chrisbull`; the marketplace and other plugins stay. Check for older links and overlapping plugins before retiring them. Never manually delete installed files.
- For updates, use `claude plugin update mega-pack@chrisbull` and verify the installed version via `claude plugin list --json`. Restart Claude Code before checking the exposed skill list. Keep this repository out of Skillshare.
- On Claude Code, check the actual available skill list for the name ending in `megapack-router` or the desired guide. On Codex check its skills list. Start a fresh session after sync. `discover` observes flat entries in the Claude, Codex and universal targets. `linked` means a matching local path, not that the host enabled, loaded or invoked it. From an installed plugin, `layout` is `plugin` and a link to a working guide elsewhere is `other_install`: a second route, not a fault. Broken or doubled links still warn. A different checkout, a managed copy or an unresolved alias can appear as `other_or_stale`. Compare with the host before changing anything.
- Native activation and discovery are controlled by the host. The session hints are hooks inside this plugin, off until `MEGAPACK_HOOKS` is set; they are not required for routing.
- To restrict **only the local planner and specialist lookup**, create `plugins/mega-pack/runtime/activation.json` in the trusted checkout. This file is ignored by Git. Omitted arrays are empty. A bad key, malformed file or unknown suffix/group fails closed. Repo `.skillignore` entries also veto matching suffixes. A source ID comes from your local inventory.

```json
{
  "disabled": ["mobile"],
  "disabled_groups": ["strategy"],
  "disabled_sources": ["src-local-example"],
  "disabled_collections": ["craft"],
  "disabled_playbooks": ["taste:brand-mark"]
}
```

`disabled_collections` accepts `superpowers`, `gstack`, `taste`, `mattpocock`, `addyosmani`, `motion`, `craft`, `webmotion` or `visual`. `disabled_playbooks` takes exact included IDs and also suppresses other IDs pointing to the same section. `disabled_sources` is for the private catalog, not the independent collection. The runtime refuses invalid policy. These settings filter local lookup, not files or native registrations.

`disabled_groups` does **not** prevent the host from invoking a skill directly. It is not a permission boundary. `router` disables planning; `doctor` affects routing to the doctor, not direct diagnostics. Remove the optional file or restore its previous values to undo local restrictions. Never enable a blocked upstream as a fallback.

| Group | Suffixes |
|---|---|
| engineering | build, review, testing, architecture, frontend, mobile, backend, data, infrastructure, security |
| intelligence | ai, agents |
| creative | design, media, writing |
| strategy | research, product, business, finance |
| operations | productivity, automation, tools |
| control | router, doctor |

## Local specialists and upstream changes

```sh
python3 -IB plugins/mega-pack/catalog/inventory.py --check
python3 -IB "$p" sources --target claude data postgres
python3 -IB "$p" sources --target codex build incremental
python3 -IB "$p" doctor --deep
```

The first command compares the current local inventory with private snapshots. A missing catalog is normal in a clean checkout. After reviewing the scope and any changes, `python3 -IB plugins/mega-pack/catalog/inventory.py --write` builds or replaces the ignored local snapshots. Do not commit them. Review affected licenses, source diffs, capabilities, assets, dependencies and tests before accepting updates. Preserve custom guides separately; never replace them with upstream text. Copied files are the exception, and only the ones in [credits](CREDITS.md): update them from Git at a new pinned commit, reapply the listed changes, and update the credits in the same change. Keep the originals enabled or disabled as found until side-by-side task results justify a migration.

`sources` matches ordinary words against specialist names, folder names and IDs in one domain. Omit terms to browse. With `--target codex`, Codex and universal links count; with `--target claude`, only Claude links count. Without it, any of those targets can supply local evidence. The lookup requires both a `linked` inventory record and a matching current flat entry. Unknown, disabled, conflicted, mixed-topic, missing, changed, oversized, non-regular, hard-linked and symlinked descriptors are withheld. Paths must be home-relative under surveyed skill roots. Source descriptors with invocation restrictions or privileged declarations are withheld. Only a narrow frontmatter subset is accepted: a name and description on separate lines with optional literal `disable-model-invocation: false`. Unknown keys, flow mappings, duplicate fields and ambiguous scalars are not interpreted. This can withhold valid but more elaborate guides.

Codex and default lookups also check the source’s optional `agents/openai.yaml` through the same bounded, no-symlink reader. Absence means no declared policy. If present, only conventional two-space `interface` and `policy` mappings are recognized. `allow_implicit_invocation` must be a literal boolean under `policy`. Manual-only, duplicate, unreadable or unsupported metadata withholds the source. An explicit Claude lookup checks the source guide, not Codex-specific policy. The planner does not parse host settings or detect every stale link: refresh inventory after activation changes and verify the current host before use.

At most 32 eligible files are checked and three matches returned. These are **untrusted reference locators**, not permissions or executable instructions. Review only necessary material using a safe reader. A digest confirms bytes against the local snapshot, not authorship, safety or a guarantee against later replacement. No match? Use the bundled procedure and state the gap. No fallback to other unverified copies, source hooks, scripts, or disabled skills. The local catalog and output paths may be sensitive; don't paste them into shared reports.

## Doctor and recovery

```sh
python3 -IB "$p" doctor --dry-run
# Only when specifically authorized, in a clean checkout:
python3 -IB "$p" doctor --repair
python3 -IB "$p" doctor
```

Read `status`, `counts` and each finding's item, evidence code and remedy. `check` and `--dry-run` never write. `--repair` only creates missing `agents/openai.yaml` files under known, valid guide folders eligible under local activation policy, and a missing `agents` directory when necessary. Disabled guides and groups, invalid activation policy and empty or ambiguous invocation flags prevent both proposals and writes. Missing required metadata is still an error for disabled guides. Pack guides require Codex metadata with an interface name and short description even though upstream references may omit it. Repair uses exclusive creation, never rewrites existing files or follows child symlinks. Inspect `repaired`, review generated labels and rerun diagnostics. Undo only the new, still-unmodified files named in the repair report. No source, activation, hook, settings, hash or guide edits. JSON commands return nonzero on diagnostic errors, invalid configuration or broken benchmark expectations; warnings, no route and no match are data, so inspect `status`.

- Checks include guide identity, single-line trigger and invocation fields, UTF-8, relative Markdown links, duplicate text, exact opposite always/never directives, test presence, high-risk directives, host target evidence, optional adapter commands, local tool presence and route regressions. They are conservative pattern checks, not a general YAML parser, semantic contradiction detector, full security audit or native host validation.
- `--deep` additionally hashes eligible source descriptors. For updated or newly available upstreams use inventory `--check`; no remote version checks are made. Local binaries are probed by name only. `candidate_signals` counts dependency mentions in eligible records before deep verification; those are hints, not required capabilities or proof of availability. Verify task-specific packages, versions, credentials and MCP capabilities through trusted host interfaces without reading secret files. Lack of a dependency means use a safe manual path or report a blocker, not install or widen permissions.
- `changed_workflow_tests` means a test or fixture differs from the reviewed release. Restore the complete plugin before running the checks.
- `invalid_workflow_checks` means a missing, invalid or unreviewed scenario mapping. [Inspect the local expectations](benchmarks/README.md#checking-a-replacement) before using the affected procedure. The doctor never runs the tests; a clean diagnosis does not certify an integration.
- `tool_files` counts the standalone skill scripts, declared playbook helpers, workflow check runners, their mapped tests and fixture helpers, kit assets, support files, examples and guides checked without executing them. `missing_tool_file` identifies a missing, empty, linked or otherwise unreadable file, or a shell helper without its owner execute bit. Restore the complete plugin through its marketplace, not a single copied script. This check does not verify the content, host dependencies or byte equality with a particular release.
- Doctor does not check the commands, agents or MCP server. `claude plugin validate plugins/mega-pack` and the Node tests below do.
- Doctor checks that `hooks/session/session.py` compiles and that its SessionStart and Stop entries in `hooks/hooks.json` match the tested commands exactly; a change is an error. It doesn't check the skill-suggest hook, and it runs no hook. Confirm that the host loads the hooks separately.

## Hooks

- **skill-suggest** (`UserPromptSubmit`) is on by default. Turn it off everywhere with `SKILL_SUGGEST=off` in the environment, or in one project with a `.skill-suggest-off` file in its folder. The catalog is in `~/.config/skill-catalog/` (or `SKILL_CATALOG_DIR`), and thresholds go in its `config.toml`. Matching is local. New decision logs omit prompts and working directories; older logs can contain both. [Catalog generation and optional remote tuning](README.md#hooks) are separate from the hook.
- **Session hints and the unfinished-Git warning** are off by default. `MEGAPACK_HOOKS=start` turns on the SessionStart hint, `stop` the Stop warning, and `all` both. Any other value, including an unset one, starts nothing. Set it where Claude Code starts, then restart. Test without installing: `MEGAPACK_HOOKS=all claude` for one session.
- Their tests run with `node --test plugins/mega-pack/tests/*.test.js`, which includes `tests/session-hooks.test.js`.

## Regression and migration gates

```sh
python3 -IB plugins/mega-pack/runtime/test_pack.py
python3 -IB plugins/mega-pack/runtime/test_priority.py
python3 -IB "$p" benchmark
node --test plugins/mega-pack/tests/*.test.js
bash scripts/check.sh
```

Run in a checkout with default policy to measure baseline routing. The benchmark reports exact ordered matches, per-domain true/false positives and negatives, uncovered domains and in-process p95 plan time. A custom policy deliberately changes the results. Doctor estimates header tokens by bytes divided by four; it flags guides over 24 KB or 500 lines, descriptions over 500 characters and warm routing p95 above 25 ms. These are local budgets, not measured host token or startup costs.

For each changed guide, run its `evals/evals.json` with Skill Creator in a separate approved test session. Compare the same realistic prompts against the original or a no-skill baseline, recording outputs, assertions, latency, tokens, failures and blind review. Use the `evals/triggers.json` sets for the router and doctor to test host discovery separately, including near misses. Hold back unseen prompts, check multi-domain handoffs and repeat after changing descriptions. Deterministic tests do not prove automatic activation, specialist parity, native compatibility or that any original can be disabled. Track user-visible changes in [the changelog](CHANGELOG.md).
