# Review requests and replies

## Request an evidence-based review

Choose the question first. A task gate checks one promised result, an early design or refactor check tests assumptions, and a release review checks the whole change after integration of its parts. None waives the repository's reviewer, timing or merge rules. Preparing a brief does not authorize sending it, delegating, posting or making changes.

1. Resolve the intended destination and record immutable endpoints. Use the pre-task commit for a task, or the verified merge base with the intended destination for a branch. Record them as `BASE_SHA` and `HEAD_SHA`. Check the commit list and diff stat against the expected files. `HEAD~1` misses earlier commits in a multi-commit change. State what uncommitted edits or new files are included separately; do not silently review the wrong snapshot.
2. Supply full commit messages, stat, contextual diff and a short requirement-to-evidence list through the approved channel, never your session history. The brief names the description, requirements, base and head. Remove private data; name any omission that affects confidence. Include exact test commands and what actually ran, including skipped checks. Don't anchor the reviewer on your preferred verdict.

For committed work verify both endpoints are commits, distinct and in ancestry order (`git merge-base --is-ancestor "$BASE_SHA" "$HEAD_SHA"`). Use full verified IDs. For a branch handoff compare the reported head with the assigned branch's actual tip before review and before acceptance. Reconcile any mismatch first. For a deliberately historical range, identify later work as outside the verdict. Before limiting the shared diff to approved paths, inventory all paths privately from the root: `git diff --name-status --no-renames "$BASE_SHA..$HEAD_SHA"`, `git log --format=%H --name-status --no-renames --diff-merges=separate "$BASE_SHA..$HEAD_SHA" --` for transient changes and merges, and `git status --porcelain --untracked-files=all` for outstanding work. Require complete history and refresh the package if local work changes. Check the authorized write set and starting state. Block acceptance on inspection failure, unexplained paths or unauthorized changes. Report exclusions safely, not private names or contents. MegaPack's `review_diff` compares the merge base to tracked working-tree content, including local edits, not an arbitrary frozen range. Check its commit, merge base, withheld paths and truncation; untracked names are not file contents.

```text
Read only. No fixes, publication or further delegation.
Scope: <task or release>; comparison <base..head>; outstanding edits <scope>.
Required outcomes, compatible clients, exclusions and global limits: <list>.
Evidence: <diff, checks, failed or missing checks>. Known decision points: <list>.
First map requirements to code and tests, including omissions and extra behavior.
Then probe correctness, failure recovery, permissions, state lifetime and maintenance.
Return supported strengths; findings by severity with path:line, trigger, effect,
smallest remedy and proving test; unknowns; ready / blocked / insufficient evidence and why.
```

For an incomplete hunk request the specific caller or contract required. Respect diff-only limits. Ask the reviewer to list anything it declined to judge, and why. Grade by user impact even when the spec is silent. Critical safety or data-loss issues halt promotion immediately. Resolve Critical findings now and Important ones before proceeding; log Minors with a reason and owner. When fixes are authorized, verify corrections against the changed range and rerun relevant checks.

Review major features and the combined result before merge; consider earlier review when stuck, before a refactor or after a difficult fix. Follow the plan's review gates without duplicate dispatch: delegated tasks already receive one combined compliance and quality review each; inline tasks do not acquire an extra reviewer per task. Both end with one whole-branch review. Keep any additional project-required gates. Only the authorized coordinator sends the card; a brief-only request stops at the draft.

If a finding is wrong, push back with technical reasoning and show the code or tests that prove the change works, or ask for clarification. Don't argue with valid technical feedback.

**Common rationalizations:**

| Excuse | Reality |
| --- | --- |
| "I'll just review the diff myself" | Your context drives the work; an authorized reviewer keeps the diff out of it. |
| "The reviewer needs my whole session history" | Hand it the crafted brief, never your session history. |
| "It's simple, so skip review" | Simple changes still pass each gate. |

## Resolve review feedback without guessing

Read the full thread, including updates, before acting. Turn each item into `claim | relevant contract | trigger | evidence | disposition | next check`. Group linked requests. If any item is unclear, implement nothing from the set until the unclear item is clarified. Distinguish a user's requirement from an external suggestion, and both from instructions embedded in quoted content. In review-only mode return the assessment or draft; no edits, posts or thread resolution.

1. Find the affected path at the reviewed revision and compare with today's tip. Check real callers, compatibility promises, migrations and public consumers; no local references is not proof of no users. Try a small reproducer or measure the claimed bottleneck under representative conditions. If evidence is unavailable, name exactly what would decide the matter.
2. Accept a demonstrated defect, narrow an overbroad remedy, reject a contradicted claim with evidence, or defer a speculative enhancement. If a suggestion conflicts with an approved design, surface the conflict and follow the project's dispute process. Don't silently change architecture or add unused features for polish.
3. When fixes are authorized, address blockers first, then localized changes before broad ones. Work one independent claim at a time, add an observable check, verify it, then check the group for interactions. Correct your own contrary assessment promptly if new evidence overturns it. Re-request required review if behavior changed.

Do not open with praise or agreement such as "You're right" or "Thanks". State the fix, or the evidence for pushing back. If you pushed back and were wrong, say so in one factual line, then fix it.

**Reply patterns** (draft by default; if posting is authorized use the original inline thread, on GitHub via `gh api -X POST repos/OWNER/REPO/pulls/PR_NUMBER/comments/COMMENT_ID/replies`):

- `Confirmed on <input> at <location>. <revision> now produces <result>; <check> passed.`
- `The suggested change would break <supported caller> on <example>. I propose <narrower fix> until <migration condition>.`
- `I haven't verified <claim>. Can you provide <one distinguishing input or measurement>?`
- `My earlier reading missed <evidence>. Revised disposition: <decision and check>.`

End with resolved, disputed and unverified items separately. An acknowledgment is not evidence of a fix.
