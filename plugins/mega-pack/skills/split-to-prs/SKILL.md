---
name: split-to-prs
description: >-
  Split current work into small reviewable PRs. Use when the user asks to split
  a chat, set of changes, branch, or PR.
---
<!-- Changed from saski/arnesto@b073e42 (Unlicense): verify the untouched source and build approved slices in isolated worktrees. -->
# Split to PRs

Turn one pile of work into a few small PRs.

## Hard rules

- Plan read-only. Get approval for the slices and local actions before creating worktrees, branches or commits. Get separate explicit permission to push named branches and open PRs; a split plan alone never authorizes publication.
- The original checkout, index and branch stay untouched. Never move work out of them, stash, reset, clean, rewrite history, force a command, delete a branch or create backup refs or copies.
- Stage only approved literal files or hunks in the slice worktree. Never stage a directory, wildcard or the entire tree.

## 1. Check the state

From the source root, identify the local default branch, its merge base with `HEAD`, and the committed changes since that fork. Inventory staged, unstaged and untracked paths with `git --no-optional-locks status --porcelain=v1 -z --untracked-files=all`. Parse NUL-delimited records, including both paths of renames. Inspect the two diff layers separately; a net diff can hide a staged change undone in the working file. Exclude secrets, ignored files and unrelated work; inspect content only within authorized scope.

Use chat context and ownership signals (`CODEOWNERS`, nested ownership files or repo equivalents) to identify reviewer boundaries.

## 2. Propose the split

Show titles, dependencies and the paths or hunks assigned to each slice, including new files, deletions and anything left out. Show a Mermaid diagram for multiple slices. Default to independent PRs off the default branch; stack foundations before consumers only for real dependencies.

Resolve ambiguous ownership or overlapping edits, including which versions to keep when staged and unstaged changes overlap. Wait for approval.

## 3. Verify the baseline before creating any slice

Keep the original files and index as the recoverable source, not just a diff or a hash. Record this comparison baseline in memory, not in the repository:

1. Pin the source branch, `git rev-parse --verify HEAD`, default tip and merge base by commit ID. Match the inventory above to the approved list, including untracked-only work.
2. For each approved repo-relative file (both sides of a rename), record its status and `git --literal-pathspecs ls-files --stage -z -- "$path"` entry: mode and staged blob ID, or explicit absence. Stop on conflicts, submodules, sparse paths, links or paths outside the checkout.
3. For each present regular file, including every approved untracked file, record its executable bit and `git hash-object --no-filters -- "$path"` from the working tree. Record a verified deletion as absent. An error is not an empty result. Do not follow symlinks or hash directories.
4. Repeat the baseline checks before starting, before each commit or publication and at the end. Stop on errors, changed inputs, missing paths or any mismatch; report the difference and revise the plan before resuming.

## 4. Build and verify the slices

For each approved slice, create a fresh branch and isolated worktree under the repository's ignored `.worktrees/` from the pinned default tip or the verified parent slice. Require an unused destination and a clean index. Never switch the source checkout.

Read each approved path from the **source** root, using the pinned fork and source commit IDs for `$fork` and `$tip`. Replay only approved hunks in the **slice** worktree, in this order:

1. Committed: `git --literal-pathspecs diff --no-ext-diff --no-textconv "$fork" "$tip" -- "$path"`.
2. Staged: `git --literal-pathspecs diff --no-ext-diff --no-textconv --cached "$tip" -- "$path"`.
3. Unstaged: `git --literal-pathspecs diff --no-ext-diff --no-textconv -- "$path"`.
4. Recreate approved untracked files only at absent destinations, verifying content and mode against the baseline. Stop on conflicts, collisions or unexpected changes; don't overwrite them.

Stage by explicit path or hunk. Compare the entire staged diff and path list to the approved slice, test it, and commit only when authorized. Check the resulting diff against its base. Account for every approved hunk and file across the slices, with no unrelated changes or duplicates. Without publication permission, stop locally.

## 5. Report back

List the verified slices, tests, local branches and worktrees, PR URLs if published, and any skipped or blocked work. State whether the source still matches the baseline; leave the original work in place.
