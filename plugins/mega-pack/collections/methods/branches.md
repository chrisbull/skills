# Isolated changes in Git

## Establish a safe working tree

Check first, even if a tool claims it already set up isolation. These are inspection commands in the intended checkout; don't print private paths outside the authorized context.

```sh
git rev-parse --show-toplevel --show-superproject-working-tree
git rev-parse --path-format=absolute --git-dir --git-common-dir
git worktree list --porcelain
git status --short --branch
git rev-parse --verify HEAD
```

Match canonical root, registered worktree, branch or detached commit, intended base and owner. A `.git` file alone proves nothing: a submodule belongs to another checkout, and a detached worktree may be managed by the host. Resolve the actual target repository first. Check the promised start commit for new work; on resume, verify ancestry and existing changes. Reuse the correct assigned tree, not someone else's; don't nest another or switch away from uncommitted work. Refuse a protected branch without explicit permission. If a named branch is required but the host supplied a detached HEAD, resolve the naming and ownership constraint before edits. Report a detached HEAD as externally managed and defer branch creation to finish time.

**Consent.** Ask before creating a worktree. Honor a declared preference, and if the user declines, work in place. If creation is authorized and needed, prefer a host tool that honors path, branch and base.

**Location, by priority:** a declared preference, then an existing `.worktrees` or `worktrees` folder, then the `.worktrees` default. Check the destination is unused and the branch name is not taken, resolving symlinks first. For an in-repo destination, from the root verify the **actual proposed path** with `git check-ignore -v -- "$relative_path/"`; require a positive ignore rule, not a negation. If the folder is not ignored, add the ignore rule on the task branch, commit it with a plain message, and only then create the worktree. Don't quietly edit ignore rules. With confirmed values, a manual creation looks like `git worktree add -b "$new_branch" "$new_path" "$base_sha"`.

**Denial and collision.** If the sandbox denies creation, tell the user the sandbox blocked the worktree, then work in the current assigned directory and run setup and baseline there. Never bypass the sandbox. On a collision or wrong base, stop and inspect. Never force, and never fall back to editing the primary checkout.

**Setup.** Run the inspection again in the new root. Auto-detect the project type (npm, cargo, pip, poetry or go mod) and run its dependency install, or use the project's setup instructions and lockfile. Check service ports, test databases and caches for shared state, since isolated files do not isolate services. Run the relevant baseline before changing behavior. If the baseline fails, report the failures and ask whether to proceed or investigate. Separate pre-existing failures from new ones. Return `tree and owner | branch/commit and base | initial changes | setup and baseline result | limitations`.

## Integrate or preserve a finished branch

**Announce at start:** "I'm using the finishing-a-development-branch skill to complete this work."

Before changing directories, record `GIT_DIR`, `GIT_COMMON`, `WORKTREE_PATH` (`git rev-parse --show-toplevel`), the topic path, checkout manager, branch or detached SHA, intended destination, comparison base and current tip. Run the project's full test suite on this tip and stop with a failure report if it fails; offer the menu only after a green run. Verify the full change, required reviews, outstanding edits and unique commits. Identify the base from the plan, the conversation or the upstream; if unknown, ask "This branch split from X, correct?" before merging, because merging into the wrong base is expensive to undo. Detect the environment by comparing the git dir with the common dir: normal repo, linked worktree or detached HEAD. That chooses the menu and the cleanup path. A commit-only assignment ends at handoff.

Offer only the options the state allows. Normal repo or named-branch worktree: merge back locally, push and create a pull request, or keep the branch as-is (local integration, remote review, hold). Detached HEAD: push as a new branch and create a pull request, or keep as-is, with no merge. Wait for the answer. Normal repo: nothing to clean up. Linked worktree on a named branch: clean up by provenance. Detached: externally managed, so leave it in place.

Keep the tree, branch and untracked notes intact until cleanup is verified; never force, reset or delete to make a push or merge easier. Ownership check before cleanup: name the topic that created the worktree, and confirm the tested revision is the merged revision, not only the topic tip.

- **Local integration (merge):** check the destination checkout is permitted, clean and at the expected revision. Run `git checkout <base>`, `git pull`, then `git merge <topic>` with the project's merge procedure. On conflicts or divergence, preserve both sides; don't overwrite or silently rebase. Run the test command on the merged result, even if the topic passed. If a merged test fails, stop: report the failing command, the merged SHA and recovery options, and leave the worktree and branch in place.
- **Remote review (push and PR):** only with authority for that remote, branch and publication. Check whether a request already exists. Run `git push -u origin <topic>` without force; from a detached HEAD, `git push origin HEAD:refs/heads/<new-name>`. Verify the remote SHA. Create the request against the base with the forge CLI or the URL push prints, following the repo's PR template: include base, behavior, test evidence and known gaps. Report the URL, leave pending checks pending, and keep the branch and tree while needed.
- **Hold:** report "Keeping branch <name>; worktree preserved at <path>", with the exact tip, workspace and remaining steps. For detached work, preserve the reference through the host's retention mechanism or an authorized new name at that SHA; don't guess a destination or leave the only copy to automatic disposal.

**Cleanup is a separate check, after a successful merge.** Verify the target contains the topic tip with `git merge-base --is-ancestor "$topic_sha" "$target_sha"`, or establish equivalent reviewed contents after a squash. Recheck the branch hasn't moved. Inspect staged, unstaged, untracked and important ignored files by name (`git -C "$worktree" status --porcelain -uall`); preserve anything not clearly yours to discard. Leave host-owned trees to their manager. If the platform provides a workspace-exit tool, use it. Otherwise run removal from outside the worktree with the captured values: `git worktree remove "$worktree"`, then `git worktree prune`. Remove only a worktree under `.worktrees/` or `worktrees/` that you created, then `git branch -d` (safe delete, never `-D`) if permitted. Never force removal. If removal is refused for uncommitted files, show them by name and ask: commit, move or delete.

**Discard** only on an explicit request. List the branch, unique commits and tree; delete only after the user types `discard`. Then clean up the worktree as above and force-delete the branch with `git branch -D`. No implicit discard, remote deletion or cleanup of unrelated trees.

**Quick reference:**

| Option | Merge | Push | Keep worktree | Cleanup branch |
| --- | --- | --- | --- | --- |
| 1. Merge locally | yes | - | - | yes |
| 2. Create PR | - | yes | yes | - |
| 3. Keep as-is | - | - | yes | - |
| Discard (explicit request only) | - | - | - | yes (force) |

**Common rationalizations:**

| Excuse | Reality |
| --- | --- |
| "Tests passed earlier this session" | Run the suite on the tree you are about to integrate. |
| "They obviously want it merged" | Integration is their decision. Present the menu and wait. |
| "'Yeah, get rid of it' counts as confirmation" | Only the typed word `discard` authorizes deletion. |
| "Removal refused; `--force` just finishes the cleanup" | The refusal means files exist only in that worktree. Show them and ask. |
| "The push was rejected; force-push will fix it" | The remote moved. Investigate; force-push only on explicit request. |
