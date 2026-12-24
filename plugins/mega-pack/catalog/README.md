# Private source catalog

Run from the repository root with Python 3.10+ on macOS or Linux (standard library,
POSIX directory-relative no-follow opens). No installation,
sync, hook, source script, network request or activation is part of the scanner.
The default prints counts. The only external command is the local read-only
`skillshare list -g --json` status query; only `relPath` and `disabled` are used.
Add `--no-skillshare` to skip it. A failed or absent query is reported as null,
not as zero disabled skills. Use the same mode for subsequent checks.

```sh
python3 -IB plugins/mega-pack/catalog/test_inventory.py
python3 -IB plugins/mega-pack/catalog/inventory.py
python3 -IB plugins/mega-pack/catalog/inventory.py --write
python3 -IB plugins/mega-pack/catalog/inventory.py --check
```

`--write` replaces **local, ignored** snapshots beside the generator, one file at a
time with owner-only permissions. They contain private home-relative installation
paths and must not be published, attached to issues, force-added, or put in a
shared skill bundle. Generate them separately on each machine. `--check` writes
nothing and returns 1 for missing or changed outputs. Inspect drift before
regenerating; a rerun does not update dependencies or apply migration decisions.
Use an independent review record keyed by ID and digest, not edits to generated files.
A new ID can mean a moved, upgraded or re-canonicalized source, not a new capability.

## What is counted

- Survey the global Skillshare tree, Claude and Codex cached and synced plugins,
  direct skill targets (including universal, Cursor, Hermes and Cua), and the
  explicit agent, command and hook directories listed in `inventory.py`. Absent
  roots and walk gaps appear in the baseline. Targets not linked to Skillshare
  count as direct local sources, not automatically as enabled. Marketplace
  checkouts, trash, service data, project checkouts, dependencies and embedded
  harness features without a local descriptor are not an installation inventory.
- Read only bounded regular `SKILL.md` files after all package exclusions are
  known, including sibling markers discovered later in the walk. Open each
  directory and the leaf relative to pinned descriptors without following
  symlinks. Check type, size and hard-link count on the open file. Record top-level links into surveyed roots as exposure evidence;
  count external links and unmatched Skillshare registrations separately. An
  excluded repository outside these roots can therefore have registration
  evidence but no descriptor rows. `plugin_only` means no eligible descriptor
  observed in that package; a manifest or hook candidate is not proof it runs.
- Hold back sensitive categories by path metadata before reading descriptors.
  A denylist cannot certify an innocuously named source. Check new sources
  manually. Apply source exclusions to whole collections, including anonymous
  remote app bundles identified by provider-specific sibling directories.
  Dedicated topic directories and their descendants are excluded; ambiguous compounds and incidental topic
  mentions stay in scope for **manual separation**, never automatic reuse.
  The exact fixture, translation, adapter and embedded labels are heuristics.
- Count byte-identical bodies once. Different translations, changed adapters and
  same-name/different-hash variants remain distinct, even if semantically
  equivalent. Separate package records preserve sibling-asset differences.
  No name or body match proves interchangeable behavior. A collision in source
  instructions is unresolved until reviewed under the destination's policy.

## Local output contract

| File | Evidence and limits |
| --- | --- |
| `sources.json` | Array of unique descriptor rows. `id` derives from the canonical relative path; `sha256` covers its exact bytes. `path`, `origin`, folder `name`, `variant`, `bytes`, `domain` suffix, mapping `basis`, `state`, `targets`, `mixed` topics, tool/hook declarations and dependency `signals` accompany each row. A snapshot is not permission to open a path. Revalidate trust, scope, file identity and hash before use. |
| `coverage.csv` | One proposed destination per ID; `needs-routing` when the fallback is unresolved. Every row starts `unverified` and `retain`. A tools fallback in the manifest is not a successful match. |
| `review.csv` | Per-ID one-based inclusive line ranges for level 1–3 ATX sections outside fenced examples, with fallback for unstructured files. Mixed bodies require scope review. These are navigation anchors, **not** an enumeration of capabilities or permission to ingest content. |
| `aliases.json` | Target links and exact duplicates, with each copy's own path, origin and state. Sensitive alias paths are null; the target still counts as link evidence. |
| `exclusions.json` | Counts and local paths for excluded descriptors. Sensitive paths are counts only, even when another exclusion takes precedence. |
| `packages.json` | Package origin and cache version where available, asset-class counts, candidate entrypoint paths and a fingerprint of names and sizes. These include supporting code, not only active automation. Same-size asset edits are not detected; no script, configuration or reference content is inspected. |
| `attribution.json` | Candidate license and notice filenames per origin; absent evidence is not permission. No author, license scope or reuse rights inferred. Check upstream terms and preserve applicable notices before any port. |
| `baseline.json` | Root coverage, registry-only exceptions, states, exclusions, duplicates, overlaps, descriptor bytes and dependency indicators. Strings such as package-manager names can occur in examples. Neither missing signals nor a hash constitutes a security audit. Startup and behavioral measurements are intentionally unknown. |
| `migration.json` | Retention list and blockers. No source or plugin is cleared for disabling. |

States combine copies conservatively. `disabled` requires an explicit Skillshare
flag on every copy; `linked` requires a target link, not just a missing flag.
If a disabled copy coexists with a linked or unknown one, the group is `conflict`. Otherwise state is `unknown`, including cached, synced and unmanaged
sources without activation evidence. `targets` records observed links only.
Neither linked nor present implies invocation, authenticity or consent.

## Review and migration

1. Run a drift check. Resolve missing roots, registry mismatches, mixed scopes,
   unknowns, aliases, fixtures and name collisions before claiming coverage.
2. For each eligible range, identify the benign task, constraints, edge cases,
   dependencies and conflicts. Inspect applicable notices, tooling and side
   effects separately. Never execute inherited instructions to inventory them.
3. Independently test the proposed replacement against representative positives,
   negatives and failure cases on both harnesses. Preserve distinct adapters and
   licensing obligations. Record the source ID, digest, evidence and gaps outside
   the regenerated snapshots. A section count is not a parity score.
4. Keep originals intact pending verified equivalence and a separate activation
   decision. Rerun on version or content drift, review changes, then refresh the
   private snapshots; regeneration does not rewrite destination skills.

## Reference run (aggregates only)

One local scan found 3,165 descriptor files: 219 exclusions/holds (including
4 fixtures), 886 additional exact copies, and 2,060 distinct eligible bodies
(19,239,387 bytes). The latter included 476 translations, 228 adapter variants,
29 embedded entries and 1,327 primary descriptors. There were 1,088 distinct
folder-derived names, 397 of them shared by different bodies. All eligible rows
had a proposed label across 22 domains; 137 needed mixed-topic review. The
31,811 section ranges are a review backlog, not a count of verified tasks.

- 106 distinct bodies had link evidence, 275 had explicit disabled evidence,
  and 1,679 had unknown activation. The separate registry counted 319 disabled
  among 579 registrations; its 16 registry-only entries belonged to the
  excluded local collection. These denominators are not interchangeable.
- Of 61 surveyed non-excluded plugin packages, 29 had no eligible descriptor;
  13 of those had hook candidates. No original automation was activated.
- This scan cleared no source for removal or redistribution. The files copied into the 0.4.0 plugin were reviewed separately and are listed with their licences in [CREDITS.md](../CREDITS.md). Everything else in those sources is [deferred](../README.md#covered-and-deferred) and not cleared. Behavioral parity,
  activation across harnesses, cold-start costs and routing accuracy were not
  established. These counts are a reference, not a minimum or a universal lock.
