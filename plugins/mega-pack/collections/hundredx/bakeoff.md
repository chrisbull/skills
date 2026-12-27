<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Test the 100x skill with a bake-off

## Bake-off: test whether the skill beats no skill

**Three-brief pilot, local preparation.** The old `--first 3 --pin` meant exactly three frozen briefs at one verified revision. Before any worker starts, report the actual initialization estimate if one exists; otherwise say cost unknown and require an approved budget. Do not guess the model or spend. For each of the six arms use a separate clean worktree under the repo’s ignored `.worktrees/` and a private task file outside the arm, inaccessible to the other participants. A folder alone is not isolation: the host must restrict each worker’s readable roots. With an approved clean repo, fixed `$revision` and unique preassigned arm ID such as `b01-left`:

```sh
git worktree add --detach .worktrees/b01-left "$revision"
git -C .worktrees/b01-left rev-parse HEAD
git -C .worktrees/b01-left status --porcelain
```

Require the exact pin and no changes. Supply the host’s authorized isolated task launcher with this cwd, that arm’s reviewed task file, the frozen model, effort, context, tools and deadline. Repeat for each distinct arm, randomizing which gets the treatment. Never reveal the opposite task file, other output, condition key or scoring notes. Verify the actual receipt before accepting a result. If task isolation or startup is unavailable, stop at preparation. The local scoring command starts nothing; a three-brief pilot cannot declare a winner.

**Keep the comparison blind.** Before launching, name the actual model on line one (or say it has not run). For a pilot freeze the first three eligible briefs, the checks, context and model. Report the estimate and require budget authority before either arm starts. Use a fresh independent judge for each pair. A reason that identifies an arm invalidates the ballot. Quarantine the invalid verdict, record the reason, reblind and obtain a fresh independent judgment with its own stop receipt. Preserve the invalidation, never count the old vote. Even a unanimous four decisive pairs cannot support “ahead”: the two-sided exact sign test needs at least six decisive pairs even for a perfect sweep. On an early stop preserve every verdict in the report and, if approved, commit it as `docs/evals/bakeoff-YYYY-MM-DD.md` with limitations. Never turn a pilot into a winner claim.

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

1. Freeze the model, effort, window, seed, pinned revision, briefs, time limits, tools, environment and scoring policy. Tell the owner the expected duration and cost before any launch. Use three briefs for a pilot, twenty for a full run. The historical pilot notation was `100x eval bakeoff init <dir> --first 3 --pin`; this plugin instead takes reviewed ballots on stdin. It does not launch helpers, install SDKs or authorize paid work.
2. For an authorized comparison require one approved, identity-reporting host integration for both arms and independent judges, run serially. Never swap in a generic task launcher, use a MAX or 1m window, or infer model identity from a preference. Require actual model and job receipts; stop on substitution (historical exit 3) or unknown identity. Allow 20 minutes per arm and 30 per judging session within the owner’s budget. Keep neutral, independent directories. Missing output means a failed arm, not a reroll.
3. Randomize the first orientation and seal its key privately before judging. Inspect for identifying labels, links and accidental disclosure. Present the same pair twice, A/B then B/A, to separate fresh judges without the key. Include two known controls. Preserve original ballots, failed arms, ties, flips and protocol amendments. If a verdict or its rationale identifies an arm, void it even when the score looks plausible. Never edit the verdict. Record the offending receipt privately, quarantine it outside the scoring set and log the broken blind. Withhold a conclusion unless the predeclared protocol allows a fresh independent judge to reassess the same anonymized artifacts under the original controls. In that case record the replacement host handle, folder, start and stop and receipt, keep the invalid original for audit and count only the valid result. Do not regenerate either arm or reroll an unfavorable vote. Do not stop because of a lead. If stopped early, report incomplete evidence, not a complete score.
4. After checking the original receipts score once with `python3 -IB "$HX/100x.py" eval bakeoff score < ballots.json` (HX is the absolute bundled toolkit/hundredx directory). This invokes the same scorer as `python3 -IB "$HX/check.py" paired < ballots.json`. Supply `model`, two actual boolean `controls` and `pairs`, one per brief. Each row looks like `{"brief":"cache","first_on":true,"votes":["A","B"]}`. `first_on` means the enabled arm occupied A in the **first** orientation. Votes are `A`, `B`, `tie` or `failed`. A failure takes precedence over a tie; choosing the same position twice is a flip. Both physical orientations are required. The scorer validates ballot shape, not the authenticity of any receipt, key or control.
5. `check.py paired` accepts exactly 3 or 20 pairs. Only a full run with both controls passed, at least six decisive pairs, a positive lead and an exact two-sided sign test p < 0.05 can return `ahead`. A pilot or fewer than six decisive pairs means `not shown`. The local scorer prints JSON, not a report file or stopping history. Preserve its exact counts, `two_sided_p`, `verdict`, `reasons` and limitations in a new `report.md` in the approved experiment folder. Keep an incomplete run’s actual evidence and stopping reason even when it cannot be scored. Follow the filing rule above. No push or publication by this procedure.
