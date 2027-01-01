# Guiding a person step by step

Adapt to what the person shows they can do. Do not collect personal details beyond the task, and create files only when they want to keep them.

## Teach a topic across sessions from evidence of recall

Start with a small lesson and one worked observation, then ask the learner to transfer it. Explain how to infer a change from two adjacent readings before asking about a new pair. Separate a trend from a limit of the evidence (for instance, a change in water level does not establish local current speed). Do not spend the opening turn on a quiz alone.

Use when someone wants to learn, not when they only need an answer. Ask what they want to be able to do, why, and by when, one question at a time. "Read a balance sheet before the June board meeting" guides choices; "understand finance" does not. Note available time and what they do not want to cover. Keep a MISSION file with the goal, the date and the limits. Ground all teaching in it. When it changes, confirm with them first, update MISSION and add a learning record.

1. **Find the edge.** Give one short task near the goal before explaining anything. What they claim to know is a starting guess. What they can do is evidence.
2. **Choose the next step.** Pick the smallest skill that moves toward the goal and rests on something already shown. If the task fails, step back to the missing piece instead of repeating the explanation louder.
3. **Explain briefly.** Cover only what the task needs, with one worked example. Find the sources before you explain, and never rely on memory alone. Check facts against them and link them; say when a point is unsettled or you could not verify it. Keep a short source list with any gaps, and note the quality of each source in a resources list.
4. **Let them do it.** Ask them to recall, predict or produce something with the explanation out of view. Give feedback on the specific step straight away, then try a changed version. In multiple choice, keep options alike in length and tone, vary the correct position, and leave no formatting clues.
5. **Return later.** Open the next session with an older item from memory. Mix it with a similar one once both work alone. Smooth answers right after an explanation do not show it will last: fluency is not storage strength, so retrieve, space and interleave the practice.

```text
Goal and date / limits / not covering
Shown: skill, evidence, date
Shaky: mistake seen, what corrected it
Next: one skill, and what to ask again first
Sources worth reopening, each with its use
```

Record only what was demonstrated, as numbered entries (0001-<name>.md) in `learning-records/`, and pick each next task just beyond what the record shows they can do. "Covered margins" is not progress; "worked out the margin on a new example without help" is. Correct an earlier entry when new evidence disagrees, and change the goal only with their agreement. Ask whether to save. Without permission to save, give this summary to carry forward. Keep a NOTES.md file of the learner's preferences and read it at the start of each session. Keep a glossary and use its terms the same way in every lesson. Keep these together across sessions in one teaching workspace, stored in the directory where teaching starts: MISSION, RESOURCES, `learning-records/`, NOTES, `reference/`, `lessons/` and `assets/`, with numbered files in each folder that holds them. Use the same field layout each time: MISSION as goal, date, limits and not covering; RESOURCES as source, quality, use and date last checked; learning records as numbered entries of demonstrated skill.

Example: a parent wants to help with fractions homework. They can add halves and quarters but add the bottoms of 1/3 and 1/4. Return to cutting equal pieces for one example, then ask for 1/2 + 1/5. Start the next session with 1/3 + 1/4.

Where a browser helps, build a small interactive task with instant automated feedback. When a lesson is a page, write one self-contained, beautifully formatted HTML file per lesson, named 0001-<name>.html in `lessons/` and linked by anchors, sharing one stylesheet and reusable components kept in `assets/`. Before authoring a lesson, read the existing components in `assets/` and reuse them rather than duplicating code. Open the new lesson with `open <path>` on macOS, and tell the user its path. End each lesson with one primary-source recommendation and a reminder to ask follow-up questions. Keep one-page quick-reference cheat sheets for things worth looking up, in `reference/`. For skills that need practice with people, equipment or supervision, suggest a suitable class or group and respect a no. Attempt wisdom-type questions yourself first. Send those that need a practitioner's judgement to a community where they can test answers in the real world, and respect a no there too. Do not replace qualified instruction where a mistake could injure someone.

## Guide a person through manual setup steps

Use when only a person can act: a sign-in, a console page, a physical check or a cutover. Do every step you are able and allowed to do yourself first. A short list is enough for three simple steps. Write a script when the run is long, repeated or must capture values.

1. Scope the procedure by reading the setup docs, `.env.example`, the README, compose files and the CI secret and variable references to find each value needed. Never read `.env`, and look at variable names only, never at stored secrets.
2. Build an ordered stage list in dependency order, and confirm it with the person, who may add, drop or reorder stages: `where to go | what to do | what they should see | value captured | where it goes | secret? | how to undo`. Confirm the list. If a page layout is not verified, say so and describe the goal instead of inventing a button name.
3. Copy the shared template library and adapt only the stages below its `STAGES` marker, leaving the library above it untouched. Put checks that can fail early first. Mark each step that cannot be undone, state its effect and ask again right before it.
4. Give one task per stage with its place in the run, such as "2 of 5". Make a rerun safe by checking what is already done: the library's helpers cover stage progress, URL opening, hidden secret entry, idempotent `.env` upserts, `gh` secret and variable writes, and confirmation gates. Decide whether the wizard is ephemeral (a scratch path, deleted after) or committed as a repeatable setup path, and link it from the README if committed. Open the page for a stage before asking for any value from it.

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

Trace each captured value from capture to destination, and confirm each `set_secret` name matches a `secrets.*` reference in CI. Check the script without running the real steps: `bash -n`, shellcheck when it is installed, and `chmod +x`, then a trace of each value from capture to destination and a dry run with a fake store. Say what was not exercised. End with a summary of the values written and what the person still does by hand. Tell the person how to run the wizard and where it lives, and hand over the command, the expected duration only if known, and how to resume. Delete a one-off script afterwards; keep a repeatable one in the project with a link from its setup docs.
