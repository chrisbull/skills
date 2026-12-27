<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# State machines read from code

## Walk a state machine read from the code

Draw a state machine that lives in the user's code (a reducer, an XState config or a `transition()` function) from the code itself. Walk every state the code can reach, and show each broken rule as a path the reader can replay. If no file or feature is named, ask which machine to draw.

**Steps**

1. **Gather.** Find the step (reducer, XState config or `transition()`), the shape of its state, and every event that reaches it. Cite each with `file:line`.
2. **Model.** Import the step from the repo. Copy a step as a hand model only when it does I/O, and say which steps were copied.
3. **Rules.** Before drawing, propose one to three rules in the user's words, each naming the state it must reject. Agree them in the chat first.
4. **Render.** Fix every ✗. Read the Page line: states, broken rules, dead ends and events that never fire. Place up to about 12 states by hand; past that, use `auto`.
5. **Prove.** Replay each broken rule's path against the real code. The last replay caption lists the events. Write the path as a one-line script or a test file the user can keep, then run it. The replay shows the rule that breaks soonest; for another rule's path, render with that rule alone. A path that does not reproduce is a bug in the model: fix the model, never the rule.
6. **Hand off.** One line per broken rule (the rule, the path, the test), then the dead ends, the events that never fire, and what the model leaves out: timers, retries, a second user, the network.

**Source format**

- Place the states as `<ve-node>` children of a `<ve-flow>`, plus a `<script type="text/plain" model>` child. The render writes the arrows and steps from the walk, so a flow with a model has no `<ve-edge>`.
- `import … from` names files by path from the repo root, never from the page. Imports outside the root, and secrets-named files, are refused. A `.ts` file works if its relative imports carry real extensions and it uses no `enum`, `namespace`, parameter properties or path aliases. Log with `console.error`, never stdout.
- `init` is the first state, as plain data (objects, arrays, strings, numbers, booleans, `null`).
- `events` maps each event, in the reader's words, to a step: `s => next state`. A step that returns the same state draws no arrow. A model that imports no code may not use plain function events, because there is nothing to cite; refuse them.
- `rules` maps each rule to `{ holds, fails }`. `holds(s)` is true while the rule holds; `fails` is a state it must reject. A rule that holds on its own `fails` state is an error, and a rule that cannot fail is not a rule.
- `state` maps each state to the node that draws it. For parallel parts it returns an object of region to node id; each part's nodes sit in a `<ve-region id label>`, and each part gets its own arrows.
- Write `init`, `events`, `rules` and `state` as plain assignments, not `const`. Helpers are fine.
- A step with I/O cannot be imported. Write it as a hand model: `{ when, then, at: "path:line" }`. `when` is optional; `at` is required and must name a line that exists.
- `<ve-flow auto>` lays out the whole walk from the model alone. Its labels are the `state()` ids, so return readable ones.

**Stepper figures**

A stepper figure has one walked flow, and only one: its markup, figcaption and the `ve-cap` and `ve-player` conventions follow the level-2 plan drawing rule in "Compare options or plan a change". Step k shows what k − 1 events reach. When a rule breaks, the last step lights the shortest path to it.

**What the render does**

- It runs the model in a separate Node process with a 10-second limit, walks from `init` (at most 2,000 states) and draws by `state()`.
- Marks: `breaks` (a reachable state where a rule fails; red, dashed); `may-break` (a state from which a failing state is reachable; amber); `bug-path` (on the shortest path; the accent line); dead end (dim, dashed; with `auto`). When a combined state breaks, mark both the Stopped and the Loud part.
- The caption reads "walked from `src/player.ts`", or "walked from a model of `src/mixer.ts`" when any step is copied.
- The Page line gives one line per machine, for example: `machine from src/player.ts · 4 states · 1 of 2 rules breaks in 1 step · 1 dead end · "you press mute" never fires`. The Page line counts whole states; the replay counts nodes per region.

**Parallel regions and layout**

- Adjacent-row regions fit. Side-by-side regions need a free column for the labels of lifted arrows.
- Lift an arrow when every other region node takes the same event to one node. Warn when that node is not at the end of its row.
- Warn when an event label is wider than its arrow gap. Advise short event names and states a column apart.

**Errors and fixes**

- A rule that cannot fail: fix its `holds` or `fails`.
- A reached state no node draws: add the node. A drawn node no path reaches: remove it or find the missing event. A region-state mismatch: fix the `state()` return.
- Six or more undrawn states: use `auto`. More than 2,000 states: model less. A throwing step, a bad hand-model `at` line, or a model over 10 seconds: fix the step.

**Judgement**

- Agree the rules with the reader first. A rule nobody asked for proves nothing they care about.
- Keep a broken rule on the page as a finding, with its path. Never weaken the rule or the model to make it pass.
- State what the model leaves out, in the caption or a note. A walk is complete only for the events it was given.
- The model is your own code and runs with your permissions; the import check is not a sandbox. On MCP, models run only when the server is started with the run-models setting on.
