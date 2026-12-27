<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Clock, fill and variants

## Clock, fill and variants

### Fill: use all the time

`100x clock` says use all the time; the clock, not your feeling, decides when you stop. `100x finish` refuses until the work time is over. Only `100x clock stop "<reason>"` ends it early. Done when the time is over, every round is logged, `100x/best` is tagged and the last stretch ran.

Before rounds, run the normal stages to a first working version, stage 7 included. Commit it and tag it `100x/best`.

#### A round (45 to 90 minutes, one lens)

1. Take the first unused lens. Run `100x clock`. Number the round `round-N`, where N is the logged round rows plus one.
2. Measure before (screenshot, test or number). Change one kind of thing. Measure after.
3. Better: commit and `git tag -f 100x/best`. Same or worse: return to `100x/best` and log "tried, no gain".
4. Judge each round with a fresh, brutal judge (solo: "Solo challenges in files"). Write `.100x/loops/round-N/ask.md` (lens, Rules, Scope, Do not, run steps, before and after numbers). Run `100x review-call --loop round-N`, wait as "Plans and agent apps" says, and read the judge section. Fix blockers and majors, answer every finding in `answers.md`, and on `Drifting: yes` return to `100x/best`.
5. Run `100x log round "<lens>" "<what changed, or why nothing>" "<before and after>"`, and update `Next:`.
6. Boundary: run `100x handoff check <used tokens>`. Never estimate; pass no argument when the app reports none. On HANDOFF, write `HANDOFF.md`, mark the handoff done, disarm the watchdog, tell the owner to resume in a fresh session, and follow "Handoff at a stage boundary".

A lens that finds nothing is still logged. Finding nothing is never a reason to stop.

#### Lenses

With a screen, the ten lenses are:

- **Fresh eyes:** screenshots on every size and state (`100x shots`), judged as a stranger with ten seconds.
- **Break it:** empty, huge, rapid taps, reload halfway, offline, keyboard only, large text.
- **Must not break:** five new cases in "Must-not-break kinds".
- **Skeptic:** one more round (`100x config set review.rounds <n> --local`); the last round is the ship test.
- **The moment:** make the signature moment 10 percent better, or build a rival branch and keep the better.
- **Weight and speed:** load time, size, jank, a 20-minute memory soak.
- **Everyone:** contrast, focus, reduced motion, screen-reader names, touch size.
- **Words:** plain short sentences; `100x text lint <file> --profile ui`.
- **Cut:** remove what does not earn its place.
- **First five minutes:** run the owner's try-first steps from a clean checkout.

With no screen the same ten apply, each ending in a measurement: a quickstart in an empty folder, bad flags, a read-only folder, the start time, an install. A lens with no findings is logged with what was checked, then the next lens starts. After lens ten, lap two has a harder bar: more sizes, a longer soak, odder data.

#### Last stretch

When the time is over, stop rounds. The report counts rounds against hours, and gives the early-stop reason when the run stopped before the time. Run the judge if code changed since its last pass, then the final matrix and must-not-break check on `100x/best` from a clean checkout, then `100x finish`. Never add unasked work, sleep to pass time, or keep a change you cannot show helped.

### Variants

`3 versions` in the brief, or `variants.count`: N prototypes of one brief. Done when each has finished or has a stated needs-work verdict, and all are on the report page.

1. Pick N directions that differ on the biggest taste axis (mechanic, world, layout or tone), never only colour. Assign each variant a different visual world from `references/looks.md`, and write one line per direction under Assumptions in `project.md`, with that look's name.
2. The first variant uses the project folder; the rest are `<project>-v2`, `<project>-v3`, each set up with `100x init`.
3. Run stage 1 for every variant first, each with its own state, log and `100x port` port.
4. Then run stages 2 to 8 through `100x finish`, highest core score first. Ties go to the owner's profile pick.
5. A dud after `polish.dudPasses` skips depth, must-not-break and review. A dud still gets the full finish: verdict `dud`, the core evidence, the likeliest single fix, and must-not-break and review marked `skipped` or `unreviewed`, each with its reason.
6. Keep a dud's core screenshots in the hero and the matrix, so the gallery shows it honestly.
7. Survivors run the full pipeline. `polish 1` keeps them cheap.
8. The report ranks all variants together on measured results. Each variant's summary names its direction, the look or mechanic it took.

Solo runs do variants one after another. Each variant is its own solo run in its own folder, following `100x ref solo`. Parallel children are opt-in and have not been run end to end. With `variants.parallel` true, a variant may run as a child through your app's subagent tool (in Cursor, `100x helper run`) with role `implementation` and isolation `shared`. Its target is what `100x config target overnight` prints; an empty target means the thread's model, unless `helper.only` is set, which means the locked selection. The task names the sibling folder, the brief and the direction, says to use the 100x skill unattended, and says to start no subagents. Prefer the sequential order unless the owner asked for parallel.
