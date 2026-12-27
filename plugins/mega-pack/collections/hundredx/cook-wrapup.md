<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Cook and wrap up 100x runs

## Cook: one sentence to a finished product

**Turn the sentence into a walkthrough.** Review every applicable finished-product criterion. List observable asks in the order a user meets them, primary job first, then failure, recovery and repeat use. A real product often has 10–25 checks; never invent features to reach a quota. Distinguish the user’s asks, necessary inferences and optional stretch ideas. Tie each to evidence and cut scope before cutting verification.

Messages to the owner follow "Voice and plain words".
Route first. A full cook takes an idea in and gives a finished product out. A one-bug or one-feature request is a plain run ("Fix" or "Feature" in the build section). A grind works on built work that already exists. Route accordingly. A solo run cannot cook: say so in one line and stop.

Build all a finished product needs; stop only when a fresh judge says ready to ship.

Done when every in-scope ask has evidence, a fresh reviewer has explicitly found the current revision ready, and the journal is closed. Otherwise state the stopping condition (stall, limit, deadline or unavailable review) and the missing evidence.

1. Ask one short question only when two readings would build different products. With no idea and no project, ask what to make and create nothing. With no idea but an unfinished project in the working directory, read what exists, keep what works, and let the inventory find what is missing.
2. Use `hundredx:100x` to open. Record `Mode: cook`, `Grind: yes` and depth zero in the brief unless extras were requested. Keep the product list as the scope. With an owner deadline set `control.py clock set normal DEADLINE` once, otherwise no clock. An optional reminder is a separate decision: `hundredx:100x-ref-watchdog`.
3. Go through every item of "The finished product": fitting items become asks, after the owner's, each with a check; the rest go under Assumptions with reasons. Order asks as a user meets them, main job first, roughly 10 to 25 asks.
4. Send the pre-flight. No end time: the cook stops when a judge says ready, after three ship tests in a row that bring nothing better, or at 15 rounds. Decide as "Unattended runs" and "The owner's rules" say.
5. Build in thin end-to-end slices: main job first, then one ask at a time. Exercise each as a stranger would from a fresh start. Close asks only against real evidence. Keep `Next:` current and commit only where authorized.
6. Then polish and the must-not-break check (build stages 4-5), including the empty, wrong and failed states.
7. Before review, use an approved clean checkout of the tested revision under the repository’s ignored `.worktrees/`. Follow the README exactly with authorized inputs. Anything the README leaves out is a bug. Stop only your processes; inspect and remove the clean test worktree.
8. Judge and fix again, as steps 4 to 8 of "Grind until a fresh judge says ready to ship" say. Add to Judge focus in `project.md`: "Could a stranger use this today with nobody to help? What would they get stuck on?" A gap in the product list becomes a new ask.
9. Follow `hundredx:100x-ref-finish`. Mark the review series ended in the decision log. Nothing goes live without separate approval.

If a paid service, domain or store account blocks one step, build and test the remaining paths with labelled local fixtures. Report the unverified integration. Do not create accounts, spend or read secrets.

Reply with the verdict and number of real completed rounds. Say a fresh judge approved only when that is true. If stopped, name why and what is missing. Never call a stopped cook finished.

## Wrapup: a path that works by the deadline

**Prove the path by the deadline.** Convert a stated deadline (“by 5pm”) to the correct dated instant and zone. Check feasibility, then use `control.py clock set normal` with that absolute deadline. Keep unrelated work untouched. Stage only owned changes on a project-compliant task branch, commit when authorized and test that exact revision in a clean detached worktree under the repository’s ignored `.worktrees/`. Run the documented install, build and start there, exercise the main path and verify the actual response. For a visual path inspect at least phone and desktop. Record failures and remove the clean verification worktree when done. Never substitute a sibling checkout outside the repo.

For an authorized wrap-up in a clean checkout use `git switch -c 100x/wrapup-<yyyymmdd>` unless a project branch policy overrides it. Stage only the files you changed, using explicit paths. Review the staged diff before any authorized commit.

Working beats finished: by the deadline one path runs from a clean start, the rest is hidden or removed, and a short note says what is what.

Done when a clean checkout starts with its written command, the path ran once with evidence, and `WRAPUP.md` records the result. Aim to reserve the final 10 percent for verification and delivery. Commit and tag only under the project’s rules.

Resolve “by five” against local time, date and offset and record the deadline in digits. With none, plan for 60 minutes, state the assumption and log it. Use `run.py init GOAL` only for a new private journal. Use `control.py clock set normal DEADLINE` only for a real user-declared deadline. An assumed budget never authorizes a timer.

1. Check the actual host model and any requested target. Never silently change either.
2. Confirm the authorized task branch from the opening step. Stage only explicit paths with `git add -- <paths>`.
3. Name the one path in a sentence of verbs ("A user signs in, adds an item, sees the total"), taken from `project.md`, the README, commits and routes. Log it with the reason.
4. Inventory by running: mark each feature works, half, broken or not started in `STATE.md`. Run the tests once; keep the output.
5. Cut what is off the path and what is half, broken or not started. Prefer one flag or route comment, which is cheap to bring back. Hide dead buttons and empty pages; flag incomplete migrations rather than changing them. Write each cut and how to restore it.
6. Fix only what blocks the path; stop at the first end-to-end success. No unrelated changes. Check `control.py clock` or elapsed time at each boundary. If a fix takes more than a quarter of remaining time or the path is still blocked at halfway, use an explicitly labelled stub where useful and disclose it in `WRAPUP.md`. Never pretend a stub is live.
7. Verify from clean. Use only a reviewed commit; where authorized, commit your selected changes first. At the repository root choose a new path under its ignored `.worktrees/` and run `git worktree add --detach .worktrees/wrapup-check HEAD`. Install reviewed dependencies, build, start and exercise the path there. Under a private `wrapup` evidence label for reviewed local HTML, run `MEGAPACK_TRUST_PAGE=1 node "$HX/shots.mjs" page.html quick --playwright /absolute/path/to/playwright-core`. Inspect both 390×844 and 1440×900 captures (1×) and preserve the generated directory with `shots.json`. For a live app or 3× phone check use an approved host driver instead. Keep private results outside the disposable worktree. Stop the test server, inspect changes, remove only your test outputs and use `git worktree remove .worktrees/wrapup-check` only when clean. Never force removal. Any later fix returns to step 6, then a new commit and a new clean verification. Do not add a new feature during wrap-up.
8. Write `WRAPUP.md`: Works (path, run command, evidence); Cut (each, and how to turn it back on); Known problems; Left to do (in order); Time (finished at, minutes to spare).
9. Stop your test servers. Commit `WRAPUP.md` and tag `100x/wrapup` only when authorized, never moving a prior tag. Keep screenshots private unless approved for inclusion. Record what worked and the path evidence in the local journal.

Rules: no new features, dependency upgrades, or schema and data changes. Hide incomplete screens via reversible flags; do not remove migrations or stored data. No deploy without the owner's words, and never production. If the path cannot work in time, say so at the halfway mark in `WRAPUP.md`. Mute every browser.

Reply: eight lines at most: whether it works, the run command, what was cut, known problems. Its closing line does not count.
