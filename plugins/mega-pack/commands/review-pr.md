---
# Changed from affaan-m/ECC@4adeee6 (MIT). See CREDITS.md.
description: Review a pull request, or the local diff, with six specialized agents. Reports only.
argument-hint: "[PR number or URL] [--focus=comments|tests|errors|types|code|simplify]"
disable-model-invocation: true
---

Run a comprehensive multi-perspective review of a pull request.

**Report only.** Don't edit files, commit, or post anything to GitHub.

## Usage

`/mega-pack:review-pr [PR-number-or-URL] [--focus=comments|tests|errors|types|code|simplify]`

If no PR is specified, review the current branch's PR. If no focus is specified, run the full review stack.

## Steps

1. Identify the PR:
   - use `gh pr view` and `gh pr diff` to get PR details, changed files, and diff
   - if `gh` is missing or not signed in, or the branch has no PR, review the local diff instead: the branch against its merge base with the default branch, plus uncommitted and untracked files. Say so in the report
2. Find project guidance:
   - look for `CLAUDE.md`, lint config, TypeScript config, repo conventions
3. Run specialized review agents:
   - `mega-pack:code-reviewer`
   - `mega-pack:comment-analyzer`
   - `mega-pack:pr-test-analyzer`
   - `mega-pack:silent-failure-hunter`
   - `mega-pack:type-design-analyzer`
   - `mega-pack:code-simplifier`

   Put the list of changed files and the project guidance in each prompt, and give the changes in one of two ways:
   - **The reviewed branch is checked out:** don't paste the diff. This covers the local diff, and a pull request when `HEAD` is its head commit and there are no uncommitted or untracked files. Give each agent `base` and `dir`: the base branch as this clone has it, such as `origin/main`, and the full path of the repository or worktree folder.
     - Tell `mega-pack:code-reviewer`, `mega-pack:comment-analyzer` and `mega-pack:type-design-analyzer`, which have no Bash, to call `review_diff` with those two arguments, and to read any untracked files it names.
     - Tell the other three to compare the files on disk in `dir` with the merge base of `base` and `HEAD`, using `git diff`, and to read untracked files too.
   - **Any other pull request, or `review_diff` isn't listed or fails:** paste the diff into each prompt.

   Tell every agent to report only. `mega-pack:code-simplifier` can write files, so tell it plainly to propose its changes as text and not to edit, write or run anything that changes a file.
4. Aggregate results:
   - dedupe overlapping findings
   - rank by severity
5. Report findings grouped by severity

## Confidence Rule

Only report issues with confidence >= 80:

- Critical: bugs, security, data loss
- Important: missing tests, quality problems, style violations
- Advisory: suggestions only when explicitly requested
