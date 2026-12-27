<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Prompt examples

## Worked prompt examples

Two finished prompts that pass `100x prompt check`, and a test keeps them passing. Copy their shape, not their words: every line changes something the builder does.

Stage 0 brief structure, as both show it: a one-line brief; a goal that states an observable definition of the product, checked by hand; rules that each name their limit, the condition that makes the rule fail or get cut; asks as a checklist of deliverables, each marked `Proof` when it verifies behavior, with a planted-case test and a limit test; test material that names its real input, used read-only; and a must-not-break line that names the invariant and the check that guards it.

Before building, the builder reads the repeat corrections in `~/.100x/profile.md` (placeholders get rejected, and the art and testing rules come from it), the named look in `references/looks.md` in the skill (palette and type used as written), and earlier idle prototypes from `100x registry list --all` (their Judge focus lines, never their code). Where the brief leaves an input out, the Assumptions section names the guess and why, so the owner can correct it.

### A game from one line

```markdown
#### lighthouse

#### Brief
an idle game where you run a lighthouse. cozy, phone first.

#### Goal
Make a cozy idle game for a phone where you keep one lighthouse lit, guide ships in, and earn while the page is closed. "Idle" means the total keeps growing while you are away, and the number you come back to can be checked by hand: 3 hours away pays 3 hours, and 30 hours pays 8. "Cozy" counts a ship that waits in the harbor and a lamp that glows softly. It does not count a countdown or a game-over screen. It is not a clicker in a lighthouse skin: the player makes one real choice in the first minute and a new one every few minutes after.

#### Read first
- `~/.100x/profile.md`, the repeat corrections. Placeholders get rejected, so the lighthouse, three ships and the sea get real art. Sound is never played while testing.
- `references/looks.md` in the skill. Deep sea for the night scene, Travel poster for the day one. Use the palette and type as written.
- `100x registry list --all`, for earlier idle prototypes. Take their Judge focus lines and reuse no code.

#### Rules
- Pay for attention, not for waiting. Away earnings stop at 8 hours, so coming back is a gift and never a chore. The limit is the tooltip: a rule that needs one is cut.
- One screen, not tabs. A whole session fits in a thumb's reach on a 390 by 844 phone. The limit is the settings page, which may open over the game.
- Real numbers, not decoration. Every number on screen is computed from the saved state, and the same state always gives the same number. The limit is the ship art, which is drawn and holds no number.
- Soft failure, not game over. A missed ship waits in the harbor. The limit is the night sea, when no ships come at all.

#### Riskiest unknown
The core loop is not fun in the first minute. The first try answers three questions. Is there a choice in the first 20 seconds? Does lighting the lamp feel like something? Does a ship arriving make the player want the next one? If not, change the mechanic before drawing anything more.

#### Asks
- [ ] 1. A lighthouse the player lights, and ships that come in and pay, on a phone screen.
- [ ] 2. It keeps earning while the page is closed, up to 8 hours, and shows what came in while you were away.
- [ ] 3. A cozy look with real art in the Deep sea world, and a sound that stays off until the player turns it on.
- [ ] 4. Proof, planted case. A test sets the clock back 3 hours, reopens, and checks the total equals the rate times 3 hours, worked out by hand inside the test.
- [ ] 5. Proof, limit. A test sets the clock back 30 hours and checks the total stops at 8 hours, and that the screen says so.
- [ ] 6. Proof, first minute. Screenshots at 0, 20 and 60 seconds from a cold start with no help, showing the first choice.
- [ ] 7. One command runs it. The README has a screenshot and the one line the game is about.
- [ ] 8. (stretch) A second upgrade path for the lamp.

#### Scope
In: one lighthouse, three kinds of ship, saving in the browser, a phone layout from 360 to 430 px wide that also works in a desktop window. Out: accounts, cloud saves, ads, purchases, other languages. The settings screen says plainly that progress lives in this browser only.

#### Test material
none: no outside files are needed, because the tests run on a fixed clock

#### Do not
- Do not use the real clock in a test, because it would pass only at the right time of day.
- Do not add a timer that ends the game, or a count of lost ships.
- Do not play sound while testing. Mute every browser you drive.

#### Assumptions
- Phone first means a web page that works well on a phone, not a store app, because the brief names no store.
- The earning rate is one constant in one file, because the brief gives no numbers and the owner will want to tune it.

#### Must not break
Kind game-economy, then screen-sizes. Away earnings equal the same time of play, capped at 8 hours, and never go negative or drop after a reload.

#### Properties
- State: coins, owned counts per upgrade, last seen time and prestige points, all finite numbers.
- Transitions: tap, buy one upgrade, tick for a number of seconds, go away and return, prestige reset.
- Preconditions: a buy needs coins at or above the price. Prestige needs at least one earned point.
- Postconditions: a buy lowers coins by exactly the price. Returning pays what the same seconds of play would have paid.
- Invariants: coins never go negative or past 1e300, and owned counts never drop except by prestige.
- Liveness: from any save the player can buy again within the stall limit, under a player who taps three times a second.

#### Moment
The lamp lights, the beam sweeps across the water, and a small ship turns toward it.

#### Judge focus
- Does the total after 3 hours away match a hand count?
- What does a player do in the first 20 seconds with no help?
- Is any art a placeholder or a stock gradient?
- Does anything move that does not need to, or any sound start without a tap?
- Does it work with a thumb on the smallest phone, with nothing clipped?
```

### A tool that runs on real files

The second example is a command-line tool, `dead-exports`, that finds dead exports in a TypeScript repo. Its full prompt is in "Dead-exports example: the rules it shows", and it is kept whole there. What it shows:

- **The word "dead".** No import, re-export or dynamic import anywhere in the repo reaches the export. An export only a test imports is not dead, and neither is one a barrel file re-exports and something imports. The tool reports and deletes nothing.
- **Rules with limits.** Silence over noise: report only what is certain, and list the rest under "maybe" with the reason. A wrong "dead" costs more than a missed one, so the limit is a count: when "maybe" is longer than "dead", the tool is not working. Resolve imports the way the repo's own `tsconfig.json` does, so the compiler answers, not a regex.
- **Asks as proofs.** A planted case: three unused exports added to a copy of a real repo, all found and nothing else. A control: a small repo where every export is used through aliases, barrel files and one test, printing nothing and exiting 0. A real-input proof: the first 20 findings in each of three repos are opened and marked right or wrong, then 10 of them go to a second model to mark blind. Pass: at most 2 wrong of 60, and the two markings agree on at least 9 of the 10. A `--json` output is a stretch ask.
- **Test material.** Real repos are read only. Copy each one to a temp folder before planting anything, keep raw findings out of shipped files, and call the repos A, B and C in anything that ships.
- **Do not.** Delete or rewrite a reported file, run the audited repo's own scripts, count an export as used because its name appears in a comment or a string, or ship a test that reads the owner's repos.
- **Must not break.** Never call a used export dead. The planted case and the control are the check.
- **Prompt check.** Both examples pass `100x prompt check`, and a test keeps them passing.
