<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Stages 1 to 3


## Stage 1: core

Done when a `core` row holds a verdict (ship, fine or needs work) and evidence. Skip when `core.enabled` is false or the brief has a clear big-change spec; log why.

1. **Name the riskiest assumption.** Use `## Riskiest unknown` in `project.md` if the prompt names one. Otherwise write one sentence: what, if false, makes the project not worth finishing. With several, take the cheapest to test and most expensive to be wrong about. Rewrite each `(not read)` `Read first` line the slice needs, saying what you took.
2. **Choose the look** under Moment in `project.md`: three adjectives, not "clean, modern, minimal"; five named color tokens with real values and one accent; display and body type that load without a network; one concrete visual world that sets shape, texture and motion. Start from a world in "Named visual looks"; invent one only at that detail. With no screen, the first run is the look: help voice, output format, first delightful command. Beat the median AI app.
3. **Build the smallest slice that tests the assumption.** Real stack, visuals and data shape, or a believable fixture. No tests, accounts or settings. Over about 90 minutes of agent time: cut it.
4. **Score it.** Run `100x shots <url> --label core --matrix standard`, open `contact-sheet.png`, and score each test 0 to 2, honestly.

- **First minute:** nothing happens unprompted (0), something works (1), something delightful within 60 seconds (2).
- **Screenshot:** you would not send it (0), fine (1), you would send it to a friend (2).
- **Second day:** no reason to come back (0), a vague one (1), a concrete one, such as progress or a streak (2).

Total 5 or 6 is ship. 3 or 4 is fine. 0 to 2 is needs work.

5. **Act on the verdict.**
   - **ship:** write the moment in one sentence and go to Build.
   - **fine:** spend one pivot on the weakest test and score again.
   - **needs work:** pivot. A pivot changes the idea, mechanic or visual world, never the polish. At most two. Log each as a `pivot` row: what changed and why it should score higher.
   - **Still needs work after two pivots:** use `polish.dudPasses` for this run. Build only what shows the idea honestly. Finish with the verdict, reason and the one change most likely to fix it.

   Write `dud` in the log row and `100x run set verdict`; the report and gallery show "Needs work".
6. **Log it:** `100x log core "<verdict> <score> of 6 on <assumption>" "<why this slice>" "<tests, screenshots>" "<ship|fine|dud>"`.

## Stage 2: build

Done when the app starts from its own command, every ask has evidence, the quick check is clean, and `100x/build` is tagged.

1. **Stack.** Use the brief's stack, else the simplest that ships a preview link: a static site with a bundler for interfaces and games, responsive and installable. Add a server only for secrets, data or accounts the brief needs. Phone apps are responsive web unless the brief says native. Few dependencies, all well known.
2. **Order.** (1) The pure core: rules, math and data model as functions of state, with no UI, clock or network. The one thing that must not break lives here. (2) The moment screen, in the core look. (3) The remaining screens, each closing an ask. (4) Persistence, settings, first run, empty and error states. Close each ask as it lands: `- [x] the ask (evidence: path or screenshot)`.
3. **Seams.** Each feature outside the moment's core is a folder or flag with one import line. Features never import each other. Keep one feature registry: removing a feature means deleting a folder and a line.
4. **While building.** Use real copy and art from the start (section "Polish passes"). Be responsive from the first screen: viewport meta, fluid units, targets of 44 px or more. For phone, touch and game targets, read "Screen runs and phone-first web" before the first screen. Keep the console clean and commit each working step with a plain message.
5. **Quick check.** Start the dev server, run `100x shots <url> --label build --matrix phone`, and run the project's own test command once, if any. Fix every broken finding before you tag. Full suites wait for the must-not-break stage.

## Stage 3: depth

Run the cut test as an actual comparison: turn off the proposed addition, restart the app and rerun the quick screenshots plus the core flow. Preserve the before and after evidence. If the product stops working, the addition belongs in the core, not optional depth.

Done when the top predicted asks are built behind seams, each with a cut hint in `run.json`, and tagged `100x/depth`.

Build only when `depth.max` is above 0 (grind and overnight runs), and it caps the features built. Skip when `depth.predictedFollowups` is false. At 0, build nothing: predict (step 1), push the likely asks (step 4), go on to polish.

1. **Predict.** Read the profile, then rank the asks this owner likely makes next, by likelihood and by cost to add later. Usual candidates: options, mobile sizes, art, number display, save and share, first run, off switches for extras, designed empty and error states, accessibility. Write the ranked list under Assumptions in `project.md`, one reason per line.
2. **Build the top N,** one at a time:
   1. Put it behind one seam: a folder or flag, one import line, no coupling.
   2. Make it good enough to show: a rough one the owner cuts is waste, and so is a hidden one.
   3. Cut test: turn it off, start the app, run the screen shots; it must still work.
   4. Record it: `100x run push features '{"name":"Prestige","cutHint":"delete src/features/prestige and its line in features.js"}'`.
   5. Log a `depth` row with the prediction and why.
3. **Options at taste forks.** Where a design choice could go two ways, build both behind a settings switch or URL parameter, and default to the better one. Log the switch and the reason.
4. **List the rest.** Predicted asks that missed the cut go in with `100x run push nextAsks "<ask>"`, in rank order, one line each; the final message names them.
