# Exploring for defects

These sections find and grade problems. Repair needs its own request and starts in `gstack:qa`. Use an isolated target and invented data. Report-only work writes nothing in the repository. Use the host's own browser tool for pages; with none, list browser coverage as missing.

## Explore a change with charters and a budget

Exploratory testing looks for failures nobody wrote down. Give it a limit, or it never ends.

1. **Write one charter per risk:** the promise being tested, where to enter, what could go wrong, how the data stays isolated, and when to stop. Take promises from the plan, the docs and the changed code.
2. **Set the budget first.** Without one from the user, use about 15 minutes for a full pass or 5 for a quick one. State it. Do not extend it because the last probe was interesting.
3. **Prove the normal path** before attacking it. Check the visible answer and the stored result. A broken baseline is the first finding.
4. **Run one probe at a time.** Before each, write what you just saw, what you now suspect and the exact next action. Change one thing, so a failure has one explanation.
5. **Repeat a failure from the same starting state**, then remove steps until it stops failing. The shortest version that still fails is the reproduction.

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
| Crash midway | Stop after the first effect, restart, then look for lost or doubled work |

For queued work, check accepted, queued, processed and final effect as four facts. A `202` proves only the first. Do not demand exactly-once delivery if the project never promised it.

Mark each row pass, fail, blocked, not run, or not applicable with a reason. Record the command, starting data, expected result with its source, actual result and revision. Name secrets by variable, never by value. A missing service is blocked. A refusal the docs promise is a pass.

## Fill one screen with worst case data

Demo data is short, complete and English. This pass puts believable hard values into one screen or component to see what breaks.

**Safety:** change data only in a mock, story, fixture or in-memory store. Never write these values to a database, a seed file or a remote service. If the screen can only read live data, stop and offer a small development-only mock. Beware autosave: a page can send injected values back.

1. **List every displayed value** with its type, source and real limit from the schema or validator. Note where the form and the database disagree.
2. **Choose hard values inside those limits:**
   - names: one letter, one word, accents, Chinese, Arabic, an emoji
   - text: a 40-letter German compound, an email with no break point, a file name with brackets
   - numbers: 0, 1, a negative, seven digits, another locale's separators
   - missing: null, an empty string, an image that fails to load
3. **Build five states:** normal, hard, empty, one item, and enough items to scroll or page. Spread the hard values over several rows, so one bad row does not hide the rest.
4. **Look at each state** at 320 px, the usual width and the widest layout, at 200% zoom, and in dark mode and right-to-left if supported.

Sort results into **broken** (information lost, overlapped or wrong, such as "1 members"), **ugly** (readable but poor) and **fragile** (fits only today's values). Give the value, state, width, cause and location for each. List what held up. Choices such as cut or wrap belong to the user.

## Grade QA findings by severity

Grade by what happens to the person using it, not by how hard the fix is.

| Severity | Meaning | Example |
| --- | --- | --- |
| Critical | Main task impossible, data lost or exposed, or a crash | Saving an invoice deletes its line items |
| High | An important feature fails and there is no way around it | Search skips every archived client |
| Medium | It works with trouble, or there is a way around it | The filter resets after each edit |
| Low | Cosmetic | An icon sits 2 px low |

Raise a grade when the failure is silent, because nobody will report it. Lower it only for reach you can show, not for "rare". Record how often it failed out of how many tries.

**Pass over each page:** layout, every control, forms with empty and invalid input, ways in and out including Back and a direct link, the empty, loading, error and full states, console and failed requests, a narrow screen, keyboard use, and wording. Do not sign the user out or change accounts to see another role; ask.

Tag each finding with one kind: function, layout, flow, content, speed, console or accessibility. Merge findings with one cause and list every place it shows. Do not turn the grades into a score unless asked: ten low findings do not equal one critical.
