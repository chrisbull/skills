---
name: megapack-router
description: Use when asked which Mega Pack guides fit a task, when two or more domains must work together, or when competing skills make the right handoff unclear. Examples include an API with regression tests or a research-backed launch brief. Skip direct single-domain tasks, simple questions, unrelated routers and Mega Pack diagnostics.
---

# Choose the smallest useful team of guides

Identify the requested output, actual project stack, constraints and what the user ruled out. A framework in a quotation is not a request to change code. For pack health issues use `megapack-doctor` directly. Never route back to this skill.

1. Resolve this `SKILL.md` to its physical file. From its containing directory in a trusted checkout, try `python3 -IB ../runtime/pack.py route 'Implement a REST endpoint then write integration tests'`. Substitute only a short sanitized objective. Add `--context ios` before the objective for an ambiguous implementation. No runtime? Use the [guide index](../README.md) and current host skill list only.
2. Check the suggested suffixes against the actual deliverables. Order by prerequisites, then user priority. For the example, `megapack-backend` defines response and failure contracts; `megapack-testing` exercises those contracts. Do not also load build for the word “implement”. Use one guide per responsibility, at most three per pass. Keep a visited set across handoffs; never re-enter a visited guide. Keep overflow as a named gap or later stage, not a recursive call.
3. Higher-priority safety and project rules apply first. Explicit exclusions and disabled states veto selection; next honor the user's specific guide request, then the narrowest domain guide over generic advice. If the policy is invalid or a source is unsafe, stop that handoff. If no clear match, answer directly or ask one question about the desired outcome. Never route prohibited work or use a specialist to evade restrictions.
4. For a routing-only request return **guide → responsibility → handoff → gap**. Otherwise on Claude call the Skill tool with the exact listed name corresponding to `megapack-<suffix>` (possibly namespaced); on Codex select that listed skill directly. Only use available, model-invocable guides. Do not activate missing skills, read around a host exclusion, run catalog entries or delegate automatically. Share the minimum necessary facts once and integrate the results against the user's acceptance criteria.

`discover` reports link evidence, not host permissions. See [operations](../OPERATIONS.md) for activation and verification limits.
