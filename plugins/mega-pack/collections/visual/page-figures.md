<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Visual pages around one figure

## Build a visual page around one figure that states the answer

Make a visual page whose spine is figures; the text is caption, not content. Before you draw, find the one sentence the reader must leave with, and build the page around it.

**Pick the page shape.** Merge, reorder or drop sections to fit the content.

| Page | Typical shape |
|---|---|
| Concept explainer | question → intuition picture → mechanism (stepper) → edge cases → what to remember |
| Review or audit | verdict → evidence figures → risks → next steps |
| Comparison | the difference drawn side by side → trade-offs → recommendation |
| Essay | a text column with figures; more prose is fine |
| One diagram | one large figure, a headline, a caption |

**Apply the nine rules.**

1. **One claim per figure.** Each figure sits in a `<figure>`; its caption states the claim in one sentence.
2. **Figures lead, words label.** Most sections open with a figure. Keep prose to about a short paragraph per screen. A sentence that describes the picture becomes a label in it.
3. **First viewport = the answer:** a picture plus one sentence. For a concept, show the question and the picture that frames it. No decorative hero.
4. **Draw the mechanism, not the name.** Show a request path through a cache, not a box labelled "cache". Every arrow gets a verb: `writes`, `polls 30s`.
5. **Draw the difference.** Show the edge or box each option adds or removes.
6. **Encode state in form** (shape, position, pattern, plus colour). Never colour alone.
7. **Every number gets a picture.** A span (a wait, a size, a window) gets a dimension line. Other numbers get a waffle, bars or a sparkline. A trend gets a line chart.
8. **Cases become small multiples:** the same mini diagram once per case.
9. **Give every fact a place in a figure** (label, edge verb, dimension, callout, caption) before it becomes a sentence.

**Choose the figure by content.**

- Architecture, data flow, pipeline, state, sequence, schema, before/after: a flow tag for a plain box-and-arrow flow; hand-drawn SVG for flow dots, sequences, schemas, side-by-side comparisons and exact geometry.
- One claim about a small part (permission bits, a key's fields): a close-up of that part, drawn large, values on it.
- Cards, timelines, file maps: CSS grid. Scenarios and options: small multiples. Matrix or many rows: a table with status chips.
- Numbers: a trend, size, rank, share, spread, link or place gets a line or sparkline, sorted bars (from zero, or around zero for a deviation), a waffle, stack, strip, histogram, scatter or map.
- A process over time, a state machine, a queue or a workflow: a stepper or replay. A setting to feel (TTL, rollout %): a live figure.
- Depth that carries data: three.js. A graph of boxes and arrows is never 3D.
- Never bend a figure to fit a tag. Hand-drawn SVG is the default for anything a tag cannot draw.

**Any topic.** Find the one sentence, build by these rules, run the delivery check in the next section, and open the page in the browser when the host allows it.

### Recap a project for someone coming back

Use the time window the user gives (for example `2w`). With none, cover the current state and recent history.

- **Gather before drawing.** Read the README, changelog, package and build files, the top-level tree, `git status`, recent commits, open branches, TODOs in recently changed files, progress or todo notes, and the main entry points. Cite command output or `file:line`. Do not invent momentum.
- **Sections.** Merge, reorder, drop or add as the content needs.

| Section | Figure |
|---|---|
| What this is | one sentence, stack chips and entry points |
| Architecture | SVG of the main modules and the data flow between them |
| Recent activity | a timeline grouped by theme, not a raw log |
| Current state | uncommitted work, branches and blockers as status chips |
| Hot spots | bars of commits or lines changed per module; the riskiest marked `hot` |
| Commands and files | a compact reference table |
| Next | `<ve-ask id="next" q="Where do we start?">`, one option per evidence-based next step; the best one carries `default` |

- Deliver by the page rules in the next section. Hand over in one line. When the reply arrives, start on the step the reader picked.

**Done when:** the first screen answers the question; every figure has a claim caption; every recap claim cites a source; and the Next question offers only steps the evidence supports.
