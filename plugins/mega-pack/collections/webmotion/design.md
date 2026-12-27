<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->
<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Surfaces and brand motion

## Build glass surfaces that stay legible

**Start with legible content.** A frosted nav, card or modal needs a real backdrop (an image, gradient or moving content); `backdrop-filter` samples what is **behind** a panel, so a solid backdrop looks flat. Choose the text colour and a scrim first. Test the lightest and darkest crops, scroll positions, focus ring, hover and open states. For WCAG AA, body copy needs at least 4.5:1 and large text 3:1 against its actual composited background. Use an opaque text plate if the photo can change unpredictably.

**Build one surface, not nested filters.** Four ingredients: a translucent fill, frost with a little saturation, a rim brighter than the fill, and a layered shadow for depth. For dark glass use a deeper black tint and soften the inner light. Try 8–12 px for small chrome; reserve stronger frost for a single modal after measuring it. The example defaults to solid and opts into translucency only where filters work. Put the decorative layers behind the text. Do not clip focus outlines on interactive descendants.

```html
<section class="glass">
  <div class="effects" aria-hidden="true"><span class="sheen"></span></div>
  <div class="copy"><h2>Preview</h2><button>Open</button></div>
</section>
```

```css
.glass {
  position:relative; isolation:isolate; border-radius:1.2rem;
  background:#172331; color:white; border:1px solid rgba(255,255,255,0.25);
  box-shadow:0 14px 32px rgb(0 0 0 / 24%), inset 0 1px rgb(255 255 255 / 32%),
             inset 0 -1px rgb(0 0 0 / 18%);
}
.glass .copy { position:relative; margin:1rem; padding:1rem; background:#15202e; border-radius:.6rem; }
.effects { position:absolute; inset:0; overflow:hidden; border-radius:inherit; pointer-events:none; }
@supports ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
  .glass {
    background:rgba(255,255,255,.12);
    -webkit-backdrop-filter:blur(16px) saturate(160%);
    backdrop-filter:blur(16px) saturate(160%);
  }
}
@supports (mask-composite:exclude) {
  .glass::before {
    content:''; position:absolute; inset:0; padding:1px; border-radius:inherit; pointer-events:none;
    background:linear-gradient(145deg,#fffc,transparent 38%,transparent 65%,#fff4);
    mask:linear-gradient(black 0 0) content-box, linear-gradient(black 0 0);
    mask-composite:exclude;
  }
}
.effects::after {
  content:''; position:absolute; inset:0; opacity:.04; mix-blend-mode:overlay;
  background-image:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='96' height='96'%3E%3Cfilter id='g'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.72' seed='11' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='96' height='96' filter='url(%23g)'/%3E%3C/svg%3E");
}
```

The mask subtracts the content box leaving a one-pixel specular rim. For older prefixed masking use two `-webkit-mask` layers and `-webkit-mask-composite:xor`, or keep the plain border. The faint, static SVG grain dithers gradient banding; remove it if the crop already has texture. For a strict CSP use a reviewed local tile instead of a data URI.

**Lift, reveal and sweep.** Keep the backdrop blur radius fixed. Re-blurring a moving photographic backdrop can be the most expensive part. Animate transform, background tint and box-shadow instead; the last two may repaint, so compare against fading a prepainted shadow. Use a separate clipped child for the sheen. Apply the state override on the root before styles resolve for stills. For scroll entrance use an IntersectionObserver to add a one-shot reveal class to visible panels and unobserve them; keep content visible before enhancement.

```css
.sheen { display:block; height:100%; transform:translateX(-110%);
  background:linear-gradient(110deg, transparent 34%, #fff5, transparent 66%); }
@media (prefers-reduced-motion:no-preference) {
  .glass { transition:transform .24s ease-out, opacity .24s ease-out; }
  .sheen { transition:transform .7s ease-in-out; }
  .glass:is(:hover,:focus-within), [data-state=hover] .glass { transform:translateY(-3px); }
  .glass:is(:hover,:focus-within) .sheen, [data-state=hover] .sheen { transform:translateX(110%); }
  @starting-style { .glass[data-enter] { opacity:0; transform:translateY(8px); } }
}
```

**Liquid lens on a single hero.** SVG `filter` normally distorts the element's own `SourceGraphic`, **not** the live scene behind it. Put an aligned copy of an approved background image in the decorative `.effects` wrapper, under the sheen; for a full-bleed original, match its rendered size and offset on resize/scroll. Apply the filter to that `.lens` image only, never body text or hit targets. If the background can't be duplicated reliably, keep plain frost. Give the image some overscan so the displacement doesn't expose seams. Start with `scale="10"` for a small ripple; enlarge only after inspecting edges. Use an inline definition next to the card:

```html
<svg id="optics" width="0" height="0" aria-hidden="true" style="position:absolute">
  <defs><filter id="ripple" x="-15%" y="-15%" width="130%" height="130%">
    <feTurbulence type="fractalNoise" baseFrequency=".009" seed="8" numOctaves="2" result="field">
      <animate attributeName="baseFrequency" values=".009;.013;.009" dur="4s" repeatCount="1"/>
    </feTurbulence>
    <feDisplacementMap in="SourceGraphic" in2="field" xChannelSelector="R" yChannelSelector="G" scale="10"/>
  </filter></defs>
</svg>
```

```css
.lens { position:absolute; inset:-5%; width:110%; height:110%; object-fit:cover; opacity:.45; }
@media (prefers-reduced-motion:no-preference) { .lens { filter:url(#ripple); } }
@media (prefers-reduced-motion:reduce) { .sheen, .lens { display:none; } }
@media (prefers-reduced-transparency:reduce), (forced-colors:active) {
  .glass { background:#172331; -webkit-backdrop-filter:none; backdrop-filter:none; }
  .glass::before, .effects { display:none; }
}
```

Also provide a manual solid setting using the same rules for browsers without the transparency preference. Under reduced motion pause SVG animation in JS and remove offsets, not just transitions. For a longer, repeating loop supply a visible pause control. Never stack backdrop filters as a shortcut to stronger frost; overlapping surfaces can repeat captures and filtering. A naive square kernel may grow quadratically with radius, but implementations vary and nesting does **not** imply a fixed multiplier. Compare frame times while scrolling the same crop on the same phone with filters on/off, then reduce covered area, number of panels or blur. Avoid permanent `will-change`.

**Freeze both clocks.** For an offline HTML demo initialize `data-state` from `?state=hover` or `rest`. To see a moving highlight, trigger a real state change after initial layout, or author a CSS keyframe sweep; a settled hover alone has no halfway transition. Wait for image decode and fonts. Use this helper for `?t=N`, including zero; Web Animations use milliseconds and SMIL uses seconds.

```js
function freezeGlass(svg, animations, seconds) {
  if (!Number.isFinite(seconds) || seconds < 0) throw new RangeError('time');
  svg?.pauseAnimations();
  svg?.setCurrentTime(seconds);
  for (const animation of animations) {
    animation.pause();
    animation.currentTime = seconds * 1000;
  }
}
```

Call `freezeGlass(document.querySelector('#optics'), document.getAnimations(), Number(t))` only if the parameter is present. Set `window.__ready = true` after the requested frame is drawn. Follow `runtime/media.md`: for a reviewed file use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" glass.html 0 2 4`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-2.png frame-4.png`. Capture hover and focus separately. Check the rim, grain, contrast, seam, console and live preference changes. Test unsupported filters by disabling both declarations and their translucent fill, not by assuming every automation tool can emulate reduced transparency.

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
