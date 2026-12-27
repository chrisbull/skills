<!-- Changed from nicobailon/visual-explainer@916b212 (MIT) -->
# Look and words for a page

## Set the look, type, layout and figures

Choose the register from the content, then let the subject tint it. Reuse the kit's classes first, and write custom CSS tokens only through the kit's steps. Use a named palette or a switchable theme only when the user asks for one.

**Registers**

| Register | Use for | Signature |
|---|---|---|
| Instrument (default) | diff and plan reviews, audits, metrics, status | a KPI strip near the top when there are metrics; tabular numbers; cells split by hairlines; status as shape and word |
| Blueprint | architecture, data flow, systems, visual plans | a 24 px grid; boundaries as dashed frames with a mono tag; numbered callouts ① ②; dimension lines for spans |
| Paper | concepts, how-it-works, fact-checks, long reading | serif headings; a narrow text column with wide figures; margin notes at 1200 px and wider; `Fig. N` labels |
| Editorial | recaps, narratives, decks, showcases | display type at full scale; an asymmetric grid with large empty areas; one number or phrase per screen |

**Principles.**

- Quiet ground, one signal. About 90% of the page is neutral. The accent marks only what the reader must look at now, on 10% of the screen or less. `ok`, `warn`, `risk` and `info` only mean status. Dimmed labels use `--text-dim`, not opacity.
- Layer the page: ground, then structure, then data, then signal. When two close lines clash, resolve them by spacing or merging them, never by colour alone.
- Make each distinction as subtle as possible while it stays clear, and use two label levels at most.
- The figure is the interface: a prose term and its element light up together.
- Overview, then detail. Raw material goes in `<details>`; sources stay visible at the end.
- Craft is meaning: one key node (`.is-key`) and one hot path (`.is-hot`).
- Motion only shows change or flow. Reduced motion shows the final state. No parallax or decorative loops. A process or a state change becomes a stepper or replay.

**Type.**

- Measure about 65ch for section text and 40–50ch for side notes. Flush left, never justified.
- `tabular-nums` in tables, KPIs and live values; proportional in prose. Right-align number columns.
- Format for reading (`5.6k`, `−86%`), repeat the unit in every label, and state the comparison ("from 5,600").
- Curly quotes; en dash for ranges; em dash for a break; true minus; `×`, `…`, `≤`; a no-break space between a number and its unit (`1 ms`).
- Bold or italic, never both. Italics or caps only for three words or fewer. Underline only links.
- Paper uses serif headings and oldstyle numerals. Each register sets its font tokens at kit level.

**Layout.**

- One flush-left edge for headline, figures and captions. Centre only a single number or a title slide.
- One dominant element per screen, one or two secondary, quiet text. Show position (`2 / 5`).
- One kind of section opener per page: `.sec-head` for reviews, a small label above the h2 for explainers, a full-width figure for narratives.
- Space above a heading is 2–3 times the space below it. Vary density; never three identical blocks in a row.
- Space first, then a hairline, then a frame. No card inside a card.
- Spacing: `s-2` to `s-4` within a component, `s-5` to `s-6` between components, `s-8` between sections.
- Radius: `r-1` for chips, buttons and inputs; `r-2` for frames, tables and overlays; nothing else rounded.
- Borders: `--border-bright` (3:1 contrast) for meaningful outlines; `--border` for decorative rules.
- Nothing shifts on load: every SVG has a `viewBox`, and every image has `width` and `height`.
- Callouts: a surface, `r-2`, `s-4` padding, a status chip as the title, and no coloured side bar. Code blocks: mono and small, on a surface with `r-2` and `s-4` padding, scrolling sideways.

**Figures.**

- Data ink only: no chart borders, plot backgrounds, heavy gridlines or 3D bars. Gridlines use `--border`, and only when values must be read.
- Labels sit on the data, horizontal, left-aligned, with the unit. No legend under five series. Put a halo behind a label where it crosses a line.
- One or two annotations per chart, at the point the caption names, with a leader line.
- Line weights: 1 for structure, 1.5 to 1.75 for data, 2.5 to 3 for signal.
- Bars start at zero. Small multiples share one scale. Sort by value unless the order means something. Line charts run about 2:1 to 3:1.
- Colour scales: sequential is one hue in lightness steps; diverging is two hues around a neutral middle; categorical is up to five hues at equal lightness.

**Topic motif.** Two or three touches at most: the subject's accent hue, adjusted to 4.5:1 in both schemes (keep the register accent if the hue reads as a status); a stage texture at 15% contrast or less (grid, ruled lines, isometric); line glyphs from the domain's own symbols; one typographic habit of the domain and its shape language, such as swimlanes, a ledger or a timing staff. No puns, mascots or illustration.

Choose a bundled register for a static deck, or use reviewed local styles in a custom project.

### Details to cover

- Let the project's own design system override the register.
- Route a named palette request to the themes reference (themes.md).
- Get register fonts and tokens on a kit page through the data-register attribute, with names in kit.md.
- Link a prose term to its figure element so they light up together, using data-ref.
- Ban scroll-jacking.
- Apply specific motion patterns: blocks rise in once, dots move at the real rate, a replay runs one event per step.
- Use shapes to say what a thing is.
- Apply the 65ch measure to text in your own cards and columns.
- Break display lines at phrase boundaries.
- Underline linked terms as well as links.
- Lay out on a 12-column grid with text about 8, figures 12 and side notes 3, and every left edge on a column line.
- Check hierarchy with a blur test: the dominant element still reads when blurred.
- Place related things closer together than unrelated ones, with a bigger gap meaning less related.
- Follow the example rhythm sequence: wide figure, number strip, small multiples, short text.
- Prefer asymmetric empty space over evenly spread gaps on any page.
- Pick the figure type from the figure table in SKILL.md.
- Style the two label levels as small and dim versus larger and bright.
- Use the --bg token for the label halo.
- Use 1.5–1.75 line weight for outlines.
- Build color scales in OKLCH, with equal chroma as well as equal lightness for categorical hues.
- Match the texture to the subject: register grid by default, ruled lines for writing, isometric for hardware.
- Cut any motif touch whose removal makes the page no harder to read and no less specific.
- Know the full token names for type, spacing, radius and motion steps (--t-label to --t-h1, --s-1 to --s-8, --fast, --med, --slow, --ease).
- Use r-1 for inline highlights.
- Use --text for text on --accent-dim.
- Animate only transform, opacity and stroke-dashoffset.
- Assign motion durations: fast for hover, med for state, slow for steps.
- Use the --lift shadow only on raised nodes and overlays.
- Get register fonts and tokens on a kit page from the data-register attribute.
- Use --text for text placed on --accent-dim.
- Link a prose term to its figure element so both light up together, using data-ref.
- Assign motion durations by purpose: fast for hover, med for state, slow for steps.
- Use shadow (--lift) only on raised nodes and overlays.
- Apply the 65ch measure to text in custom cards and columns.
- Underline only links and linked terms.
- Lay out on a 12-column grid (text about 8, figures 12, labels and side notes 3) with every left edge on a column line.
- Check the hierarchy with a blur test: the dominant element still reads when blurred.
- Prefer deliberate asymmetric empty space over evenly spread gaps on any page.
- Choose the figure type using the figure table in SKILL.md.
- Style two label levels as small and dim versus larger and bright.
- Put a halo in --bg behind a label where it crosses a line.
- Apply the data line weight (1.5–1.75) to outlines as well.
- Construct color scales in OKLCH, with equal chroma as well as equal lightness for categorical hues.
- Match the stage texture to the subject: register grid by default, ruled lines for writing, isometric for hardware.
- Know the kit's token names and ranges for type sizes, spacing, radius, duration and easing.
- Apply r-1 to inline highlights.


## Words, the never-list and known traps

Use one visible name for each actor from the heading through the last arrow. Read the title, caption and figure in sequence; if a reader could reasonably count two actors where there is one, rewrite the labels together. Introduce an unfamiliar acronym once, not a second label halfway through.

Precedence: the user's words, then the project's design system, then the style guide. **Never use:** Inter, Roboto, Arial or system-ui as the only font; violet or fuchsia accents; neon; glassmorphism; gradient text, backgrounds or blobs; clip-art, mascots or emoji markers; centred everything; an accent bar on a rounded card; `01 / 02 / 03` when the order does not matter.

**Words.**

- Write at about 80% of ASD-STE100. Answer first. Headings state the takeaway ("Cache hits skip Postgres"), not the topic.
- One idea per sentence, mostly under 20 words. Active voice, present tense. Paragraphs of one to three sentences.
- One term per concept, named by what the reader sees. No idioms, metaphors, filler or hedges.
- Numbered lists for steps. Spell out an abbreviation once.

**Known traps.** Put code in a scroll container and let long paths wrap (`overflow-wrap:anywhere`). No `display:flex` on an `<li>` whose marker matters. Inside KaTeX or MathJax, write `<` as `&lt;`. Section navigation only for four or more sections.

## Themes and font pickers, only when asked

Explain the opt-in: only a request for switching or a named palette warrants a picker. Give working defaults for both color and font, for example `:root { --page: #282a36; --text: #f8f8f2; --body: system-ui, sans-serif; }`. Use those variables in the base rules, outside media queries. Keep the fixed palette usable without scripts. The offline renderer ships fixed registers; a custom switcher requires a separate authorized project implementation.

Use this only when the user asks for switchable themes or names a palette.

- One fixed palette per theme, not a light and dark pair. The picker is the reader's light/dark control, so theme values never go inside `prefers-color-scheme`.
- Dark ids: dracula, nord, one-dark, catppuccin-mocha, tokyo-night, gruvbox-dark, synthwave-84. Light ids: solarized-light, github-light, catppuccin-latte, gruvbox-light. Font pairs: dm, instrument, plex, bricolage, jakarta. Load all the font families in one Google Fonts link.
- Pick the palette from the named theme table and set every token column. Derive the rest: each `-dim` variant is the same hex at about 12% alpha; `--border` is an rgba per mode; `--border-bright` comes from `--text-dim`. Use `--node-a`, `--node-b` and `--node-c` only for fills, strokes and chip markers.
- Keep the display heading face in `--font-display`; the picker does not change it.
- `applyTheme` sets every token with `root.style.setProperty`; `applyFont` sets `--font-body` and `--font-mono`. Both update `aria-pressed` and redraw baked or measured content, such as canvas charts. Read fonts only through `var(--font-body)` and `var(--font-mono)` in rules.
- Set the default theme and font in `:root` as plain CSS, so the page renders without JavaScript. The picker bar sits top right, each control with `aria-pressed`, hidden in print, and built from the theme data.
- Seed the defaults from the project config (`visual-explainer.config.md`, `theme:` and `font:`), with a personal override in `.claude/visual-explainer.local.md`. An unknown value falls back to the page's own choice.

### Details to cover

- Apply themes/font picker only when the user asks for switchable themes or fonts, or names a palette.
- Set exact hex values per theme for bg, surface, text, text-dim, accent, node-a/b/c, ok, warn, risk and info from the palette table.
- Use contrast-tuned text tokens that already reach 4.5:1.
- Set --border to rgba(255,255,255,.08) on dark themes and rgba(0,0,0,.08) on light themes.
- Map font pair ids to specific body and mono families (e.g. dm = DM Sans / Fira Code).
- Lay out the bar as theme dots (fill --surface, ring --accent), a divider, then Aa font chips each in its own family.
- Draw the active ring with var(--text), not white.
- Build dots and chips from the THEMES / FONT_PAIRS data, never by hand.
- Apply the feature only when the user asks for switchable themes or fonts, or names a palette.
- Set the exact contrast-adjusted hex value of every token for each theme (palette table).
- Rely on palette text tokens already reaching 4.5:1 contrast.
- Map each font pair id to its specific body and mono families.
- Build the dots and chips from the THEMES / FONT_PAIRS data, never by hand.

