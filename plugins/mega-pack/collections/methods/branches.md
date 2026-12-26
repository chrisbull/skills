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

Match canonical root, registered worktree, branch or detached commit, intended base and owner. A `.git` file alone proves nothing: a submodule belongs to another checkout, and a detached worktree may be managed by the host. Resolve the actual target repository first. Check the promised start commit for new work; on resume verify ancestry and existing changes. Reuse the correct assigned tree, not someone else's; don't nest another or switch away from uncommitted work. If a named branch is required but the host supplied detached HEAD, resolve the naming/ownership constraint before edits. Don't infer permission to use a protected branch.

If creation is authorized and needed, prefer a host tool that honors path, branch and base. Otherwise follow the repository's location policy. Check for an existing ignored worktree parent, then an allowed external location. Resolve symlinks, check the destination is unused and confirm the branch isn't taken. For an in-repo destination, from the root verify the **actual proposed path** with `git check-ignore -v -- "$relative_path/"`; require a positive ignore rule, not a negation. If not ignored, choose a permitted location or resolve the policy first; don't quietly edit ignore rules. With confirmed values, a manual creation looks like `git worktree add -b "$new_branch" "$new_path" "$base_sha"`. On denial, collision or wrong base, stop and inspect; never force, bypass the sandbox or fall back to editing the primary checkout.

Run the inspection again **in the new root**. Use the project's setup instructions and lockfile, not guessed installers. Check service ports, test database and caches for shared state; isolation of files does not isolate services. Run the relevant baseline before changing behavior. Return `tree and owner | branch/commit and base | initial changes | setup and baseline result | limitations`. Separate pre-existing failures from new ones; resolve a blocking baseline before proceeding.

## Integrate or preserve a finished branch

Record the topic path, checkout manager, branch or detached SHA, intended destination, comparison base and current tip before changing directories. Verify the full change, required reviews, test results on this tip, outstanding edits and unique commits. Identify the destination from the task and repository policy; a common ancestor alone cannot tell you which branch was intended. If checks fail, report them and keep recovery state. A commit-only assignment ends at handoff. Offer only the options the state allows: local integration, remote review and hold; on a detached tree offer remote review and hold. Wait for the answer. If the base is unknown, confirm it before merging: "This branch split from X, correct?" Normal repo: nothing to clean up. Linked worktree on a named branch: clean up by provenance. Detached: externally managed, so leave it in place.

Keep the tree, branch and untracked notes intact until cleanup is verified; never force, reset or delete to make a push or merge easier. Ownership check before cleanup: name the topic that created the worktree, and confirm the tested revision is the merged revision, not only the topic tip.

Follow the authorized route, including any intermediate branch gates. Only ask about genuinely undecided alternatives:

- **Local integration:** verify the destination checkout is permitted, clean and at the expected revision. Use the project's merge procedure. On conflicts or divergence, preserve both sides; don't overwrite or silently rebase. Inspect and retest the actual merged revision, even if the topic passed. A failed merged test blocks further promotion, push and cleanup. Report failing command, merged SHA and recovery options rather than resetting shared history.
- **Remote review:** only with authority for that remote, branch and publication. Check the target and whether a request already exists. Push the intended named tip without force, verify the remote SHA and open or update the request as authorized. Include base, behavior, test evidence and gaps. Verify the returned reference and leave pending checks pending. Keep the branch and tree while needed.
- **Hold:** report exact tip, workspace and remaining steps. For detached work preserve the reference through the host's retention mechanism or an authorized new name at that SHA; don't guess a destination or leave the only copy to automatic disposal.

**Cleanup is a separate check.** For a successful integration, verify the intended target contains the topic tip (`git merge-base --is-ancestor "$topic_sha" "$target_sha"` exits zero), or establish equivalent reviewed contents after a squash. Recheck the branch hasn't moved. Inspect staged, unstaged, untracked and important ignored files by name; preserve anything not clearly yours to discard. Leave host-owned trees to their manager. From a safe directory outside your own unused linked tree, use normal worktree removal, then safe branch deletion only if permitted. If refused, stop and report the residual files or references. Never force removal. For an explicit discard request, identify exact tree, unique commits and data at stake; require unambiguous authorization for that loss: list the branch, unique commits and tree, and delete only after the user types an explicit confirmation word. No implicit discard, remote deletion or cleanup of unrelated trees.
