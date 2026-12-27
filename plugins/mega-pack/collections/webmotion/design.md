<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->
<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Surfaces and brand motion

## Build glass surfaces that stay legible

**Budget a single filtering pass.** In the usual hover treatment changing the backdrop blur radius is the most expensive part. Keep it fixed; change transform, background tint and shadow instead (profile paint for the last two). Never stack backdrop filters: rendering a filtered layer over already filtered pixels can repeat capture and filtering work. Flatten nested glass cards into solid or translucent fills. Compare frame times and contrast over the brightest and darkest parts of the photograph, then verify an opaque reduced-transparency alternative.

**Implementation and measurement.** Use one filtering surface. On hover hold the blur radius fixed, translate the control slightly and change its background tint and shadow (prefer cross-fading a prepainted shadow). Remove movement for reduced motion. Give reduced transparency and unsupported filters an opaque, contrasting background. Compare frames on the same phone with blur on and off over the same photo. Repeated backdrop filtering is usually the most expensive part here. Nesting can re-filter earlier surfaces, so test one layer and then two. Do not infer a universal quadratic stacking law from a naive blur kernel or assume shadows are free.

**Cost check.** A direct two-dimensional blur samples roughly `(2r + 1)²` neighbours per pixel: doubling the radius approaches four times the samples. Separable passes and browser caching can change the measured cost, so profile rather than promising a fixed multiplier. Keep blur static and avoid nesting glass; test scrolling on the slowest target device.

Treat animating the backdrop blur radius as the most expensive part of this effect: surrounding pixels must be sampled and filtered repeatedly. Hold blur constant and move a composited layer instead. Compare frame timings on the slow target device.

Glass needs four ingredients together, or it reads as a flat translucent box. Route here when the request names glassmorphism, frosted glass, a translucent panel, a glass modal or nav bar, a liquid-glass hero, or glass motion on hover or enter.

**Build the four ingredients**

1. Frost: `backdrop-filter: blur(16px) saturate(160%)`, with `-webkit-backdrop-filter` for Safari. For light chrome, use 8 to 12 px blur and a fill alpha of 0.08 to 0.14. For a heavy modal, use 24 to 40 px and an alpha of 0.10 to 0.18.
2. Translucency: a background alpha of about 0.08 to 0.18. Never fully opaque, never fully clear.
3. An edge (below).
4. Depth: layered `box-shadow`, with an ambient drop shadow, an inset top highlight and an inset bottom shade.

`backdrop-filter` blurs only what sits behind the element. Over a flat colour it does nothing, so the glass must overlap a real, busy backdrop such as a photo, a gradient or a video.

**Specular edge and anti-banding grain**

```css
.glass { position: relative; }
.glass::before {                 /* a masked 1px ring, lit from the top left */
  content: ""; position: absolute; inset: 0; padding: 1px; border-radius: inherit; pointer-events: none;
  background: linear-gradient(135deg, rgba(255,255,255,.6), rgba(255,255,255,.05) 40%, rgba(255,255,255,.15));
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor; mask-composite: exclude;
}
.glass::after {                  /* a faint feTurbulence noise overlay against banding, opacity 0.06 or less */
  content: ""; position: absolute; inset: 0; border-radius: inherit; pointer-events: none; opacity: .05;
  background-image: url("data:image/svg+xml,…<svg><filter><feTurbulence …/></filter></svg>…");
}
```

**Motion.** Animate the qualities of the glass, such as frost, highlight and lift, not its geometry. On hover, raise the panel about 4 px, and change its shadow and background:

```css
.glass { transition: transform 300ms, box-shadow 300ms, background-color 300ms; }
.glass:hover { transform: translateY(-4px); background: rgba(255,255,255,.14); }
```

For an entrance, the frost resolves from clear. Pair a `[data-enter]` transition with `@starting-style`:

```css
.glass[data-enter] { transition: backdrop-filter 600ms, opacity 600ms, transform 600ms; }
@starting-style { .glass[data-enter] { backdrop-filter: blur(0); opacity: 0; transform: translateY(16px); } }
```

For a specular sweep, a skewed white gradient crosses the surface on hover. Use a child element, so the grain overlay stays free:

```css
.sheen { position: absolute; inset: 0; pointer-events: none;
  background: linear-gradient(115deg, transparent 40%, rgba(255,255,255,.35) 50%, transparent 60%);
  transform: translateX(-120%) skewX(-20deg); transition: transform 900ms; }
.glass:hover .sheen { transform: translateX(120%) skewX(-20deg); }
```

Animating the blur radius is the most expensive part, because the backdrop is re-blurred every frame. If hover janks, keep the blur change small or snap it, and animate `transform`, `box-shadow` and `background` instead.

**Liquid glass: refraction.** Feed an `feTurbulence` into an `feDisplacementMap`, and apply the filter to one element over a `backdrop-filter` frost. Use a base frequency of about 0.008 to 0.012, animated over 12 to 20 seconds. A displacement scale of 8 to 14 is subtle, 20 to 30 pronounced, and above 40 molten. Use it on one hero element only:

```html
<svg width="0" height="0" style="position:absolute">
  <filter id="liquid">
    <feTurbulence type="fractalNoise" baseFrequency="0.008 0.012" numOctaves="2" seed="3" result="n">
      <animate attributeName="baseFrequency" dur="16s" values="0.008 0.012;0.012 0.008;0.008 0.012" repeatCount="indefinite"/>
    </feTurbulence>
    <feDisplacementMap in="SourceGraphic" in2="n" scale="22" xChannelSelector="R" yChannelSelector="G"/>
  </filter>
</svg>
<div class="glass liquid">…</div>   <!-- .liquid { filter: url(#liquid); } -->
```

**Performance.** Limit visible glass panels. Avoid stacking `backdrop-filter` elements: each nested surface can re-filter pixels that were already blurred. Above a 40 px radius on a large panel, reduce the radius or the filtered area and measure again. Add `will-change` only while the element animates.

**Accessibility (required)**

```css
@media (prefers-reduced-transparency: reduce) { .glass { background: #1a1a2e; backdrop-filter: none; } .glass::after { display: none; } }
@media (prefers-reduced-motion: reduce) { .glass, .sheen { transition: none; animation: none; } .liquid { filter: none; } }
@supports not (backdrop-filter: blur(1px)) { .glass { background: rgba(30,30,50,.85); } }
```

Over photos, put a scrim under the text. Body text needs 4.5 to 1 contrast and large text 3 to 1, measured against the brightest part of the backdrop. A text shadow can help.

**Standalone file and seek harness.** The deliverable is one `.html` file: a busy backdrop, the glass markup, the CSS, and the inline SVG filter. No build step is needed. The harness pins a state and a frame:

```html
<script>
  const p = new URLSearchParams(location.search), state = p.get("state"), t = p.get("t");
  if (state) document.documentElement.dataset.state = state;          // CSS keys off :root[data-state="hover"]
  if (t !== null) {
    document.getAnimations().forEach(a => { a.currentTime = parseFloat(t) * 1000; a.pause(); }); // freeze the CSS sweep
    document.querySelector("svg")?.setCurrentTime?.(parseFloat(t));  // freeze the SMIL refraction
    window.__ready = true;
  }
</script>
```

**Verify.** Screenshot the rest and hover states, and one frozen frame of the loop:

```bash
./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/glass.html?state=hover" hover.png
./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/glass.html?t=2" loop.png
```

For a reviewed page with a `?t=N` harness, wait for `window.__ready = true` after drawing. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1` with the actual file and times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`. Check that the blur and edge highlight are visible, that the grain stops banding, and that text contrast holds. Watch for these artifacts: a flat box because the backdrop is not busy, banding, and text lost against bright areas. To check the fallback, emulate `prefers-reduced-transparency` in Playwright and confirm the panel is solid and readable.

| Need | Approach |
|---|---|
| Frost | `backdrop-filter` blur with saturate |
| Edge | masked `::before` ring with a lit corner |
| Hover | `transform`, `box-shadow` and `background` |
| Entrance | `@starting-style` with `[data-enter]` |
| Refraction | `feDisplacementMap` driven by `feTurbulence`, on one element |
| No `backdrop-filter` | `@supports not` opaque fallback |

**Before you finish.** The file opens with no console errors. The glass reads as glass, with blur, edge highlight, layered shadow and grain all visible. Contrast holds at 4.5 to 1 over the brightest backdrop. `?state=` and `?t=N` land a deterministic frame. Reduced transparency gives a solid panel, reduced motion stops the sweep and refraction, and the `@supports` fallback applies. Glass count is limited, nothing is nested, and refraction sits on one element.

**Done when** the panel reads as glass in its default state, the hover and frozen frames are correct, and the solid fallback is legible.

## Write the brand motion system

For a product, deliver the full seven-part motion document even if the immediate request covers only tokens and a component. Put the requested entries first, then show how they fit the other parts. Tokens are mandatory; define both directions and the reduced-motion result for each component.

The output is a fill-in motion guidelines document, not code. Scope it first:
- One site or campaign: a light version, with principles, tokens and a short library.
- A product (app or web): the full seven-part document, with tokens mandatory.
- A brand across product, marketing and broadcast: the full document, plus one named motion personality preset that every medium follows. Snappier presets give shorter durations; premium presets give longer, smoother ones.

Write the seven parts in this order:
1. Principles: three to five named beliefs, each with a one-line numeric rule. Do not write adjectives.
2. Timing and easing tokens, named by purpose (for example `duration-base`), not by value (`duration-250`).
3. Motion library: entrance, exit and transition patterns, each naming the tokens it uses.
4. Logo rules, with an allowed list and a never list. Allowed: one signature reveal at `duration-slow` to `duration-slower` with `ease-emphasized`. Never: stretching, free rotation, a colour off the palette, animating on every appearance, or exceeding the maximum duration.
5. Feedback and state: loading uses a skeleton for layout, a spinner only for short waits, and progress for waits over about one second. Success and error pair motion with a label or icon. Hover and focus use `duration-fast` with `ease-standard`.
6. Accessibility: reduced motion swaps movement for fades or instant changes. Flashing stays at three or fewer per second, with no full-screen strobing. No meaning is carried by motion or colour alone. Focus indicators never animate out of view.
7. Do and don't pairs, each with a millisecond value.

Tokens:
- Durations: `instant` 100 ms (taps and toggles); `fast` 150 ms (hover, small state change); `base` 250 ms (the default); `slow` 400 ms (modals, sections); `slower` 600 ms (hero or full-screen moments).
- Easing: `standard` cubic-bezier(0.4, 0, 0.2, 1) for moves within view; `decelerate` (0, 0, 0.2, 1) for entrances; `accelerate` (0.4, 0, 1, 1) for exits; `emphasized` (0.2, 0, 0, 1) for brand moments; `spring` only for playful accents; `linear` only for continuous loops such as spinners and progress.

Rules that decide the token:
- A larger element or a longer travel takes a longer duration.
- Entrances decelerate. Exits accelerate, and are shorter than the entrance.
- Stagger items by 30 to 50 ms, so the group feels alive without dragging.
- If a motion cannot name its token, it is a one-off, and one-offs make a system feel inconsistent.

Examples: a fade-in is `base` with `decelerate`. A modal opens with `slow` and `emphasized`, scaling from 0.96 to 1 while the backdrop fades in, and closes with `base` and `accelerate`.

Anti-pattern: "Animations should feel smooth, modern and delightful, with nice easing." It names no token and no value, so no engineer can build from it, and every reader will interpret it differently.

Check the document: three to five principles, each with a rule. Every duration and easing has a value. Every library pattern names its tokens. The logo section has both allowed and never lists. An accessibility section is present. Every do and don't pair has values. No token is named by its literal value.

Done when an engineer can implement any pattern in the library from the document alone. If the team uses an upstream principles framework, cite it rather than copying its tables.
