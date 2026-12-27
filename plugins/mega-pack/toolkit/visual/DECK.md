# Editable flows and bars in PowerPoint

Use `deck.py --figures` when the slide needs the evidence as well as the claim. The regular [render.py export](USAGE.md) stays text-only. This optional command uses the same passive HTML source, bundled Python files and Python 3.10+ standard library. It does not launch a browser, load images, fetch URLs or open the result.

Set `VISUAL` to this trusted toolkit directory. In an approved output folder, save this synthetic example as `slides.src.html` and review it before exporting:

```html
<!doctype html><html lang="en"><head><title>Cache example</title></head><body>
<section class="slide">
  <h1>Cached reads skip the database</h1>
  <p>On a hit, the app only reads local storage.</p>
  <figure><ve-flow label="Read path">
    <ve-node id="app" at="0 0">App</ve-node>
    <ve-node id="cache" at="1 0" sub="local" key>Cache</ve-node>
    <ve-edge from="app" to="cache" label="read" hot/>
  </ve-flow><figcaption><span class="fig-n"></span> A cache hit</figcaption></figure>
</section>
<section class="slide">
  <h2>A warm read takes a quarter of the time</h2>
  <figure><ve-bars max="8" unit=" ms">
    <ve-bar value="8">Cold</ve-bar><ve-bar value="2">Warm</ve-bar>
  </ve-bars><figcaption>Illustrative timings, not a benchmark</figcaption></figure>
</section></body></html>
```

```sh
python3 -IB "$VISUAL/deck.py" --figures cache.pptx < slides.src.html
```

Use a **new local filename**. Validation happens before file creation. UTF-8 source is limited to 1 MiB and 1–200 slides. Correct rejected inputs and retry; the command never replaces an existing file.

- Keep the claim outside the figure. On a visual slide, use a title of at most 50 characters and up to two additional lines of 80 characters each. Text-only slides can appear in the same deck.
- Use one chart per visual slide. It can stand alone or sit directly inside a `figure` with one `figcaption` (up to 100 characters including any generated figure number).
- Flows need 2–4 nodes in one row and one directed edge between each adjacent pair. Horizontal coordinates set order, not spacing. Keep the flow label to 70 characters, nodes to 18, subtitles to 20 and edge labels to 12. `key` and `hot` highlight nodes and arrows. Split branches, state walks and asynchronous flows into simpler diagrams first.
- Bars need a positive `max` and 1–5 labelled values from zero to that maximum. Allow 22 characters per category and 16 for each number including its unit. A zero keeps its value label without drawing a bar.

These are editable shapes, not linked charts or SmartArt. Moving nodes does not reroute arrows; editing a number does not recalculate widths. Edit the HTML and export a fresh file to keep them consistent. SVG, interactive controls, other meters, CSS and animations are not transferred. Inspect labels, spacing and evidence in the target reader before sharing; a successful write is not a fit check.
