# Agreeing what is wanted and testing what was decided

Questions and reviews here change nothing by themselves. Skip them for small, clear, easily undone work.

## Find out what a request is for before specifying it

Use this when a request names a thing ("a dashboard", "make it faster") but not who needs it, what changed, or how anyone will know it worked. First read what is already available, so you never ask for it. This needs a person who can answer. In an unattended run, record the gap as a blocker instead.

1. Write your best reading in one sentence, then what you do not yet know. "You want to see which trials are still running. Unknown: for whom, and what you do when one has stalled."
2. Ask **one** question, the one whose answer would change the work most. Attach your guess and why you think so, because correcting a guess is easier than starting from nothing. Use choices if the person prefers them. Make some guesses you expect to be wrong; steady agreement tells you little.
3. Listen for borrowed answers: "scalable", "best practice", "like other apps". Ask about the last time this went wrong, or what they would choose if nobody else would see it.
4. After each answer, update the sentence. The thing itself may change. "A dashboard" can turn out to be one list that nobody keeps.
5. Stop when you can predict the next few answers. If several rounds bring you no closer, say so and name what is missing. Do not keep asking.

Play it back in their words:

`For whom | what changes for them | why now | how we will know | the limit that matters most | not included`

"Not included" is where hidden disagreement shows, so always fill it in. Ask what is wrong with the summary, not whether it is fine. "Whatever you think" hands you the choice, so name the two real options and your pick, then ask once. If they still leave it to you, choose the one that is easier to undo and label it your assumption.

Agreement on the purpose is not approval to build. Give the summary to the next step they choose. If the purpose is clear and only the approach is open, use `superpowers:brainstorming`. To test whether anyone needs it at all, use `gstack:office-hours`.

## Try to break a decision before building on it

Use this in the middle of the work, on a decision that would be costly to get wrong: new branching logic, a promise between two parts, ordering or concurrency, a data change, or a claim such as "this is safe to retry". Skip renames and anything one test run settles.

1. **State it so it can be false.** "Two workers can never send the same reminder, even if one restarts." Add what breaks if it is wrong. If you cannot write it, there is no decision yet.
2. **Try the cheapest disproof first.** If a test can break the claim, write that test. A failing case ends the discussion.
3. **Otherwise get a fresh reader**, if the host and the user's limits allow one. Give it the smallest piece that can be judged, the rules it must meet and any evidence that points the other way. Leave out your claim, your reasoning and how sure you are; they invite agreement. Ask: "Which input, order of events or missing assumption makes this break its rules? Give the case. If you find none, list what you tried." Tell it to change nothing.
4. **Judge each reply against the text itself:**

| Reply | Do |
| --- | --- |
| Your rules were unclear | Fix the rules, then ask again |
| A real failing case | Fix it, and keep the case as a test |
| Real, but costs more to fix than to accept | Write it down for the owner to decide |
| Wrong | Say which fact it missed. If the reader had no way to know it, add that to the rules |

5. **Stop** when replies are minor or repeats, or after three rounds. Real problems still appearing in round three mean the piece is too large or the design is wrong. Tell the owner.

If no fresh reader is available, reread it yourself after writing down the rules, and call the result a self-check. Offer a different vendor's model only as an option the user approves, since it costs money and sends text elsewhere. Send the text through a file or standard input, never inside a shell command. For a finished change, use the review guide instead.

## Write the quality bar down and notice when it drops

Agents under pressure take the shortest way to a green check. A bar that exists only in chat cannot stop that. Keep it in one file at the project root, such as `CONSTRAINTS.md`, and link it from the agent rules. If the project already has one, follow it.

**Fill it from evidence.** Read the test runner, linters, build steps and today's results first. Then ask only what is left: which qualities matter beyond the basics, what blocks and what only warns, and how long a check may take before people skip it.

| Rule | Number and why | Command that decides | Where it runs |
| --- | --- | --- | --- |
| Changed lines are tested | 80%: forces a test, allows a settings line | the project's coverage command | end of task, build |
| Whole-project coverage | today's value, may not fall | same report | build |

- A number without a command is a wish. List it separately as *not enforced*.
- When nobody has a number, measure today and refuse to get worse. A target far above today gives a build that is always red, and people stop looking.
- Put checks that take seconds after each edit, slower ones at the end of a task and the slowest in the build. Limit them to changed files where the tool can.
- Include at least one judge the author does not control, such as an accessibility engine, a vulnerability database or a browser measurement. An agent's own tests can agree with its own mistake.
- Every exception names a path, a reason, an owner and an end date.

**Prove each check.** Run the real command on a planted violation, on a clean case and with the tool made to crash. It must fail, pass and fail. Some scanners exit with 0 while listing problems.

**Look for a lowered bar** in every review. Run this from the root, with new files included by `git add -N .` if changing the index is allowed:

```sh
base=$(git merge-base origin/main HEAD)
echo '-- silenced or skipped'
git diff -U0 "$base" | grep -E '^\+.*(@ts-(ignore|nocheck|expect-error)|eslint-disable|# *(noqa|type: *ignore)|nosemgrep|gitleaks:allow|(istanbul|v8|c8) ignore|\.(skip|only)\(|not implemented)'
echo '-- assertions removed, then added'
git diff -U0 "$base" | grep -cE '^-.*(expect|assert)'
git diff -U0 "$base" | grep -cE '^\+.*(expect|assert)'
echo '-- deleted files'
git diff --name-only --diff-filter=D "$base"
echo '-- the bar itself'
git diff --stat "$base" -- CONSTRAINTS.md '*eslint*' '*tsconfig*' '*vitest*' '*jest*' pyproject.toml .github
```

Adjust the patterns to the language. A hit is a question, not a verdict: a moved test also shows as deleted. Read the diff for the ones no pattern finds, such as an empty `catch` or an assertion that now accepts anything. Making the bar stricter needs no discussion. Making it looser needs the owner's yes, in its own change.
