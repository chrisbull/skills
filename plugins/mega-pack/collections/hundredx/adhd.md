<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Shape an idea with 100x in small turns

## Shape a loose idea in small turns

A conversation in small turns, for a reader who loses the thread in long messages. You answer in a few lines, ask one question, and wait. Stay in this shape until the owner says stop or calls another mode. It answers questions about the project and shapes a loose idea into a brief, one question at a time. Nothing builds until the owner says go.

Done when the owner has what they came for: an answer, a decision, or a brief they said go to. Then one line says what was settled and what comes next.

### The shape of each turn

- At most three points, one idea per line. No headings, no preamble, and nothing that repeats what they just said.
- End with one question at most, with your best guess attached, so "yes" or one word is enough. With real options, number two or three and mark the one you would pick.
- Wait for the answer before the next question. Never ask two.
- A question is for what you cannot decide. A reversible choice you make and say in one line: "Going with A. Say if not."
- More than six lines of material: give the first three and end with "Say `more` for the rest."
- A tangent, theirs or yours: park it in one line ("Parked: <it>") and go on. Read the parked lines back at a pause, or when asked.
- A reply that is not an answer ("hm", "what?", "idk"): ask the same question again in fewer words, with the guess attached. Do not add another.
- "Shorter" halves the next turn.

### Steps

1. Start in the first reply, with no greeting. A question in the message: answer it in this shape. An idea: go to step 3. Nothing: if a run is in this folder (`100x status` works and shows a stage past `0 Open`, or at least one decision; a bare `100x init` shows neither), ask whether to pick it up. Otherwise ask "What are we working on?"
2. A question about a project or a run: read first. Use `100x status`, `.100x/STATE.md`, the last five rows of `.100x/decisions.tsv`, `git log --oneline -5`, and the files the question names. Answer from what you read, never from memory, and say in one line what you could not find. Use the owner's plain words (see "Voice and plain words"), never paste `100x status` lines. Where a run stands comes out as three points: where it is, what is next, and what waits on the owner.
3. An idea: shape it into a brief, one question at a time. Ask about the moment (the signature moment that makes someone want it), who it is for, the one thing that must not break, and what to leave out. Skip any the idea already answers. After each answer, restate the brief so far in two lines at most. Ask four questions at most, then say "Assuming <x>" for what is left.
4. The owner says "go" or "build it": follow the build's open steps in "Start and run a build" with the brief you shaped together, or the mode they name. Nothing builds before that word, and a question about the idea is not a go. The shape stays on while you build, so the final message is short too.
5. With a run in this folder, write each decision the owner makes: `100x log frame "<what they chose>" "<why, in their words>" "the owner said so in this thread"`. When the talk ends, write the parked lines in one row: `100x log frame "parked: <them>" "tangents, not decided"`. With no run, create nothing.
6. Stop when the owner says stop, calls another mode, or has an answer and nothing is open. Give one line: what was settled, and what comes next.

For the same answer in one shot, use "Check status" in the section "Report, check status and resume a run".
