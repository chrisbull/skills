<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Cook and wrap up 100x runs

## Cook: one sentence to a finished product

**Before any judge.** In the pre-flight, count what the owner explicitly requested separately from what you inferred. Explain each inference and cap scope at the owner’s actual main job. Verify that job from a clean build first. For a booking app, create an available slot with authorized fixtures, make the booking through the real interface, check the confirmation and persistence after reload and prove a second booking cannot claim the same slot. Record the evidence; a mock or an unverified build cannot start the first ship review.

**Turn the sentence into a walkthrough.** Review every applicable finished-product criterion. List observable asks in the order a user meets them, primary job first, then failure, recovery and repeat use. A real product often has 10–25 checks; never invent features to reach a quota. Distinguish the user’s asks, necessary inferences and optional stretch ideas. Tie each to evidence and cut scope before cutting verification.

Messages to the owner follow "Voice and plain words".
Route first. A full cook takes an idea in and gives a finished product out. A one-bug or one-feature request is a plain run ("Fix" or "Feature" in the build section). A grind works on built work that already exists. Route accordingly. A solo run cannot cook: say so in one line and stop.

Build all a finished product needs; stop only when a fresh judge says ready to ship.

Done when every in-scope ask has evidence, a fresh reviewer has explicitly found the current revision ready, and the journal is closed. Otherwise state the stopping condition (stall, limit, deadline or unavailable review) and the missing evidence.

1. Ask one short question only when two readings would build different products. With no idea and no project, ask what to make and create nothing. With no idea but an unfinished project in the working directory, read what exists, keep what works, and let the inventory find what is missing.
2. Use `hundredx:100x` to open. Record `Mode: cook`, `Grind: yes` and depth zero in the brief unless extras were requested. Keep the product list as the scope. With an owner deadline set `control.py clock set normal DEADLINE` once, otherwise no clock. An optional reminder is a separate decision: `hundredx:100x-ref-watchdog`.
3. Go through every item of “The finished product”. Put non-applicable items under Assumptions with reasons. Preserve the owner’s numbering and add an observable check for each in-scope item. Register these with `run.py ask ID REQUEST`. For a booking flow, order the checks as a customer would see them: find a slot, book it, verify the confirmation and handle a full class.
4. Send the pre-flight. No end time: the cook stops when a judge says ready, after three ship tests in a row that bring nothing better, or at 15 rounds. Decide as "Unattended runs" and "The owner's rules" say.
5. Build in thin end-to-end slices, main job first. Exercise each as a stranger would. Use `run.py resolve ID done EVIDENCE` only against verified results; an authorized cut uses `run.py resolve ID dropped REASON`. Reconcile `open_asks` in `run.py recover` before review. Commit only where authorized.
6. Then polish and the must-not-break check (build stages 4-5), including the empty, wrong and failed states.
7. Before review, use an approved clean checkout of the tested revision under the repository’s ignored `.worktrees/`. Follow the README exactly with authorized inputs. Anything the README leaves out is a bug. Stop only your processes; inspect and remove the clean test worktree.
8. Judge and fix again, as steps 4 to 8 of "Grind until a fresh judge says ready to ship" say. Add to Judge focus in `project.md`: "Could a stranger use this today with nobody to help? What would they get stuck on?" A gap in the product list becomes a new ask.
9. Follow `hundredx:100x-ref-finish`. Mark the review series ended in the decision log. Nothing goes live without separate approval.

If a paid service, domain or store account blocks one step, build and test the remaining paths with labelled local fixtures. Report the unverified integration. Do not create accounts, spend or read secrets.

Reply with the verdict and number of real completed rounds. Say a fresh judge approved only when that is true. If stopped, name why and what is missing. Never call a stopped cook finished.

## Wrapup: a path that works by the deadline

**Clean-path evidence.** After an approved commit, install, build, start and complete the real path inside the detached check worktree. For a reviewed self-contained build make a separate private output directory, place its self-contained `page.html` there, and run `MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots page.html --label wrapup --matrix mockup --playwright "$PLAYWRIGHT"` after reviewing the page and tool paths. Expect 1170×2532 pixels for 390×844 at 3× and 1440×900 for desktop. Inspect both. For a server-dependent path, use the approved project browser harness against only the clean local instance: two fresh contexts, those CSS viewports and scale factors, phone touch on, no stored login; replay the documented path, assert the visible outcome, await fonts and capture viewport PNGs at device scale. Verify dimensions and preserve the actual evidence under the run’s private shots directory before stopping the server. Static preview alone never proves the live workflow.

**Deadline and independent proof.** Resolve a clear “by five” at 2pm to by 5pm that day in the established local timezone; convert to a dated ISO instant with offset. `hx clock set END_ISO` records the deadline without extending it. Use a dedicated dated wrapup branch following local branch policy. Stage only owned changes. After the path works, commit the candidate and verify that exact revision from a clean detached worktree inside the repository’s ignored `.worktrees/`. Install only approved dependencies, build, start, exercise the real path, capture both viewports for visual work and inspect the output. Preserve reviewed evidence before removing the clean worktree without force. Only then write and commit WRAPUP.md and tag the verified result when authorized.

In these examples `hx` means `python3 -IB "$HX/100x.py"`, where HX is the absolute bundled `toolkit/hundredx` directory. Substitute real observations; never run a launcher from PATH.

**Prove one path by the deadline.** Hide broken detours with reversible changes, not data deletion. The result must work from a clean checkout of the tested revision. A successful run in your working copy is not enough.

Use the project’s authorized task branch and worktree. If policy permits a new local review branch and the checkout is clean and yours, confirm the intended base with `git status --short --branch` and `git rev-parse HEAD`, then use `git switch -c "100x/wrapup-$(date +%Y%m%d)"`. Stop on a collision; never reset another branch, stash unrelated edits or push as part of this step. Review `git diff --cached` before any authorized commit.

Working beats finished: by the deadline one path runs from a clean start, the rest is hidden or removed, and a short note says what is what.

Done when a clean checkout starts with its written command, the path ran once with evidence, and `WRAPUP.md` records the result. Aim to reserve the final 10 percent for verification and delivery. Commit and tag only under the project’s rules.

Resolve a clear deadline once. At 2pm, “by five” means “by 5pm” that day in the agreed zone. Record those words, convert to a dated instant with offset, then use `control.py clock set normal DEADLINE` once for a new clock. Inspect any existing `control.py clock` first; do not reset or extend it. With no deadline, plan for 60 minutes, log the assumption and set no timer. Use `run.py init GOAL` only for a new private journal.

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
