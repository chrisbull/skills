# Isolated changes in Git

## Establish a safe working tree

Check first, even if a tool claims it already set up isolation. These are inspection commands in the intended checkout; don't print private paths outside the authorized context.

```sh
git rev-parse --show-toplevel --show-superproject-working-tree
git rev-parse --path-format=absolute --git-dir --git-common-dir
git worktree list --porcelain
git status --short --branch
git rev-parse --verify 'HEAD^{commit}'
```

Match canonical root, registered worktree, branch or detached commit, intended base and owner. A `.git` file alone proves nothing: a submodule belongs to another checkout, and a detached worktree may be managed by the host. Resolve the actual target repository first. Check the promised start commit for new work; on resume, verify ancestry and existing changes. Reuse the correct assigned tree, not someone else's; don't nest another or switch away from uncommitted work. Refuse a protected branch without explicit permission. If a named branch is required but the host supplied a detached HEAD, resolve the naming and ownership constraint before edits. Report a detached HEAD as externally managed and defer branch creation to finish time.

**Consent.** Honor existing authorization and required isolation; otherwise ask before creating a worktree. Record the requested base as a full commit ID (`base_sha`), defaulting to the current local tip, not the remote default. If no commit exists, resolve the starting point first. For a cross-repo plan verify a separate tree and base in each repo; match task branch names where permitted.

**Location, by priority:** required project path, declared preference, existing `.worktrees` or `worktrees` folder, then `.worktrees`. Check the destination is unused and the branch name is not taken, resolving symlinks first. For an in-repo destination, from the root verify the **actual proposed path** with `git check-ignore -v -- "$relative_path/"`; require a positive ignore rule, not a negation. If missing, resolve the ignore rule through the permitted task-branch workflow before proceeding. Never modify the primary checkout as a shortcut. Prefer a host tool that honors path, branch and base. Otherwise, where allowed: `git worktree add -b "$new_branch" "$new_path" "$base_sha"`.

**Denial and collision.** Report a declined or blocked creation. Continue in place only if already assigned a permitted workspace meeting the isolation rules. Never bypass a sandbox or force a collision.

**Base check.** Repeat inspection in the returned path, even if the host didn't change directories. If HEAD differs, `git merge-base --is-ancestor HEAD "$base_sha"` tests whether the tool left out local commits. Only in a clean, newly assigned task branch, when authorized and that check succeeds, use `git merge --ff-only "$base_sha"` there and verify the result. If the tip is ahead, check the reverse ancestry and confirm the extra commits are intended; an exact base still requires equality. On divergence, error or unexpected history, stop and resolve the base, never reset.

**Setup.** Use the project's setup instructions and lockfile in that tree; install only if authorized. A `pyproject.toml` alone does not establish Poetry: check `poetry.lock` or `[tool.poetry]`. Check service ports, test databases and caches for shared state, since isolated files do not isolate services. Run the relevant baseline before changing behavior. If the baseline fails, report the failures and ask whether to proceed or investigate. Separate pre-existing failures from new ones. Return `tree and owner | branch/commit and base | initial changes | setup and baseline result | limitations`.

## Integrate or preserve a finished branch

Before changing directories, record the topic root (`git rev-parse --show-toplevel`), checkout manager, branch or detached SHA, intended destination, comparison base and current tip. Compare `git rev-parse --path-format=absolute --git-dir --git-common-dir` to detect a linked tree; check detached status separately with `git branch --show-current`. Confirm the destination from the plan or project; ask if ambiguous. A commit-only assignment ends at handoff.

**Preserve local work.** In a linked tree check `git -C "$worktree" status --porcelain -uall --ignored=matching` now and again immediately before removal. Inspect names only, including inside collapsed ignored directories: look for unfinished plan workspaces, saved mockups and sibling sessions (including `.megapack`, `.superpowers/sdd` and `.superpowers/brainstorm`). A clean ordinary status can hide them and even unforced removal can erase them. Stop cleanup on inspection errors or unaccounted files. Neither a cleanup request nor branch discard authorizes deleting local files.

Verify the full change, required reviews, outstanding edits and unique commits. Run the project's full suite against the exact tip to integrate, not a dirty overlay; stop promotion on failure or missing proof. Preserve unrelated files while testing or integrating authorized commits. Follow an already authorized outcome; otherwise offer only permitted options and wait. Normal repo or named-branch worktree: local integration, remote review, or hold. Detached HEAD: publish as a new branch for review or hold, no local merge. Leave detached and host-owned workspaces to their manager.

Keep the tree, branch and untracked notes intact until cleanup is verified; never force, reset or delete to make a push or merge easier. Ownership check before cleanup: name the topic that created the worktree, and confirm the tested revision is the merged revision, not only the topic tip.

- **Local integration (merge):** check the destination checkout is permitted, clean and at the expected revision. Update it through the project's process, then merge the verified topic tip there. On conflicts or divergence, preserve both sides; don't overwrite or silently rebase. Run the test command on the merged result, even if the topic passed. If a merged test fails, stop: report the failing command, the merged SHA and recovery options, and leave the worktree and branch in place.
- **Remote review (push and PR):** only with authority for that remote, branch and publication. Check whether a request already exists. Run `git push -u origin <topic>` without force; from a detached HEAD, `git push origin HEAD:refs/heads/<new-name>`. Verify the remote SHA. Create the request against the base with the forge CLI or the URL push prints, following the repo's PR template: include base, behavior, test evidence and known gaps. Carry all deferred and parked findings from the handoff into the description, excluding private details. Report the URL, leave pending checks pending, and keep the branch and tree while needed.
- **Hold:** report "Keeping branch <name>; worktree preserved at <path>", with the exact tip, workspace and remaining steps. For detached work, preserve the reference through the host's retention mechanism or an authorized new name at that SHA; don't guess a destination or leave the only copy to automatic disposal.

**Cleanup is a separate check, after a successful merge.** Verify the target contains the topic tip with `git merge-base --is-ancestor "$topic_sha" "$target_sha"`, or establish equivalent reviewed contents after a squash. Recheck the branch hasn't moved. Only retire your own task tree in the project-approved directory. After repeating the preservation check, use the permitted workspace-exit tool or, from outside that tree, `git worktree remove "$worktree"`. Only after successful removal, if permitted, use `git branch -d` for the merged topic. Never force removal or prune unrelated trees.

If uncommitted files or saved sessions remain, or removal is refused, preserve the tree and branch. List the affected names privately and ask about those specific items: keep, move, commit eligible project files or explicitly delete. No answer means keep. Never clear them by cleaning, stashing, restoring or resetting; never force-add ignored scratch. Recheck after the user's choice.

**Discard** only on an explicit request. List the branch, unique commits and tree; require the user to type `discard` and follow project policy. Apply the same file and ownership checks first. No implicit discard, remote deletion or cleanup of unrelated trees.

**Quick reference:**

| Option | Merge | Push | Keep worktree | Cleanup branch |
| --- | --- | --- | --- | --- |
| 1. Merge locally | yes | - | - | yes |
| 2. Create PR | - | yes | yes | - |
| 3. Keep as-is | - | - | yes | - |
| Discard (explicit request only) | - | - | until cleared | only if authorized |

**Common rationalizations:**

| Excuse | Reality |
| --- | --- |
| "Tests passed earlier this session" | Run the suite on the tree you are about to integrate. |
| "They obviously want it merged" | Follow explicit authority; if absent, present the permitted choices and wait. |
| "'Yeah, get rid of it' counts as confirmation" | Only the typed word `discard` authorizes deletion. |
| "Removal refused; `--force` just finishes the cleanup" | The refusal means files exist only in that worktree. Show them and ask. |
| "The push was rejected; force-push will fix it" | The remote moved. Investigate; force-push only on explicit request. |
