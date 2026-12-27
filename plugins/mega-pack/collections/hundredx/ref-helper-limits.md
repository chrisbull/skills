<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Helper limits and judge choice

## Helper limits and judge choice

**Window and effort are separate.** In the recorded Cursor catalog, 1m variants were MAX mode. A default 1m selection could enter MAX without an explicit choice. Require an actually offered 300k window (`--context 300k` on the historical helper); `max` reasoning effort is not MAX mode. Read model, effort and window from the returned result. A MAX or substituted run does not count: stop, retain the mismatched evidence, correct the selection and use a fresh authorized attempt. Never guess a current ID. `subagents.atOnce` limits child requests only; `helper.ceiling` is the separate helper limit. Leave capacity for the parent, judges and existing live sessions. Use the smallest available limit, not the sum. No room means queue, not a second launcher.

### Cursor measurements

- Measured on the owner's account: the Task tool took `muse-wonder-1.0-xhigh` and every helper in the hooks log still ran `composer-2.5-fast`. `cursor-agent -p --model muse-wonder-1.0-max` stopped with "out of fast requests", because the account runs on an unlimited slow queue. The SDK started a real Muse Wonder helper at max effort and 300k context in about 5 seconds, and its result names the model that ran.

### The window and MAX mode

- In the recorded catalog every 1m window was a MAX mode variant. For example, `muse-wonder-1.0` defaulted to `context 1m, reasoning_effort xhigh`. Omitting `--context` could therefore select MAX mode without warning. Check the actual host’s current variants before relying on that historical selection.
- `100x helper run` also refuses a named 1m window, whether or not the catalog flags it, and a selection that no listed variant matches.
- The SDK result names the model, the effort and the window that ran. In the runs checked it did not report MAX mode itself, so the check is the catalog's variant plus the window the result reports.

### Helper count and sessions

- `subagents.atOnce` caps concurrent child requests (default 1; local range 1–32), not lifetime totals or live sessions. It excludes judges and the parent chat. They still use actual host capacity. Apply the owner’s “max N subagents” as a ceiling, not a request to fill all N slots.
- Where a session limit applies, keep **both** `subagents.atOnce` and `helper.ceiling` low enough to leave room. Count occupied slots once. For example: four total sessions minus this chat, one judge slot and one other active job leaves room for **one** new child, even if the owner allows five. Include already-running children when enforcing the child cap. With no free slot, wait.
- With `HX` set to the trusted bundled `toolkit/hundredx` directory, inspect `python3 -IB "$HX/100x.py" config get subagents.atOnce` in the private run directory. The old `helper.ceiling` and `helper.only` belong to host policy, not writable keys in this kit. Never change global settings to make room.
- Historically an empty target meant this thread’s model, except under `helper.only`: then `100x config target overnight` and `100x night next` print the locked selection.
- The old `helper.only` in the global config (`muse-wonder-1.0 reasoning_effort=max context=300k`) locks every helper on the machine to one selection.

**Example: two children authorized, one available slot.** Only if the agreed run cap is two and no stricter local cap applies, set it once. Supply the actual host ceiling to the read-only calculation (one in this example):

```sh
python3 -IB "$HX/100x.py" config set subagents.atOnce 2 --local
python3 -IB "$HX/control.py" helpers 1
```

Expect `child_limit: 1`. This is a ceiling on requests, not a reservation or a session count. If a child already uses that allowance, request none. `helpers 0` reports zero; zero is **not** a writable `subagents.atOnce` value. With unknown capacity, do not infer spare slots from a saved preference. Recheck actual occupancy before requesting work. No command above launches anything.

### Judge choice

- Check owner choices and locks first. With no named judge or lock, list only reviewers the app or an approved local integration can actually start for this task. Exclude unapproved providers, expired entitlements and unavailable slots. Pick the strongest suitable reviewer from a different vendor than the builder using the host’s current capability evidence, not a model name or price. If no approved independent choice remains, report that gap rather than silently using the builder.
- The reason a judge must differ from the builder is that two copies of one model share blind spots.
- If nothing else can start, the run is UNREVIEWED and says so.
- Where `helper.only` applies, use only the locked selection. The old `100x helper run` launch is not bundled. No substitution; if the lock conflicts with required independence or the host cannot enforce it, report UNREVIEWED.

**Worked selection, not a launch.** Suppose the current chat builds and the approved inventory offers one suitable independent reviewer. This is the shape of a synthetic `inventory.json`, not IDs to request:

```json
{"models":[{"provider":"fixture-a","model":"builder","context":180000,"options":{}},{"provider":"fixture-b","model":"judge","context":200000,"options":{"reasoning_effort":"high"}}],"chat":{"provider":"fixture-a","model":"builder","context":180000,"options":{}}}
```

Substitute complete reviewed host profiles and their exact option names. From the approved private run folder, preview the role without writing it:

```sh
python3 -IB "$HX/control.py" config role review --provider fixture-b --model judge --context 200000 --option reasoning_effort=high --preview --reviewed < inventory.json
```

Compare the proposal to the owner’s policy and the actual builder. Only if authorized, repeat without `--preview` to save that one local preference. No request has been made. After a real review, add `observed` to the inventory in `result.json` using the actual returned profile, never the requested one. Cursor evidence also requires `max_mode: false` and context `300000`; if unreported the match is unconfirmed.

```sh
python3 -IB "$HX/control.py" config match review --reviewed < result.json
```

A match checks the supplied fields only. Inspect the host job ID, completion, revision and findings separately. A mismatch or unavailable reviewer means “UNREVIEWED: the approved reviewer could not be confirmed,” not a license to substitute.
