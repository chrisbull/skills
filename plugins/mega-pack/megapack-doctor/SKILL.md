---
name: megapack-doctor
description: Use when diagnosing Mega Pack health, missing guides, wrong triggers, drift or hook issues.
---

# Diagnose before changing anything

**Priority.** Follow safety, project and process rules and explicit user choices first. Report-only means no writes, repairs or commits.

Diagnose the pack itself, not application bugs or unrelated setup. A repair preview is not permission to apply it.

Resolve this `SKILL.md` to its physical file first. Use its containing directory, not the harness symlink or project directory. Run the following only in a trusted checkout. If unavailable, inspect the named guide and metadata as text; mark runtime, links and hashes unverified.

Start with `python3 -IB ../runtime/pack.py doctor`. **No writes by default.** Report errors before warnings, then what is unknown. Choose the next check by symptom:

| Symptom | Evidence to collect |
|---|---|
| Missing or double entry | After `doctor`, run `discover`. Compare policy and target link evidence with the host's actual list. Different checkouts, duplicate installs and stale sessions are distinct causes. |
| Wrong skill | `benchmark`, then replay a sanitized example with `route`. Compare the requested output, exclusions, enabled categories and overlapping descriptions. Distinguish planner errors from host trigger misses. |
| Missing detail after upgrade | `doctor --deep` checks eligible local hashes. Use the inventory's `--check` for wider drift. Changed is not trusted. Review the upstream diff, rights and affected evals before considering a refresh. |
| Slow or missing hints | Inspect reported header bytes, routing latency and optional adapter findings. Check the host's hook list and switch separately. A valid bundled adapter does not prove it ran. |

For dependencies check the actual task's required binary, package lock, host tools and MCP availability separately. Never read secret settings, launch an installer or infer authorization from presence.

## Missing bundled workflows

Check `playbooks` in the Doctor output. For `invalid_collection` check the named map, plain Markdown filenames, unique headings and cases. For `untested_playbook` add an offline scenario in a reviewed change, not via repair. Compare a known ID with `python3 -IB ../runtime/pack.py playbook --show -- superpowers:writing-plans`. A blocked or disabled lookup is not a broken installation. Coverage counts are not passing scores.

## Repair boundary

`python3 -IB ../runtime/pack.py doctor --dry-run` lists proposed creates. Only when explicitly asked to apply those fixes, use `doctor --repair` from the same checkout. It creates missing `agents/openai.yaml` files for valid known guides eligible under the current local policy. Disabled guides and ambiguous invocation flags are never repair candidates. Inspect the diff and rerun the read-only check. Do not overwrite custom files, change activation, follow links to repair targets or update hashes to silence drift. For any other fix give a separate plan.

Return **status → affected item and evidence → smallest next step → retest result or unknown**. Example: “Blocked: the reporting source changed. Review the local diff before refreshing. The bundled data guide remains available; specialist parity is unknown.” See [operations](../OPERATIONS.md) for limits and recovery.
