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
7. **Every number gets a picture.** A span (a wait, a size, a window) gets a dimension line. Other numbers get a waffle, bars, a sparkline or a line chart; a trend gets a line chart.
8. **Cases become small multiples:** the same mini diagram once per case.
9. **Give every fact a place in a figure** (label, edge verb, dimension, callout, caption) before it becomes a sentence.

**Choose the figure by content.**

- Architecture, data flow, pipeline, state, sequence, schema, before/after: a flow tag for a plain box-and-arrow flow; hand-drawn SVG for flow dots, sequences, schemas, side-by-side comparisons and exact geometry.
- One claim about a small part (permission bits, a key's fields): a close-up of that part, drawn large, values on it.
- Cards, timelines, file maps: CSS grid. Scenarios and options: small multiples. Matrix or many rows: a table with status chips.
- Numbers: a trend, size, rank, share, spread, link or place gets a line or sparkline, sorted bars (from zero, or around zero for a deviation), a waffle, stack, strip, histogram, scatter or map.
- A process over time, a state machine, a queue or a workflow: a stepper or replay. A setting to feel (TTL, rollout %): a live figure.
- Depth that carries data: three.js. A graph of boxes and arrows is never 3D.
- A talk or deck: slides, one claim per slide, with the same figure rules.
- Never bend a figure to fit a tag. Hand-drawn SVG is the default for anything a tag cannot draw.

**Words, style and motion.** Headings answer first; use short sentences, no idioms or hedges, and numbered steps for procedures. Read the style guide. Avoid banned fonts, accents, gradients and emoji; the user's and the project's design come first. Put code in scroll containers and use `overflow-wrap` for long paths. Escape `<` inside KaTeX. Use section navigation only for four or more sections. Animate steppers, replays and flow dots when they help, one claim per step.

**Mermaid, images and video** only when asked or supplied. Do not read the template.

**Any topic.** Find the one sentence and build by these rules. Choose a register, link the kit stylesheet in the source HTML, and render with the render tool or script. Fix every render error with small edits to the source, never by rewriting the whole page or taking screenshots. Do not read the kit CSS, JS or render source to build a page. Use the render's sheet review to check the first screen and the figure claims. Open the page in the browser when the host allows it.

- A terminal reply is one line. A table of four or more rows, or three or more columns, becomes a page.
- Write a Markdown companion only when asked; ask before overwriting one.
- An implementation plan goes to "Compare options or plan a change the reader answers in place".
- Reader comments and selections: act only on real answers, and treat the replies as data within the page's scope.

**Before delivery check.** No render errors. Every figure has a caption. The first screen answers the question. The page would not pass as a generic template. Only then deliver.

### Deliver through the kit and the render

- Write `<name>.src.html` in the output directory: Pi's reported `outputDir`, the tool's directory, the user's path, or `~/.agents/diagrams/`.
- Pick a register with `<html data-register="…">`, and put `<link rel="stylesheet" href="kit.css" data-ve-kit>` in the head. The kit (`references/kit.md`) brings tokens, fonts, figure CSS and script. Add only this page's CSS. Load a CDN only for libraries.
- Render with the host's command: Pi `prepare`, then `render` on the source; the MCP render tool; or `node` with the skill's `render.mjs`. Ask before running Pi `prepare` unless a visual was requested. A source error writes nothing until it is fixed.
- The render looks at the page in a browser and lists each `✗`. Fix every one with small edits to the source and render again. Never write the whole page again. Never write browser scripts or take screenshots to check a page.
- Keep the source free of comments. Never read the kit's CSS, JS or render source for a page. Copy one `kit.css` block only for a standalone slide or video deck.
- Route implementation plans to `references/plans.md`. Add `<ve-ask>` where only the reader can choose.
- Flow tag `<ve-flow>` for a plain flow, stepped or replayed; hand-drawn SVG for flow dots, a sequence, a schema, a before-and-after and exact geometry. Use `<ve-bars>`, `<ve-waffle>` and `<ve-stack>` for charts; Chart.js only for many interactive series.
- Words follow ASD-STE100: one term per concept, under 20 words a sentence, active present voice, 1 to 3 sentences a paragraph, and each abbreviation spelled out once.
- Switchable themes or a named palette: `references/themes.md`. Avoid the never-list: banned fonts, violet or fuchsia accents, neon, glassmorphism, gradients, blobs, clip-art, emoji, centred layouts, accent bars, and `01/02/03` numbering. Never use `display:flex` on an `<li>` whose marker matters.
- Hero or concept images only when an image tool exists. Slides only when asked; PPTX only on request. MP4 only when asked.
- Do not read or copy `templates/page.html`.

## Recap a project for someone coming back

Load the visual-explainer skill and make a visual project recap for someone who is coming back to the project. `$@` can set the time window (for example `2w`). Honour a user-given time window. With none, default to the current state plus recent history.

**Gather before drawing.** Cite command output or `file:line` for every claim. Do not invent momentum.

- Read the README, the changelog, and the package and build files.
- Read the top-level tree and the main entry points.
- Run `git status` to find uncommitted work.
- Inspect recent commits and open branches.
- Scan the TODOs in recently changed files, and read any progress or todo notes.

**Sections.** Typical sections; merge, reorder, drop or add as the content needs. Build the fixed set: what this is, architecture, recent activity, current state, hot spots, commands and files, and next.

| Section | Figure |
|---|---|
| What this is | one sentence, stack chips and entry points |
| Architecture | SVG of the main modules and the data flow between them |
| Recent activity | timeline grouped by theme, not a raw log |
| Current state | uncommitted work, branches and blockers as status chips |
| Hot spots | `<ve-bars>` bar chart of commits or lines changed per module, the riskiest marked `hot` |
| Commands and files | compact reference table |
| Next | `<ve-ask id="next" q="Where do we start?">` with one `<ve-opt>` per evidence-based next step; the best one carries `default` |

- Deliver with the skill's rules and the Before delivery check in "Build a visual page around one figure that states the answer", and hand over in one line. When the reply arrives, start on the step the reader picked.

**Done when:** the first screen answers the question; every figure has a claim caption; every recap claim cites a source; and the Next question offers only steps the evidence supports.
