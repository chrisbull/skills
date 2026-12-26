# Release controls

Treat setup, publication, merge, rollout, monitoring and rollback as separate permissions. Require explicit deployment authorization for the exact target, including merges that trigger deployment. A green check, old handoff or recommendation grants no authority. Read-only and planning requests produce a reply only. Never install integration tools, alter permissions, bypass a gate or expose credentials.

## Define the deployment contract

Detect the platform from its config files: fly.toml, render.yaml, vercel.json, netlify.toml, a Procfile, railway settings, or GitHub deploy workflows. Give each platform its own steps and note which ones deploy on merge. Identify the trusted deployment definition, responsible operator and supported environments. For each, record branch, trigger, build source, immutable artifact identifier, destination, readiness signal, timeout and last known good version. Distinguish preview URLs from stable production addresses. Identify database compatibility, background workers and required post-release checks. Use capability status, not secret values.

Walk a hypothetical revision from approval to delivery. If the platform deploys on merge, mark that merge as a deployment boundary. Specify how to confirm the running version, observe error and latency budgets, halt promotion and recover state. Missing rollback ownership or ambiguous target means setup is incomplete.

Once complete, propose a short Deploy Configuration block for the repo's instructions file, with the platform, target, trigger and recovery owner. Write it there only with authority to edit the repo.

Return a proposed settings diff or checklist first. Only with configuration authority, make the smallest non-triggering change and validate through a genuinely non-mutating preview. If saving the setting can deploy, stop for explicit rollout permission. Verify the resolved target and trigger; on mismatch restore only the authorized change. Do not run a release to prove setup.

## Read the release queue without reserving a version

Record the observation time, target branch, version scheme and latest confirmed release. Read permitted open changes and local sibling proposals separately. For each show version, owner branch, head, status, target and evidence freshness. Group by release line and destination before sorting by the project's version rules. A local worktree is not a remote claim.

Flag duplicate claims first, then stale proposals and higher active siblings. If a query fails, mark that view stale or offline; an empty response is not evidence of a free slot. Calculate a provisional next version only from a complete compatible view and known bump policy. Never write a stamp, reserve a number, refresh refs via writes or advance a queue.

Treat a sibling as active only when it is ahead of base, changed within the last 24 hours and has no open PR; list the others separately as possibly stale. Show a next-version preview for each bump type (patch, minor, major), and end with one suggested next action.

Two claims on 2.4.1 must be ordered before assigning another version. A local 2.4.2 proposal deserves a collision check, not automatic priority. Recommend refreshing the queue and recalculating just before landing.

## Prepare a reviewed change for a pull request

Confirm target, branch ownership, current base, intended diff and authorized actions. Keep draft-only work in the reply. Check for unrelated local changes, existing PRs and release or deployment triggers. If base integration is authorized, reconcile it in isolation; stop on a semantic conflict or changed scope. Never rewrite someone else's work.

Match each promised behavior to a test and review finding. Migration verification and review are gates: verify a migration on a fresh schema and on an upgrade, and make the release notes match the final diff. Verify required build, platform, migration, accessibility and repository gates against the exact candidate. Check version policy and queue, update authorized release notes, compatibility guidance and docs, then recheck the final diff. A new migration in B invalidates a green result on A. Include fresh-schema, upgrade and recovery checks. Missing evidence means draft or blocked, never ready.

Trace each changed code path and check its test coverage. Where a gap is clear, write the missing test, at most two generation passes, and record the test count before and after. Compare the bound plan with the diff and report any scope drift before review. Run review with a specialist pass where one applies, and an adversarial pass on larger diffs. Each finding must quote the line behind it; a finding without a quoted line is unverified and is dropped. Triage review-bot comments as valid, already fixed or false positive; a false positive is closed only with the user's decision. Choose the version bump from the diff and the queue, add the CHANGELOG entry under Unreleased, and update TODOS only when the user asked to add an item.

Draft the change summary, user impact, checks with revisions, known gaps, rollout and backout. Only with permission publish the intended branch and create or update one PR. Verify target and remote head; after an uncertain response look for an existing result before retrying. Stop at the requested boundary; opening a PR is not permission to merge or deploy.

## Separate landing from production rollout

Identify the exact PR, current base and head, target environment, trigger type and recovery owner. Require explicit deployment authorization before a rollout or any merge that triggers one. If merge deploys and the user approved only merge, **stop before merging**. Offer a non-deploying route or request explicit permission for that target. A merge-only step is possible only when it cannot deploy and is independently permitted.

1. Confirm review, green required checks, version availability, compatible data changes and an actionable recovery path. On first use verify the target through a non-mutating preview. Wait only to the agreed deadline. Any changed head, stale result or uncertain trigger reopens preflight.
2. For an authorized landing, require the verified base and head pair to remain current through the merge. If either moves, revalidate the new candidate before proceeding; hold if the platform cannot enforce this. Read back the resulting revision. If automation owns rollout, observe that run rather than starting a duplicate. For a separately authorized manual rollout, promote only the verified artifact.
3. Match the served version to the release and verify a representative journey, service dependencies, workers and error signals. A successful build is not a successful deployment.

Readiness also covers the PR description and the docs it makes stale. Never use auto-merge or an admin override to get past a pending or failing check. Wait for each platform's own deployment to finish, and after rollout watch the agreed window before calling it done. Write the revert steps before rollout so recovery is ready.

On timeout reconcile actual state before retry. On regression hold further promotion, preserve the prior baseline, notify the operator and propose the last compatible version or a forward fix. Rollback requires its own authorization and data compatibility check. State separately what landed, what runs and what remains unknown.

## Watch a release without changing it

Identify release, baseline, affected journeys, check interval, observation window and escalation policy. Compare the same routes, data, viewport and environment. Use approved read-only probes; verify both the served version and a meaningful page indicator. Distinguish an instrumentation outage from an application failure. Without a trustworthy baseline state absolute failures and gaps only. When asked for a baseline, capture it before the change ships and stop there. Propose the pages to watch and wait for the user to confirm the list. Give each round an overall status of HEALTHY, DEGRADED or BROKEN, with the reasons. Offer a baseline update only when the user approves it, and never take it from an unhealthy observation.

Track consecutive observations per route and **failure signature**, not total error count. Under the default comparison rule, mark the first occurrence pending; confirm after two consecutive occurrences, resetting on recovery. Classify verified load failure as critical, new console error as high, load over twice baseline as medium and new missing link as low. Follow stricter incident rules immediately. Escalate confirmed high or critical failures promptly with times, affected route, revision and impact.

If X persists from baseline and Y appears twice, alert on Y alone: a signature already in the baseline is reported as persisting, not alerted. One 2.3× spike remains unconfirmed. Report sample count, pending and recovered events and blind spots at the deadline. Never auto-roll back or replace a known-good baseline with an unhealthy observation.

## Control a merge train by revision

Keep a single authorized controller; a planning request neither dispatches work nor merges. For each independent lane require immutable head and observed base, scope, dependencies, review disposition, test evidence, remaining approvals and cost limits. Reject stale or incomplete readiness messages. Order by prerequisites, serializing overlapping changes. Verify the combined candidate and every required gate before calling a slot.

Before each authorized landing compare the actual head and base to the verified pair. Confirm the resulting revision and health before advancing. If slot two changes after slot one landed, preserve slot one, invalidate two and dependent three, rebuild on the new base and refresh evidence. Do not transfer approvals across materially changed candidates.

Accept a lane's READY only with a full commit SHA, a pre-ship gate that passed on that exact tree, and a ship receipt for the same head; anything else is incomplete. Stamp each slot on call and verify the stamp before merging. Freeze the base during a train and check it again before each landing, so a moved base is never merged over silently. Record every flaky case with both runs in a ledger, and review that ledger in a daily fix pass; a second failure is never called a flake. Put owner decisions in the controller's record in the owner's own words, and require a short plan before a lane starts building.

On failure stop the queue. Compare the same check on the unchanged candidate and control only within permitted rerun limits. Isolate a first failing prefix if authorized; do not retry until lucky or spend beyond approval. Rebuild once after isolating the cause; persistent failure stays blocked. Return a digest of landed revisions, waiting slots, dependencies, confirmed flakes, next owner and decisions. Deployment is never implied by train membership.
