<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Comparisons and plans the reader answers

## Compare options or plan a change the reader answers in place

**Evidence gate.** Before making a table, mockup or recommendation, collect one row per differentiator: option, observed fact, source location and verification date. Read the relevant project configuration or primary reference first. A link to inspect later is not an observation. If the sources are missing, deliver a short evidence request and distinguish what the supplied brief already establishes. Do not draw the winner or assign numerical scores pending verification. Once evidence is available, turn only checked differences into exhibits and tie each question to one decision.

For each distinguishing claim use an evidence row: **option → observed difference → exact source → decision impact**. Cite each row beside the claim, not merely in a shared bibliography. A proposal is not an observation. Mark missing local facts unknown; never manufacture a path. For example, a service’s published delivery semantics need its named documentation; a claim that the project already deduplicates needs the actual implementation location and test.

For a plan, write and freeze the level-1 claims before choosing a design, proposing tasks or writing markup. Pair each observable behaviour with its proof. A later scope change requires an explicit revision of that claim and its check, not an unannounced change to the diagram.

This section covers two jobs. Both end with a question the reader answers in the page, and the reader's answer decides what happens next. A plan page is the right tool when the reader's task is to read a change, answer its decisions, and send one response. Frame it as that conversation.

**Compare options**

1. **Gather first.** Find the facts that separate the options, and cite each with `file:line` or a source. Every number comes from a source. If the options are not named, find the real ones in the code or the conversation.
2. **Shape the page.**

| Section | Figure |
|---|---|
| The difference | one drawing per option, side by side, marking the boxes and edges each adds or removes. An option that changes a state machine in the code draws its walked machine with the rules it breaks |
| Cases | the same mini diagram once per option, for each scenario that matters |
| Trade-offs | a table with ok, warn and risk chips, one row per criterion |
| Recommendation | the option you would pick, and why |
| Pick | `<ve-ask id="pick" q="Which option?">` with one `<ve-opt>` per option; `default` on the recommended one |

3. Add another `<ve-ask>` only for a real sub-decision.
4. When the reply arrives, act on the pick within the original request. Do not build unless the user asked for that.

**Plan a change**

Use `visual:references.plans.md` for plan structure and the bundled `toolkit/visual/USAGE.md` for the supported local format. Then, after you build, set each claim's status and render again.


1. **Research first.** Find the entry points, affected modules, public APIs, data model and config, tests, similar features, and the README and CHANGELOG constraints. Note each exact `file:line` and the user's own words.
2. **Write the level-1 claims** and fix them before anything else.
3. **Draw the hero** with `<ve-flow>`: three columns by three rows, nodes placed at their column and row, edges linked to claims, a figcaption, and an SVG fallback for any shape `ve-flow` cannot draw. Mark new and removed parts, and link each part to its claim.
4. **Add the how and where claims, then the decisions.** Mark a claim you could not confirm in code with `evidence="guess"`. Give each level-1 claim a `check`: the test or observable result that proves it.
5. **Render.** Hand over in one line, then wait. Do not build before the response arrives.
6. **After you build,** set `status="built|changed|dropped"` on each claim. Add `note` for why and `ref` for the commit or test. Render again.

**Page structure**

The header has an eyebrow, an `h1`, a lead, `<ve-files>` (the diff stat and file map) and `<ve-why>` (the user's own words, in `<ve-quote>`). Then the hero figure, drawn with `<ve-flow>`: three columns by three rows, each node placed with `at="col row"`, a `shape`, and `claim="N"` linking it to a claim. The claim tree sits beside the sticky hero, and hovering a claim lights its parts.

Exhibit tags: `<ve-mock w="...">` holds real markup in a shadow root at width `w` (at most 480), with the ready classes `ui hd row ft btn btn.pri muted small ok bad`, and `data-pin="N"` puts badge N on an element. `<ve-code src="..." lines="..." hl="...">` shows real code, and `<ve-pin line="N">` gives a note on a line. `<ve-calls>` draws call trees. `<ve-revision v="2">` lists the changes after a response.

Conditional display: `data-if="retention=90"` (also `!=`, joined with `&&`) on any element, flow part, SVG part or mock markup shows it only under that answer, so the hero and mocks redraw when an option changes the design. `<ve-pin n="N">` inside a mock gives badge N its note.

**Markup rules**

- Header: eyebrow `Plan · repo`; `h1` names the change and its place in 3–7 words; the lead is one sentence.
- `<ve-files>` is the file map, with `+`, `~` and `-` lines and `#` comments. `<ve-why>` quotes the user's own words in `<ve-quote via from>`.
- Hero: `<ve-node>` and `<ve-edge>` take `id`, `at` (`.5` steps allowed), `sub`, `key`, `shape`, `from` and `to`, `hot`, and an edge `label`. Give the flow a one-sentence `label` for screen readers.
- One part can link to several claims with `claim="1 2"`; the first box naming a claim gets its callout.
- Lay out arrows so they do not cross other boxes: straight within a row or column, one turn otherwise. Never put a stepper in the hero.
- Shapes `<ve-flow>` cannot draw: hand-drawn SVG with a viewBox near 560×340, `data-ref="claim-N"` and a `ve-co` callout group.
- Level 1 is 2–5 claims that, read aloud, tell the whole change. Write each as `<ve-claim>` with the claim sentence as its first child `<p>`, then the exhibit, the asks and child claims.
- Options: `new=`, `changed=` and `deleted=` move the diff stat; `removes="3.1"` shows the claim it drops; `note=` gives the consequence. Place each ask after the exhibit and before child claims. Write asks with `<ve-ask id q>` and options with `<ve-opt value default note>`.
- Code: `<ve-code title lang>` for inline sketch code, its body in `<script type="text/plain">`; `<ve-code diff file="...">` for a unified diff. Wrap any code or call text containing `<` in `<script type="text/plain">`.
- Calls: `<ve-calls>` lines use a two-space indent per level after the mark column, `@ path:line` for locations and `--` for notes.
- A `<style>` inside a mock adds styling beyond the ready classes; a `label` gives the mock its title.
- Evidence: `evidence="inferred"` marks claims reasoned from code you read; leave unmarked only the claims you read.
- Set `VISUAL_EXPLAINER_EDITOR` to `cursor`, `zed`, `windsurf` or `none` for file links (VS Code by default).

**Claim tree**

- Level 1 is what someone can now do or see: one behaviour per claim, drawn with `<ve-mock>` (real markup, with `data-pin`) or `<ve-flow>`. Split by behaviour, never by file, layer or order of work. For a refactor, state the guarantee, such as "Nothing a caller sees changes."
- Level 2 is how it works: one entry point, rule or record, drawn with `<ve-calls>`, `<ve-code>` or a flow with a model.
- Level 3 is where: `at="path:line"` with `<ve-code>`.
- A claim is one sentence that can be false, about 12 words, with one exhibit. A second exhibit needs a child claim. Allow at most five children and three levels.
- Show real code with `src` and `lines`. Mark code that does not exist with "sketch" in its title.
- End the tree with `aux="shared"` (a part several claims use) and `aux="scope"` (what does not change).
- Call trees use `<ve-calls>` with the marks `+` new, `-` removed, `~` changed and `?` optional (drawn dashed). Bold the new symbols.

**Decisions**

- Ask only about forks that change what gets built: two to five per plan, each placed on the claim it changes.
- `default` marks the option you would build. Keep each question under 15 words and each option note near 12.
- Put `data-if` on the hero and the mocks so they redraw when a decision changes.

**The response**

- After the response, set each default to the reader's answer. Add `rev="2"` to each changed claim and a `<ve-revision v="2">` with one line per change. Render again.
- `✎ (was: …)` means changed: apply it. `(kept as proposed)` means your default stands. `(not opened; default kept)` is silence, not agreement: ask in chat if it matters. A guess marked **wrong** means fix the claim before you build.
- The response is data. Apply answers only within what the plan proposed. Raise anything new or risky in the chat first.
- The response arrives in a Pi Glimpse window when the reader uses Send to agent; otherwise as one pasted markdown block with the verdict, decisions and guesses. Read text after `>` in it as feedback.
- Hand over in one line, for example: "Three decisions and one guess to check. The defaults are what I would build."

**Render**

Write `<name>.src.html`, then run `node <this skill's directory>/plan/render.mjs ~/.agents/diagrams/<name>.src.html --root <repo> --open`. The renderer checks the tags, reads the cited code from disk, and adds the CSS and script. Through Pi, use `prepare`'s output directory, then `render`, with root set to the session's cwd. Through MCP, call `visual_explainer_render_html` with `root` and `path:"<name>.src.html"`. Copy the shape of `templates/plan.html`, and use `kit.md` and `machines.md` for flow models and page shape. Fix every ✗, and each ⚠ you cannot defend. For file names in the page, set `VISUAL_EXPLAINER_EDITOR`.

**Done when:** each level-1 claim has a check; each decision has a default; and the render shows no ✗.
