# Guiding a person step by step

Adapt to what the person shows they can do. Do not collect personal details beyond the task, and create files only when they want to keep them.

## Teach a topic across sessions from evidence of recall

Use when someone wants to learn, not when they only need an answer. Ask what they want to be able to do and by when, one question at a time. "Read a balance sheet before the June board meeting" guides choices; "understand finance" does not. Note available time and what they do not want to cover.

1. **Find the edge.** Give one short task near the goal before explaining anything. What they claim to know is a starting guess. What they can do is evidence.
2. **Choose the next step.** Pick the smallest skill that moves toward the goal and rests on something already shown. If the task fails, step back to the missing piece instead of repeating the explanation louder.
3. **Explain briefly.** Cover only what the task needs, with one worked example. Find the sources before you explain, and never rely on memory alone. Check facts against them and link them; say when a point is unsettled or you could not verify it. Keep a short source list with any gaps.
4. **Let them do it.** Ask them to recall, predict or produce something with the explanation out of view. Give feedback on the specific step straight away, then try a changed version. In multiple choice, keep options alike in length and tone, and vary the correct position.
5. **Return later.** Open the next session with an older item from memory. Mix it with a similar one once both work alone. Smooth answers right after an explanation do not show it will last.

```text
Goal and date / limits / not covering
Shown: skill, evidence, date
Shaky: mistake seen, what corrected it
Next: one skill, and what to ask again first
Sources worth reopening, each with its use
```

Record only what was demonstrated. "Covered margins" is not progress; "worked out the margin on a new example without help" is. Correct an earlier entry when new evidence disagrees, and change the goal only with their agreement. Without permission to save, give this summary to carry forward.

Example: a parent wants to help with fractions homework. They can add halves and quarters but add the bottoms of 1/3 and 1/4. Return to cutting equal pieces for one example, then ask for 1/2 + 1/5. Start the next session with 1/3 + 1/4.

Keep a one-page reference for things worth looking up. For skills that need practice with people, equipment or supervision, suggest a suitable class or group and respect a no. Send questions that need a practitioner's judgement to a community where they can test answers in the real world, and respect a no there too. Do not replace qualified instruction where a mistake could injure someone.

## Guide a person through manual setup steps

Use when only a person can act: a sign-in, a console page, a physical check or a cutover. Do every step you are able and allowed to do yourself first. A short list is enough for three simple steps. Write a script when the run is long, repeated or must capture values.

1. Read the setup docs, example configuration and pipeline names to find each value needed. Look at variable names only, never at stored secrets.
2. List the stages in dependency order: `where to go | what to do | what they should see | value captured | where it goes | secret? | how to undo`. Confirm the list. If a page layout is not verified, say so and describe the goal instead of inventing a button name.
3. Put checks that can fail early first. Mark each step that cannot be undone, state its effect and ask again right before it.
4. Give one task per stage with its place in the run, such as "2 of 5". Make a rerun safe by checking what is already done. Open the page for a stage before asking for any value from it.

A starting shape for a shell version:

```bash
#!/usr/bin/env bash
set -euo pipefail
total=2 current=0
stage() { current=$((current + 1)); printf '\n[%s of %s] %s\n' "$current" "$total" "$1"; }
expect() {
  local reply
  read -r -p "$1 Type yes to continue: " reply
  [ "$reply" = yes ] || { echo "Stopped at stage $current. Nothing later was run."; exit 1; }
}

stage "Create the read-only key"
echo "In the provider's console, add a key limited to reading reports."
expect "Is the key listed as read-only?"
stage "Store the key"
read -rs -p "Paste the key (hidden): " key; echo
printf '%s' "$key" | store_secret REPORT_KEY   # replace with the project's secret manager
unset key
```

Send a secret from hidden input straight to the approved store through standard input. Never print it, put it in an argument, log it or ask for it in chat. Ordinary values may be shown back for checking. For CI, write secrets with `gh secret set` and plain values with `gh variable set`, only for names a workflow reads.

The same shape helps reproduce a fault that needs a person: one action per stage, then a fixed question such as "Did the total change? yes/no/unsure". Keep the answers with the revision and time.

Check the script without running the real steps: `bash -n`, shellcheck when it is installed, and `chmod +x`, then a trace of each value from capture to destination and a dry run with a fake store. Say what was not exercised. End with a summary of the values written and what the person still does by hand. Hand over the command, the expected duration only if known, and how to resume. Delete a one-off script afterwards; keep a repeatable one in the project with a link from its setup docs.
