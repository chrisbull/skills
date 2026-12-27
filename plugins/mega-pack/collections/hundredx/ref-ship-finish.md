<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Ship and finish the run

## Ship

The original preview policy defaults to `deploy.preview=auto`: a deploy file makes an authorized preview eligible. Configuration is not consent. Check the project target and permission first, never infer production approval and record a skip if authorization is missing.

Done when `100x finish` succeeds. It refuses unproven runs: fix the cause it names, never the check.

Done when a preview URL is tested quickly, or a reason for none is recorded. Production only if the brief says "deploy to production" in words.

- **When:** `deploy.preview` decides: `auto` deploys when the project has a deploy file; `ask` or `off` skips and logs why. Only the global `deploy.previewCommand` overrides it.
- **How:** preview mode, never production: `vercel` and `netlify deploy` without `--prod`; `wrangler pages deploy` to a non-production branch; `firebase hosting:channel:deploy`. Use the existing login. If sign-in is asked, log "no preview, not signed in to <platform>" and move on. Never create accounts or paste tokens.
- **Test:** `100x shots <preview url> --label ship --matrix phone`. A preview that does not render is a finding.
- **Record:** `100x run set ship '{"preview":"<url>","note":""}'`, or `'{"note":"<why>"}'` with none.
- **Production:** preview first, then the production command, both tested. Record both URLs under `ship` and log a `ship` row naming the brief's sentence.
- **Never** push to a remote, open a pull request, change DNS, or deploy a project with secrets in it. Tell the owner.

## Finish and close the run

**Checks:**

- **Hero:** an 8-bit PNG from `100x shots` (the only kind that can be checked for a blank page), at least 200 by 200 pixels, inside the project, not one flat color. Other formats are refused. A blank hero usually means the page was not up when shot. No-screen projects shoot their real output.
- **Matrix:** the latest `100x shots` run, started after this run began and signed by `100x shots`, covering what `url` opens: a file in the project, a page on this machine, or the address `run.json` names. Screens of a file never back a served `url`, or the reverse. Hand-typed matrices and others' sites do not count. No screen: `100x run set matrixSkipped "<reason>"`.
- **Verdict:** `ship` needs a final matrix with 0 broken and no failing must-not-break check; otherwise `fine`.
- **Must-not-break:** each check (one or two) has `.100x/must-not-break/<kind>.txt`, a summary with numbers, and no contradiction between its status and that output. `screen-sizes` rests on its all-rotate screen run, which `100x shots` signs; it needs no file, and typed words never count.
- **Passes:** `polishPasses` is no more than the passes on disk (`shots/pass-N`, `loops/pass-N`). Those reach `polish.passes` (`polish.dudPasses` after a needs-work run; none for a mockup), unless 80 percent of the clock went to wrap-up. Fewer only when the owner asked: `100x config set polish.passes <n> --local`. With `polish.judge` on, each pass also needs its judge and answers.
- **Asks:** each is `- [x] text (evidence: where to look)` or `- [~] text (dropped: reason)`. "Where to look" names a commit, a file, a command in backticks or a number.
- **Review:** a reviewed run has a `review` log row (the judge writes it in stage 6), and each finding has a checkable triage reason.
- **Mockup:** `MOCKUP.md` in the project folder, no polish passes, and `100x clock set +15m` in its first minutes.
- **Length:** facts the owner reads in ten seconds: `title` 70 characters, `pitch` and `moment` 240, `verdictWhy` 320, one `tryFirst` step 200, one must-not-break summary 400. The refusal names the fact and the length.

**Steps:**

1. **Final proof.** `100x shots <url> --label final --matrix all`, with `--steps` for the key states. Zero broken. Fix weak lines or log why they stay. Close each `project.md` ask with its evidence or reason.
2. **Record facts** with `100x run` only, never by editing the file:
   - `100x run set` for `title`, `pitch`, `verdict`, `verdictWhy`, `moment`, `url`, `runCmd`, `hero`, `polishPasses`, `lineup` and `ship`; `100x run push` for `tryFirst` and `nextAsks`. Stages 3, 5 and 6 set `features`, `mustNotBreak` and `review`; check them with `100x run show`.
   - `verdict` is the core stage's word after polish. Change it only with a reason in `verdictWhy`: one or two plain sentences on what you saw and why it earns the word. Scores, file names and frame counts go in the report.
   - `runCmd` is the project's own start command, typed in the folder (`npm start`). Never `100x` in it, and no port of yours: the report sets the port from `url`. `100x finish` refuses a command that runs `100x`, or names a package script or file the folder lacks. `url` is the address it opens by default; leave it out for a command line tool.
   - `hero`: the screenshot that sells the moment, usually a phone portrait of the signature moment, picked from the final shots. `tryFirst`: two to four steps that reach the moment fast, for someone who has never seen it.
   - `lineup`: who worked, in your own words, on one line of 100 characters at most, with real names (`<model> builds, <model> judges`). Add a percent split only when known; never copy a guide. Leave out the mode and the light: `100x finish` writes both, and a ship verdict earns a green light only when a judge looked and no check failed. With no lineup, the line names only the judge and helper models recorded, since 100x cannot see which model this chat runs on. `run set lineup` refuses line breaks, light words and whole lines.
   - `review`: `100x run set review '{"status":"reviewed","model":"<model id>"}'`, or `'{"status":"unreviewed","note":"<reason>"}'`. Leave reviewed counts out; they come from the triage files.
   - Mockup: `100x run set mode mockup`. Finish then accepts UNREVIEWED with no judge attempt and no must-not-break check. Solo: `100x run set mode solo`, and no other mode. Finish then checks `.100x/solo` (`100x solo check` runs the same check), the suspicions in every round and loop file, and that no helper or judge command started. It marks a self-review, with `review.model` set to this chat's model.
3. **Close.**
   1. Stop every dev server you started.
   2. `100x finish --check`; fix what it names. It also names stock phrases in the pitch, moment, verdict reason, steps and asks: rewrite them with the `100x run set` command it prints. A phrase is a warning, not a refusal.
   3. Commit, then tag `100x/finish` on that commit. After a later change, commit and run `git tag -f 100x/finish`.
   4. `100x finish` copies the hero, writes `.100x/REPORT.html` and `.100x/REPORT.md`, and writes `.100x/finished.json` last. If it stops partway, the run stays open; if `100x status` lists the report, run it again.
   5. Disarm the watchdog if you armed one (`references/watchdog.md`).
   6. `100x log done "<verdict> and <n> decisions" "run closed" "<finish output line>" done`, as the last row.
   7. Send the finish output as your final message. Your own notes, such as the UNREVIEWED reason, go above it. A `Look first.` line stays right after the verdict if present (a failed check, a broken screen size, no judge, or a judge who said not ready to ship). The last line is `<mode>: <how staffed>; <lineup>. <light>`. Send it as it is, add nothing after it, and stop. Do not ask what is next.

### After the run is closed

The run is closed when `100x status` says FINISHED. Messages from the app or a late job are not the owner's, so do not reopen the run or resend the final message, except below. The owner's own messages get answers, such as how to run the project; a new ask is new work.

- **Reply interrupted, owner may not have seen it:** run `100x finish --show` and send its output once. It builds the message from the run as saved now and writes nothing. Never run `100x finish` again, and never rebuild the message yourself.
- **Any other app or late-job message, and each further app ask:** one plain line: what arrived, that it changes nothing, and the closing commit. No closing line, list or new work, and no look into the app's logs or settings. Exception: a late result that contradicts the run, such as a check that now fails. Say so in one line, name the check, and point to `100x-continue`.
- **The app keeps asking:** the same one line each time. Say once that it asks again after a closed run, and leave its settings to the owner.
