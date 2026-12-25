---
name: megapack-router
description: Use first for ambiguous or multi-domain tasks, competing guides or Mega Pack routing questions.
---

# Choose the smallest useful team of guides

**Priority.** Follow safety, project and process rules and explicit user choices first. Report-only means no writes, repairs or commits. `projects-task-router` owns eligible multi-step execution; never dispatch from this guide.

This is the primary entry for ambiguous or multi-domain requests. For a clear deliverable use its Mega Pack domain directly. Skip simple questions and unrelated routers. Keep one owner per deliverable; use [specialist options](../README.md#specialist-gaps) only for a concrete gap, never as a second default. Do not bypass hidden, disabled or manual-only restrictions.

Identify the requested output, actual project stack, constraints and what the user ruled out. A framework in a quotation is not a request to change code. For pack health issues select `megapack-doctor` directly using the host instructions in step 4. Never route back to this skill.

1. If the `route` tool is listed, use it with a short sanitized objective, and add `context` such as `ios` for an ambiguous implementation. Otherwise run the command below.

   Resolve this `SKILL.md` to its physical file. From its containing directory in a trusted checkout, try `python3 -IB ../runtime/pack.py route 'Implement a REST endpoint then write integration tests'`. Substitute only a short sanitized objective. Add `--context ios` before the objective for an ambiguous implementation. No runtime? Use the [guide index](../README.md) and current host skill list only.
2. Check the suggested suffixes against the actual deliverables. Order by prerequisites, then user priority. For the example, `megapack-backend` defines response and failure contracts; `megapack-testing` exercises those contracts. Do not also load build for the word “implement”. Use one guide per responsibility, at most three Mega Pack domains per pass. Required process and verification gates are separate. Keep a visited set across handoffs; never re-enter a visited guide. Keep overflow as a named gap or later stage, not a recursive call.
3. Higher-priority safety and project rules apply first. Explicit exclusions and disabled states veto selection; next honor the user's specific guide request, then the narrowest domain guide over generic advice. If the policy is invalid or a source is unsafe, stop that handoff. If no clear match, answer directly or ask one question about the desired outcome. Never route prohibited work or use a specialist to evade restrictions.
4. For a routing-only request return **guide → responsibility → handoff → gap**. Otherwise on Claude call the Skill tool with the exact listed name corresponding to `megapack-<suffix>` (possibly namespaced); on Codex select that listed skill directly. Only use available, model-invocable guides. Do not activate missing skills, read around a host exclusion, run catalog entries or delegate automatically. Share the minimum necessary facts once and integrate the results against the user's acceptance criteria.

For specialist work use the [bundled collections](../README.md#bundled-workflows) before a legacy router. If the `playbook_search` tool is listed, use it with the topic, then `playbook_read` with the returned id. Otherwise run the command below.

In that trusted directory use `python3 -IB ../runtime/pack.py playbook -- 'topic'` with sanitized positive terms, then `python3 -IB ../runtime/pack.py playbook --show -- 'family:id'` with one returned ID.

Honor exclusions and ownership. A router-owned section is a selection aid here, not a handoff back to this guide. Do not invoke an original merely to follow a section.

`discover` reports link evidence, not host permissions. See [operations](../OPERATIONS.md) for activation and verification limits.
