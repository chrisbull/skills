<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Test the 100x skill with a bake-off

## Bake-off: test whether the skill beats no skill

Start the reply with the actual model ID. In an existing controller experiment the same `100x helper run` launcher starts both arms and judges, not Task or cursor-agent; exclude the 1m window. With no launcher, mark that comparison unrun. A lead requires six decisive pairs. Below that threshold give only the counts and an inconclusive result. Preserve every verdict including an early stop: when commits are authorized, commit the scoring report as `docs/evals/bakeoff-<yyyy-mm-dd>.md`.

Does the same agent make prototypes that a blind judge prefers when it follows the mockup part of "Mockup: the idea as running code", compared with the same agent without it? It tests the skill; it builds no prototype and never argues for it.

Two arms, `skill-off` and `skill-on`, make the same briefs under one model, 20 minutes each. Each pair is judged twice, A and B swapped, from folders with no arm name. A hash seals the key that says which arm is which, before any judge starts. The tool decides the word: "ahead" needs at least 6 decisive pairs, an exact sign test under 0.05 and a judge that passed two controls; otherwise "not shown", with the reason.

Done when `100x eval bakeoff score` has written `report.md`, the report sits in `docs/evals/` with a picture of each pair, and the reply carries the counts and verdict line word for word. "Not shown" is a finished bake-off.

Messages to the owner: the answer first, one idea per line, one question last, every fact kept.

### Steps

1. **Helper.** `100x helper models` must list models. "The Cursor SDK is not installed": run `100x helper setup`. "no valid login": run `100x helper login`, or set `CURSOR_API_KEY`. Run it, then check again. Run `100x browsers` before any arm starts.
2. **Protocol.** Read the protocol file `100x eval bakeoff init` prints. Once an arm has started, change nothing in it.
3. **One model.** Use the model the owner's rules name, or this chat's, and say which on the reply's first line. Start every arm and judge with `100x helper run`, never the Task tool or `cursor-agent`. Use the id `100x helper models` lists, with the effort and context the rule gives. Always name the window, never 1m, which is MAX mode and refused. A model that did not run is not a run. Check first: `100x helper run --model <id> --effort <level> --context <size> --task "Reply with the word ok."` Exit code 3 means another model ran: stop and give the owner the one decision.
4. **Folder.** Use a neutral folder, never under `.100x` or with `100x` in its path; a judge sees its path. `100x eval bakeoff init <dir> --first 3 --pin` is the pilot; only the full twenty-brief run can say "ahead". Tell the owner the cost `init` prints before the first arm starts. Log the seed, the folder and the pinned commit.
5. **Arms**, one helper at a time, in init's order. Run `100x eval bakeoff mark <dir> <brief>/<arm> start`, then `100x helper run --model <id> --effort <level> --context <size> --task-file <dir>/tasks/<brief>--<arm>.md --cwd <that run's folder, as `100x eval bakeoff status <dir>` prints it> --minutes 20 --receipt <dir>/helper-receipts/<brief>--<arm>.json --json`, with `block_until_ms` 0 in Cursor. A helper gets only its task file. On finish, run `100x eval bakeoff mark <dir> <brief>/<arm> stop --receipt <that receipt>`, never with `--ran`. Exit code 3 voids the run. No `index.html` means failed: do not open, write or rerun it.
6. **Pairs.** Run `100x eval bakeoff pairs <dir>`. It builds the pairs and controls, scans the judge folders for the skill's name, the arm names, `unreviewed` and `mockup`, seals the key and prints its hash. Log the hash before any judge starts. It refuses symbolic links and files over 25 MB. On a refusal it names a file and line: remove only those words from that arm's folder, log each edit, and rerun with `--edit "<file and what you removed>"` for each. Say in the reply that folders were edited. Judge nothing until the scan passes. For arms with no `index.html`, run `pairs --blank-missing` and log those runs.
7. **Judges.** One fresh helper per folder under `<dir>/judge/`, one at a time: `100x helper run --model <id> --effort <level> --context <size> --cwd <that folder> --minutes 30 --receipt <dir>/helper-receipts/<folder name>.json --json --task "Open this folder and follow ask.md in it."` Never say what the folders are for or that a skill exists, and never point a judge at `<dir>`, `key.json` or `tasks/`. On finish, run `100x eval bakeoff mark <dir> judge/<folder name> stop --receipt <that receipt>`. Never edit a `verdict.json`. A `why` that names an arm, a key or a skill, or says the judge looked elsewhere, voids it: delete the file, log it, and judge that folder again with a fresh helper. `100x eval bakeoff status <dir>` says when every verdict is in and adds a `Reach:` line. When "ahead" can no longer be reached, stop judging, run `score`, and say so. An early stop commits `score`'s report.md as docs/evals/bakeoff-<yyyy-mm-dd>.md, since the gallery needs every verdict. A lead is never a reason to stop.
8. **Score.** Run `100x eval bakeoff score <dir>`. It withholds the word on any failed check, and its screen lists each reason. Pairs whose page carries `unreviewed` or `mockup` are set aside and counted. Score on the machine that built the pairs. Exit code 2 means withheld: do not quote "ahead" or commit a gallery. Read `report.md` whole.
9. **Gallery.** Once every verdict is in, run `100x eval bakeoff gallery <dir> --out docs/evals/bakeoff-<yyyy-mm-dd>`, and commit it.

### Reply

Six lines at most. Line 1 names the model. Then the counts line and the `Verdict:` line of `score`, word for word, with each caution under them; then the one limit that matters most, the minutes per arm, and the report path. If something could not run, say what, and give the owner's one decision.

### Rules

- The tool's word is the only verdict: "ahead" when the report says so, "not shown" otherwise. Print every p value as the tool gives it.
- Blind: a judge never learns which side is which, never sees the key, and judges one folder per helper.
- The same conditions for both arms.
- Failed runs, ties and flips stay in the count.
- No sound, no push, no prototype built here.

### Details to cover

- Trigger on /100x-bakeoff or an owner question such as 'does 100x help' or 'compare with and without the skill', and route a project's own review to 100x-judge instead.
- Stop when the helper still cannot list models, giving the line it printed and the login step that is the owner's.
- Record any protocol change as an amendment at the bottom.
- Split a combined model name from a rule into id, effort and context flags, as in the worked example.
- When a result reports no model, recognize that no receipt can be made and the word is withheld, and say so.
- Tell the owner the expected number of decisive pairs before the first arm starts.
- Take run minutes from the clock and never from what a helper says.
- Read `modelCheck` to learn why a run was voided.
- Use `--allow` to let `mockup` through for a brief that is itself about a mockup.
- Use `--no-capture` only for tests and never for a run whose result will be quoted.
- Know what the scan misses or catches: page titles, attributes, pictures, compressed images and spelling variants of the name.
- Know that a judge record needs no start and that score withholds the word unless every judge folder has a record.
- Know that each verdict carries the start of the key hash as `sealed`, proving it came after the seal.
- Know the specific reasons score withholds the word, such as a changed or unsigned key, missing verdict, failed control, mixed models or missing receipts.
- Expect gallery and pairs to take minutes and print a line per picture or page.
- Take any number the owner reads from the committed gallery file.
- Make no other claim about the skill in the reply.
- Never use a stand-in model or method without saying so in the first line.
- Know that only the second arm's task has a method paragraph.
- Trigger on /100x-bakeoff or owner questions such as 'does 100x help' or 'compare with and without the skill', and route a project's own review to 100x-judge instead.
- Stop when the helper still cannot list models, quoting the printed line and naming the login as the owner's step.
- When the result reports no model, recognize that no receipt can be made and the word is withheld, and say so.
- Tell the owner how many decisive pairs to expect before the first arm starts.
- Take minutes from the clock and never from what a helper says.
- Know the scan's limits: name variants it catches, and titles, attributes, pictures and compressed images it lets pass.
- Know that each verdict.json carries the start of the key's hash as `sealed`, proving it came after the seal.
- Know the specific conditions that make score withhold the word or refuse a key whose hash changed.
- Know that scoring elsewhere gives only a recount with signatures unchecked.
- Run nothing on a stand-in model without saying so in the first line.

