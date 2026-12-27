---
name: opensource-pipeline
description: Use when preparing, auditing or packaging a private project for an explicitly approved public release.
---
<!-- Changed from affaan-m/ECC@a1e84ca (MIT): standalone operation and metadata. -->

# Prepare a public release

Run the stages inline. Preparing a release never authorizes publication. Never change the source repository, its history or remotes.

- **Fork** prepares a local candidate, verifies it and packages it. Resolve the source revision, intended owner, name, audience, description and redistribution rights. Confirm the license with the owner; never guess.
- **Verify** runs the checks below read-only. **Package** requires a passed scan and triggers a new scan after writing.
- **List** shows staged projects in the approved area only. **Status** reads a project's redacted reports, last checked revision and pending decisions. Neither mode writes.

## Stage approved material

Choose a new empty directory outside the source tree but inside the allowed workspace. Reject links, nested sources and preexisting destinations. Keep private reports outside the candidate. Inventory tracked paths at the agreed revision. Export only explicitly reviewed files, never recursively copy a working tree. Exclude history, private configuration, credentials, environment files, vendor directories, caches, builds, dumps and logs. Never follow symlinks or silently vendor submodules. Check rights for dependencies, fonts, media and data.

Use synthetic examples. Replace private registries, endpoints, customer references, personal data and machine paths with parameters. Document configuration names without reading or copying private values. Record the revision, staged paths, categories omitted and unresolved decisions in a private FORK_REPORT.md.

## Verify, package, verify again

Check the manifest against the intended release. Review hidden files, generated archives, binaries, metadata, licenses, notices, CI, docs, fixtures and dependencies. Use an approved offline redacting scanner; do not upload code or print matches. Report the exact tree or revision, tools, counts, unreadable paths, warnings and blockers. Standalone Verify returns that report in chat and stops here without writing. Only when file output is authorized, keep a private SANITIZATION_REPORT.md outside the candidate. If exposure is suspected, stop and alert the owner privately. Tool errors, unreadable files, unreviewed binaries or partial scans block release. Fix in staging with permission or exclude the affected material and rescan. Require zero blockers, zero unreadable files and disposition of all warnings.

Generate or verify README (requirements, install, local start, example and troubleshooting), repository guidance (commands, architecture and key files), repeatable executable setup script, approved license and notices, contribution instructions, bug and feature templates. Check a clean bootstrap, build, tests and startup on disposable data without live credentials or deployment. Record untested steps. Scan again including generated files.

## Review and publication

Show the destination, visibility, file list, diff, exclusions, license, warnings, scan and test results. Keep both private reports out of version control. With commit authority, initialize new history only in staging, stage reviewed paths explicitly and verify one parentless commit with an exact approved tree and a clean working directory. Never publish previous history. If revision or contents change, repeat final verification and approval; never publish a correction on top of a rejected snapshot.

Stop unless publication of this revision to that destination is explicitly authorized. Check for an existing destination with the approved hosting CLI; do not overwrite a project. Publish only the approved branch. Verify remote head and visibility and report the URL and revision. Inspect remote state after an uncertain result before retrying. Retain staging until cleanup is authorized.
