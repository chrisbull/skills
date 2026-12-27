<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Prompt rules and profile

## Prompt rules, owner profile and chat use

**When there is no profile.** Use the current request and project rules, not a guessed global preference. A run that finishes beats a run that asks about routine choices: choose a reversible local default, record the alternative and keep going. Honor explicit corrections such as no sound on completion. Stop for materially different outcomes, spending, external publication, irreversible work or missing owner-only access. A local prototype request authorizes neither deployment nor charges. Do not create, import or change a global profile. Report the outcome first, then the evidence and any unverified limit.

Prefer a completed run over another round of questions. The point is less back and forth: resolve reversible choices from the project, log what you picked and escalate only missing authority or a consequential unresolved choice.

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
- `100x config preset full --local --keep-mine` leaves every number the owner set, so an owner on lite stays on lite. Skip it for a mockup.

### Owner profile

Stage 0 reads the owner's profile on every run. Repeat corrections become rules, or Do not lines, when they apply here.

- Starts many projects and keeps the ones that prototype well. The first version has to be impressive.
- Drives direction. Rarely reports bugs, so correctness on the one important thing matters more than breadth of testing.
- Wants less back and forth. A run that finishes beats a run that asks.
- Reads short messages. Assume ADHD: lists over paragraphs, one idea per line, no preamble. Shape: "Voice and plain words".
- Reads plain language. Never show a setting name or value such as `after-polish` in a message. Phrases: "Voice and plain words".
- Iteration axes, most repeated first: art and assets (placeholders get rejected); removing and simplifying (every extra needs an off switch); adding features, often several at once; mobile and resolution behaviour; visual polish (layout, hierarchy, spacing); numbers and balance; options and variants of the same thing; performance; copy.
- Repeat corrections: boring or generic, vibe-coded visuals; not enough options at taste forks; over-hedged answers that avoid a decision; an ask in the brief that vanished without a word; sound played on the owner's machine during testing.
- A good morning: several prototypes, ranked, each with a screenshot worth sending, a run button, a one-line moment and a clear list of what to cut.

### Using another chat

- `100x prompt` prints the prompt as one text, and refuses while the check has anything to say.
- Paste it after the skill name in another chat to run it there.
- `--where <dir>` names that chat's folder. `--with-brief` adds the owner's words.
- It lists on stderr, with the line, any word in the text that would turn on a mode there, such as "overnight" or "3 versions".
