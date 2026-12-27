# Offline visual pages and slides

Use this original, standard-library alternative to the `visual:` playbooks’ package, template, install and `--open` steps. Use Python 3.10+ from a trusted install. Set `VISUAL` to this physical directory (`../toolkit/visual` from the resolved guide). Run in the **approved output directory**; stdin is reviewed UTF-8 HTML, not a URL. A new local filename is required. Never pipe unreviewed markup or private material into a deliverable.

```sh
python3 -IB "$VISUAL/render.py" page.html < page.src.html
# Only on request, from the same source:
python3 -IB "$VISUAL/render.py" slides.pptx < slides.src.html
```

No original skill, npm, browser, network or MCP service is needed. The renderer validates before creating a file, refuses overwrites, and never opens the result. On failure fix the reported source, then retry. A successful render does **not** mean layout, citations or accuracy passed review.

## Source contract

Use explicitly closed tags, unique IDs, short labels, fragment links and a title. Limit: 1 MiB. For a deck use one `section.slide` per scene.

```html
<!DOCTYPE html><html lang="en" data-register="paper">
<head><title>Read path</title><link rel="stylesheet" href="kit.css" data-ve-kit></head>
<body><main><section class="slide">
<h1>Cached reads skip the database</h1><p>The app reads from its cache.</p>
<figure id="path"><ve-flow label="App reads cached records">
<ve-node id="app" at="0 0">App</ve-node><ve-node id="cache" at="1 0" key>Cache</ve-node>
<ve-edge from="app" to="cache" label="read" hot/>
</ve-flow><figcaption><span class="fig-n"></span> Cache hit</figcaption></figure>
</section></main></body></html>
```

- HTML: paper, editorial, blueprint or instrument palette, built-in CSS, optional reviewed inline styles, prose, lists, tables, code, passive SVG. Include a caption on every figure. Empty `.fig-n` spans and figure links are filled automatically.
- Flows: static rectangular nodes at column/row coordinates, optional `sub` and `key`; directed edges with optional `hot`, `async` and `label`. Use a whole cell between nodes. Avoid crossing boxes. `ve-bars` requires `max`, with labelled `ve-bar value` children; `ve-waffle value` is a percentage meter. For static plans use `ve-claim`, `ve-files`, `ve-why`, `ve-quote`, `ve-calls` and `ve-revision` with visible text. Paste reviewed, escaped code into `pre` rather than reading files through markup.
- PPTX: exports editable text only, first line as title. Use headings, paragraphs, simple lists, table rows and `pre`. Put the takeaway **outside** every figure. No figure, CSS, interactivity, embedded media or animations transfer. Keep HTML as the source. Inspect the deck in the target reader before claiming fit.
- This is not a full kit runtime. Use static alternatives for conditional plans, live replies, special shapes, model execution, steppers, external assets and scripts. Unsupported elements can fail validation. No video renderer, host integration, automated contact sheet or slide-fit checker. Check the actual page in an approved browser (include a narrow viewport, scrolling figures and short slides), or disclose the missing check. Do not install upstream tools to fill gaps.
