# Agreeing what is wanted and testing what was decided

Questions and reviews here change nothing by themselves. Skip them for small, clear, easily undone work.

## Find out what a request is for before specifying it

Use this when a request names a thing ("a dashboard", "make it faster") but not who needs it, what changed, or how anyone will know it worked. Skip it when the ask is unambiguous, mechanical, a pure information request, or the user asked for speed. In that case, if the request is clear enough, name your most likely reading and act on it in the final message rather than asking first. First read what is already available, so you never ask for it.

This needs a person who can answer. In a non-interactive context (CI, scheduled runs, loops), do not run the interview. Flag the underspecified ask as a blocker and stop there.

1. Write your best reading in one sentence, with a confidence number and the reason for it. Below about 70%, say what you do not yet know. "You want to see which trials are still running (about 60% sure). Unknown: for whom, and what you do when one has stalled."
2. Ask **one** question, the one whose answer would change the work most. Attach your guess and why you think so, because correcting a guess is easier than starting from nothing. Use choices if the person prefers them. Make some guesses you expect to be wrong; steady agreement tells you little.
3. Listen for borrowed answers: "scalable", "best practice", "like other apps". Ask about the last time this went wrong, or what they would choose if nobody else would see it.
4. After each answer, update the sentence and its confidence. The thing itself may change. "A dashboard" can turn out to be one list that nobody keeps. Confidence should rise round by round.
5. Stop when you can predict the user's reaction to the next three questions. If several rounds bring no progress, stop with a "want to step back?" message and name what is missing. Do not keep asking.

Play it back in their words, and ask for a yes, no or refine:

`Outcome | User | Why now | Success | Constraint | Out of scope`

"Out of scope" is where hidden disagreement shows, so always fill it in. Ask what is wrong with the summary, not whether it is fine. "Whatever you think" hands you the choice: name the two real options and your pick, then ask once. If they still leave it to you, choose the one that is easier to undo and label it your assumption.

**Only an explicit yes closes the summary.** "Sounds good", "sure, let's go" and silence after the summary are not yes. Ask what they would refine, fold in each correction, and play it back again until they say yes in words. Silence followed by "okay, start" means they have stopped answering, so ask whether something was missed. Do not save a doc before the confirmation.

**Once they say yes, end the turn.** Deliver the confirmed summary, offer the next steps (save it, write a spec, plan the tasks), and stop. Do not call tools or start downstream work in the same turn. If they want it kept across sessions, save it as `docs/intent/<topic>.md` with the playback headings, and only after they confirm.

The confirmed intent is the deliverable. Agreement on the purpose is not approval to build. Hand it to the next step they choose, framed in terms of that confirmed intent: the design guide (`superpowers:brainstorming`) when the purpose is clear and only the approach is open; a planning guide for tasks; and an office-hours style check (`gstack:office-hours`) to test whether anyone needs it at all.

**Red flags:** asking several questions in one message, guessing without saying so, treating a hollow "yes" as confirmation, and saving docs before the user has confirmed.

**Before handing off, check:** the restated summary was confirmed explicitly, and the stop rule was followed.

Example: the request "build me a dashboard for our metrics" becomes "You want to see which experiments are running and their early signal. Unknown: who asks, and what a stalled one means." The first answer reveals there is no list yet, so the work is a list, not a dashboard.

## Try to break a decision before building on it

Use this in the middle of the work, on a decision that would be costly to get wrong: new branching logic, a promise between two parts, ordering or concurrency, a data change, or a claim such as "this is safe to retry". Apply it to non-trivial decisions with branching, a boundary crossed, unverifiable properties or an irreversible blast radius. Skip renames and anything one test run settles.

1. **State it so it can be false.** "Two workers can never send the same reminder, even if one restarts." Add what breaks if it is wrong. If you cannot write it, there is no decision yet.
2. **Try the cheapest disproof first.** If a test can break the claim, write that test. A failing case ends the discussion. Keep a failing test from TDD's RED step as the doubt step for behavioural claims.
3. **Otherwise get a fresh reader**, if the host and the user's limits allow one. Extract the smallest reviewable unit (the artifact and its contract) and strip your reasoning, but keep contradicting evidence: the caller, the guard, the test. Leave out your claim and how sure you are; they invite agreement. Use a role-based reviewer and ask for issues only: "Which input, order of events or missing assumption makes this break its rules? Give the case. If you find none, list what you tried." Tell it to change nothing. Send the text through a file or standard input, never inside a shell command.
4. **Judge each reply against the text itself:**

| Reply | Do |
| --- | --- |
| Your rules were unclear | Fix the rules, then ask again |
| A real failing case | Fix it, and keep the case as a test |
| Real, but costs more to fix than to accept | Write it down for the owner to decide |
| Wrong | Say which fact it missed. If the reader had no way to know it, add that to the rules |

5. **Stop** when replies are minor or repeats, or after three rounds. Detect doubt theater: zero actionable findings across cycles while the reviewer's output is substantive means escalate, not stop. Real problems still appearing in round three mean the piece is too large or the design is wrong; tell the owner.

If the decision is inside a persona or subagent, do not run this there. Escalate to the main session. If a nested spawn is impossible, fall back to self-questioning: reread the rules, write the three most likely failing inputs, and call the result a self-check.

Offer a cross-model second opinion only as an option the user approves each cycle, since it costs money and sends text elsewhere. Check that the CLI is on the PATH and confirm the exact invocation with the user. Never invoke an external CLI without explicit authorization. In a non-interactive context, announce that the cross-model check was skipped. If the cross-model reviewer runs, use a read-only sandbox, so instructions inside the artifact cannot act on the workspace.

When a real failure mode or framework fact surfaces, fall back to the debugging method or check the claim against the library's own documentation (the source-driven guide). For a finished change, use the review guide instead.

**Repeat-verification checklist:** name the claim; get a fresh review; keep the reviewer blind to the claim; use an adversarial prompt; classify each finding; state the stop condition; cross-check the result with a test.

## Write the quality bar down and notice when it drops

Agents under pressure take the shortest way to a green check. A bar that exists only in chat cannot stop that. Keep it in one file at the project root, `CONSTRAINTS.md`, and link it from `AGENTS.md` and `CLAUDE.md` with a read-before-coding rule. If the project already has one, follow it.

**Detect first.** Read the stack, test runner, linters, coverage tool, build steps and CI from repo files, and today's results. Ask only what is left: which qualities matter beyond the basics, what blocks and what only warns, and how long a check may take before people skip it. In a non-interactive context (CI, scheduled runs, loops), skip the interview: apply the floor only, flag the rest for a human, and state that the user must be consulted before anything else is adopted.

**The file has four parts:** the floor; an enforced-with-numbers table; a measured-not-enforced table; and an exceptions table.

| Rule | Number and why | Command that decides | Where it runs |
| --- | --- | --- | --- |
| Changed lines are tested | 80%: forces a test, allows a settings line | the project's coverage command | end of task, build |
| Whole-project coverage | today's value, may not fall | same report | build |

- A number without a command is a wish. List it separately as *not enforced*.
- When nobody has a number, measure today and refuse to get worse. A target far above today makes the build always red, and people stop looking.
- Put checks that take seconds after each edit, slower ones at the end of a task, and the slowest in the build. Limit expensive checks (mutation, Semgrep, coverage) to changed files or the diff where the tool can. Read coverage from the existing lcov output, intersected with the git diff, instead of running the suite twice.
- Include at least one judge the author does not control, such as an accessibility engine, a vulnerability database or a browser measurement. An agent's own tests can agree with its own mistake.
- Every exception names a path, a reason, an owner and an end date.

**Prove each check.** Run the real command on a planted violation, on a clean case, and with the tool made to crash. It must fail, pass and fail. Some scanners exit with 0 while listing problems.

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

Adjust the patterns to the language. A hit is a question, not a verdict: a moved test also shows as deleted. Read the diff for what no pattern finds, such as an empty `catch` or an assertion that now accepts anything. Red flags in the review: suspicious threshold moves, unowned exceptions, slow checks in the edit loop, `--no-verify` use, and a `CONSTRAINTS.md` that never changes. Making the bar stricter needs no discussion. Making it looser needs the owner's yes, in its own change.

**Ask four questions at most, each with a default.** Which qualities to enforce beyond the basics (default: test coverage and security scanning). Whether a failing check blocks or warns (default: block the floor, warn on the rest for two weeks). Whether to measure today's value or set a target (default: measure and hold). The slowest check you will tolerate before work goes back (default: about 90 seconds at task end). "I don't know" still gives a working setup.

**The floor needs no setup and applies to every change.** No new suppression comments (`@ts-ignore`, `eslint-disable`, `# noqa`, `# type: ignore`). No stub that throws "not implemented", no empty `catch`. No skipped or deleted test without a reason in the commit. No secret in source. The bar file is never weakened to get a change through.

**Pick a tool for each dimension, and run it by a command.** Use what the project already has; install only what is missing.

| Dimension | Tool and command | Gate |
| --- | --- | --- |
| Types | `tsc --noEmit` or `mypy .` | any error |
| Lint | the project's linter, on changed files | any error |
| Coverage | the test runner's coverage, read on changed lines | the changed-line number |
| Mutation | the mutation tool, on changed files | the agreed score |
| Secrets | `gitleaks dir . --redact` | any finding |
| Dependencies | `osv-scanner scan source -r .` | high or above |
| Page speed | Lighthouse against a running URL | LCP, CLS |
| Accessibility | axe-core against a running URL | zero critical or serious |
| Architecture | `depcruise src` | any violation |

Use `--redact` on secret scanners, so the matched value never reaches a transcript. A dimension with no URL to test, such as a CLI or a library, is dropped rather than faked.

**Default numbers, each with its reason.** Changed-line coverage at 80%, which forces a test but allows a config line. Project coverage at today's value, not allowed to fall. Nothing at high or above in dependencies, since lower is mostly noise. LCP at 2500 ms or less and CLS at 0.1 or less, the Core Web Vitals "good" thresholds. Zero critical or serious accessibility violations, since moderate ones are often debatable. Exceptions expire after 90 days. A threshold without a reason is deleted by the next person who hits it.

**Rank checks by how circular they are.** External checks (axe-core, a vulnerability database, a browser measurement) cannot be argued with. Project checks (lint rules, layer boundaries) are owned by a person. Suite checks (your own tests) are the only circular kind, so a bar made only of them is weak.

**Wire the checks into `package.json` scripts by lifecycle phase:** `check:fast` after each edit, `check:task` at the end of a task, `check:security`, `check:a11y`, and `check:full` in the build. Climb in levels only as needed. Level 1 is a written file the agent reads: free, but it relies on compliance. Level 2 is a script such as `npm run check`, wired to the post-edit hook and CI. Level 3 is a tool-backed runner for diff scope, budgets and ratchets, needed once the shell script passes about thirty lines. Most projects stop at 2.

**Before finishing,** confirm the setup is correct: the floor passes, each check has been proven, the exceptions table is current, and `CONSTRAINTS.md` is linked from both agent rule files.
