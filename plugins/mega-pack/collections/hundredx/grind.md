<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Grind a 100x build to ship

## Grind until a fresh judge says ready to ship

Record only the independent readiness verdict and its proof. Do not put your own opinion of readiness in the brief, even as a fallback after a timeout.

Judge, fix, judge again, for as long as it takes. The usual review stops after `review.rounds` whatever the last judge said; a grind stops only when a fresh judge says the product is ready to ship. Use it only on a 100x project with judge rounds, never to carry on an ordinary code task until its tests pass.

The green light is a ship test (the last lens, over everything) where the judge writes "Ready to ship: yes" and lists no blocker and no major finding. A judge that gave no answer has not said yes. `100x triage` decides this from the files.

Done when `100x triage` says Green light and `100x finish` accepts the run. Or the grind stopped on a stall, the round limit or the clock, and the final message says which, in plain words.

Messages to the owner follow "Voice and plain words": the answer first, one idea per line, one question last, every fact kept.

### Steps

1. Read the message and run `100x status`. A solo run cannot grind: say so in one line and stop.
   - A brief: a normal build with the grind on. Follow "Start and run a build" from Stage 0; its number-phrase step turns the grind on once the folder exists, with the full preset unless the owner set other numbers.
   - No brief, a run in this folder: grind it. A run before stage 6 goes through "Report what finished" first. A finished run is ground and finished again, which replaces its report and row.
   - No brief and no run: one line asking for the brief. Create nothing.
2. For a run that exists, turn the grind on: `100x config set review.grind true --local`, write `Grind: yes` under Modifiers in `.100x/project.md`, and log `100x log frame "grind until a judge says yes" "<why>"`. Leave its preset alone. `5 rounds of judging` sets the usual rounds, which come before the extra ones.
3. Send the pre-flight. For a build, its time line says there is no end time: the grind ends on a green light, after three ship tests in a row that bring nothing better, or at 15 rounds. For a run that exists, send at most four lines: where it stands, the rounds held and what the last judge said (`100x status`), that same stop line, and one "call X to change Y" line.
4. Run each round by "Judge the build in rounds and triage the findings", never shortening one. With the grind on, `100x triage` keeps planning ship tests until one is green. Each answered round is a stage boundary, so a grind hands off and continues in a fresh session like any run. Read the last line of `100x triage`:
   - `Next, 100x brief for round N`: start that round. After the usual rounds, the brief begins "Not green yet."
   - `Green light`: go to step 6.
   - `Stalled` or `Round limit`: go to step 7.
   A run that already holds rounds gets the same words from `100x brief` when its grind is over.
5. Fix between rounds.
   - Fix every accepted finding at its cause, blockers first, and run the product again to see it hold.
   - A finding that comes back means your fix missed the cause. Reproduce the judge's evidence before you edit, and try a different fix, never the same one.
   - A finding you reject with evidence still counts until the next judge drops it. Put the evidence in `triage.md`.
   - Never edit `findings.md`, never ask a judge for a yes, and never write your own opinion of readiness into the brief. The yes must come from a fresh judge looking at the real product.
   - Build what a finding asks for and nothing else.
   - Keep `.100x/STATE.md` true after every round (stage, round, `Next:`), and send long output to files.
6. Green light: the run is marked reviewed. Finish the stages left (ship, then finish). A run that finished before first makes its facts true again: run the final screens (`100x shots`), look at them, and update `run.json` wherever a number or screenshot changed (see "Ship and finish the run"). Then `100x finish` replaces its report and row. Last, `100x config set review.grind false --local`. On a finished run, that setting is how "Report, check status and resume a run" knows the grind is over.
7. Stalled, at the round limit, or with no room on the clock: stop, and do not ask another judge. A stall is three ship tests in a row that found nothing better than the best so far, counting blockers and majors first, then findings. If `review-call` says the clock has no room, run the `100x run set review` command it prints. Finish with `100x finish`, which shows the judge's no on the report, then turn the grind off as in step 6. In the final message, give what the judges keep saying (at most three lines), what you tried, and the one decision that is the owner's.
8. No judge at all: a grind with no judge is a build with no judge. Follow "When the call fails" in the judge section, finish UNREVIEWED with the reason, turn the grind off as in step 6, and say that no judge green-lit it.

### Reply

Put one line above the `100x finish` output: "Green light after N rounds." or "Stopped after N rounds, <why>. <the one decision>." Point to "Report what finished" for the gallery. The output ends with its closing line, and nothing goes after it. No questions.
