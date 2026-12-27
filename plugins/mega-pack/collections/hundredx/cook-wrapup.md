<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Cook and wrap up 100x runs

## Cook: one sentence to a finished product

Messages to the owner follow "Voice and plain words".
Route first. A full cook takes an idea in and gives a finished product out. A one-bug or one-feature request is a plain run ("Fix" or "Feature" in the build section). A grind works on built work that already exists. Route accordingly. A solo run cannot cook: say so in one line and stop.

Build all a finished product needs; stop only when a fresh judge says ready to ship.

Done when every ask in `.100x/project.md` has evidence, `100x triage` said Green light and `100x finish` accepted the run. Or it stopped (stall, round limit or owner's time), and the final message says which and what is missing.

1. Ask one short question only when two readings would build different products. With no idea and no project, ask what to make and create nothing. With no idea but an unfinished project in the working directory, read what exists, keep what works, and let the inventory find what is missing.
2. Follow the build's open steps, changed: Modifiers `Mode: cook` and `Grind: yes`; `100x config set review.grind true --local`, `100x config preset full --local --keep-mine`, `100x config set depth.max 0 --local` unless extras were asked. The product list is the scope; build nothing past it. An owner's time is a limit: `100x clock set <when>` (no `--fill`), watchdog as "Watchdog: the scheduled tick" says. No time, no clock.
3. Go through every item of "The finished product": fitting items become asks, after the owner's, each with a check; the rest go under Assumptions with reasons. Order asks as a user meets them, main job first, roughly 10 to 25 asks.
4. Send the pre-flight. No end time: the cook stops when a judge says ready, after three ship tests in a row that bring nothing better, or at 15 rounds. Decide as "Unattended runs" and "The owner's rules" say.
5. Build in thin end-to-end slices: main job first, then one ask at a time. After each, use the product as a stranger would from a fresh start, close an ask only with evidence from the running product, and commit. Keep `STATE.md`'s `Next:` line current so a cook survives a context reset.
6. Then polish and the must-not-break check (build stages 4-5), including the empty, wrong and failed states.
7. Stranger test before the first judge: copy the project as git has it into an empty folder, follow the README word for word, and do the main job. Anything the README leaves out is a bug.
8. Judge and fix again, as steps 4 to 8 of "Grind until a fresh judge says ready to ship" say. Add to Judge focus in `project.md`: "Could a stranger use this today with nobody to help? What would they get stuck on?" A gap in the product list becomes a new ask.
9. Finish as the build section says; turn the grind off as its step 6 says. Nothing goes live without the owner's words.

If the owner must supply something (a paid key, a domain, a store account), build around it and never stop the cook.

Reply: one line above the `100x finish` output: "It's ready. A fresh judge said ship after N rounds." If stopped: "Not ready yet. Stopped after N rounds, <why>. Missing: <what>." Never call a stopped cook finished; its closing line ends the reply.

## Wrapup: a path that works by the deadline

For an authorized wrap-up in a clean checkout use `git switch -c 100x/wrapup-<yyyymmdd>` unless a project branch policy overrides it. Stage only the files you changed, using explicit paths. Review the staged diff before any authorized commit.

Working beats finished: by the deadline one path runs from a clean start, the rest is hidden or removed, and a short note says what is what.

Done when a fresh checkout installs and starts with its written command, the path ran once with output kept, `WRAPUP.md` is written, and the work is committed and tagged `100x/wrapup` with 10 percent time to spare.

Write the deadline in digits: "by five" is `by 5pm`. With none, use 60 minutes, say so, and log `100x log frame "no deadline given, 60 minutes" "<why>"`. Never ask. Run `100x init` if there is no `.100x`, then `100x clock set "<deadline>"`.

1. Run `100x config target quick`. If it names another model, say so in one line.
2. Confirm the authorized task branch from the opening step. Stage only explicit paths with `git add -- <paths>`.
3. Name the one path in a sentence of verbs ("A user signs in, adds an item, sees the total"), taken from `project.md`, the README, commits and routes. Log it with the reason.
4. Inventory by running: mark each feature works, half, broken or not started in `STATE.md`. Run the tests once; keep the output.
5. Cut what is off the path and what is half, broken or not started. Prefer one flag or route comment, which is cheap to bring back. Remove dead buttons, empty pages and half migrations. Write each cut and how to restore it.
6. Make the path work: fix only what blocks it; stop at the first version that runs end to end. No refactors, upgrades or polish unless they hide the path. A fix taking over a quarter of the time left becomes a labelled stub, never an unlabelled fake. Check `100x clock` at each boundary; at the 50 percent mark, still broken, stub the part and say so in `WRAPUP.md`.
7. Verify from clean. Use only a reviewed commit; where authorized, commit your selected changes first. At the repository root choose a new path under its ignored `.worktrees/` and run `git worktree add --detach .worktrees/wrapup-check HEAD`. Install reviewed dependencies, build, start and exercise the path there. For reviewed local HTML use the bundled `shots.mjs` quick matrix at 390×844 and 1440×900 (1×), inspecting both. For a live app or 3× phone check use an approved host driver instead. Keep private results outside the disposable worktree. Stop the test server, inspect changes, remove only your test outputs and use `git worktree remove .worktrees/wrapup-check` only when clean. Never force removal. Any later fix returns to step 6, then a new commit and a new clean verification. Do not add a new feature during wrap-up.
8. Write `WRAPUP.md`: Works (path, run command, evidence); Cut (each, and how to turn it back on); Known problems; Left to do (in order); Time (finished at, minutes to spare).
9. Stop your test servers. Commit `WRAPUP.md` and tag `100x/wrapup` only when authorized, never moving a prior tag. Keep screenshots private unless approved for inclusion. Record what worked and the path evidence in the local journal.

Rules: no new features, dependency upgrades, or schema and data changes. No deploy without the owner's words, and never production. If the path cannot work in time, say so at the halfway mark in `WRAPUP.md`. Mute every browser.

Reply: eight lines at most: whether it works, the run command, what was cut, known problems. Its closing line does not count.
