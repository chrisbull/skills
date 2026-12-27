<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Details for judging loops and helper children

## Loop judges, numbers and the children rule

### Loop judges

A fill round, and each polish pass with `polish.judge` on, asks a fresh judge the brutal question through `100x review-call --loop <name>`. The ask is at `.100x/loops/<name>/ask.md`, and the answers go in `answers.md`. Start and wait for a loop judge as in steps 5 and 6 of "One round" in "Judge the build in rounds and triage the findings", with the loop's 20-minute deadline.

A loop judge adapts to its loop. It judges what a user sees, with its eyes on the single screenshots and never from code. It runs flows end to end and tests numbers with its own inputs. Its first line says how it judged.

### Children

At most `subagents.atOnce` helpers run at once, 1 by default. The cap never blocks a judge, which runs alone.

Apart from judges, a child starts only from `100x-overnight` or for parallel versions, on the `target` that `100x config target overnight` prints. The rest is in "Helper limits and judge choice".

### Messages and solo runs

Messages to the owner follow "Voice and plain words": the answer first, one idea per line, one question last, every fact kept.

In a solo run (`run.json` says mode solo), no second model starts, so skip steps 5 and 6, the check of the model that ran, and "When the call fails": nothing can fail to start and nothing falls back. `100x review-call` says so. The rounds are written challenges by this model: follow "Solo challenges in files" for them, including the log rows of steps 4 and 10, worded there as a self-review. `review.model` is this chat's own model, never one a check names.

### Timing a round

Start after polish and the one thing that must not break check. Before each round run `100x clock`. The last fifth of a plain deadline belongs to wrap up, and a fill clock keeps 5 minutes for triage and finish, so the judge never runs into them.

### Starting the reviewer

With no judge chosen, `100x review-call` says so and prints no `via`, and the `none` bullet of step 5 applies. Write the step 4 log row after step 5 has picked one.

Harness: in Cursor never use the Task tool, because it ran Composer for every helper whatever model was asked for. Cursor helpers start through the SDK, at the 300k window and never in MAX mode (`100x helper run` refuses a selection that could be): `100x helper run --model <target.model> --effort <the effort> --context <the context window> --task "<task>"` with `block_until_ms` 0, and wait for its finished notice. Elsewhere start a subagent on `target.model` with `task` as its instruction.

None: where `helper.only` is set this never happens: with no judge model set, `100x review-call` makes the judge the locked selection and prints it. Otherwise pick the strongest model from a different vendor than yours that this app or a command line on this machine can start, check that it starts, log the choice and why, and go on. In Cursor the only way to start one is `100x helper run` with the SDK, at a 300k window and never in MAX mode, and never the Task tool. If nothing can start, take the last bullet under "When the call fails".

### Checking the model that ran

For an SDK helper, the `ran` line of `100x helper run` is the record, and exit code 3 means another model ran. For a Task helper, `100x review-verify --requested <model>` reads the app's own record of the helper it started and prints `ok`, `mismatch` or `unknown`. A model name in a note is only what someone wrote. `mismatch` means the app ran another model: stop that helper, the round does not count as a review by the model you chose, and the next judge starts another way (`100x review-run`, or an app that honors the model). `unknown` means the app keeps no record. Write "model not verified by the app" in the review note, and `100x review-verify --setup` prints the one hook that makes Cursor keep it.

### Waiting for the result

Wait the way "Plans and agent apps" says. A call that waits for the result gives up after about a minute while the reviewer keeps going, so never use one. Read the result once, and do not poll a running task. A real review takes 10 to 60 minutes.

### Findings and the close

`100x finish` fills in the counts and the rounds from the files, and refuses while a planned round is missing.

Reject only with your own evidence. Two models share priors, and the common mistake is defending your own work, so if you reject more than half, read them again.

Reviewed means a different model reviewed it. Only then does the review count as reviewed.

### Settings

Model, effort, context window, timeout and fallback live in config, not in this skill. `100x config print` shows them and `100x-setup` changes them. Nothing vendor specific is built in. `100x doctor` says whether a reviewer is chosen.
