# Standalone Taste studio

For the bundled `taste:taste-skill` workflow and its five specialist checks, use these **original MegaPack implementations** in place of the external kit commands mentioned in the trial text. No Taste install, Node, packages, network, vendor assets or hook required. This is not a compatibility layer for upstream file names or a reproduction of its galleries.

Resolve this guide's physical location. Set `studio` to the absolute path of [runtime/studio.py](../runtime/studio.py), then run from the trusted project folder with Python 3.9+. `python3 -IB "$studio" --help` lists commands. Files are local relative paths under the working directory; no hidden components, symlinks, parent traversal or URLs. The script writes only to stdout; checks return 2 on failure. Direct HTML or SVG output only to a **new** preview file when implementation is in scope. No rendering or file creation for a critique or brief.

## Select, then compose

```sh
python3 -IB "$studio" style place 'Lake and hillside' --media photo
python3 -IB "$studio" style place 'Lake and hillside' --from horizon,close,stage --count 3 --sheet --type
python3 -IB "$studio" style product 'Repair study' --from close --start --story --type --image seam.jpg --alt 'Stitches across the torn seam'
python3 -IB "$studio" style software 'Query editor' --light dfe2cb,afdbe3 --start --title 'Compare queries'
```

- The first call ranks five sketches by kind, media and brief words. Use `site`, `product`, `place`, `portfolio`, `software` or `dashboard`. `--seed N` changes ties, `--pool N` caps candidates (eight original directions), `--single` drops paired layouts. Select a viable ID, not a favorite from a gallery. Compare subject, desktop proportions and phone reading order.
- `--start` emits a responsive opening; `--story` adds seven evidence prompts except on a dashboard. `--sheet` compares candidates. `--type` fits live system type without downloading fonts. `--words labels.json` replaces `--title`, e.g. `{"lang":"en","title":"Repair study","brand":"Sample","context":"A close view","menu":["Need","Process"],"action":"Draft email"}`. In a story, the native disclosure menu links to sequential sections. Actions start disabled: wire and verify the real effect. Replace prompts and study notes; never publish them as proof. `--embed` inlines a local raster up to 4 MiB: the resulting HTML contains the photo, so keep it private. Without it save the preview alongside the relative image path.
- `button 'Save changes'` gives a command fragment; `button 'Read the terms' --href '#terms'` gives a link. `sign 'Harbour' --cut arch --id harbour` gives an editable SVG type study (`block` for straight type). Supply unique IDs, keep existing logos and proof the actual font. These are not bespoke glyph outlines.

## Check the direction against the source

- Reuse existing type and spacing roles. With no design system, start with readable navigation and one accent drawn from the work. Keep the wordmark still and legible without scripts. Use material effects such as lacquer or wool on lettering studies, not on the only copy of the title.
- For a photo-led layout, try a lead crop occupying about three fifths of the composition, running off two edges, and a detail three to four times closer. Mark the focal point on each crop. Move text into negative space; if the subject disappears on phones, supply a portrait crop (try 3:4 or 4:5) instead of shrinking the wide shot.
- Illustrate only what the supplied material cannot show. Never invent documentary details or measurements. A mascot can demonstrate an action, not decorate every row or distract from a security alert.
- Label demo values as samples. Check causal words such as “so”, “as” and “wegen” against the evidence. Never invent urgency, timing or a causal link. If saving a draft fails, keep it available for correction and retry; do not report success.

## Data and evidence

```sh
python3 -IB "$studio" rates --example | python3 -IB "$studio" rates --json
python3 -IB "$studio" rates counts.json
python3 -IB "$studio" fixture --seed 7
python3 -IB "$studio" assets hero.webp detail.jpg heading.woff2
```

`rates --example` prints the input schema. For 2–40 disjoint groups each row is `[label, earlier part, earlier total, later part, later total]`. Compare the same population; unknown is not zero. HTML shows counts, shares and totals; `--json` calculates percentage-point change using combined counts, never a mean of group percentages. A known zero denominator yields a dash or JSON null. `fixture` builds a repeatable illustrative figure with text values, not data to cite. `assets` checks raster dimensions (PNG, JPEG, GIF, WebP), font signatures (WOFF, WOFF2, TTF, OTF) and sizes, not full decoding, orientation, licensing or glyph coverage. Keep credits and test the actual crop and fallback.

## Five static specialist checks

Run `python3 -IB "$studio" check MODE preview` against `preview/index.html` or pass a relative HTML file. Use `.` for the current folder. Keep related files beside the HTML.

| MODE | What to supply and inspect |
| --- | --- |
| `brand-mark` | `mark.svg` with one paint, `favicon.svg`, positive viewBoxes and linked icon. Inside **each** `nav` and `footer` region place the mark in a real link, e.g. `<a href="/"><img src="mark.svg" alt="Home"></a>`. Use a path, HTTP(S) URL or existing local fragment, not an empty link or `#`. The check does not visit links. |
| `image-direction` | Local raster `img` sources, alt attributes and intrinsic dimensions matching headers. |
| `illustrate` | Named inline scene or hidden decorative art, local `use` references, standalone titled `share.svg` with `0 0 1200 630` viewBox. |
| `mascot` | `poses.svg` with 3–5 `pose-*` groups or symbols, reused parts and a linked `favicon.svg`. Select a named pose with `<svg aria-label="Guide"><use href="poses.svg#pose-wave"/></svg>`. An `img` pointing at the sheet does not instantiate a symbol, even with a fragment. |
| `data-picture` | Named `figure data-picture`, visible numeric text, valid SVG sizing and labels. Start from `fixture` to try this offline. |

These checks cover static conventions, not DOM correctness, visibility, complete CSS or SVG security. Review stencils, focus order and accessible names in context. Never use a passing check as permission to open untrusted content.

## Render and production boundary

`python3 -IB "$studio" look preview --kind site --full --copy` checks static viewport, heading, image, reference, section count and common placeholder issues. Omit `--full` for a partial page. No quota on `dashboard`. For a trusted local file or loopback preview, `python3 -IB "$studio" probe` prints a read-only browser expression. Evaluate it with browser tooling at 1440, 390 and 320 CSS pixels after loading and after changing states. Compare overflow, flagged bounds, small targets, missing images and running animations with reduced motion off and on. It does not click, submit, capture, fetch or modify the page. Inspect actual screenshots and the action by keyboard and touch; use `mega-pack:pixel-audit` after UI edits. Report skipped checks.

No original is needed for these local paths. For an existing project explicitly requiring a particular Taste release, only that exact kit can certify its armed production gate, reproduce its generated files or supply its exact template, lettering, photo/effect, animation and reference libraries. Do not install, run or emulate a third-party Stop hook. Preserve the project requirement and report the gate **unchecked** without its own evidence. For other work use approved project material, local markup and the bundled drawing, identity, material, copy and task procedures. Private media, exact catalog matches and automated upstream browser reports are not supplied here.
