<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Draw figures by hand, with tags and motion

## Draw figures by hand, with tags and motion

Use hand-drawn inline SVG for any figure a tag cannot draw. Sketch it in ASCII first, then turn the columns and rows into coordinates. Add motion only where it shows a process, a flow or a change of state.

### Hand-drawn SVG

- **Grid.** Keep boxes 40 units or more apart, in columns about 240 apart. Draw edges orthogonally (`M x y H x V y`). Put each edge label 9 units above its line.
- **Labels.** Labels are 14 units or more, so they stay readable on a phone. SVG text does not wrap: keep lines to about 18 characters and take a second line with `<tspan x="…" dy="1.2em">`.
- **Density.** Over about 12 nodes, draw a 5–8 node overview and put the detail in cards or a second figure.
- **Boundaries.** A process, network or trust zone is a dashed `rect.ve-bnd` with a `text.ve-bnd-t` tag at its top left.
- **Shapes.** A shape says what the thing is: a rect for a service, a cylinder for a datastore, a rect with three short dividers for a queue, a dashed rect for something optional or down. Add a glyph (`.gl`, 16 units, top left) only when the name does not say the kind. Never use emoji.
- **Edges.** Solid = sync call. Dashed = async or optional. Thick glowing accent = the path the figure is about. Red ✕ = blocked. Every arrow gets a verb.
- **Sequence.** One column per actor with a thin lifeline. Time runs down. Label each arrow with its call.
- **Schema.** One box per table, key fields in mono, crow's-foot ends for many.
- **Dimensions.** A number that measures a span sits on that span. Draw two extension lines, a dimension line and a 45° tick at each end. The value is centred 6 units above the line, never on it. Chain spans that add up on one rail, with the total on the next rail out. Give the one dimension that carries the claim `.is-key`.
  Markup: `<g class="ve-dim"><path class="ext" d="M120 300V322M380 300V322"/><path class="ln" d="M120 316H380M116 320l8-8M376 320l8-8"/><text x="250" y="310">9 ms</text></g>`
- **Callouts.** A numbered circle whose leader line ends on the point it names. Use 3–6 per figure. In a stepper, callout N is step N. Otherwise list the callouts under the figure as one-line notes.
- **Before and after.** Draw one figure in the same coordinates, with a toggle (`button[aria-pressed]` flips `figure[data-view]`). Added parts use the ok stroke; removed parts a dashed risk stroke. For a static page, draw two panels at the same scale.
- **Small multiples.** The same diagram once per case, in the same coordinates, so only the difference shows. The changed part takes the case's status colour. Each card holds a chip, a short title and the mini diagram, and no sentence.
- **Charts.** `<ve-waffle>` for "N of 100", `<ve-bars>` for two to five values, `<ve-stack>` for a share of a whole. A trend is a sparkline: `viewBox="0 0 100 24"`, one polyline with `vector-effect: non-scaling-stroke`, and an `aria-label` holding the values. Axes use `.ve-axis`; their labels use `.ve-axis-t`.
- **Other shapes.** A file map is a nested `<ul>` in mono, each path with a status chip and a count such as `+12 −3`. A timeline is a CSS grid with one rail and dated nodes; the newest gets the accent.
- **Mermaid and images.** Use Mermaid only when the user asks or supplies the source: put it in `<pre class="mermaid" aria-label="…">` inside a frame. Mermaid does not step, so draw a moving figure by hand. Use an image only for a hero or concept art, and only when an image tool exists, never for data or structure. Put `<img src="hero.png" alt="…">` in the source, and after each render replace the src with a base64 data URI. Never write base64 yourself.

### Motion

- **Rules.** Blocks rise in once. Dots move at the real rate. Steps reveal parts. A replay runs one event per step. No parallax, scroll-jacking or decorative loops. Animate only `transform`, `opacity` and `stroke-dashoffset`: `fast` for hover, `med` for state, `slow` for steps. Shadows only on raised nodes and overlays. Under reduced motion, show the final state. Never autoplay.
- **Flow dots.** Show direction and volume when traffic moves, with spawn intervals at the real split (intervals of 420 and 7000 show about a 94 to 6 split). Routes pass through node centres. Use one moving layer per page.
- **Stepper.** Each step brings parts forward with a one-line caption. `data-s="N"` shows a part at step N; a path draws in with `pathLength="1"`. For a scene player, add `ol.ve-cap > li[data-n="1/5"]`, buttons `data-go="-1"`, `data-play` and `data-go="1"`, and an `input[type=range]`. Steps equal the number of `li`, and `data-s` counts from 1. Open on the last step, the complete picture; Play replays from step 1. One claim per scene, and something visibly changes at every step.
- **Replay.** Each step is one event. The caption says what happened and cites the guard that fired: `miss → fetch, because the TTL expired (cache.ts:48)`. Never invent the reason. Pick 6–12 events that carry one claim; show another branch as a second stepper. If the events come from a real run, say so in the figcaption. Tokens (`.ve-tok`, `offset-path`) run once: `--dur` sets the run (900 ms), and `--d` staggers a burst about 150 ms apart. `.ve-at` shows parts that come and go; `.ve-vals` holds one value per step; `rect.ve-slot` (`.is-on`) fills a shared resource. A machine read from code is walked, not replayed.
- **Live figure.** One to three controls, each changing something the reader cares about. One pure `model(settings)` feeds the figure, numbers and sentence. Default to the real current value, marked on the scale. Hide the controls in print. Show the formula in the caption or a `<details>`; label a simplified model "illustrative", and never copy production logic.
- **Three.js.** Only where depth carries data (embeddings, spatial layouts, height as a quantity, geometry), never for a graph of boxes and arrows. Use a `.frame` with a fixed aspect ratio, `role="img"`, an `aria-label`, a `Fig. N` caption and a text fallback with the key numbers. Pin the import map to a version (the source uses three 0.186). Colours from the page tokens; `CSS2DRenderer` labels; one directional and one ambient light; no bloom, fog or particles. `OrbitControls` with damping, zoom limits and "Reset view"; open on an angle that shows the answer; auto-rotate only until the first interaction, never under reduced motion. `setPixelRatio(Math.min(devicePixelRatio, 2))`, a `ResizeObserver`, and render only while visible.

**Done when:** each figure's claim is visible without its caption; the render lists no ✗ for it; and under reduced motion the figure shows its final state.
