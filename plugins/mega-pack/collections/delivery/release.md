# Release controls

Treat setup, publication, merge, rollout, monitoring and rollback as separate permissions. Require explicit deployment authorization for the exact target, including merges that trigger deployment. A green check, old handoff or recommendation grants no authority. Read-only and planning requests produce a reply only. Never install integration tools, alter permissions, bypass a gate or expose credentials.

## Define the deployment contract

Detect the platform from its config files: fly.toml, render.yaml, vercel.json, netlify.toml, a Procfile, railway settings, or GitHub deploy workflows. Give each platform its own steps and note which ones deploy on merge. Identify the trusted deployment definition, responsible operator and supported environments. For each, record branch, trigger, build source, immutable artifact identifier, destination, readiness signal, timeout and last known good version. Distinguish preview URLs from stable production addresses. Identify database compatibility, background workers and required post-release checks. Use capability status, not secret values.

Walk a hypothetical revision from approval to delivery. If the platform deploys on merge, mark that merge as a deployment boundary. Specify how to confirm the running version, observe error and latency budgets, halt promotion and recover state. Missing rollback ownership or ambiguous target means setup is incomplete.

Once complete, propose a short Deploy Configuration block for the repo's instructions file, with the platform, target, trigger and recovery owner. Write it there only with authority to edit the repo.

Return a proposed settings diff or checklist first. Only with configuration authority, make the smallest non-triggering change and validate through a genuinely non-mutating preview. If saving the setting can deploy, stop for explicit rollout permission. Verify the resolved target and trigger; on mismatch restore only the authorized change. Do not run a release to prove setup.

Existing configuration. First look for a `## Deploy Configuration` section in the repo's CLAUDE.md. If one exists, show it and offer three choices: reconfigure from scratch (overwrite), edit one field, or done. Done stops the skill without writing.

Default branch and merge method. Resolve the default branch with `gh repo view --json defaultBranchRef`. Ask for the merge method, limited to the methods the repo allows (squash, merge or rebase).

Platform steps. Use the detected platform, and ask which one serves production if several are found.
- Fly.io (`fly.toml`): take the app name from the file, check that the `fly` CLI exists, and run `fly status` if it does. Infer `https://<app>.fly.dev` and confirm it with the user, because some apps use custom domains. Use `/health` as the health check if it returns a 2xx status, otherwise the root URL.
- Render (`render.yaml`): take the service name and type from the file. Check only whether `RENDER_API_KEY` is set, and print only "set" or "not set", never any part of the key. Infer `https://<service>.onrender.com` and confirm it. Render auto-deploys from the connected branch on merge, so the wait after a merge polls that URL until it shows the new version.
- Vercel (`vercel.json` or `.vercel/`): check for the `vercel` CLI and list production deployments if it exists. Vercel auto-deploys on merge only when the project is connected to this Git repo; for a CLI-only project, ask how it deploys. Ask for the production URL if the CLI cannot give it.
- Netlify (`netlify.toml`): auto-deploys on push. Ask for the production URL and confirm it. Never infer it from the repo name.
- GitHub Actions only: read the deploy workflow, ask for the production URL, and use `gh run list --workflow <file> --limit 1 --json headSha,status,conclusion` as the status command.
- Heroku or Railway markers: treat them as a suggestion only. Collect the URL, trigger and status check through the manual questions.
- Custom or manual: ask one question at a time. How are deploys triggered: automatically on push to the default branch, through a GitHub Actions workflow, through a script or CLI command, manually, not yet (the first production deploy is still to come), or never (a library, CLI or tool). Then ask for the production URL, the way a deploy is checked (an HTTP health check at a URL, a CLI command, the Actions workflow status, or just the URL loading), and any commands to run before the merge or after it but before verification.

Nothing deployed yet. If the answer is that the first production deploy is still to come, write nothing. Tell the user to run this skill again after the first production deploy, because there is no URL or trigger to record yet.

Never deploys. For a library or CLI that never deploys, write a configuration that says so, with the trigger and URL set to none.

Write. Collect any unconfirmed field before writing, and write only fields the user confirmed or a platform step set. Write the block with the platform, URL, workflow or auto-deploy note, status command, merge method, project type and health check, plus the hooks: pre-merge command, deploy trigger, deploy status, and health check. The hook commands must be the exact commands the land-and-deploy skill runs. Replace the existing section, or append a new one, only in a repo where the user has authority to edit.

Verify. Try the health check URL and the status command once each. Report the results. A failed check does not block the configuration, because the health check may be down temporarily. Do not run a release to prove the setup.

## Read the release queue without reserving a version

Record the observation time, target branch, version scheme and latest confirmed release. Read permitted open changes and local sibling proposals separately. For each show version, owner branch, head, status, target and evidence freshness. Group by release line and destination before sorting by the project's version rules. A local worktree is not a remote claim.

Flag duplicate claims first, then stale proposals and higher active siblings. If a query fails, mark that view stale or offline; an empty response is not evidence of a free slot. Calculate a provisional next version only from a complete compatible view and known bump policy. Never write a stamp, reserve a number, refresh refs via writes or advance a queue.

Treat a sibling as active only when it is ahead of base, changed within the last 24 hours and has no open PR; list the others separately as possibly stale. Show a next-version preview for each bump type (patch, minor, major), and end with one suggested next action.

Two claims on 2.4.1 must be ordered before assigning another version. A local 2.4.2 proposal deserves a collision check, not automatic priority. Recommend refreshing the queue and recalculating just before landing.

Base branch. Use the current PR's base branch if there is one, else the repo's default branch, else `main`. Print the base branch name.

Current versions. Read the current branch's VERSION at HEAD. Fetch the base branch from origin, then read its VERSION there. If the base cannot be read, report it as unreadable; do not guess a value.

Queue. Query the version queue once for each bump level (micro, patch, minor, major) with the `gstack-next-version` utility, and write each answer to its own file in a private temporary folder. If a query fails, record an offline marker for that level instead of an empty answer. Treat `patch.json` as the canonical queue and sibling list, and read its claimed versions, sibling worktrees and active siblings with jq, plus the detected host (github, gitlab or unknown).

Temporary folder. Create the folder with mktemp under the temp directory. Before removing it, check that its path matches the temporary pattern, that it is a real folder owned by the current user and not a link. Remove only the four level files, then the folder, without recursive deletion. If cleanup fails, name the folder in the report so the user can remove it.

Dashboard. Render the report as a fixed box with the repo, the base version, the host, and a status of ONLINE, or OFFLINE with the reason. Under it, list open PRs that claim versions on the base, marking any two claims on the same version as a collision. Then list the sibling worktrees in a table: path, branch, VERSION, last commit age, PR, and an active marker. A sibling is active only when it is ahead of base, changed within the last 24 hours, and has no open PR; list the rest as possibly stale.

Previews. Show the next version for each bump type: micro, patch, minor and major, and mark any bump that would pass a claimed version.

Offline. When the queue is unavailable, show a short OFFLINE block with the reason, and note that local bumps still work but collisions cannot be detected.

Next action. End with one suggested action: refresh and recalculate before landing when there is a collision; rebump at land time when an active sibling outranks the branch; or say the queue is clean. Only offer the audit utility for sibling worktrees whose last commit is weeks old, and only as a read-only check.

Read-only. This skill writes no files other than its temporary level files, makes no git changes and no network state changes. It is safe in plan mode.

## Prepare a reviewed change for a pull request

Trace each changed code path and check its test coverage. Where a gap is clear, write the missing test, at most two generation passes, and record the test count before and after. Compare the bound plan with the diff and report any scope drift before review. Pick review depth from the diff's size and risk: a specialist pass where one applies, and an adversarial pass on larger diffs. Each finding must quote the line behind it; a finding without a quoted line is unverified and is dropped. Triage review-bot comments as valid, already fixed or false positive; a false positive is closed only with the user's decision. Choose the version bump from the diff and the queue, apply it with the project's version tool rather than by hand, add the CHANGELOG entry under Unreleased, and update TODOS only when the user asked to add an item. Audit the docs in a separate pass before push.

Draft the change summary, user impact, checks with revisions, known gaps, rollout and backout, and use it as the PR title and body. Only with permission publish the intended branch and create or update one PR. With permission, open the PR early once free tests pass, so review runs in parallel. Verify target and remote head; after an uncertain response look for an existing result before retrying. Record a receipt for each step so a rerun does not repeat a bump, push or PR. When asked, hand off without opening a PR. Commit generated tests with the change when committing is authorized. Stay within the token budget, and hand off what does not fit. Stop at each gate until the problem is fixed or the user answers, and stop at the requested boundary; opening a PR is not permission to merge or deploy.

Branch gate. Abort when the current branch is the base or the repo's default branch: "You're on the base branch. Ship from a feature branch." App Store or TestFlight distribution for an Apple app runs through its own release adapter from the current branch. The branch gate and the repository landing steps apply only to repository landing.

Pre-flight. Merge the base branch into the feature branch before the tests, resolve any conflicts, and rerun the tests after the merge. Never force-push.

Tests and evals. Run the test suite. Run the eval selector for any changed prompt or eval, and record `evals: none affected` when none apply. On a red eval or a failed test shard, diagnose from its output and fix the cause, then re-run only the failing cases. Do not re-run a paid eval hoping for a pass.

Coverage and plan. Trace each changed code path and check its test coverage. Where a gap is clear, write the missing test and record the test count before and after. Generated tests must pass before anything is committed. Compare the plan with the diff, and report scope drift before review.

Review depth. Classify the diff first (docs-only, small, or large or risky), and escalate the review depth automatically from that: a specialist pass where one applies, and an adversarial pass on large or risky diffs. Each finding must quote the line behind it; a finding without a quoted line is unverified and is dropped. Only test failures, production-breaking defects, and data or secret loss block the ship. Report everything else without blocking. Report a review or coverage gap as missing, never as a pass.

Review bot comments. Triage each one as valid, already fixed, or false positive. Close a false positive only with the user's decision.

Version and notes. Choose the version bump from the diff and the queue, and apply it with the project's version tool, never by hand. Add the CHANGELOG entry under Unreleased. When the change finishes a TODO item, mark it completed in the same change. Add new TODO items only when the user asks.

Docs audit. Before the push, run the documentation audit as a separate pass that does not write the PR.

Verification. Verify the exact candidate against the build, test and repository gates before the push. Reuse an earlier verification receipt only when it is bound to the current HEAD; otherwise repeat the verification.

Publishing. Only with permission, publish the branch and create or update one PR. Draft the summary, user impact, checks with revisions, known gaps, rollout and backout, and use it as the PR title and body. With permission, open the PR early once the free tests pass, so review runs in parallel. After an uncertain response, look for an existing PR before retrying. Record a receipt for each step so a rerun does not repeat a bump, push or PR. Stop at each gate until the problem is fixed or the user answers. Opening a PR is not permission to merge or deploy.

Before the pull request, verify that database migrations apply and roll back, get review, and confirm the release notes match the change.

## Separate landing from production rollout

Identify the exact PR, current base and head, target environment, trigger type and recovery owner. Require explicit deployment authorization before a rollout or any merge that triggers one. If merge deploys and the user approved only merge, **stop before merging**. Offer a non-deploying route or request explicit permission for that target. A merge-only step is possible only when it cannot deploy and is independently permitted.

1. Confirm review, green required checks, version availability, compatible data changes and an actionable recovery path. On first use verify the target through a non-mutating preview. Wait only to the agreed deadline. Any changed head, stale result or uncertain trigger reopens preflight.
2. For an authorized landing, require the verified base and head pair to remain current through the merge. If either moves, revalidate the new candidate before proceeding; hold if the platform cannot enforce this. Read back the resulting revision. If automation owns rollout, observe that run rather than starting a duplicate. For a separately authorized manual rollout, promote only the verified artifact.
3. Match the served version to the release and verify a representative journey, service dependencies, workers and error signals. A successful build is not a successful deployment.

Readiness also covers the PR description and the docs it makes stale. Never use auto-merge or an admin override to get past a pending or failing check. Wait for each platform's own deployment to finish, and after rollout watch the agreed window before calling it done. Write the revert steps before rollout so recovery is ready.

On timeout reconcile actual state before retry. On regression hold further promotion, preserve the prior baseline, notify the operator and propose the last compatible version or a forward fix. Rollback requires its own authorization and data compatibility check. State separately what landed, what runs and what remains unknown.

Platform. Detect the host from the remote URL: github.com means GitHub, a URL with "gitlab" means GitLab. Otherwise check the GitHub CLI's auth status, then GitLab's. This skill supports GitHub only. On GitLab or an unknown host, stop and say so; do not guess the merge route. Resolve the base branch from the PR's target, then the repo's default branch, then `origin/HEAD`, `main` or `master`.

Authentication. Run `gh auth status` first. If it fails, stop and ask the user to run `gh auth login`, then retry.

Resolve the PR. Take the PR number from the argument, or from the current branch. Read the PR's number, state, title, URL, mergeability, base and head branch names, and head and base SHAs in one query, and fail if any field is unknown. Tell the user the number, title, head → base and head SHA. Every later command targets this repo and this PR, never the current branch. No PR: stop and suggest `/gstack-ship`. Closed: stop and ask whether to reopen. Merged: stop, suggest `/canary <url>`, and do not merge again or claim a deploy happened.

Local checkout. Before relying on local evidence, confirm the checkout is on the PR's head branch, at the PR's head SHA, with no uncommitted changes. On a mismatch, stop and ask the user to save their work and check out the PR branch. Never switch, reset or stash for them. Fetch the base branch, then record its SHA and the change scope before merging. Docs-only is true only when the changes are all in docs; unknown scope is not docs-only.

Dry run. Before the first rollout to a target, run the dry-run validation in the deploy section, and save its confirmation fingerprint. If the deploy configuration or deploy workflow files change later, validate again. A saved fingerprint proves setup was confirmed, not that a deploy succeeded.

CI gate. Gate on every check on the PR's head SHA, required or not. An error (auth, network or schema) is an error, never "no required checks". Stop on a failing required check. Only a failing non-required check, or no checks at all after a 60-second re-poll, needs the user's explicit approval before merging. Check for merge conflicts too: stop on `CONFLICTING`, and stop if the mergeability read fails.

Wait. Use one watcher to wait for CI to turn green, not a loop of your own. A red required check or a blocked result stops the run. If the head moves, it is a new push: restart from the pre-flight.

Merge only with permission. Merge only after the user has explicitly authorized it for this target. Never use auto-merge or an admin override to pass a pending or failing check. If the merge triggers a deploy and the user approved only the merge, stop before merging.

Revision check. After the merge, read the resulting revision back, and check that the base and head pair stayed current through the merge.

Version drift. Before the merge, compare the VERSION file and its CHANGELOG entry with the base branch and with the versions other open pull requests claim. Stop on any drift or clash.

Readiness gate. Run one last readiness check immediately before the merge: required checks green on the same SHA, no conflicts, and no new commits since the user approved the merge.

Deploy path. Before merging, say whether the merge goes straight to the base, through a merge queue, or triggers an auto-deploy.

Deploy run. Find the deploy run for the exact merge commit and the target environment. A run for another SHA or environment does not count. Watch it with progress updates, one check at a time, and stop at the agreed deadline.

Failure. On a failed deploy, pull the failed run's logs first, then offer three choices: revert, run a health check, or finish unverified. Never revert without the user's approval.

Revert. Revert by merge shape: for a two-parent merge, revert against the mainline parent; for a squash, revert that one commit; for a rebase range, revert each commit in reverse order. On a protected branch, open a revert pull request instead of pushing; the user approves any push.

Canary. After the deploy, run the health canary on the production pages: reachability, console errors, load time and screenshots.

Report. Report three lines (what landed, what is running, what is unknown), then one verdict. Save a short deploy report with each step's timing in the run's report folder.

Follow-ups. Suggest the next steps: the canary, a benchmark if performance may have changed, and a docs update if the docs went stale.

Cleanup. Clean up the merged branch only after the user confirms, and never the base branch or a branch with unmerged work.

Guards. Stop on red or unknown readiness, conflicts or failing tests, and never merge past them. Never force-push.

## Watch a release without changing it

Identify release, baseline, affected journeys, check interval, observation window and escalation policy. Compare the same routes, data, viewport and environment. Use approved read-only probes; verify both the served version and a meaningful page indicator. Distinguish an instrumentation outage from an application failure. Without a trustworthy baseline state absolute failures and gaps only. When asked for a baseline, capture it before the change ships and stop there. Propose the pages to watch and wait for the user to confirm the list. Give each round an overall status of HEALTHY, DEGRADED or BROKEN, with the reasons. Offer a baseline update only when the user approves it, and never take it from an unhealthy observation.

Track consecutive observations per route and **failure signature**, not total error count. Under the default comparison rule, mark the first occurrence pending; confirm after two consecutive occurrences, resetting on recovery. Classify verified load failure as critical, new console error as high, load over twice baseline as medium and new missing link as low. Follow stricter incident rules immediately. Escalate confirmed high or critical failures promptly with times, affected route, revision and impact.

If X persists from baseline and Y appears twice, alert on Y alone: a signature already in the baseline is reported as persisting, not alerted. One 2.3× spike remains unconfirmed. Report sample count, pending and recovered events and blind spots at the deadline. Never auto-roll back or replace a known-good baseline with an unhealthy observation.

Browser and platform. Run the browse skill's Aside readiness check before any browser step. Use Aside if it is ready; otherwise use gstack's own headless browser (`$B`). Follow the browse rules: own tabs only, consent before a non-local mutating action, no credential handling. Detect the git platform and base branch from the remote URL, using the GitHub or GitLab CLI when needed.

Setup. Create the report folder `.gstack/canary-reports/` (by default), with `baselines/` and `screenshots/` inside. Parse the arguments: the URL, `--baseline`, `--pages`, `--quick` (one pass only), and a duration from 1 to 30 minutes. The default duration is 10 minutes.

Baseline. With `--baseline`, capture the state before the deploy ships, for each page in `--pages` or the homepage. Each page records its screenshot, console error count and messages, load time (`loadEventEnd`), the text snapshot, and any 404 links. Save the manifest as `.gstack/canary-reports/baseline.json`. Then stop and tell the user: deploy, then run the canary to monitor. Never take a baseline from an unhealthy observation.

Pages. Without `--pages`, auto-discover pages from same-origin navigation links. Leave out logout, signout, delete, remove, cancel and unsubscribe URLs. Keep the top five plus the homepage. Confirm the list with the user before monitoring, with the options: the recommended list, add pages, or the homepage only.

Pre-deploy reference. If no `baseline.json` exists when monitoring starts, take a snapshot of each page, save it as `.gstack/canary-reports/pre-monitor.json`, and leave any baseline file untouched. It is a monitoring-start reference, not proof of health.

Monitoring loop. Run one check per page, once a minute, until the deadline. Never overlap rounds: if a round runs longer than a minute, start the next one at once. Each check reopens the page from its URL and saves a fresh screenshot named for the page and check number. For `--quick`, run one pass and stop.

Classification. Track each failure by its signature (the route plus the failing identity), not by its total count. The first occurrence is pending. Two consecutive occurrences confirm it, and a recovery resets it. A verified page-load failure is critical. A new console error is high. A load time over twice the baseline is medium. A new missing link is low. A signature already in the baseline is reported as persisting, not alerted. Stricter incident rules apply immediately.

Escalation. When a critical or high failure is confirmed, tell the user promptly. Give the time, the page, the type, the finding, the screenshot path, the baseline and current values, and the revision. Offer four choices: investigate now, keep monitoring, roll back, or dismiss as a false positive. The canary never rolls back on its own.

Evidence. Save a screenshot for every check and every alert in the screenshots folder.

Report. At the end, or when the user stops early, give each page a status of HEALTHY, DEGRADED or BROKEN, with its error and load-time figures, the alert counts by type, the sample count, the pending and recovered events, and the blind spots. Give the overall status: BROKEN if any critical alert was confirmed, DEGRADED if any alert was confirmed, otherwise HEALTHY. Save the report as markdown and JSON in `.gstack/canary-reports/`, dated.

Baseline update. Offer to update the baseline only when the deploy is healthy and the user approves it. Then copy the latest screenshots into `baselines/` and rewrite `baseline.json`.

## Control a merge train by revision

Keep a single authorized controller; a planning request neither dispatches work nor merges. For each independent lane require immutable head and observed base, scope, dependencies, review disposition, test evidence, remaining approvals and cost limits. Reject stale or incomplete readiness messages. Order by prerequisites, serializing overlapping changes. Verify the combined candidate and every required gate before calling a slot.

Before each authorized landing compare the actual head and base to the verified pair. Confirm the resulting revision and health before advancing. If slot two changes after slot one landed, preserve slot one, invalidate two and dependent three, rebuild on the new base and refresh evidence. Do not transfer approvals across materially changed candidates.

Accept a lane's READY only with a full commit SHA, a pre-ship gate that passed on that exact tree, and a ship receipt for the same head; anything else is incomplete. Stamp each slot on call and verify the stamp before merging. Freeze the base during a train and check it again before each landing, so a moved base is never merged over silently. Record every flaky case with both runs in a ledger, and review that ledger in a daily fix pass; a second failure is never called a flake. Put owner decisions in the controller's record in the owner's own words, and require a short plan before a lane starts building.

On failure stop the queue. Compare the same check on the unchanged candidate and control only within permitted rerun limits. Isolate a first failing prefix if authorized; do not retry until lucky or spend beyond approval. Rebuild once after isolating the cause; persistent failure stays blocked. Return a digest of landed revisions, waiting slots, dependencies, confirmed flakes, next owner and decisions. Deployment is never implied by train membership.

Hold the dependent third slot in place while the first two land. When the base lands, rebuild that slot against the landed base and re-verify it. Never merge it on the old base.
