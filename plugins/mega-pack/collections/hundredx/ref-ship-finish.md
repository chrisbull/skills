<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Ship and finish the run

## Ship and finish the run

### Ship

Done when a preview URL is tested quickly, or a reason for none is recorded. Production only if the brief says "deploy to production" in words.

- **When:** `deploy.preview` is `auto`: deploy when the project has a deploy file. `ask` or `off` skips and logs why. Only the global `deploy.previewCommand` overrides.
- **How:** preview mode, never production: `vercel` and `netlify deploy` without `--prod`; `wrangler pages deploy` to a non-production branch; `firebase hosting:channel:deploy`. Use the existing login; if sign-in is asked, log "no preview, not signed in to <platform>" and move on. Never create accounts or paste tokens.
- **Test:** `100x shots <preview url> --label ship --matrix phone`; a preview that does not render is a finding.
- **Record:** `100x run set ship '{"preview":"<url>","note":""}'`, or with none `100x run set ship '{"note":"<why>"}'`.
- **Production:** preview first, then the production command, tested; record both URLs under `ship`; log a `ship` row naming the brief's sentence.
- **Never** push to a remote, open a pull request, change DNS, or deploy a project with secrets in the repo. Tell the owner.

### Finish

Done when `100x finish` succeeds. It refuses unproven runs: fix the cause it names, never the check.

**Checks:**

- **Hero:** an 8-bit PNG of at least 200 by 200 pixels, inside the project, from `100x shots`, not one flat color. Other formats are refused. No-screen projects shoot real output.
- **Matrix:** latest `100x shots` run, started after this run, signed by `100x shots`, covering what `url` opens (file, page or `run.json` address). Hand-typed matrices and others' sites don't count. No screen: `100x run set matrixSkipped "<reason>"`.
- **Verdict:** `ship` needs a final matrix with 0 broken and no failing must-not-break check; else `fine`.
- **Must-not-break:** each check (one or two) has `.100x/must-not-break/<kind>.txt` with numbers in its summary matching its status. `screen-sizes` uses its signed all-rotate run and needs no file; typed words never count.
- **Passes:** `polishPasses` is at most the passes on disk (`shots/pass-N`, `loops/pass-N`), reaching `polish.passes` (`polish.dudPasses` after needs work; none for a mockup) unless 80 percent of the clock went to wrap-up. Fewer by owner request: `100x config set polish.passes <n> --local`. With `polish.judge`, each pass needs its judge and answers.
- **Asks:** `- [x] text (evidence: where to look)` or `- [~] text (dropped: reason)`; "where to look" names a commit, file, command or number.
- **Review:** a reviewed run has a `review` log row; each finding's triage reason is checkable.
- **Mockup:** `MOCKUP.md` in the project folder, no polish passes, and `100x clock set +15m` in its first minutes.
- **Length:** `title` 70 characters, `pitch` and `moment` 240, `verdictWhy` 320, `tryFirst` step 200, must-not-break summary 400.

**Steps:**

1. **Final proof.** `100x shots <url> --label final --matrix all` with `--steps` for key states. Zero broken. Fix weak lines or log why. Close each `project.md` ask with evidence or reason.
2. **Record facts** with `100x run` only:
   - `100x run set` for `title`, `pitch`, `moment`, `url`, `runCmd`, `hero`, `polishPasses`, `ship`; `100x run push` for `tryFirst` and `nextAsks`. Check `features`, `mustNotBreak` and `review` with `100x run show`.
   - `verdict` is the core stage's word; change it only with a reason in `verdictWhy`.
   - `runCmd`: the project's start command, typed in the folder. No `100x`, no port of yours, no missing script or file. Leave `url` out for a command line tool.
   - `hero`: the screenshot selling the moment. `tryFirst`: two to four steps to the moment.
   - `lineup`: 100 characters or less, your words, real names; percent split only if known; never copy a guide. Leave out mode and light. Green light needs a ship verdict, a judge and no failed check. `run set lineup` refuses line breaks, light words and whole lines. No lineup: `--check` warns.
   - `review`: `100x run set review '{"status":"reviewed","model":"<model id>"}'`, or `'{"status":"unreviewed","note":"<reason>"}'`. Leave reviewed counts out.
   - Mockup: `100x run set mode mockup` (UNREVIEWED, no judge attempt). Solo: `100x run set mode solo`, no other mode; finish checks `.100x/solo` (`100x solo check`), suspicions in every round and loop file, and that no helper or judge started; it marks a self-review; `review.model` is this chat's model.
3. **Close.**
   1. Stop your dev servers.
   2. Run `100x finish --check`; fix what it names. It also flags stock phrases; rewrite them with the `100x run set` command it prints. A phrase is a warning, not a refusal.
   3. Commit, then tag `100x/finish` (re-tag with `git tag -f` after changes).
   4. Run `100x finish`: it writes `.100x/REPORT.html`, `.100x/REPORT.md` and `.100x/finished.json` (last). A stopped finish leaves the run open; if `100x status` lists the report, run `100x finish` again.
   5. Disarm the watchdog if armed: section "Watchdog: the scheduled tick".
   6. Run `100x log done "<verdict> and <n> decisions" "run closed" "<finish output line>" done` as the last row.
   7. Send the finish output unchanged as your final message, your own notes above it; add nothing after it, and stop. Keep a `Look first.` line right after the verdict. The last line is the closing line, `<mode>: <how staffed>; <lineup>. <light>`. Do not ask what is next.

### After the run is closed

The run is closed when `100x status` says FINISHED. Later app messages are not the owner's: do not reopen the run or resend the final message, except below. Answer owner messages; a new ask is new work.

- **Reply interrupted, owner may not have seen it:** send `100x finish --show` output once. Never run `100x finish` again or rebuild the message yourself.
- **Other messages and later asks:** one plain line: what arrived, that it changes nothing, and the closing commit. No closing line, list or new work. Exception: a late result contradicting the run: say so, name the check, and point to "Report, check status and resume a run".
- **Still asking:** the same one line each time; say once it asks after a closed run; leave its settings to the owner.
