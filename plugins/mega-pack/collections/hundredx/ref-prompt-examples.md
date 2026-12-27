<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Prompt examples

## Worked prompt examples

The idle-game example needs two distinct proofs. **Accounting:** inject a fixed clock and set last seen three hours earlier. Persist the save, close and reopen the game with that clock, then compare the restored balance. Reopen again without advancing time to catch double credit. The real clock would make the planted case pass only at the right time of day. Calculate the expected total by hand: at 4 coins/hour a fresh balance gains 12 coins after three hours, 32 after thirty hours (eight-hour cap). **Progress:** from every legal save, simulate three taps per second; after each purchase assert that another becomes affordable within the specified stall limit. The must-not-break line names game-economy, then screen-sizes; it covers away earnings across reloads. Put purchase liveness separately under Properties. Do not invent a stall time if the brief lacks one.

Two worked examples from the original prompt format. Its test runner is not supplied; check the examples against the project’s actual rules. Copy their shape, not their words: every line changes something the builder does. Each is a whole `.100x/project.md`. Before building, the builder reads the repeat corrections in `~/.100x/profile.md`, the named look in `references/looks.md` and earlier prototypes from `100x registry list --all` (their Judge focus lines only). Where the brief leaves an input out, Assumptions names the guess.

### A game from one line

Moment: the lighthouse lamp lights, the beam sweeps, and a ship turns toward it.

- **Brief and goal.** "An idle game where you run a lighthouse. cozy, phone first." A cozy idle game for a phone: keep one lighthouse lit, guide ships in, earn while the page is closed. 3 hours away pays 3 hours; 30 hours pays 8. A countdown or game-over is not cozy. One real choice in the first minute, a new one every few minutes.
- **Read first.** Placeholders get rejected, so real art for the lighthouse, three ships and the sea; Deep sea for night, Travel poster for day, palette and type as written.
- **Rules with limits.** Pay for attention, not waiting; away earnings stop at 8 hours (limit: the tooltip). One screen, usable with a thumb on a 390 by 844 phone (limit: settings may open over it). Real numbers from saved state (limit: ship art holds none). Soft failure: a missed ship waits (limit: the night sea, when none come).
- **Riskiest unknown.** Is the loop fun in the first minute? Is there a choice in 20 seconds, does lighting the lamp feel like something, does an arriving ship make the player want the next? If not, change the mechanic before drawing.
- **Asks as proofs.** A lighthouse and paying ships on a phone screen. Earns while closed, up to 8 hours, and shows what came in. Cozy real art; sound off until tapped. Planted case: clock back 3 hours, reopen the game, total equals rate times 3, worked out by hand in the test. Limit: clock back 30 hours, total stops at 8 and the screen says so. First minute: screenshots at 0, 20 and 60 seconds from a cold start. One command runs it; the README has a screenshot. Stretch: a second lamp upgrade.
- **Scope and test material.** One lighthouse, three ship kinds, browser saving, phone layout 360 to 430 px that also works on desktop; the settings screen says progress lives in this browser only. Out: accounts, cloud saves, ads, purchases. No outside files: tests run on a fixed clock.
- **Do not.** Use the real clock in a test. Add a timer that ends the game or a count of lost ships. Play sound while testing; mute every browser you drive.
- **Assumptions and must not break.** Phone first means a web page, since no store is named. The earning rate is one constant in one file. Away earnings equal the same play time, capped at 8 hours, never negative or lower after a reload.
- **Properties.** State: coins, owned counts, last seen, prestige points, all finite. Transitions: tap, buy, tick, go away and return, prestige reset. Buy needs coins at or above the price and lowers them by exactly that; prestige needs one earned point. Coins stay between 0 and 1e300; owned counts drop only by prestige. From any save the player can buy again within the stall limit, tapping three times a second.
- **Judge focus.** Does the total after 3 hours match a hand count? What happens in the first 20 seconds? Any placeholder or stock gradient art? Anything moving, or sound starting, without a tap? Does it work with a thumb on the smallest phone?

### A tool that runs on real files

Moment: the first run on a known repo gives a short list that is fully correct.

`dead-exports` is a CLI that finds dead exports in a TypeScript repo. Its full prompt is in "Dead-exports example: the rules it shows".

- **Dead.** No import, re-export or dynamic import anywhere in the repo reaches it. An export only a test imports is not dead, and neither is one a barrel file re-exports and something imports. It reports and deletes nothing.
- **Rules with limits.** Silence over noise: report only what is certain, the rest under "maybe" with a reason (limit: when "maybe" is longer than "dead", the tool is not working). Resolve imports the way the repo's `tsconfig.json` does (limit: dynamic strings such as `import(name)` go under "maybe"). No config on the first run, though it reads `tsconfig.json`. Output one line per finding, `path:line name`, sorted, exit 1 when any is dead. `--json` is a stretch.
- **Read first.** The TypeScript Compiler API, for references and module resolution, since `paths` aliases are where tools go wrong. The `knip` README, for why the tool exists: credit the idea, copy no text.
- **Scope.** `.ts`, `.tsx`, `.js`, `.mjs` in one repo; `paths` aliases, barrels, type-only exports, test files as users. Skips `node_modules`, `.gitignore` entries and generated `.d.ts`. Node 20 and only `typescript` as a dependency. Out: monorepos with several tsconfigs, deleting or fixing, editor and CI plugins.
- **Asks as proofs.** Planted case: add 3 unused exports (a function, a type, a re-export) to a copy of a real repo; all 3 found, nothing else. Control: a small repo where every export is used through aliases, barrels and one test prints nothing and exits 0. Speed: a 2,000-file repo in under 10 seconds, with no config. Real input: first 20 findings in each of three repos opened and marked right or wrong; 10 go to a second model to mark blind. Pass: at most 2 wrong of 60, and the markings agree on at least 9 of 10. Honest limit: help text and README say what it cannot see (dynamic imports, string-loaded plugins, importers outside the repo), and it prints "maybe" for those. README with install, one command, real output.
- **Test material.** The owner's `shop` (412 files), `blog` (96) and `tools` (230), found with `ls ~/Documents/GitHub/*/tsconfig.json`. Read only: copy each to a temp folder before planting; raw findings stay there. Shipped files call them repo A, B and C.
- **Do not.** Delete or rewrite a reported file; run the audited repo's scripts or touch its git state; print a finding only a regex found; count an export as used because its name is in a comment or string; ship a test that reads the owner's repos.
- **Assumptions, must not break, properties.** A file named by `main` or `exports` has importers outside the repo, so its exports go under "maybe". Never call a used export dead; the planted case and control are the check. The same input gives the same report, and a scan ends within the size cap.
- **Judge focus.** Can it call a used export dead through aliases, barrels, type-only imports or a test-only file? How many "maybe" lines does a real repo get? What does the first run print with and without `tsconfig.json`? Is the help honest? How long does the largest repo take?

### Details to cover

- See the exact `.100x/project.md` layout: literal headings, section order, numbered checkbox asks and the `(stretch)` marker.
- Include the user's brief in their own words at the top of the prompt.
- Write a goal that defines its key words by what counts and what does not, with a checkable number (3 hours pays 3, 30 pays 8).
- State what the project is not (not a clicker in a lighthouse skin; not a style linter, deletes nothing).
- Mark sources that have not been read yet and name the stage that opens them.
- Treat a command line tool's help text and first output as its look, with the care a screen would get.
- Cut any game rule that needs a tooltip to explain it.
- Name the riskiest unknown for the tool (calling a used export dead), with three questions for the first try.
- If `paths` aliases fail in the first try, switch the approach to the compiler's own find-references.
- Game proof, first minute: screenshots at 0, 20 and 60 seconds from a cold start with no help, showing the first choice.
- Require one command to run the game and a README with a screenshot and the one line the game is about.
- Record assumptions with the reason for each guess.
- Tag must-not-break items with a named check kind (game-economy, screen-sizes, main-flow).
- Write tool properties: state, transitions, preconditions, postconditions, invariants and liveness.
- Require classification to run only after every file in the scan was read.
- Game judge focus: hand count, first 20 seconds, placeholder art, needless motion or untapped sound, smallest phone with nothing clipped.
- Need no config on the first run, but let a file add entry points later.
- Offer `--json` as a stretch ask that changes nothing in the default format.
- Name the command `deadx`.
- Have `--help` state what is out of scope.
- Keep private findings out of the README and tests, and call the repos A, B and C in anything that ships.
- Do not run the audited repo's scripts, install anything in it or touch its git state.
- Assume the tool is only for repos with a `tsconfig.json`.
- Must not break for the tool: never call a used export dead, checked by the planted case, the control and the real input run's count of wrong findings.
- See the literal `.100x/project.md` layout: exact section headings, their order, and numbered checkbox asks with '(stretch)' and 'Proof, ...' labels.
- Keep the owner's brief verbatim in a Brief section, separate from the expanded Goal (the game brief is quoted, the tool brief is not).
- State in the Goal what the product is not (not a clicker in a lighthouse skin, not a style linter).
- Apply the profile to a command line tool: its look is its first run, so help text and first output get the care a screen would.
- Name the riskiest unknown for the tool (calling a used export dead), with first-try questions on aliases, barrels, test-only files and 'maybe' counts.
- Switch to the compiler's own find-references if alias resolution fails.
- Require one command to run the game and a README with a screenshot and a one-line description.
- Tag Must not break with check kinds (game-economy then screen-sizes; main-flow).
- Specify tool properties: state, transitions, preconditions, postconditions, invariants and liveness.
- Classify exports only after every file in the scan has been read.
- Run with no config at first, while allowing a later file to add entry points.
- Offer `--json` as a stretch that leaves the default output unchanged.
- Keep raw findings out of the README and tests, and call the repos A, B and C in anything shipped.
- Assume the tool is only for repos that have a `tsconfig.json`, with the reason.

