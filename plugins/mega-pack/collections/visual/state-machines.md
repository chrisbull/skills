<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# State machines read from code

## Walk a state machine read from the code

**Executable finite walk.** After reviewing the actual local reducer, write a thin adapter that supplies its real initial state, every supported input and a collision-free key over the complete finite state. Never import untrusted code. Use the pure synchronous reducer, not a second model with guessed transitions. Example adapter contract: `playing`, `loud`, `muted` booleans and an event of type `TRACK_END`. Adapt the names and predicates to the agreed meaning. The edge check is on **every transition**, including transitions to already visited states.

```js
function walk(initial, events, step, key) {
  if (!events.length || events.length > 64) throw Error('require 1–64 finite inputs');
  const nodes = new Map([[key(initial),0]]), edges = [];
  const queue = [[initial, []]], seen = new Set([key(initial)]), broken = new Map();
  function inspect(state,path) {
    if (!state.playing && state.loud && !broken.has('loud while stopped')) broken.set('loud while stopped',path);
  }
  inspect(initial,[]);
  let reason = null;
  explore: for (const [state, path] of queue) {
    if (path.length >= 256) { reason = 'path limit'; break explore; }
    for (const [index,event] of events.entries()) {
      const next = step(structuredClone(state), structuredClone(event));
      const route = path.concat([event]), id = key(next);
      if (event.type === 'TRACK_END' && state.muted && !next.muted && !broken.has('unmuted on end'))
        broken.set('unmuted on end',route);
      inspect(next,route);
      if (!seen.has(id)) {
        if (seen.size >= 10000) { reason = 'state limit'; break explore; }
        nodes.set(id,seen.size); seen.add(id); queue.push([next, route]);
      }
      edges.push(`s${nodes.get(key(state))} -> s${nodes.get(id)} [label="e${index}"];`);
    }
  }
  const dot = ['digraph Walk {', ...edges, '}'].join('\n');
  return {complete:reason===null, reason, states:seen.size, violations:Object.fromEntries(broken), dot, nodes};
}
```

If `complete` is false, label the graph and all unproven properties incomplete and give the stopping reason. Keep confirmed counterexamples even when truncated. The returned `dot` is a Graphviz graph with numeric IDs only. Save it to a new `walk.dot`, check the graph size, render a small graph locally with `dot -Tsvg walk.dot` to an unused output, and pair it with the `nodes` key-to-ID legend and `events` indexed from zero. Label any filtered view and report omitted nodes and edges. Check that every event from each reachable state has an edge, including self-loops. Keep real user data out of the legend.

Use a stable primitive key, e.g. a JSON tuple with all finite fields in fixed order. Reject unsupported async or mutable transitions, bound the input alphabet and resource use, and mark a truncated walk incomplete. For each shortest counterexample replay its concrete event list in a reducer test. If the path fails to reproduce, correct the adapter, fixture or model and walk again. Keep the agreed rule unchanged; do not weaken it to turn a failed reproduction into a pass. For a negative control make an isolated double unmute on end while returning to a previously visited state. Confirm the edge check still fires, then restore it.

Do not call the drawing proof. Resolve every ✗, read the Page line and correct the model first. Save one repeatable test file per broken rule in the authorized project test location. Run each test against the real implementation, record the exact failure and rerun it after a fix. For a read-only review provide the proposed file contents and commands, marked not run.

Draw a state machine that lives in the user's code (a reducer, an XState config or a `transition()` function) from the code itself. Walk every state the code can reach, and show each broken rule as a path the reader can replay. If no file or feature is named, ask which machine to draw.

**Steps**

1. **Gather.** Find the step (reducer, XState config or `transition()`), the shape of its state, and every event that reaches it. Cite each with `file:line`.
2. **Model.** Import the step from the repo. Copy a step as a hand model only when it does I/O, and say which steps were copied.
3. **Rules.** Before drawing, propose one to three rules in the user's words, each naming the state it must reject. Agree them in the chat first.
4. **Render.** Fix every ✗ before reading the Page line. The Page line lists the states, the broken rules, the dead ends and the events that never fire on the page. Place up to about 12 states by hand; past that, use `auto`.
5. **Prove.** Prove each broken rule by replaying its path against the real code. The last replay caption lists the events. Save each replay as a test file and run it. The replay shows the rule that breaks soonest. To replay another rule's path, render with a single rule. A path that does not reproduce is a bug in the model: fix the model, never the rule.
6. **Hand off.** One line per broken rule: the rule, the path, the test. Then list the dead ends, the unfired events and the omissions: timers, retries, a second user, the network.

## Machine source, render and errors

Make the model boundary concrete. A synchronous single-user walk over only the listed inputs excludes real network timing, retry schedules, timers and concurrent edits unless those are explicitly modelled. Name those exclusions on the figure. Separately account for states visited but not visible. Never guess what unprovided application code actually does.

Describe the actual boundary, not just “some states omitted”. Name the states hidden in the drawing and count them separately from cases the model never explores. List the omitted events, data or environmental effects relevant to this example. If source data is missing, say which omissions are unknown and what evidence would settle them. Never equate an unshown state with an unreachable one.

**Source format**

- Place the states as `<ve-node>` children of a `<ve-flow>`, plus a `<script type="text/plain" model>` child. The render writes the arrows and steps from the walk, so a flow with a model has no `<ve-edge>`.
- `import … from` names files by path from the repo root, never from the page. Import paths are root-relative and carry real extensions, and they never use `enum`, `namespace` or path aliases; a `.ts` file works under those rules. Imports outside the root and secrets-named files are refused. Log with `console.error`, never stdout.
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

Per-error fix guidance:

| Error | Fix |
|---|---|
| A rule that cannot fail | Fix its `holds` or `fails`. |
| A reached state that no node draws | Add the node. |
| A drawn node that no path reaches | Remove it, or find the missing event. |
| A region-state mismatch | Fix the `state()` return. |
| Six or more undrawn states | Use `auto`. |
| More than 2,000 states | Model less. |
| A bad hand-model `at` line | Fix the line. |
| A throwing step, or a model over 10 seconds | Fix the step. |

**Judgement**

- Agree the rules with the reader first. A rule nobody asked for proves nothing they care about.
- Keep a broken rule on the page as a finding, with its path. Never weaken the rule or the model to make it pass.
- State what the model leaves out, in the caption or a note. A walk is complete only for the events it was given.
- Trust boundary: the model runs with the user's permissions. The import check is not a sandbox. On MCP, models run only when the server is started with run-models enabled.

### Details to cover

- Decide when to use a walked machine: the state machine lives in the user's code (reducer, XState config, transition()); a machine with no code to cite stays a hand-drawn replay.
- Omit data-s attributes from a flow with a model.
- Follow a complete worked example of a stepper figure with model, nodes, events, rules and state.
- Set the repo root with --root on the command line (default: session working directory).
- Avoid TypeScript parameter properties in imported code.
- Know that the walk compares whole states as JSON, so a coarser state() does not reduce the state count.
- Know that the render writes the walked-from caption itself.
- Keep node ids distinct across parallel parts.
- Merge several events between the same two states into one arrow with a joined label.
- Mark the first state alone when a rule already fails at the start.
- Leave out ve-cap captions or the ve-player so the render writes them, and match the step count when writing captions by hand.
- In a plan, treat a flow with a model as a level-2 exhibit drawn without the replay, with states placed by hand because auto draws only on a page.
- Know that auto output is a static drawing with no replay.
- Fix region errors: a node in no region, a region that is not a key of state(), or a region with no nodes.
- Reduce events or state fields when the walk exceeds 2,000 states.
- Diagnose import failures (path not found, or TypeScript that Node cannot strip) by fixing the code or writing a hand model.
- Diagnose a model timeout as a step that never returns or an import that waits on I/O.
- Diagnose an event or rule that throws at a reached state.
- Resolve the error from combining auto with hand-placed nodes by removing the nodes or dropping auto.
- Match exact error message texts and their line references to their meaning.
- Enable models on the MCP server by starting it with VISUAL_EXPLAINER_RUN_MODELS=1.
- Decide when to use a walked machine: the page draws a state machine that lives in the user's code (reducer, XState config, transition()); a machine with no code to cite stays a hand-drawn replay.
- Omit data-s attributes in a flow that has a model.
- Follow a complete worked example of a model figure (nodes with at/sub/key, import, init, events, rules, state, figcaption).
- Set the repo root with --root on the command line (default is the session's working directory).
- Rely on the render to write the 'walked from' caption automatically.
- Keep node ids different across parallel parts.
- Know that several events between the same two states share one arrow with a joined label.
- Handle a rule that already fails at the first state by marking that state alone (breaks at the start).
- Leave out .ve-cap captions or the whole .ve-player so the render writes them; captions written by hand must match the step count.
- Know that auto gives a static drawing with no replay.
- Recognize errors by their exact message text and script line reference.
- Fix import errors: path not found under root, or code that does not load as stripped TypeScript (fix it or write a hand model).
- Fix a model that does not finish in 10 s, caused by a step that never returns or an import that waits on I/O.
- Fix a rule that throws on a reached state.
- Fix region mismatches: a node in no region, a region that is not a key of state(), or a region with no nodes.
- Fix auto combined with hand-placed nodes by removing the nodes or dropping auto.
- Enable models on the MCP server with VISUAL_EXPLAINER_RUN_MODELS=1.

