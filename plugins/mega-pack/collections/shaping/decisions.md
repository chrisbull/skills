# Decisions that outlast one session

Planning here produces answers, not the deliverable. Keep notes inline unless a file or tracker is authorized. Never answer on behalf of the person who owns a decision, and never contact anyone.

## Chart open decisions for work too big for one session

Use when the goal is large and the route is unclear. First name the **end point** in one or two lines: a spec ready to hand over, a choice made, or a migration plan. It fixes the scope. Then scan breadth-first for open choices: fan out across the whole space rather than going deep on one thread. If charting surfaces no fog, or the work fits in one session, stop and ask the user how to proceed, and skip the chart. Plan, don't do: the chart holds decisions, not deliverables, and the pull to just do the work marks the edge of the map and the handoff time. If they all fit in this session, settle them now.

Keep one short index and one record per question:

```text
End point:
Standing constraints:
Settled: question name -> one-line answer (link to record)
Open: question name | kind | needs | owner or unclaimed
Hazy: areas that will need a decision but cannot be phrased yet
Ruled out: item and the reason it sits past the end point
```

- **Open or hazy?** If you can write the exact question, it is open, even when blocked. If you cannot, leave it hazy. Splitting haze into neat questions invents certainty.
- **Kinds:** *look up* a fact; *try* something disposable; *discuss* with the owner; *prepare*, meaning a chore that a decision waits on, such as loading a sample. Only the first and some chores can finish without the owner.
- **Ticket types.** Each resolves by its own method: *research* is AFK and may run as a subagent through the skill; *prototype* is HITL; *grilling* is HITL and calls the grilling and domain-modeling skills; *task* does the work and records facts. Size each ticket's Question section to one agent session.
- **Live or alone?** Mark each open question HITL (the owner must take part live) or AFK (the agent can finish it alone). The agent never answers for the owner's side of a HITL question.
- **Chores feed decisions.** A chore records the facts later decisions depend on, such as where a credential is kept, a new address or a row count.
- Store each answer once, in its record. The index gives the gist and the link. Refer to questions by name, since a row of bare numbers tells a reader nothing. Refer to every map and ticket by its title, never by a bare id, number or slug, with the link inside the name. Keep assets created while resolving linked from the issue, not pasted into it. Keep the Map or Notes block of standing preferences and the skills every session should consult; carry execution into the map through its Notes.

Working session:

Charting: create the tickets first, then wire blocking and cross-references in a second pass with real ids. Use the tracker's native blocking relationships; the frontier is open, unblocked, unclaimed children. Keep wayfinder to labels only, never triage labels such as `ready-for-agent`. Use the tracker-specific wayfinding operations for the tracker in use; default to a local markdown tracker, and ask for setup if none is given.

1. Read the index, not every record. Compare it with recent changes, because others may be editing.
2. Take one unblocked, unclaimed question and claim it (assign it to yourself) before starting, so concurrent sessions skip it. Resolve no more than one ticket per session; research tickets are the exception. Independent research lookups may run side by side as parallel subagents, pushed to a throwaway `research/<name>` branch with no pull request, only under the existing coordinator.
3. Record answer, evidence, date, who decided and what would reopen it. Post the resolution comment, close the issue, append a context pointer to Decisions-so-far, and add the index line.
4. Update what the answer touched: phrase newly clear questions, withdraw ones it made moot, and move anything past the end point to **Ruled out** with a reason. If it contradicts a settled answer, reopen that one openly.

Example: moving a clinic's bookings to a new system. "Which system owns a booking during the changeover?" is open. "Something about reminders" stays hazy until that is answered. A patient app is ruled out, because the end point is a migration plan.

Stop after charting; charting hand-resolves nothing. Stop when nothing open or hazy stands before the end point. Hand over the settled list and constraints as input for a spec. Feeling ready to build is a sign to check that list, not permission to start.

## Write a questionnaire for the person who holds the answer

Use when a decision waits on what someone else knows. Ask the user one question at a time, in one exchange each, rather than grilling them on the subject itself. Ask only about sending it, and skip what is already known: who will answer and what they know, then what the user must be able to decide afterwards. Do not quiz the user on the subject matter. Check available records first; do not spend someone's time on a fact you can look up.

1. List the decisions that are stuck and the missing fact behind each. Drop any question whose answer would change nothing.
2. Write one idea per question in the reader's own terms. Ask for a recent real case, a number with its unit and period, or a choice with "other" and "don't know". Avoid wording that suggests the answer you hope for.
3. Order by what you most need if they stop halfway. Group by topic past about six questions. Explain why you ask only when a reader might take the question the wrong way.
4. Leave visible room for each answer: an answer stub beneath each question. Example of a well-formed question with its stub and why it matters: "Q4. On last week's busiest day, when did the final van leave? ___ Why: it sets the cut-off time directly."

```text
Title and the decision this feeds
Purpose
From / to / how the answers will be used / reply by / honest time needed
Context: one short paragraph for someone outside the project
How to answer: deadline, effort, partial answers, "I don't know"; mark guesses; say who else would know
Theme sections, questions most important first
Anything else? (closing catch-all)
```

Example: to choose a delivery cut-off, ask a depot lead "On last week's busiest day, when did the final van leave?" rather than "Is 4 pm realistic?" The first gives evidence; the second invites a polite yes.

Test it by answering as the reader with only the page in hand. Each stuck decision needs at least one question, and no question should need private context. Remove confidential details the reader does not need. Write the questionnaire to `to-questionnaire-<slug>.md` in the current directory and report its path. Return the draft; the user sends it. When answers arrive, keep statements, guesses and gaps apart, and mark which decisions are now unblocked. Each question needs its answer stub; check each stuck decision against the questions before sending.
