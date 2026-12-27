<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Cook and wrap up 100x runs

## Cook: one sentence to a finished product

**Before building: turn the sentence into a checklist.** Use `hundredx:100x-ref-product` (“The finished product”) and `hundredx:100x-ref-product-keys` for the handover checks. Go through **every item**: the main job, first minute and return, failure and recovery, people and data, devices and accessibility, speed, clean setup, tests, service keys and kind-specific needs. In `.100x/project.md` put the main job first and then asks in the order a person meets them. Most products have **10 to 25 asks**. Give each an ID and observable check, mark direct requests separately from inferences and put every non-applicable item under Assumptions with its reason. Do not invent features to reach a count. The list plus the owner’s brief is the scope.

For a studio booking app the first asks might be “Find an available class → choose a time → reserve → see confirmation → reload and find the booking”. Add checks for a full class, duplicate submission and two users competing for the last place. Confirm with authorized fixtures. A stranger must be able to repeat the path on the real build, not just in a mockup.

Messages to the owner follow "Voice and plain words".
Route first. A full cook takes an idea in and gives a finished product out. A one-bug or one-feature request is a plain run ("Fix" or "Feature" in the build section). A grind works on built work that already exists. Route accordingly. A solo run cannot cook: say so in one line and stop.

Build just what a finished product needs. A positive fresh ship test is the success condition; limits can stop the run without success.

Done when every in-scope ask has evidence, a fresh reviewer has explicitly found the current revision ready, and the journal is closed. Otherwise state the stopping condition (stall, limit, deadline or unavailable review) and the missing evidence.

1. Ask one short question only when two readings would build different products. With no idea and no project, ask what to make and create nothing. With no idea but an unfinished project in the working directory, read what exists, keep what works, and let the inventory find what is missing.
2. Use `hundredx:100x` to open. Always record `Mode: cook` and `Grind: yes` in the brief. Set `depth.max: 0` there unless the owner requested extras. These are brief fields, not local config keys. Keep the product list as the scope. With an owner deadline set `control.py clock set normal DEADLINE` once, otherwise no clock. An optional reminder is a separate decision: `hundredx:100x-ref-watchdog`.
3. Apply the checklist above. Preserve the owner’s numbering as IDs even when presenting the asks in user order. Register each in the open journal: `python3 -IB "$HX/run.py" ask reserve "Book one available class and see the saved confirmation"` is one example (`HX` = trusted absolute `toolkit/hundredx`).
4. Send the pre-flight with counts of requested and inferred asks, the assumptions and how to correct them. If no deadline was given, state there is no end time: the cook stops when a judge says ready, after three ship tests in a row that bring nothing better, or at 15 rounds. Decide as "Unattended runs" and "The owner's rules" say.
5. Build in thin end-to-end slices, main job first. Exercise each as a stranger would. Use `run.py resolve ID done EVIDENCE` only against verified results; an authorized cut uses `run.py resolve ID dropped REASON`. Reconcile `open_asks` in `run.py recover` before review. Commit only where authorized.
6. Then polish and the must-not-break check (build stages 4-5), including the empty, wrong and failed states.
7. **Stranger test before the first judge.** Check that all required source is committed with authorization. Set `repo` to the verified absolute main repository root, not a nested task checkout. From the tested task checkout use `git worktree add --detach "$repo/.worktrees/cook-check" HEAD` at an unused path under the repo’s ignored `.worktrees/`. This checks out only what Git has, without copying local dependencies or settings. In that clean folder follow the README word for word: approved install, build, start, URL and the first user path. Record the revision, exact commands, result and omissions. Missing steps are bugs. Stop only your test processes, inspect changes and remove your clean checkout with `git worktree remove "$repo/.worktrees/cook-check"` only when safe. Repair, recommit and repeat from clean before review. If the test is blocked, disclose it; do not present the working copy as a pass.
8. Judge and fix against the **same product list**. Add to Judge focus in `project.md`: “Could a stranger use this today with nobody to help? What would they get stuck on?” Link every defect to an existing ask or a missing check for an in-scope item. For example, a duplicate reservation breaks the booking path; a new loyalty scheme goes on a later list. Build nothing beyond the agreed list. A fix invalidates the earlier clean test and review; recommit if authorized, repeat the stranger test and obtain a fresh judgment.
9. Follow `hundredx:100x-ref-finish` only after checking the actual stop decision below. Mark the review series ended in the decision log. Nothing goes live without separate approval.

**Check the stop decision.** `Grind: yes` in a brief does not enable local extensions. Check `review.rounds` before review; all rounds together must fit 15. Follow `hundredx:100x-judge` for ordinary lenses. Only for an authorized extension, set `review.grind` true locally with `python3 -IB "$HX/100x.py" config set review.grind true --local`. After the first ship test and each repeat, use **all** completed rounds, in order, with real reports and decisions in the `rounds.json` format from `hundredx:100x-grind`:

```sh
python3 -IB "$HX/100x.py" review-call --plan --grind < rounds.json
```

`green` requires the fresh ship reviewer’s explicit yes, no blockers or majors and no accepted fix; verify the revision still matches. `stalled` means three ship tests in succession did not improve on the best earlier score, not simply three rounds elapsed. `limit` stops at 15. Only `budget` permits considering another authorized ship test. A partial or missing review is not an empty completed round. Stop and report missing evidence or budget rather than inventing a verdict. The planner launches nobody. On **every** exit turn off only an extension you enabled (`config set review.grind false --local`) and verify `config get review.grind`.

If a paid service, domain or store account blocks one step, build and test the remaining paths with labelled local fixtures. Report the unverified integration. Do not create accounts, spend or read secrets.

Reply with the verdict and number of real completed rounds. Say a fresh judge approved only when that is true. If stopped, name why and what is missing. Never call a stopped cook finished.

## Wrapup: a path that works by the deadline

**One path from a clean checkout by the deadline.** No new features, dependency upgrades, schema or data changes. Hide unfinished detours reversibly. No automatic push or deployment; preview requires express approval, never production. Mute every browser. Keep the final 10 percent for verification and delivery. Set `HX` to the absolute trusted `toolkit/hundredx` directory. The Git examples assume an approved task worktree, authorized commits and a clean index free of unrelated edits. Follow stricter project rules instead of overriding them.

### Set the clock and cut scope

At 2pm, “due by five” means **by 5pm** that day in the established local zone. Record those words without asking. The older clock accepted the phrase; the bundled operator requires a future date, time and offset, for example `2030-07-10T17:00:00-04:00` only if that is the actual end. Check the existing clock in the private run directory first. For a new deadline only, set `end` to the resolved ISO instant and verify the readback:

```sh
python3 -IB "$HX/100x.py" clock
# Only if the clock has no mode and the owner supplied a deadline:
python3 -IB "$HX/100x.py" clock set "$end"
python3 -IB "$HX/100x.py" clock
```

Require `mode: normal`, the resolved `deadline` and a live clock. If a write is interrupted, read back first; reuse a matching clock and stop on a conflict. Never reset or extend one. For a 2–5pm run the normal clock reserves its final fifth from 4:24pm; the final 18 minutes from 4:42pm are inside that window, not extra time. Start clean verification early enough to repeat it. With no deadline, plan for 60 minutes, log that assumption and set no timer. Use `run.py init GOAL` only for a new private build journal, never to replace a previous run. The wrapup note is not a full build finish.

1. Check the actual host model and any requested target; never silently switch. Verify the authorized base with `git status --short --branch` and `git rev-parse HEAD`. Preserve unfinished owner edits, do not stash them or switch away from mixed work.
2. For a new job in a clean owned task checkout, when a new dated branch is permitted, run `git switch -c "100x/wrapup-$(date +%Y%m%d)"`. Otherwise use the assigned task branch. On resume verify the existing branch and saved revision; do not start another branch. Stop on collision; never reset another branch. Stage **only** your named paths with `git add -- <owned-paths>`; inspect `git diff --cached --name-only` before reviewing the actual staged changes.
3. From the brief, README, routes and commits, name the one path in verbs and log why: “Sign in, add an item, see the total.”
4. Inventory by running. Mark each feature works, half, broken or not started in `STATE.md`. Run the tests once and keep the result.
5. Cut everything off that path, including the half-built payments page. Prefer one reversible flag or route comment. Hide dead entries, not stored data. Record how to restore each cut (e.g. “Enable the payments route and its nav flag”). Flag unfinished migrations; do not edit them.
6. Fix only path blockers. Stop scope expansion at first end-to-end success. Check the clock or elapsed time at each boundary. If a fix consumes a quarter of remaining time or the path is blocked at halfway, record the blocker and use a labelled stub only where useful. A stub is not a working integration. Carry the halfway result into `WRAPUP.md`.

**2pm decision record.** Keep “by 5pm” in the note, not the clock argument. The cut is the payments entry point, not the payment data. For example, after actually disabling the route and its nav entry with the same existing flag, in an open private journal:

```sh
python3 -IB "$HX/run.py" log 'Due by 5pm. Keep sign in, add item, see total. Hid payments route and navigation; restore by enabling their shared flag. Clean check pending.'
```

Use the real flag name and file in the cut list. For example, if only `src/features.ts` changed, `git add -- src/features.ts` stages that path alone in the approved task checkout. Review the index before the commit step below. If the build fails when the flag is off, repair the path or record a blocker; do not start finishing payments.

### Step 7. Verify the committed path from clean

**Use the reviewed commit, whether new or already present.** From the owned task checkout, check the branch and full HEAD against the intended revision (on resume, the saved candidate). Set `repo` to the verified absolute main repository root. Confirm its `.worktrees/` is ignored, the check path is unused and no merge or rebase is underway. Capture the state for review:

```sh
unset approved_tree
reviewed_branch=$(git symbolic-ref --short HEAD) &&
reviewed_head=$(git rev-parse --verify 'HEAD^{commit}') &&
reviewed_tree=$(git write-tree) &&
git status --short --branch --untracked-files=all &&
git diff --cached --name-only "$reviewed_head" --
```

Stop on errors, unexpected HEAD, conflicts, unrelated staged files, unstaged or untracked work, or a required change missing from the candidate. Preserve those edits; do not reset or stash them. Reconcile them or use a separate authorized clean checkout.

- **Already committed, including a restart after commit:** verify HEAD contains the whole tested path and the index matches it. Leave `approved_tree` unset. Reuse HEAD without an empty commit.
- **Staged changes:** review the full staged diff on the authorized paths. Only if the entire index is intended and committing is authorized, set `approved_tree=$reviewed_tree` in this shell. This records the review, not permission. If anything changes, stop and review again.

Run this check from the same owned checkout. It refuses a changed branch, HEAD or index and checks the resulting tree before making the clean checkout:

```sh
(
  set -eu
  check="${repo:?}/.worktrees/wrapup-check"
  test ! -e "$check" && test ! -L "$check" || exit 1
  test "$(git symbolic-ref --short HEAD)" = "$reviewed_branch"
  test "$(git rev-parse HEAD)" = "$reviewed_head"
  test "$(git write-tree)" = "$reviewed_tree"
  git diff --quiet --
  untracked=$(git ls-files --others --exclude-standard)
  test -z "$untracked"
  candidate=$reviewed_head
  base_tree=$(git rev-parse "$reviewed_head^{tree}")
  if test "$reviewed_tree" != "$base_tree"; then
    test "${approved_tree:-}" = "$reviewed_tree"
    git commit -m 'Keep the main path working and hide unfinished routes'
    candidate=$(git rev-parse --verify 'HEAD^{commit}')
    test "$(git show -s --format=%P "$candidate")" = "$reviewed_head"
  fi
  test "$(git rev-parse HEAD)" = "$candidate"
  test "$(git rev-parse "$candidate^{tree}")" = "$reviewed_tree"
  state=$(git status --porcelain --untracked-files=all)
  test -z "$state"
  git worktree add --detach "$check" "$candidate"
  test "$(git -C "$check" rev-parse HEAD)" = "$candidate"
  state=$(git -C "$check" status --porcelain --untracked-files=all)
  test -z "$state"
  printf 'candidate=%s\n' "$candidate"
)
```

Only on success, record the printed full SHA and set `candidate` to it for the later steps. A failure after commit requires a fresh review of HEAD, not another blind commit. If a check worktree was created, inspect it before cleanup. In the verified clean worktree follow the README’s approved install, build and start commands from scratch. Do not borrow working-copy dependencies, data or credentials. Wait for readiness, exercise the actual path with authorized fixtures, verify the final total and record evidence. Failure or a missing prerequisite is not a pass.

**Visual path.** Use 390×844 at 3× and 1440×900 at 1×, the `mockup` matrix (not `quick`). For a reviewed self-contained output, put `page.html` from the clean build in a fresh private evidence folder. Review the page, dependencies and absolute Playwright package directory (`PLAYWRIGHT`) first. From that folder:

```sh
MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots page.html --label wrapup --matrix mockup --playwright "$PLAYWRIGHT"
```

For a served application use the approved browser harness against the clean instance instead: two fresh contexts at the same CSS sizes and scales, phone touch on, no saved sign-in. Replay the path, assert its outcome, wait for fonts, capture both viewport PNGs at device scale. A static preview does not prove the live path. Inspect both images (1170×2532 and 1440×900 pixels), report any clipped controls and retain the tested revision. If either cannot be captured, report that gap.

**Preserve evidence before cleanup.** Copy the inspected shots and their real manifest into a fresh private `.100x/shots/` subfolder in the original approved run directory, not the disposable checkout. For example, from the capture directory, with `run_root` set to the absolute, verified private run root and an existing owned `.100x/shots/`:

```sh
evidence="$run_root/.100x/shots/wrapup-$candidate"
mkdir -m 700 "$evidence" && cp shot-390x844.png shot-1440x900.png shots.json "$evidence/"
```

Use the actual filenames for a live driver; never create a fake `shots.json`. Compare the original and copied files byte for byte and open both saved images. Do not overwrite earlier evidence or commit private captures. Stop only your own servers. Return to the task checkout. The earlier `check` was inside a subshell; reconstruct the path from the same verified main root. Inspect **all** outputs before cleanup:

```sh
check="${repo:?}/.worktrees/wrapup-check"
git worktree list --porcelain
git -C "$check" rev-parse --show-toplevel
git -C "$check" rev-parse --verify 'HEAD^{commit}'
git -C "$check" branch --show-current
git -C "$check" status --porcelain=v1 --untracked-files=all --ignored
```

Require successful reads, the exact owned path registered as detached, no branch name and the recorded `candidate` SHA. A different revision or tracked change invalidates the clean proof. `??` and `!!` are untracked and ignored files, not permission to remove them. Preserve any unidentified files, report them and stop cleanup. Only after verifying the saved evidence, remove your own disposable outputs by exact path. Repeat the checks; only on an empty status and matching identity run `git worktree remove "$repo/.worktrees/wrapup-check"` from the task checkout. Never force removal. Verify the worktree is gone. **Any later code fix returns to step 6**: recommit, repeat the entire clean check and recapture. The old evidence cannot certify a changed build.

### Steps 8–9. Close this path

8. Only now write `WRAPUP.md`: **Works** (path, tested commit, run command, evidence); **Cut** (each item and restoration); **Known problems** (including stubs and failed checks); **Left to do** in order; **Time** (finished at, minutes to spare). Record the result in the existing log. A working copy alone is insufficient. If the deadline or a failed clean check blocks completion, write a blocker note instead of a success claim; include the last confirmed step and exactly what was not tested.
9. If authorized, verify the task branch is unchanged, `git rev-parse HEAD` still equals the tested `candidate` and the only new change is the note. Stop on unrelated index entries or a moved HEAD; review any new candidate from clean. If the note changed, run `git add -- WRAPUP.md`, inspect `git diff --cached`, then `git commit -m 'Document the verified wrapup path and cuts'`. Never make an empty commit. Record `closed=$(git rev-parse --verify 'HEAD^{commit}')` and verify the same branch, clean checkout, expected parent and **only** the reviewed `WRAPUP.md` diff from `candidate` (or the unchanged candidate when no note change was needed). A later code fix goes back to step 6, not straight to tagging. Check `git tag --list 100x/wrapup`; only on a verified path, express tag authority and **no existing tag**, run `git tag 100x/wrapup "$closed"`. Compare `git rev-parse --verify 'refs/tags/100x/wrapup^{commit}'` with the exact recorded commit. On a collision or unexpected target stop, never move a previous tag. If the path failed, report what failed without a success tag.

Reply in at most eight lines: whether it works, how to run it, what was cut and known problems. The closing line does not count.
