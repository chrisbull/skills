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

Keep init’s `seal` privately outside the controller. Take each `job` from `next`, one at a time. The pilot freezes exactly the first three briefs, six random arm jobs, six blind judging jobs and two control sessions. Init checks the quote for all fourteen. No helper starts here. **Historical Cursor protocol:** every arm and every judge started through `100x helper run --model <exact-id> --effort <level> --context 300k --task-file <private-file> --cwd <folder>` via the SDK, never the Task tool or `cursor-agent`, never MAX or a 1m window. This is not a bundled launcher. Today require a separately authorized identity-reporting host that enforces the exact per-job request or stop at preparation.

Give every builder a distinct clean worktree at the pin under `.worktrees/`, every judge a fresh neutral workspace and each only its own reviewed task. Verify HEAD and cleanliness. Restrict readable roots: never expose the controller, another task, condition key, identifying artifact metadata or scoring notes. Stage only the requested blinded A/B artifacts for judges, verify their digests and reverse the order for the second independent judgment. The operator submits the returned `mission`, full observed `actual` settings, fresh session and stop receipt IDs, start/stop times, outcome and reviewed submission. Match actual host, model, effort and window exactly; unknown identity or substitution stops the run, never authorizes a reroll.

**Keep the comparison blind.** If `why` names an arm, even after a prior judgment, the entire verdict is void. **Never edit `verdict.json`.** Preserve the original privately for audit, remove it from the active scoring set, log the broken blind and withhold any affected conclusion. At initial review submit the unchanged vote and reason with `blind:false`. If already accepted, even after completion, suspend new work. `request` records an outstanding mission before returning it; only its matching receipt can close it. If another job is in flight, first reconcile it with the host and `submit` its real stop receipt, including a failure or timeout. Invalidation is refused until `status.outstanding` is null. Without a trustworthy receipt stop incomplete, never restart or fabricate evidence. Then append a void using the offending **judge job and its exact stop receipt**, never a builder or another judge’s receipt. Supply a non-sensitive `reason.json`, e.g. `{"reason":"The rationale identifies the treatment."}`:

```sh
python3 -IB "$HX/100x.py" eval bakeoff invalidate trial "$seal" "$judge_job" --receipt "$receipt_id" < reason.json
```

Withdraw affected exports and conclusions. The original stays in the audit log, its vote is excluded and export is blocked. Only if the frozen protocol permits it, reblind the same artifacts and have a fresh independent helper judge that pair again with separate approval. In `needs-rejudge`, append `--approved-rejudge` to both local `request` and `submit` (before stdin redirection). The new mission requires a distinct, freshly provisioned workspace, never the compromised directory; record the new session, start, stop and receipt. Never count the old vote or replace a merely unfavorable result. Historically the fresh judge’s final stop was `100x eval bakeoff mark <dir> judge/<folder name> stop --receipt <that receipt>`. That is historical syntax only; local `submit` checks the full envelope instead. One replacement per **entire run**; a second broken blind anywhere permanently blocks export.

### Replying to an existing score

Lead with the supplied verdict line **verbatim** (for JSON, use the actual `verdict` value), not a model introduction, a prediction or a claim that one side led. Give the decisive count and the actual reason judging stopped. A decisive pair means both orientations picked the same build. Six such pairs are necessary, not sufficient: even five unanimous results give a two-sided p of 0.0625, above the cutoff. Four cannot establish a win, but four alone does not tell you why judging stopped. If the reason is unknown, say so. Give the actual report path; if only the filename is known, locate it relative to the named bake-off folder. Do not rescore, pad missing ballots or invent a path.

Example owner reply when the scorer reported four decisive pairs and stopped because the win condition had become unreachable:

> Verdict: not shown
> Only 4 pairs gave a clear result. At least 6 are needed.
> Judging stopped because even the remaining votes could not change the verdict.
> Report: `report.md` in the bake-off folder.

Keep that owner update to six lines or fewer. Keep full evidence in the report. The gallery needs **every verdict**, including inconclusive and early-stop results. Preserve the scorer’s original `report.md`. With authorization, commit the reviewed report as `docs/evals/bakeoff-<yyyy-mm-dd>.md` using the actual date, without overwriting another result. Otherwise give its existing location and say what remains unfiled. Never claim a gallery update, commit or publication that did not happen.

### Running a new comparison

Compare the same builder with and without the selected guidance, not two different models. For a launch request, name the actual model ID on the first reply line; if no model ran, say so. Never report a preference from a hypothetical run.

1. Freeze model, effort, window, seed, revision, briefs, checks, time limits, tools, environment and scoring policy. Use `--first 20 --pin` for a full run. Preserve init’s private randomized arm assignments and first orientations. No preparation command installs SDKs or authorizes paid work.
2. Use the same approved integration serially, with 20 minutes per builder and 30 per independent judging session. Confirm actual model and job receipts; an identity mismatch in `actual` stops the queue with exit 3. Missing output is a failed job, not a reroll. Submit the observed failure and `submission:null` with its stop receipt. An absent receipt is incomplete evidence, not permission to invent a failure.
3. Check both orientations for identifying labels, links and accidental disclosure. Preserve original ballots, failed arms, ties, flips, controls and protocol amendments. Never regenerate an arm or stop because of a lead. If stopped early, report incomplete evidence and the actual reason, not a complete score.
4. After verifying original receipts, inspect `python3 -IB "$HX/100x.py" eval bakeoff ballots trial "$seal"`. Keep the complete export privately as `ballots.json`. Score once with `python3 -IB "$HX/100x.py" eval bakeoff score < ballots.json`, equivalent to `python3 -IB "$HX/check.py" paired < ballots.json`. It accepts `model`, two actual boolean `controls` and `pairs`, one per brief: `{"brief":"cache","first_on":true,"votes":["A","B"]}`. `first_on` means the enabled arm occupied A in the **first** orientation. Votes are `A`, `B`, `tie` or `failed`. A failure takes precedence over a tie; choosing the same position twice is a flip. Both orientations are required for judging. A confirmed failed arm precludes comparison: both slots carry failure markers, not fabricated votes. The scorer checks shape, not authenticity.
5. `check.py paired` accepts exactly 3 or 20 pairs. Only a full run with both controls passed, at least six decisive pairs, a positive lead and an exact two-sided sign test p < 0.05 can return `ahead`. A pilot or fewer than six decisive pairs means `not shown`. The local scorer prints JSON, not a report file or stopping history. Preserve its exact counts, `two_sided_p`, `verdict`, `reasons` and limitations in a new `report.md` in the approved experiment folder. Keep an incomplete run’s actual evidence and stopping reason even when it cannot be scored. Follow the filing rule above. No push or publication by this procedure.
