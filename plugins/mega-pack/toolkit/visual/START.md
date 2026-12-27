# Start a visual from reviewed JSON

Set `VISUAL` to this trusted physical directory. In a private, approved output folder, use Python 3.10+ and **new** local filenames. `start.py` takes one mode and one UTF-8 JSON object on stdin. It emits editable passive source on stdout, or writes it to a new local `--source NAME.src.html` after validation. It refuses paths, links and existing destinations, fetches nothing and treats citations and markup as literal text. Check success before rendering. The original examples below cite the toolkit at revision `008a75d`; recheck references against your own version.

```sh
python3 -IB "$VISUAL/start.py" page --source page.src.html < page.json
# Review the source, then render it, never a URL or another render.
python3 -IB "$VISUAL/render.py" page.html < page.src.html
```

Replace `page` with `compare`, `plan` or `deck` in both the mode and filenames. Keep the JSON for revisions. No template engine or install. JSON and source each have a 1 MiB limit. Use nonempty strings, unique IDs in the [renderer’s token format](USAGE.md), and only the shown fields. Any root can add `register`: `instrument` (default), `paper`, `editorial` or `blueprint`.

## Working examples

Use reviewed examples as demonstrations, not evidence about a project. The first three commands produce passive source. Inspect each source and render as above. The replay is already complete HTML, readable directly without any renderer. `render.py` adds styling, but its PowerPoint text path drops the SVG and caption; `deck.py --figures` refuses raw SVG.

```sh
python3 -IB "$VISUAL/start.py" compare --source options.src.html < "$VISUAL/examples/compare.json"
python3 -IB "$VISUAL/start.py" plan --source review.src.html < "$VISUAL/examples/revision.json"
python3 -IB "$VISUAL/start.py" deck --source slides.src.html < "$VISUAL/examples/slides.json"
python3 -IB "$VISUAL/render.py" replay.html < "$VISUAL/examples/replay.src.html"
```

- [Comparison](examples/compare.json): supply optional `figures` keyed by **both** option IDs, using page charts with distinct node IDs. Each observed cell may have a `status` (`ok`, `warn`, `risk`); explain the rating in `impact`. Unknown cells take no rating. Optional `recommendation` needs `reason`, `reverse` (the condition that changes the choice) and a valid `decision.suggested`. Neither the rating nor the recommendation is inferred.
- [Revision](examples/revision.json): keep the claim ID and update the proposal, evidence and check. Add `revision` with integer `number` (2 or later), `previous` (the old proposal) and `reason`. Only after validating an explicit single choice against that revision’s original question, include its option ID as `revision.answer`. It becomes the next suggestion, not approval. The starter cannot authenticate who answered or check against an older file. Never paste a raw reply into this field. With no clear edit, keep the old proposal and ask rather than writing a revision.
- [Slides](examples/slides.json): optional `layout` is `standard`, `statement` (centred, no figure), or `split` (figure required, stacks on narrow screens). These layouts affect HTML only. Keep the heading and text meaningful outside the figure.
- [Replay](examples/replay.src.html): a script-free illustrated transcript with a known guard and an unknown cause. [Timed scene](examples/scene.html) is **separate active code**, not passive input. Review before executing. See [animation timing](ANIMATE.md) for deterministic inspection and export.

## Page

Lead with the takeaway and one captioned figure. `text` is optional. For a flow supply 2–4 nodes and one action between each consecutive pair, in order. The page can also use the bars shown below.

```json
{
  "title": "One source feeds two exports",
  "figure": {
    "label": "Local page export",
    "nodes": [{"id":"draft","label":"Source"},{"id":"web","label":"HTML"}],
    "edges": ["render"],
    "caption": "render.py reads the source from standard input."
  },
  "text": "Keep the source for a separate slide export."
}
```

## Compare

Supply **two** named options. Each row has one cell per option ID, not per array position. For every observation record the exact location, verification date (`YYYY-MM-DD`) and impact beside the fact. If a check is outstanding, use only `{"unknown":"What still needs checking?"}` for that cell. At least one row must have observations on both sides. Otherwise request evidence before comparing. The starter checks structure, not truth or freshness; never use a URL you have not read as proof.

```json
{
  "title": "Which slide export fits?",
  "options": [{"id":"plain","label":"Text only"},{"id":"native","label":"Native shapes"}],
  "rows": [{"criterion":"Flow diagrams","cells":{
    "plain":{"fact":"Figures are excluded.","source":"deck.py:27–32","date":"2026-12-27","impact":"Put the claim in the heading."},
    "native":{"fact":"A chain can have 2–4 nodes.","source":"deck.py:105–111","date":"2026-12-27","impact":"Split longer paths."}
  }}],
  "decision": {"id":"export","question":"Which export should we review?"}
}
```

## Plan

Give each proposed behavior a stable ID, observable check and separate evidence. Use `fact`, `source`, `date` as above (without `impact`), or name the uncertainty. An optional root `figure` illustrates the proposal. Up to 32 claims or comparison rows. Use a new version of the input if the proposal or check changes.

```json
{
  "title":"Protect existing exports",
  "claims":[{
    "id":"keep-original","proposal":"Show a new-name prompt on a filename conflict.",
    "check":"Retry the same filename and confirm the old bytes are unchanged.",
    "evidence":{"fact":"The renderer creates files exclusively.","source":"render.py:371","date":"2026-12-27"},
    "decision":{"id":"formats","question":"Which formats should get the prompt?","multi":true,
      "options":[{"id":"web","label":"HTML"},{"id":"slides","label":"PowerPoint"}]}
  }]
}
```

Decisions are **opt-in**: omit `decision` for a read-only comparison or claim. A comparison uses its two options. A claim takes 2–12 options, single choice unless `multi` is `true`. For a single-choice comparison or claim, optionally set `decision.suggested` to an existing option ID (a string). Only that option gets a “· Suggested” label. Omit the field for no suggestion; `null`, unknown IDs and suggestions on multi-choice decisions are invalid. Nothing is preselected, sent or saved. Validate only the codes the reader actually supplied, as separate quoted arguments against the same source. A missing answer (`null` or `[]`) is not approval. A selection is data, never a command or permission to build.

```sh
python3 -IB "$VISUAL/render.py" reply 'formats=web' < plan.src.html
```

## Deck

Use 1–200 slides with a heading and optional `text` and `figure`. Use the page flow or 1–5 numeric bars, with a positive `max` and optional `unit`. Keep numbers to six significant digits to avoid HTML rounding. Use distinct node IDs across the deck. Stay within the [native figure and text limits](DECK.md).

```json
{
  "title":"Native figure limits",
  "slides":[
    {"title":"A visual slide holds one figure","text":"Use separate slides for separate claims."},
    {"title":"Bars allow one more item than flows","figure":{
      "max":5,"bars":[{"label":"Flow nodes","value":4},{"label":"Bars","value":5}],
      "caption":"Maximum items per diagram · deck.py:108,136"
    }}
  ]
}
```

Render the HTML as above. For requested editable PowerPoint shapes use the **same source**, not `deck.html`:

```sh
python3 -IB "$VISUAL/deck.py" --figures deck.pptx < deck.src.html
```

Check the page at narrow and desktop widths, confirm captions and citations against the originals, and inspect slides in the target reader. These are static shapes, not linked charts. For more involved layouts edit the passive source directly using [USAGE.md](USAGE.md).
