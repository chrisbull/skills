# Decisions that outlast one session

Planning here produces answers, not the deliverable. Keep notes inline unless a file or tracker is authorized. Never answer on behalf of the person who owns a decision, and never contact anyone.

## Chart open decisions for work too big for one session

Use when the goal is large and the route is unclear. First name the **end point** in one or two lines: a spec ready to hand over, a choice made, or a migration plan. It fixes the scope. Then scan broadly for open choices before going deep on any one. If they all fit in this session, skip the chart and settle them now.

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
- **Live or alone?** Mark each open question HITL (the owner must take part live) or AFK (the agent can finish it alone). The agent never answers for the owner's side of a HITL question.
- **Chores feed decisions.** A chore records the facts later decisions depend on, such as where a credential is kept, a new address or a row count.
- Store each answer once, in its record. The index gives the gist and the link. Refer to questions by name, since a row of bare numbers tells a reader nothing.

Working session:

1. Read the index, not every record. Compare it with recent changes, because others may be editing.
2. Take one unblocked, unclaimed question and claim it before starting. Settle one discussion per session. Independent lookups may run side by side only under the existing coordinator.
3. Record answer, evidence, date, who decided and what would reopen it. Close it and add the index line.
4. Update what the answer touched: phrase newly clear questions, withdraw ones it made moot, and move anything past the end point to **Ruled out** with a reason. If it contradicts a settled answer, reopen that one openly.

Example: moving a clinic's bookings to a new system. "Which system owns a booking during the changeover?" is open. "Something about reminders" stays hazy until that is answered. A patient app is ruled out, because the end point is a migration plan.

Stop when nothing open or hazy stands before the end point. Hand over the settled list and constraints as input for a spec. Feeling ready to build is a sign to check that list, not permission to start.

## Write a questionnaire for the person who holds the answer

Use when a decision waits on what someone else knows. Ask the user only about sending it, one question at a time, and skip what is already known: who will answer and what they know, then what the user must be able to decide afterwards. Do not quiz the user on the subject itself. Check available records first; do not spend someone's time on a fact you can look up.

1. List the decisions that are stuck and the missing fact behind each. Drop any question whose answer would change nothing.
2. Write one idea per question in the reader's own terms. Ask for a recent real case, a number with its unit and period, or a choice with "other" and "don't know". Avoid wording that suggests the answer you hope for.
3. Order by what you most need if they stop halfway. Group by topic past about six questions. Explain why you ask only when a reader might take the question the wrong way.
4. Leave visible room for each answer.

```text
Title and the decision this feeds
From / to / who will see the answers / reply by / honest time needed
Background: one short paragraph for someone outside the project
How to answer: partial is fine; mark guesses; say who else would know
Questions, most important first
Anything we should have asked?
```

Example: to choose a delivery cut-off, ask a depot lead "On last week's busiest day, when did the final van leave?" rather than "Is 4 pm realistic?" The first gives evidence; the second invites a polite yes.

Test it by answering as the reader with only the page in hand. Each stuck decision needs at least one question, and no question should need private context. Remove confidential details the reader does not need. Return the draft; the user sends it. When answers arrive, keep statements, guesses and gaps apart, and mark which decisions are now unblocked.
