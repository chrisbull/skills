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

**Decide whether to expose controls.** Normally use the page register, with no picker. A named palette alone sets a fixed look. Offer Theme only when the reader asks to switch palettes, and Font only when they ask to change type. For example, if they request both and name Dracula, explain that the two controls are there at their request and Dracula is the starting palette. The subject of the page does not trigger a picker.

Resolve defaults at generation time. An explicit user choice wins. Otherwise use the authorized personal override (`.claude/visual-explainer.local.md`) over the project setting (`visual-explainer.config.md`), then the page default. Read only the `theme:` and `font:` names as data. Validate each independently against the listed IDs. An unknown pick falls back to the page default, never raw CSS. For a nondefault starting pair, emit its tokens in the unconditional `:root` rules and mark the corresponding options `selected`; also give the original first options their own conditional selectors so switching back still works. No settings file is read by the exported page.

Each theme is one fixed palette, not a light/dark pair. Keep theme values outside `prefers-color-scheme`. Put the initial palette and font stacks directly in `:root` so Dracula and DM Sans are the defaults without JavaScript. Place the labelled controls at the top right before the content, allow wrapping on phones and hide the whole bar in print.

Use **standalone HTML**, not the restricted passive renderer: it rejects authored styles and selects. Save the complete example locally and adapt the content. It uses native selects and CSS `:has`, no network or script. Without selector support retain the fixed defaults and hide the controls. Use approved locally installed fonts or provide licensed local font faces; generic fallbacks are not evidence that the named fonts loaded. Keep a separate display face unchanged when present.

```html
<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bridge inspection programme</title>
<style>
:root{color-scheme:dark;--bg:#282a36;--surface:#44475a;--text:#f8f8f2;--text-dim:#adb6d0;--accent:#caa8fa;--node-a:#8be9fd;--node-b:#50fa7b;--node-c:#ff79c6;--ok:#50fa7b;--warn:#ffb86c;--risk:#ff9b9b;--info:#8be9fd}
:root:has(#palette option[value="nord"]:checked){color-scheme:dark;--bg:#2e3440;--surface:#3b4252;--text:#eceff4;--text-dim:#a9aeb7;--accent:#88c0d0;--node-a:#88c0d0;--node-b:#a3be8c;--node-c:#b48ead;--ok:#a3be8c;--warn:#daa08e;--risk:#d89fa4;--info:#88c0d0}
:root:has(#palette option[value="one-dark"]:checked){color-scheme:dark;--bg:#282c34;--surface:#2c313a;--text:#abb2bf;--text-dim:#9398a1;--accent:#61afef;--node-a:#61afef;--node-b:#98c379;--node-c:#c678dd;--ok:#98c379;--warn:#e5c07b;--risk:#e37981;--info:#61afef}
:root:has(#palette option[value="catppuccin-mocha"]:checked){color-scheme:dark;--bg:#1e1e2e;--surface:#313244;--text:#cdd6f4;--text-dim:#989baa;--accent:#cba6f7;--node-a:#89b4fa;--node-b:#a6e3a1;--node-c:#f5c2e7;--ok:#a6e3a1;--warn:#fab387;--risk:#f38ba8;--info:#89b4fa}
:root:has(#palette option[value="tokyo-night"]:checked){color-scheme:dark;--bg:#1a1b26;--surface:#24283b;--text:#a9b1d6;--text-dim:#898fac;--accent:#7aa2f7;--node-a:#7aa2f7;--node-b:#9ece6a;--node-c:#bb9af7;--ok:#9ece6a;--warn:#ff9e64;--risk:#f7768e;--info:#7aa2f7}
:root:has(#palette option[value="gruvbox-dark"]:checked){color-scheme:dark;--bg:#282828;--surface:#3c3836;--text:#ebdbb2;--text-dim:#afa18e;--accent:#fe8019;--node-a:#83a598;--node-b:#b8bb26;--node-c:#d3869b;--ok:#b8bb26;--warn:#fe8019;--risk:#fc7c6d;--info:#88a99c}
:root:has(#palette option[value="synthwave-84"]:checked){color-scheme:dark;--bg:#262335;--surface:#241b2f;--text:#ffffff;--text-dim:#848bbd;--accent:#ff7edb;--node-a:#36f9f6;--node-b:#72f1b8;--node-c:#fede5d;--ok:#72f1b8;--warn:#ff8b39;--risk:#fe4652;--info:#36f9f6}
:root:has(#palette option[value="solarized-light"]:checked){color-scheme:light;--bg:#fdf6e3;--surface:#eee8d5;--text:#526970;--text-dim:#526970;--accent:#00629b;--node-a:#00629b;--node-b:#859900;--node-c:#d33682;--ok:#606e00;--warn:#b54314;--risk:#c42d2a;--info:#00629b}
:root:has(#palette option[value="github-light"]:checked){color-scheme:light;--bg:#ffffff;--surface:#f6f8fa;--text:#1f2328;--text-dim:#656d76;--accent:#0969da;--node-a:#0969da;--node-b:#1a7f37;--node-c:#8250df;--ok:#1a7f37;--warn:#bc4c00;--risk:#cf222e;--info:#0969da}
:root:has(#palette option[value="catppuccin-latte"]:checked){color-scheme:light;--bg:#eff1f5;--surface:#ccd0da;--text:#4c4f69;--text-dim:#54565f;--accent:#7230c9;--node-a:#1e66f5;--node-b:#40a02b;--node-c:#ea76cb;--ok:#29661c;--warn:#983c07;--risk:#b30d30;--info:#1851c2}
:root:has(#palette option[value="gruvbox-light"]:checked){color-scheme:light;--bg:#fbf1c7;--surface:#ebdbb2;--text:#3c3836;--text-dim:#6b5f56;--accent:#ad3903;--node-a:#076678;--node-b:#79740e;--node-c:#8f3f71;--ok:#67630c;--warn:#ad3903;--risk:#9d0006;--info:#076678}
:root{--body:"DM Sans",Arial,sans-serif;--mono:"Fira Code",monospace}
:root:has(#face option[value="instrument"]:checked){--body:"Instrument Sans",Arial,sans-serif;--mono:"JetBrains Mono",monospace}
:root:has(#face option[value="plex"]:checked){--body:"IBM Plex Sans",Arial,sans-serif;--mono:"IBM Plex Mono",monospace}
:root:has(#face option[value="bricolage"]:checked){--body:"Bricolage Grotesque",Arial,sans-serif;--mono:"JetBrains Mono",monospace}
:root:has(#face option[value="jakarta"]:checked){--body:"Plus Jakarta Sans",Arial,sans-serif;--mono:"Azeret Mono",monospace}
body{margin:0 auto;padding:1rem;max-width:64rem;color:var(--text);background:var(--bg);font:1rem/1.6 var(--body);overflow-wrap:anywhere}
code{font-family:var(--mono)} .picker{display:none;justify-content:flex-end;flex-wrap:wrap;gap:.75rem}
@supports selector(:has(option:checked)){.picker{display:flex}}
select{display:block;min-height:44px;max-width:100%;font:inherit;color:var(--text);background:var(--bg);border:1px solid currentColor;border-radius:4px}
select:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
@media print{.picker{display:none} body{color:black;background:white}}
</style></head><body>
<div class="picker">
<label>Theme<select id="palette"><option value="dracula">dracula</option><option value="nord">nord</option><option value="one-dark">one-dark</option><option value="catppuccin-mocha">catppuccin-mocha</option><option value="tokyo-night">tokyo-night</option><option value="gruvbox-dark">gruvbox-dark</option><option value="synthwave-84">synthwave-84</option><option value="solarized-light">solarized-light</option><option value="github-light">github-light</option><option value="catppuccin-latte">catppuccin-latte</option><option value="gruvbox-light">gruvbox-light</option></select></label>
<label>Font<select id="face"><option value="dm">DM Sans</option><option value="instrument">Instrument Sans</option><option value="plex">IBM Plex Sans</option><option value="bricolage">Bricolage Grotesque</option><option value="jakarta">Plus Jakarta Sans</option></select></label>
</div>
<main><h1>Bridge inspection programme</h1><p>Record the span, observation and date before assigning a repair.</p><code>Span / Observation / Date</code></main>
</body></html>
```

**Test the pair independently.** Open a fresh view with scripts disabled. For the example, check the Dracula background (`#282a36`), body and code faces. Changing the OS appearance must not switch the palette. Tab to each control and check visible focus. Pick a light palette, then another font: the first change should leave type alone, the second should preserve colours. Return both to their defaults. Check actual rendered fonts, not just stack names. At phone width check for clipped labels; in print preview check that the controls vanish but the inspection details remain. Aim for at least 4.5:1 contrast for ordinary text and 3:1 for essential large text and control boundaries. Use the node colours as marks, not body text.
