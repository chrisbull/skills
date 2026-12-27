<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Draw figures by hand, with tags and motion

## Draw figures by hand

Use hand-drawn inline SVG for any figure a tag cannot draw, with exact placement and the page's own tokens and fonts. Sketch it in ASCII first, then turn the columns and rows into coordinates. The kit's CSS and "Animate figures" cover styling and motion; read them when you draw.

- **Grid.** Boxes 40 units or more apart, in columns about 240 apart. Edges are orthogonal (`M x y H x V y`), and each edge label sits 9 units above its line. Over about 12 nodes, draw a 5–8 node overview and put the detail in cards or a second figure.
- **Labels.** 14 units or more, so they read on a phone. SVG text does not wrap: keep lines to about 18 characters and take a second line with `<tspan x="…" dy="1.2em">`. Warn when an edge label is wider than its gap; use short event names.
- **Boundaries.** A process, network or trust zone is a dashed `rect.ve-bnd` with a `text.ve-bnd-t` tag at its top left.
- **Shapes.** A rect is a service, a cylinder a datastore, a rect with three short dividers a queue, a dashed rect something optional or down. Add a glyph (`.gl`, 16 units, top left) only when the name does not say the kind. No emoji. Put a kind label above a node where it helps: fact, decision, state or effect.
- **Edges.** Solid is a sync call, dashed async or optional, a thick glowing accent the path the figure is about, a red ✕ blocked. Every arrow gets a verb. Number edges with `ve-co.q` badges that captions can cite.
- **Sequence and schema.** A sequence has one column per actor with a thin lifeline, time running down, and each arrow labelled with its call. A schema has one box per table, key fields in mono, and crow's-foot ends for many.
- **Dimensions.** A number that measures a span sits on that span: two extension lines, a dimension line and a 45° tick at each end. The value is centred 6 units above the line, never on it. Chained spans add up on one rail, with the total on the next rail out. The dimension that carries the claim gets `.is-key`.
  Markup: `<g class="ve-dim"><path class="ext" d="M120 300V322M380 300V322"/><path class="ln" d="M120 316H380M116 320l8-8M376 320l8-8"/><text x="250" y="310">9 ms</text></g>`
- **Callouts.** A numbered circle whose leader ends on the point it names; 3–6 per figure. In a stepper, callout N is step N. Otherwise list them under the figure as one-line notes.
- **Before and after.** One figure in the same coordinates with a toggle (`button[aria-pressed]` flips `figure[data-view]`): added parts in the ok stroke, removed parts in a dashed risk stroke. A static page gets two panels at the same scale.
- **Small multiples.** The same diagram once per case, in the same coordinates, so only the difference shows; the changed part takes the case's status colour. Each card holds a chip, a short title and the mini diagram, and no sentence.
- **Linked highlighting.** `data-ref` links a part across prose, nodes, edges and cards. A prose term gets `tabindex` so it can be focused. Two to four key terms per figure.
- **Flow dots.** Show direction and volume at the real split. Spawn intervals of 420 and 7000 give about 94 to 6: `<path data-flow="hit" data-every="420" d="…"/>`, `<path data-flow="miss" data-every="7000" d="…"/>`. Routes pass through node centres, and an invisible route can carry the dots. One moving layer, drawn after the edges and before the nodes.
- **Charts.** `<ve-waffle>` for "N of 100", `<ve-bars>` for two to five values with `hot` on the one that matters, `<ve-stack>` for a share of a whole. A trend is a sparkline: `viewBox="0 0 100 24"`, one polyline with `vector-effect: non-scaling-stroke`, and an `aria-label` holding the values. Axes use `.ve-axis`; their labels `.ve-axis-t`.
- **Other shapes.** A file map is a nested `<ul>` in mono, each path with a status chip and a count such as `+12 −3`. A timeline is a CSS grid with one rail and dated nodes; the newest gets the accent.
- **Page structure.** Four or more sections get the kit's `ve-toc` navigation, with a section id for each.

**Done when:** each figure's claim is visible without its caption, the render lists no ✗ for it, and under reduced motion the figure shows its final state.

### Details to cover

- Use inline SVG as the default figure, with exact placement and the page's tokens and fonts.
- Follow a worked ASCII grid example with sample x/y coordinates.
- Build the cylinder with the kit markup path.sh + ellipse.sh.lid.
- Run dimensions on rails beside the shapes, with the shortest nearest.
- Limit .is-key to one dimension per figure.
- Provide the g.ve-dots aria-hidden container that holds the dots, after edges and before nodes.
- Limit flow dots to one moving layer per page.
- Give one element several refs (data-ref="hit miss").
- Tie callout N to step N in a stepper by setting data-s on the circle and its leader.
- Write callouts with the kit markup (path.ann leader, g.ve-co with circle r=11 and text).
- Group before/after parts with .only-before and .only-after classes.
- Apply small-multiple status colour with .case[data-st], .is-st and var(--st).
- Use a small chart only for a number that does not measure a span, placed beside that number.
- Place the nav.ve-toc before main.
- Default to inline SVG for figures, using page tokens and fonts for exact placement.
- Build the cylinder with the kit markup path.sh plus ellipse.sh.lid.
- Mark the claim-carrying dimension with .is-key, limited to one per figure.
- Provide the g.ve-dots aria-hidden container for dots, placed after edges and before nodes.
- Give one element several refs in a single data-ref (data-ref="hit miss").
- Link buttons to figure parts through data-ref.
- Tie callout N to stepper step N by setting data-s on both the circle and its leader.
- Group before/after content with .only-before and .only-after classes.
- Apply small-multiple status color with .case[data-st], .is-st and var(--st).
- Place the ve-toc nav before main.
- Consult the companion references for kit markup and for steps, replays, live figures and 3D.


## Animate figures: steppers, replays, live figures and 3D

**Local fallback.** Before writing animation, list each discrete state, its visible explanation and its valid next and previous choices. For example a three-stop queue can show intake, validation, then storage. Back from storage restores validation, not intake. For a reviewed interactive implementation, open on step N (the complete diagram). On navigation clamp to [1,N]. For a simple cumulative stepper set each part’s visibility from `Number(part.dataset.s) <= current` on **every** change, including Back. For example, at step 3 of 5, parts 1–3 show and 4–5 hide; returning to 2 hides 3 as well. Do not just change the text or keep the entire drawing visible at earlier steps. Disable autoplay. In reduced motion show the complete picture with no transition. For the separate passive page include a numbered transcript and ordinary fragment links with descriptive Previous and Next text. Keep the whole sequence readable with scripts off. Test Tab, Enter, focus destination, both endpoints and reduced motion. Use the documented finite walk in `toolkit/visual/USAGE.md` for explicit transitions; passive source is not a JS runtime. A film is separate: use `animate.mjs` only for a reviewed, seekable, self-contained page.

Use a separate row for every frame: change in the drawing | one plain sentence explaining the cause | exact guard and source location. Write the captions themselves, not just the method. Preserve the supplied event count and attach each reason to the event it actually explains. For example, if expiry caused a fetch to fail, cite the expiry guard on that failure, not on a preceding miss. A later store or hit can be recorded even when the intervening recovery is unknown. State the run’s provenance in the figure caption. `toolkit/visual/examples/replay.src.html` is an illustrative offline transcript, not evidence for the user’s run. Keep the last frame to one claim too. If event history contradicts a transition, show the affected sequence as conditional. Mark each missing cause or guard as unknown; do not attribute a guessed condition to code you have not read. Animate only transform and opacity and show a complete still when motion is reduced.

**Caption example.** Illustrative trace only: T1 miss, T2 failed fetch, T3 store, T4 hit. Its supplied note G1 says the fetch failed because the deadline elapsed. These example IDs refer only to this paragraph.

1. “The lookup missed (T1). The trace does not record which guard caused the miss.”
2. “The fetch failed because its deadline elapsed (T2; deadline guard G1).”
3. “The value was stored (T3). No reason or recovery after the failure is recorded.”
4. “The lookup hit (T4). The trace does not identify the condition that allowed the hit.”

Use the actual source locations instead of example IDs. If the requester identifies a real run, say in the `figcaption` that these events came from that run and identify the supplied trace. Do not add a retry to bridge a gap.

Read this when a figure should change on the page. Choose the kind: a stepper, a scene player, a replay, a live figure, or 3D. Never autoplay any of them. The drawing itself follows "Draw figures by hand".

- **Stepper and scene player.** Each step brings its parts forward with a one-line caption. Parts take `data-s="N"` (shown from step N); a path draws in with `pathLength="1"`. A scene player adds `ol.ve-cap > li[data-n="1/5"]`, buttons `data-go="-1"`, `data-play` and `data-go="1"`, and an `input[type=range]` scrub bar. Steps equal the number of `li`; `data-s` counts from 1. It opens on the last step, the complete picture; Play replays from step 1. One claim per scene, with something visibly changing at each step. Insert the controls from JS and hide them in print, so print and no-JS show the final state.
- **Replay.** For a state machine, workflow or reducer, each step is one event. The caption says what happened and cites the guard that fired, when known. Never invent the reason. Keep every supplied event; when selecting examples from a longer trace, aim for 6–12 events that each carry one claim; show another branch as a second stepper or small multiples. If the events come from a real run, say so in the figcaption. Keep event evidence separate from causal evidence. Use “event — because [verified guard] ([path:line])” when established. Otherwise say “event — cause not recorded” and identify the missing guard. A failed operation followed by a success in the trace is not proof of a retry; flag the gap and ask for the intervening event. In the figcaption distinguish recorded events from invented examples.
- **Replay parts.** `data-s` may list steps: a part appears at the first and lights on each. `data-s="0"` draws it from the start, so the whole machine is drawn at 0 and the run lights its path: give every edge on a route the step and run one token along the joined path. Tokens (`.ve-tok`, `offset-path`) run once under the nodes, and slot-landing tokens go after them. `--dur` lengthens a run (900 ms default); `--d` staggers a burst about 150 ms apart. Parts that come and go (a queued job, the current state's ring) are `.ve-at` groups over a drawn empty slot. A changing value (a count, a TTL) is one text per step inside `.ve-vals`. A shared resource (a worker pool, permits) is a dashed `.ve-bnd` holding `rect.ve-slot` slots (`.is-on` when filled) and its count.
- **Machines in code.** A machine that lives in the user's code is not replayed by hand. Walk its `<ve-flow>` model and let the render write the steps (`machines.md`).
- **Live figure.** One to three controls (`input[type=range]`, `button[aria-pressed]`), each changing something the reader cares about: a TTL slider moves the hit rate, the dot split and the headline. One pure `model(settings)` feeds the figure, the numbers and the sentence. Default to the real current value, marked on the scale. Hide the controls in print. Show the formula in the caption or a `<details>`; label a simplified model "illustrative". Model the concept; never copy production logic.
- **Three.js.** Only where depth carries data (embeddings, spatial layouts, height as a quantity, geometry). A graph of boxes and arrows is never 3D. Pin the import map to a version (three 0.186). Use a `.frame` with a fixed aspect ratio, `role="img"`, an `aria-label`, a `Fig. N` caption and a one-line text fallback with the key numbers. Colours come from the page tokens via `getComputedStyle`; labels use `CSS2DRenderer`; one directional light plus ambient; no bloom, fog or particles. `OrbitControls` with damping, zoom limits and "Reset view"; open on an angle that shows the answer; auto-rotate only until the first interaction, never under reduced motion. `setPixelRatio(Math.min(devicePixelRatio, 2))`, a `ResizeObserver`, and render only while visible.
- **Motion rules.** Blocks rise in once. Dots move at the real rate. Steps reveal parts; a replay runs one event per step. No parallax, scroll-jacking or decorative loops. Animate only `transform`, `opacity` and `stroke-dashoffset`, in durations `fast` for hover, `med` for state and `slow` for steps. Shadows only on raised nodes and overlays. Under reduced motion, show the final state.

**Done when:** each figure's claim is visible without its caption, the render lists no ✗ for it, and under reduced motion the figure shows its final state.

## Mermaid, images and older recipes

- **Mermaid.** Only when the user asks or supplies source. For an approved Mermaid-capable host, put the HTML-escaped source inside `<div class="frame"><pre class="mermaid" aria-label="Deployment path">flowchart LR …</pre></div>`. Preserve the actual nodes and edges; inspect the output SVG and labels on a phone. Require strict rendering, reject active links, directives and external resources. Mermaid does not step; draw moving sequences by hand. The bundled passive renderer is not a Mermaid engine. If the host lacks support, hand over the escaped source and clearly label any static flow fallback.
- **Images.** Use a reviewed local hero only for atmosphere, not as the evidence. Do not send private details to image tools. Keep a descriptive alt. The passive renderer does not accept arbitrary images; do not weaken its CSP. For a separately authorized standalone document with a compatible image policy, reserve exactly one `<img src="hero.png" alt="…">`. In a private folder, after each render, run the following as `node embed.cjs` on fresh public inputs and use a new output name. Review the real PNG first (including metadata); a signature check alone does not sanitize it.

```js
const fs = require('node:fs');
function read(name, limit) {
  const fd = fs.openSync(name, fs.constants.O_RDONLY | fs.constants.O_NOFOLLOW | fs.constants.O_NONBLOCK);
  try {
    const stat = fs.fstatSync(fd);
    if (!stat.isFile() || stat.nlink !== 1 || !stat.size || stat.size > limit) throw Error('invalid input');
    const data = Buffer.alloc(stat.size);
    if (fs.readSync(fd, data) !== data.length) throw Error('short read');
    return data;
  } finally { fs.closeSync(fd); }
}
const html = new TextDecoder('utf-8',{fatal:true}).decode(read('page.html', 1<<20));
const png = read('hero.png', 4<<20), marker = '<img src="hero.png"';
if (png.subarray(0,8).toString('hex') !== '89504e470d0a1a0a' || html.split(marker).length !== 2) throw Error('expected one PNG and marker');
const result = html.replace(marker, '<img src="data:image/png;base64,'+png.toString('base64')+'"');
fs.writeFileSync('embedded.html', result, {flag:'wx',mode:0o600});
```

Open the final document offline, verify the actual image loaded with its correct aspect ratio, inspect the alternate text, the narrow layout and the first screen, and confirm no external requests. Do not claim it is embedded if policy blocks it.

- **Older recipes.** Adapt the mechanics of already supplied examples to the local project. Use the bundled flow, bars or a labelled static sequence when a library is missing. No remote template, renderer or automatic download is required.
