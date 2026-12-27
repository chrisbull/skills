# Exploring for defects

These sections find and grade problems. Repair needs its own request and starts in `gstack:qa`. Use an isolated target and invented data. Report-only work writes nothing in the repository. Use the host's own browser tool for pages; with none, list browser coverage as missing.

## Explore a change with charters and a budget

Exploratory testing looks for failures nobody wrote down. Give it a limit, or it never ends.

1. **Write one charter per risk:** the promise being tested, where to enter, what could go wrong, how the data stays isolated, and when to stop; each charter ends with its stop condition, for example 'stop after the first confirmed redemption error'. Take promises from the plan, the docs and the changed code.
2. **Set the budget first.** Without one from the user, use about 15 minutes for a full pass or 5 for a quick one. State it. Do not extend it because the last probe was interesting.
3. **Prove the normal path first.** Make one successful transaction on isolated data. Record the request, visible outcome and persistent change together (for a coupon: the discount and a single stored redemption). If that evidence is missing, stop and report the gap rather than testing misuse. Reset fixtures between independent probes, not between a use and its attempted reuse.
4. **Run one probe at a time.** Before each, write what you just saw, what you now suspect and the exact next action. Change one thing, so a failure has one explanation.
5. **Repeat a failure from the same starting state**, then remove steps until it stops failing. The shortest version that still fails is the reproduction.

Check the time left before each probe and stop when it runs out; charters not reached become gaps. Keep each probe's exit code, standard output and error output as separate records, so a failure can be traced to the step that caused it.

Example: a coupon works once. Suspect the check runs before the save. Send two applications together, then count stored redemptions, not success messages.

Finish with charters completed, charters cut by the budget, confirmed failures, and failures seen once. A probe that was refused, timed out or never ran is a gap, not a pass. After any code change, rerun the probes that relied on it.

## Probe an API, CLI or job against its contracts

For software without a screen, list what it promises and test each promise with the project's own commands. Do not build a new harness.

| Promise | What proves it |
| --- | --- |
| Success | The final effect, such as a stored row or a sent message, not only the reply |
| Bad input | One request per documented rule, breaking only that rule: the right error, nothing changed |
| Access | Allowed user, no user, wrong owner and wrong role; each refusal leaves no trace in the data |
| Process result | Exit code, output and error output, checked separately |
| Timeout or cancel | What was left half done, and whether it recovers |
| Retry | Attempts and waits match the documented limit, then it stops |
| Repeat | The same request twice gives the number of effects the docs promise |
| Order | Two competing requests finishing in either order leave a valid result |
| State transitions | Each state (initial, intermediate, completed, failed) and only the transitions it permits |
| Crash midway | Stop after the first effect, restart, then look for lost or doubled work |

For queued work, check accepted, queued, processed and final effect as four facts (for an uploaded file: the upload returns, it is queued, it is parsed, and the output file exists and matches), with retries and dead-letter placement as separate facts. A `202` proves only the first. Do not demand exactly-once delivery if the project never promised it.

Before probing, confirm the test environment is isolated from production data. A quick pass checks success and the riskiest changed edge only. A regression pass first replays the failures from the previous report, then runs the table.

For the bad-input row, break one documented input rule per request and check that nothing changed after each. Mark each row pass, fail, blocked, not run, or not applicable with a reason. Record the command, starting data, expected result with its source, actual result and revision. Name secrets by variable, never by value, and redact tokens and personal data from every captured output. A missing service is blocked. A refusal the docs promise is a pass.

Break one documented input rule per request (a wrong type or an out-of-range value), then check that the system rejected it and that no state changed: no new records, files or side effects.

## Fill one screen with worst case data

Demo data is short, complete and English. This pass puts believable hard values into one screen or component to see what breaks.

**Safety:** change data only in a mock, story, fixture or in-memory store. Never write these values to a database, a seed file or a remote service. If the screen can only read live data, stop and offer a small development-only mock. If the app has a development-only data switch, such as a URL parameter like `?qa-data=worst-case` that never ships in a release, use it. When data can only be injected in the browser, label the findings text-only: layout checked, plurals and formatting not. Beware autosave: a page can send injected values back.

1. **List every displayed value** with its type, source and real limit from the schema or validator. Note where the form and the database disagree.
2. **Choose hard values inside those limits:**
   - names: one letter, one word, accents, Chinese, Arabic, an emoji
   - text: a 40-letter German compound, an email with no break point, a file name with brackets
   - numbers: 0, 1, a negative, seven digits, another locale's separators
   - missing: null, an empty string, an image that fails to load
   - plurals and scripts: 0, 1, and 2, 5, 11 or 21 where a language has more plural forms; Chinese, Japanese or Korean text; family emoji; combining accents; another locale's number grouping
3. **Build five states:** normal, hard, empty, one item, and enough items to scroll or page. Spread the hard values over several rows, so one bad row does not hide the rest.
4. **Look at each state** at 320 px, the usual width and the widest layout, at 200% zoom, and in dark mode and right-to-left if supported. Where a design lint is available, run it at 320 px, 1920×1080 and 720×480 (200% zoom of a 1440 px window).

Sort results into **broken** (information lost, overlapped or wrong, such as "1 members"), **ugly** (readable but poor) and **fragile** (fits only today's values); the report has exactly these three groups. Give the value, state, width, cause and location for each. List what held up. Choices such as cut or wrap belong to the user. Give broken, ugly and fragile as three separate lists, then 'cut or wrap: user to choose'.

## Grade QA findings by severity

Grade by what happens to the person using it, not by how hard the fix is.

| Severity | Meaning | Example |
| --- | --- | --- |
| Critical | Main task impossible, data lost or exposed, or a crash | Saving an invoice deletes its line items |
| High | An important feature fails and there is no way around it | Search skips every archived client |
| Medium | It works with trouble, or there is a way around it | The filter resets after each edit |
| Low | Cosmetic | An icon sits 2 px low |

Use the four levels as written: a feature that fails with no way around is High, not Critical or Low. Raise a grade when the failure is silent, because nobody will report it. Lower it only for reach you can show, not for "rare". Each grade's reason names the effect on the user (what they lose or cannot do), never how long the fix takes. Record how often it failed out of how many tries.

**Pass over each page:** layout, every control, forms with empty and invalid input, ways in and out including Back and a direct link, the empty, loading, error and full states, console and failed requests, a narrow screen, keyboard use, and wording. Do not sign the user out or change accounts to see another role; ask.

Look for these too: wrong stacking (z-index), janky animation or unfinished transitions, missing loading and empty states, deletes with no confirmation, placeholder or lorem ipsum text, CORS and mixed-content errors, low contrast, focus traps, missing ARIA labels and missing alt text. A page that takes over 3 seconds to load, or makes over 50 requests, is a speed finding with the numbers shown.

Tag each finding with one kind: function, layout, flow, content, speed, console or accessibility. Merge findings with one cause and list every place it shows. Do not turn the grades into a score unless asked: ten low findings do not equal one critical.

Grade each finding on its evidence, not its position. Critical means data loss, a security breach or a blocked release. High means a broken core flow with no workaround. Low means cosmetic or minor. Report the grades in the order the findings were supplied.
