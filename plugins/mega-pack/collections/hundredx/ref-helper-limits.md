<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Helper limits and judge choice

## Helper limits and judge choice

**Window and effort are separate.** In the recorded Cursor catalog, 1m variants were MAX mode. A default 1m selection could enter MAX without an explicit choice. Require an actually offered 300k window (`--context 300k` on the historical helper); `max` reasoning effort is not MAX mode. Read model, effort and window from the returned result. A MAX or substituted run does not count: stop, retain the mismatched evidence, correct the selection and use a fresh authorized attempt. Never guess a current ID. `subagents.atOnce` limits child requests only; `helper.ceiling` is the separate helper limit. Leave capacity for the parent, judges and existing live sessions. Use the smallest available limit, not the sum. No room means queue, not a second launcher.

### Cursor measurements

- Measured on the owner's account: the Task tool took `muse-wonder-1.0-xhigh` and every helper in the hooks log still ran `composer-2.5-fast`. `cursor-agent -p --model muse-wonder-1.0-max` stopped with "out of fast requests", because the account runs on an unlimited slow queue. The SDK started a real Muse Wonder helper at max effort and 300k context in about 5 seconds, and its result names the model that ran.

### The window and MAX mode

- The catalog marks every 1m window as a MAX mode variant, and the default variant of a model with a window is one of them: `muse-wonder-1.0` defaults to `context 1m, reasoning_effort xhigh`. A helper started without `--context` would therefore run in MAX mode without a word.
- `100x helper run` also refuses a named 1m window, whether or not the catalog flags it, and a selection that no listed variant matches.
- The SDK result names the model, the effort and the window that ran. In the runs checked it did not report MAX mode itself, so the check is the catalog's variant plus the window the result reports.

### Helper count and sessions

- At most `subagents.atOnce` helpers at once, 1 by default, or the owner's "max N subagents" phrase. The cap is never a total and never blocks a judge. It counts children only, not judges or this thread, and it caps what a night or a run asks for, not live sessions.
- Where a session limit applies, set `subagents.atOnce` and `helper.ceiling` low enough to leave room.
- An empty target means this thread's model, except under `helper.only`: then `100x config target overnight` and `100x night next` print the locked selection.
- `helper.only` in the global config (`muse-wonder-1.0 reasoning_effort=max context=300k`) locks every helper on the machine to one selection.

### Judge choice

- Nobody has to name a judge for a run to work. Setup proposes one, and a run with none picks the strongest model from a different vendor than the builder that the app or a command on this machine can start.
- The reason a judge must differ from the builder is that two copies of one model share blind spots.
- If nothing else can start, the run is UNREVIEWED and says so.
- Where `helper.only` is set, the judge is the locked selection, started with `100x helper run`, and no other model or vendor is substituted.
