<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Reviews the reader can act on

## Check a diff, plan or page against the code, with each fix to accept

**Establish what changed before drawing.** Identify both exact revisions and their merge base. For a local branch against main, use `git diff --stat main...HEAD`, `git diff --name-status main...HEAD` and `git diff --no-ext-diff --no-textconv main...HEAD` scoped to reviewed non-sensitive paths. Inspect the complete affected files on both sides, callers, tests and changed execution paths. Never open credentials. Separate worktree and staged edits from committed changes. Cite each claim with a path or `file:line`, describe the trigger, observed effect and focused test, and flag unverified behavior. If a file cannot be inspected, name the gap rather than inventing a finding. Give each finding an explicit choice. Only on an authorized user-owned branch apply the selected fixes, retest, then check the resulting diff. On another person’s PR give proposed changes only, without writing to that branch, posting or merging.

**Choose one output contract.** Without a readable patch or source, request the missing base, diff or file first. Do not fabricate line numbers or present hypothetical bugs as findings. For a verified diff use a one-to-one register: risk ID → observed file:line → consequence → smallest fix → separate Fix/Leave decision → test. For two distinct fixes, give two real questions, never a single blanket approval. On the user’s own branch apply only explicitly selected fixes, inspect the resulting diff and rerun the named tests. On a contributor’s branch return the selected comments as unposted drafts. For a plan, place the handoff instructions and any unresolved evidence **before** the final `aux="scope"` section. The scope section ends the review, with no additional closing paragraph.

The evidence rule applies to every factual statement, including the summary, unchanged behaviour and coupling: attach the actual path or file:line, not just a reference on high-risk findings. A proposed fix is not a verified observation. Decide ownership before acting: on the user’s own branch apply only explicitly selected fixes. For a contributor’s PR, return unposted draft comments instead. A displayed default is never a selection.

Choose the review type before drawing. For a plan use `Review: <plan name>` and open with **Approve**, **Revise** or **Reject**, followed by the reason. Put the fact-check totals and changes at the top of the checked page. For a diff, first inspect `git diff --stat`, `git diff --name-status`, the patch and the complete changed files against the same base. No source means no invented findings or paths. For a contributor’s PR give an unposted, ready-to-send comment with a concrete request (for example, “Could you add a regression test showing that a retry leaves only one saved record?”). On the owner’s branch, apply only explicitly selected changes, run the relevant checks and show the resulting diff. An untouched default is not consent.

Before drawing, collect the diff stat and name-status, then read whole files and trace callers. Attach a path and line to each distinguishing fact as you write it, including the opening verdict. Missing sources mean no verdict yet. Show context in blue, removals in red, additions in green and risk in amber. After an explicit reply, apply only selected fixes on a user-owned branch when authorized. Never edit another contributor’s branch. A default fix, a blank answer or an untouched question grants no permission.

### Diff review

- **Scope.** A branch, commit, range, PR or `HEAD`. If empty, compare the working tree with `main` or `master`.
- **Gather before drawing.** Collect the diff stats, name-status, the full changed files and the code paths around them, public API or type changes, tests, dependency and config changes, and commit messages. Every claim cites a path or `file:line`. Do not invent a rationale.
- **Sections.** Merge, reorder, drop or add as the content needs.

| Section | Figure |
|---|---|
| Verdict | one sentence, a merge or blocked chip, a stack of lines added and removed |
| What changed | a file map with added, modified and deleted chips; bars of lines per file |
| Behaviour | before and after of the same SVG, added and removed edges highlighted. A changed state machine or queue replays one event per step; a machine from code is walked before and after |
| Risks | a severity-chip table: correctness, tests, API, security, performance |
| Coupling | a small SVG of what depends on the changed code |
| Fixes | each risk worth acting on: `<ve-ask id="r1" q="…">` (then `r2`, …) with `<ve-opt value="fix" default>` and `<ve-opt value="leave">`; name the risk in a few words |

- Colours: red = removed or before; green = added or after; amber = risk; blue = context.
- **When the reply comes.** Check current ownership, revision and each selected ID. On a user-owned branch apply only the explicitly selected fixes within the authorized scope, then recheck and cite the changed paths. On another person’s PR, draft review comments for the author and do not post or edit. State which of those two paths applies and what would change on the other. Blank, suggested and unanswered are not yes. If the revision moved, reconcile each observation before relying on it.

### Plan review

- **Input.** A plan path or the plan text. If empty, ask for the plan.
- **Check each proposed change** against the code. Read the whole plan, every file it references, and the code that depends on them. Confirm that the file, function or type exists; that current behaviour matches what the plan assumes; that no ripple effect is missed; and that its tests fit the repo's style. Cite the plan section and `file:line`.
- **Write the review as a plan page.**
  - Header: an h1 "Review: <plan name>". The lead gives the verdict (approve, revise or reject) and the reason.
  - Hero: a `<ve-flow>` of the planned design, with each part a finding touches marked `gone` or `new` and linked to its claim.
  - Claims: one level-1 claim per finding, as a sentence that can be false ("Step 3 edits a function that no longer exists."), most serious first, at most five. Smaller findings become child claims. Prove each with `<ve-code src lines>` or a quote from the plan. Mark an unconfirmed finding `evidence="guess"`.
  - Decisions: each finding gets `<ve-ask id="f1" q="Fix the plan this way?">` (then `f2`, …) with `accept` (default, describing the fix) and `reject` ("Keep the plan as written"), plus any real alternative.
  - End with `aux="scope"`: what the plan gets right.
- Hand over in one line. When the response arrives, edit the plan file: apply accepted fixes and leave rejected ones as written.

### Fact-check a generated page

Check the supplied document against the actual source and Git history. If a folder was explicitly authorized instead, select its newest rendered HTML page, excluding `.src.html` files, and identify the selected revision. If more than one candidate is plausible, request the specific artifact. Never search unrelated folders.

1. **Extract** every verifiable claim: paths, names, behaviour, data flow, APIs, commands, dependencies, tests, numbers and git history. Skip opinions.
2. **Check** each claim against the source or `git show`. Mark it verified, corrected, unsupported or unverifiable.
3. **Fix** errors with small edits to the source (`<name>.src.html` when it exists, otherwise the HTML). Render again and keep the structure and style. A wrong edge or label is a wrong claim too.
4. **Add a verification strip** at the top: the count per status as chips, with a `<details>` list of what changed.
5. **Open the result.** For a Markdown page, report its path instead.

**Done when:** every plan finding cites a plan section and a `file:line`, or is marked as a guess; every diff risk worth acting on is in Fixes; and every fact-checked claim has one of the four statuses, with the rendered page showing no ✗.
