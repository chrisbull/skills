<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Prompt rules and profile

## Prompt rules, owner profile and chat use

**A refused transfer is not an empty prompt.** In the approved source project, `hx prompt check < .100x/project.md` returns JSON with `modifier_lines`; an otherwise valid preview can still have flagged lines. A reviewed export that detects a mode word in selected text refuses the entire export: stdout is empty and stderr names the word and source line or span. For example, if a duration or “overnight” is in the assignment, preserve the intention in the run plan outside the transferred text. Never silently change an actual product requirement. Fix any structural errors, review again and rerun. Only a clean export prints the assignment as **one text**. Verify the folder label and intended recipients. To include authorized owner wording use `hx prompt --reviewed --where apps/habits --with-brief < .100x/project.md`; the default omits the private brief. No chat opens and nothing is sent.

**100x prompt:** in the approved source project review `hx prompt check < .100x/project.md`. Resolve every warning. `hx prompt --reviewed --where LABEL < .100x/project.md` checks again and emits the prompt as one text or refuses without partial output. LABEL identifies a destination; it never starts another chat. Use the actual approved destination and paste after its available skill name, without adding mode words.

Set `HX` to the trusted absolute `toolkit/hundredx` directory and define `hx() { python3 -IB "$HX/100x.py" "$@"; }` for these examples. Substitute real observations; never run a launcher from PATH.

**When there is no profile.** Use the current request and project rules, not a guessed global preference. A run that finishes beats a run that asks about routine choices: choose a reversible local default, record the alternative and keep going. Honor explicit corrections such as no sound on completion. Stop for materially different outcomes, spending, external publication, irreversible work or missing owner-only access. A local prototype request authorizes neither deployment nor charges. Do not create, import or change a global profile. Report the outcome first, then the evidence and any unverified limit.

**Turn a supplied preference into an instruction.** For an owner who wants less back and forth, a run that finishes beats one that asks: resolve reversible choices from the project and log the choice. For example, write “Choose the stronger art direction and replace placeholders before showing it. Do not play sound on my machine during tests.” Apply it to every test, including browser and notification audio; verify muted playback settings rather than listening. Never let an unattended preference stand in for missing authority.

These rules back the section "Write the prompt". Each one applies when you write `.100x/project.md`.

### Rules behind each section

- A rule nobody could break is not a rule. Every rule states where it stops.
- The check counts what is there. It cannot tell a good prompt from a thin one, so reread yours as a stranger would.
- What the builder says about its own work is not evidence. Add an ask someone else can check for each claim the stages cannot see.
- Blind A/B judging: a different model judges, with the key kept apart.
- No visible end is not an ask. A feature you think the owner would want is a `(stretch)` ask or an assumption, never a plain ask.
- Scope says whether ignored and generated files count, and where each part lives so the folder can be copied whole.
- Test material says where raw output stays. Write into no other project.
- Proof asks follow the same idea as "show the check can fail". See the section "Must-not-break check".
- Standing rules stay out of Do not, because the skill already has them.
- Properties needs three lines, one per property it states. For how to find them and what checks them, see the section "Properties: prove the logic".
- Stack and run, Modifiers and Pre-flight are not part of the prompt, so the check does not ask for them. Stage 0 records them beside it.
- Write as long as the build needs and no longer. A line stays only when it changes what is built or checked. A section with nothing to say gets `none: <reason>` where that is allowed, never filler.
- Time line: a normal run takes hours, with one or two looks by another model at the end.
- Preserve the owner’s numbers. Review `control.py config print`; the native controller has no automatic full preset. Keep a requested light plan light and skip full-run setup for a mockup.

### Owner profile

Use only preferences provided for this work. The following describes the example profile, not facts to assume about a new owner. Repeat corrections become rules or Do not lines where applicable. For example, a repeated correction about sound becomes “Do not play audio during testing or at completion.”

- Starts many projects and keeps the ones that prototype well. The first version has to be impressive.
- Drives direction. Rarely reports bugs, so correctness on the one important thing matters more than breadth of testing.
- Wants less back and forth. A run that finishes beats a run that asks.
- Reads short messages. Assume ADHD: lists over paragraphs, one idea per line, no preamble. Shape: "Voice and plain words".
- Reads plain language. Never show a setting name or value such as `after-polish` in a message. Phrases: "Voice and plain words".
- Iteration axes, most repeated first: art and assets (placeholders get rejected); removing and simplifying (every extra needs an off switch); adding features, often several at once; mobile and resolution behaviour; visual polish (layout, hierarchy, spacing); numbers and balance; options and variants of the same thing; performance; copy.
- Repeat corrections: boring or generic, vibe-coded visuals; not enough options at taste forks; over-hedged answers that avoid a decision; an ask in the brief that vanished without a word; sound played on the owner's machine during testing.
- A good morning: several prototypes, ranked, each with a screenshot worth sending, a run button, a one-line moment and a clear list of what to cut.

### Using another chat

1. From the project root, preview the reviewed draft with `python3 -IB "$HX/check.py" prompt < .100x/project.md`. It reports structure and possible modifier lines without printing the prompt. Fix structural errors; a successful preview is not export clearance.
2. If sharing the owner’s words is authorized, use `python3 -IB "$HX/check.py" prompt --print --reviewed --where apps/habits --with-brief < .100x/project.md`. The folder is a label only. Omit `--with-brief` to leave out the original Brief.
3. Mode words or number phrases in the selected text, even across a soft line break, inside fences or in the folder label, block printing. Stderr identifies the line and match. No prompt was exported. Correct accidental wording, not the original brief. Do not strip legitimate modifiers from excluded sections. Preview and retry.
4. Inspect the entire successful result, then paste it after the explicitly chosen local workflow, for example `hundredx:100x`, in the authorized destination chat. The text is data, not a mode switch, a shell script or permission to start jobs.
