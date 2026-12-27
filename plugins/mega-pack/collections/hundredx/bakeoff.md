<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Test the 100x skill with a bake-off

## Bake-off: test whether the skill beats no skill

**Three-brief pilot, local preparation.** On a run request, line one names the **actual model ID** from the host result, or says **No model has run yet.** Never substitute a requested ID. Before the first arm starts, tell the owner the cost printed by init (`estimate.usd_cents` in USD cents), the serial time allowance (360 minutes for the pilot, excluding overhead and replacements) and the possible range: **0–3 decisive pairs**, below the minimum six. A pilot can never declare a winner. **Only the full twenty briefs can show `ahead`** (0–20 decisive pairs, at least six necessary but not sufficient). Require explicit budget, isolation and host authority. No confirmed quote means cost unknown: stop.

Set `HX` to the approved absolute `toolkit/hundredx` directory. In the clean, reviewed Git root, use a new ignored `trial/`, an ignored `.worktrees/` and private, reviewed `plan.json` as specified in `toolkit/hundredx/COMPAT.md`. Supply the actual HEAD, the ordered eligible briefs with checks, guidance, two known controls, exact host settings and per-job rates with total. These are supported local commands:

```sh
python3 -IB "$HX/100x.py" eval bakeoff init trial --first 3 --pin < plan.json
python3 -IB "$HX/100x.py" eval bakeoff status trial "$seal"
python3 -IB "$HX/100x.py" eval bakeoff request trial "$seal" "$job"
# Only after the separately approved host returns the real stop receipt:
python3 -IB "$HX/100x.py" eval bakeoff submit trial "$seal" "$job" < envelope.json
```

Pause after init. Keep its `seal` privately outside the controller. The pilot freezes exactly the first three briefs, six randomized arm jobs, six blind judging jobs and two control sessions. Example **only** for a checked quote of 100 cents per arm and 50 per judge:

> No model has run yet.
> Three briefs: six builds and eight reviews, $10.00 total before any replacement.
> Allow 360 minutes plus overhead. At most three decisive pairs; only the full twenty briefs can establish a win.

**Quote tokens separately before the first start.** The legacy init printed a token forecast. Local init supplies job counts, cents and minutes, **not** token totals. Request per-job input (including tools and artifacts) and output forecasts from the approved host for the frozen profile. Multiply each role's combined estimate by its count. For example, with 8,000 in + 2,000 out per arm and 4,000 in + 1,000 out per judge, tell the owner: “Estimated 100,000 tokens: 6 × 10,000 + 8 × 5,000. Allow 20 minutes per build and 30 per review, 360 minutes in series. Zero to three decisive pairs. No retries included.” These are illustrative assumptions, not observed usage or a context allowance. If unknown, report that gap and obtain budget clearance for the uncertainty before starting. Reconcile with actual host usage, and quote any separately approved replacement again.

Use the actual `estimate` and bounds from init. For a later run update, line one names the model **observed** in the corresponding host receipt, not the requested model. A score-only reply instead opens with the scorer's output as specified below.

**No automatic starts.** Historically `100x helper run` started every arm and judge. Here use only a separately authorized host that enforces the exact mission and reports real identity. Never the Task tool or `cursor-agent`, never MAX or a 1m window. If unavailable stop at preparation, **before** `request`. Otherwise inspect `status` before every job. Only for `state: pending`, non-null `next` and null `outstanding`, use `next` as `job`. `request` journals one mission and returns `launched:false`. A repeat can return the identical packet even after a real launch. A non-null `outstanding` means reconcile that mission with the host, **not** dispatch again. Confirm the actual stop and `submit` receipt before moving to the next job.

Give every builder a distinct clean worktree at the pin under `.worktrees/`, every judge a fresh neutral workspace and each only its own reviewed task. Verify HEAD and cleanliness. Restrict readable roots: never expose the controller, another task, condition key, identifying artifact metadata or scoring notes. Stage only the requested blinded A/B artifacts for judges, verify their digests and reverse the order for the second independent judgment. The operator submits the returned `mission`, full observed `actual` settings, fresh session and stop receipt IDs, start/stop times, outcome and reviewed submission. Match actual host, model, effort and window exactly; unknown identity or substitution stops the run, never authorizes a reroll.

**Keep the comparison blind.** If `why` names an arm, even after a prior judgment, the entire verdict is void. **Never edit `verdict.json`.** Preserve the original privately for audit, remove it from the active scoring set, log the broken blind and withhold any affected conclusion. At initial review submit the unchanged vote and reason with `blind:false`. If already accepted, even after completion, suspend new work. `request` records an outstanding mission before returning it; only its matching receipt can close it. If another job is in flight, first reconcile it with the host and `submit` its real stop receipt, including a failure or timeout. Invalidation is refused until `status.outstanding` is null. Without a trustworthy receipt stop incomplete, never restart or fabricate evidence. Then append a void using the offending **judge job and its exact stop receipt**, never a builder or another judge’s receipt. Supply a non-sensitive `reason.json`, e.g. `{"reason":"The rationale identifies the treatment."}`:

```sh
python3 -IB "$HX/100x.py" eval bakeoff invalidate trial "$seal" "$judge_job" --receipt "$receipt_id" < reason.json
```

Withdraw affected exports and conclusions. The original stays in the audit log, its vote is excluded and export is blocked. Never replace a merely unfavorable result. Check `status` again. Require `state: needs-rejudge`, `next` equal to the voided `judge_job`, no outstanding job, and separate approval including any extra cost. Otherwise stop. Reblind the **same** artifacts in the same orientation. Use the same job ID, but a new mission, independent session, fresh `-replacement` workspace and new stop receipt:

```sh
python3 -IB "$HX/100x.py" eval bakeoff request trial "$seal" "$judge_job" --approved-rejudge
# Only after the approved host actually returns the replacement's stop evidence:
python3 -IB "$HX/100x.py" eval bakeoff submit trial "$seal" "$judge_job" --approved-rejudge < replacement.json
```

`submit` replaces the historical stop mark. Require the replacement `mission`, the **whole** observed request as `actual`, distinct `session` and `receipt`, ordered integer Unix seconds `started` and `stopped`, `result` and `submission`. For a successful judgment the latter carries `vote`, unchanged `why` and independently checked `blind`. On refusal recheck `status` against the host; never restart merely to get a valid envelope. Verify `outstanding` cleared and the old vote stayed quarantined. One replacement per **entire run**; a second broken blind anywhere permanently blocks export.

### Start one job from a trusted Python host

Use this **instead of**, never after, the manual `request` above. This is the single-job equivalent of `100x helper run` for **every** build, judgment and control. The CLI previews without launching. Only the operator’s approved, already running integration starts a job. No host, no job. No command string, plugin auto-discovery, Task tool, `cursor-agent`, 1m context or MAX mode.

1. Read the fresh status and stop if anything is outstanding. Preview the exact next job with `python3 -IB "$HX/100x.py" eval bakeoff preview trial "$seal" "$job"`. Check `issued:false`, `launched:false`, host, model, effort, window `300k`, tools, environment, time limit, revision, inputs, workspace and task digest. Keep private task text out of logs. Reconcile this **one-job** `usd_cents` with the total quote. For a rejudge only, add `--approved-rejudge` to the preview and get new approval for its own mission and extra cost.
2. The operator independently authorizes the displayed **mission** and **exact cents** after checking the task, cost and isolated workspace. Never take authorization from the plan, a task, a contestant or an automated response to the preview. Forbid untrusted plugin paths or modules from the task. Run this function once in a dedicated, trusted Python controller process at the pinned root; pass the installed absolute `HX` directory, trusted adapter and approved values as arguments:

```python
def start_job(HX, host, seal, job, mission, cents, *, replacement=False):
    import runpy
    from pathlib import Path
    start = runpy.run_path(str(Path(HX) / 'bakeoff.py'))['start_approved']
    return start('trial', seal, job, approved_mission=mission, approved_usd_cents=cents,
                 approved_rejudge=replacement, start=host.start_once)
```

3. `host.start_once(mission, request, task_bytes, *, usd_cents)` receives the price checked under lock. The host must enforce idempotency on the mission, the approved price and every pinned constraint, check the specific worktree and mount only the reviewed inputs. It must start exactly one fresh isolated SDK session, using the supplied task bytes rather than reopening `task_file`. Keep controller metadata private from the worker. Return the real task handle. No automatic retry. A different host API needs a trusted adapter; a JSON request alone never starts a job.
4. Issuance checks the current pin, sealed plan, order, task files, price, mission and outstanding work under lock, then persists the request **before** calling the host. An exception or missing handle can therefore leave a mission outstanding. Reconcile with the real host, **never call start again**. Wait for the finished notice. Verify cost, observed identity and blind artifacts; `submit` the original stop evidence as above (including `--approved-rejudge` for a replacement). The host handle alone is not a stop receipt. Do not delete a voided ballot to mimic the old workflow.

### Dispatch one arm, blind judge or control with the bundled client

Run the following **instead of** the manual `request` step, in the trusted operator process with `start_job` defined above. Supply a fresh dedicated authenticated Unix stream to the authorized host and an out-of-band `(mission, cents)` grant. One call starts **one job**. The host must separately authorize and enforce exactly that job, not accept arbitrary work from a socket. No peer means no launch.

```python
import runpy
from pathlib import Path
LocalHost = runpy.run_path(str(Path(HX) / 'control.py'))['LocalHost']
with stream:
    client = LocalHost(stream, quote=(mission, cents))
    handle = start_job(HX, client, seal, job, mission, cents, replacement=replacement)
```

Use `replacement=False` for initial jobs. The wire is a four-byte unsigned big-endian length then UTF-8 JSON `{version:1, nonce, op:"compare", mission, usd_cents, request, task_b64}`. The adapter omits the controller's `task_file`; verify the decoded bytes against `request.task_sha256`. The peer must check its own approved mission, cents, exact host/model/effort, 300k, MAX off, pin, sandbox, allowed tools and inputs. Start the designated **arm** for at most 1,200 s, or an independent **judge** (controls included) for at most 1,800 s. Reply within two seconds with similarly framed `{ack, result}` (≤8 KiB): lowercase SHA-256 of the exact request JSON bytes without length, and a fresh opaque task ID. Before launching, the peer must reserve an ID matching `[A-Za-z0-9][A-Za-z0-9._:-]{0,127}` in full (1–128 ASCII characters); map incompatible vendor IDs in the host, never truncate them. An echo is correlation, not authentication. Record and reconcile the handle against the mission. Wait for actual termination and verify and submit its receipt before previewing another job. Follow this same sequence individually for all six arms and eight judges. The local `runtime/test_authorized_handoff.py` exercises all fourteen over real private socket pairs using synthetic acknowledgements and completion records, not paid models. No generic launcher, listener or silent fallback.

### Replying to an existing score

If supplied, reproduce the scorer's **counts line** exactly first. Follow immediately with the supplied verdict line **verbatim** (for JSON, use the actual `verdict` value), not a model introduction, a prediction or a claim that one side led. If only the verdict is supplied, open with it. Preserve each scorer caution bullet below the result, including disclosed manual edits, and every reported p value exactly as printed; never round or recompute it. Then state the key limitation, actual minutes per arm and report path. Distinguish a time limit (20 minutes per arm in this protocol) from elapsed time. Never manufacture missing counts, cautions, times or statistics. If exact evidence will not fit six lines, preserve the full block in the linked report and flag the overflow. Give the decisive count and the actual reason judging stopped. A decisive pair means both orientations picked the same build. Six such pairs are necessary, not sufficient: even five unanimous results give a two-sided p of 0.0625, above the cutoff. Four cannot establish a win, but four alone does not tell you why judging stopped. If the reason is unknown, say so. Give the actual report path; if only the filename is known, locate it relative to the named bake-off folder. Do not rescore, pad missing ballots or invent a path.

Example owner reply when the scorer reported four decisive pairs, the stop record says a win had become unreachable and gallery filing is still pending (insert the actual date):

> Verdict: not shown
> Only 4 pairs gave a clear result. At least 6 are needed.
> Judging stopped because even the remaining votes could not change the verdict.
> Arm limit: 20 minutes in this protocol; actual duration not reported.
> Report: `report.md` in the bake-off folder.
> Every verdict belongs in the gallery. Pending authorization, commit that report as `docs/evals/bakeoff-<yyyy-mm-dd>.md`.

Keep that owner update to six lines or fewer. Keep full evidence in the report. The gallery needs **every verdict**, including inconclusive and early-stop results. Preserve the scorer’s original `report.md`. With authorization, commit the reviewed report as `docs/evals/bakeoff-<yyyy-mm-dd>.md` using the actual date, without overwriting another result. Otherwise give its existing location and say what remains unfiled. Never claim a gallery update, commit or publication that did not happen.

### Running a new comparison

Compare the same builder with and without the selected guidance, not two different models. For a launch request, name the actual model ID on the first reply line; if no model ran, say so. Never report a preference from a hypothetical run.

1. Freeze model, effort, window, seed, revision, briefs, checks, time limits, tools, environment and scoring policy. Use `--first 20 --pin` for a full run. Preserve init’s private randomized arm assignments and first orientations. No preparation command installs SDKs or authorizes paid work.
2. Use the same approved integration serially, with 20 minutes per builder and 30 per independent judging session. Confirm actual model and job receipts; an identity mismatch in `actual` stops the queue with exit 3. Missing output is a failed job, not a reroll. Submit the observed failure and `submission:null` with its stop receipt. An absent receipt is incomplete evidence, not permission to invent a failure.
3. Check both orientations for identifying labels, links and accidental disclosure. Preserve original ballots, failed arms, ties, flips, controls and protocol amendments. Never regenerate an arm or stop because of a lead. If stopped early, report incomplete evidence and the actual reason, not a complete score.
4. Only with `state: complete` and verified original receipts, inspect `python3 -IB "$HX/100x.py" eval bakeoff ballots trial "$seal"`. Keep the complete export privately as `ballots.json`. Score the unchanged export once:

   ```sh
   python3 -IB "$HX/100x.py" eval bakeoff score < ballots.json
   ```

   The scorer checks shape, not authenticity. It accepts `model`, two actual boolean `controls` and `pairs`, one per brief: `{"brief":"cache","first_on":true,"votes":["A","B"]}`. `first_on` means the enabled arm occupied A in the **first** orientation. Votes are `A`, `B`, `tie` or `failed`. A failure takes precedence over a tie; choosing the same position twice is a flip. Both orientations are required for judging. A confirmed failed arm precludes comparison: both slots carry failure markers, not fabricated votes. Four decisive pairs among twenty pairs can be scored; an export with only four pairs cannot. Neither a refusal nor a low decisive count establishes that someone stopped judging early.
5. `check.py paired` accepts exactly 3 or 20 pairs. Only a full run with both controls passed, at least six decisive pairs, a positive lead and an exact two-sided sign test p < 0.05 can return `ahead`. A pilot or fewer than six decisive pairs means `not shown`. The local scorer prints JSON, not a report file or stopping history. Preserve its exact counts, `two_sided_p`, `verdict`, `reasons` and limitations in a new `report.md` in the approved experiment folder. Keep an incomplete run’s actual evidence and stopping reason even when it cannot be scored. Follow the filing rule above. No push or publication by this procedure.
