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
- Where a session limit applies, keep **both** `subagents.atOnce` and `helper.ceiling` low enough to leave room. Count occupied slots once. For example: four total sessions minus this chat, one judge slot and one other active job leaves room for **one** new child, even if the owner allows five. Include already-running children when enforcing the child cap. With no free slot, wait.
- With `HX` set to the trusted bundled `toolkit/hundredx` directory, inspect `python3 -IB "$HX/100x.py" config get subagents.atOnce`, then `python3 -IB "$HX/control.py" helpers "$host_ceiling"` for a known positive host ceiling. `child_limit` is the lower configured cap, not live availability. The old `helper.ceiling` and `helper.only` belong to the host policy, not writable keys in this kit. Never change global settings to make room.
- Historically an empty target meant this thread’s model, except under `helper.only`: then `100x config target overnight` and `100x night next` print the locked selection.
- The old `helper.only` in the global config (`muse-wonder-1.0 reasoning_effort=max context=300k`) locks every helper on the machine to one selection.

### Judge choice

- The original setup proposed a judge. Absent a named judge, prefer the strongest authorized model from a different vendor to reduce shared blind spots. Check the actual task, review and resource limits before requesting it through the host. A local preference does not dispatch a judge.
- The reason a judge must differ from the builder is that two copies of one model share blind spots.
- If nothing else can start, the run is UNREVIEWED and says so.
- Where `helper.only` applies, use only the locked selection. The old `100x helper run` launch is not bundled. No substitution; if the lock conflicts with required independence or the host cannot enforce it, report UNREVIEWED.
