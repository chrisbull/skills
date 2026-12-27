<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->
<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Surfaces and brand motion

## Build glass surfaces that stay legible

**Frosted nav over a photo.** Put a scrim or opaque plate under the text. Check the brightest and darkest scroll positions, hover, focus and open states: WCAG AA requires 4.5:1 for body text and 3:1 for large text against the composited result. Default to solid; under reduced transparency turn **both** filter properties off and restore an opaque fill. Keep the text layer separate from animated reflections.

**Use one filter.** Put `backdrop-filter` on the shared panel, not each link or dropdown. Use a solid or tinted inner scrim, not another blur. Nested layers can add captures, compositing passes and overlapping work. A naive kernel samples `(2r + 1)²` pixels as radius grows; this does **not** imply quadratic cost in nesting depth. Measure actual frame time on the target phone.

For a glass card over a photo or gradient, try 12% white fill, 16 px blur at 160% saturation, a 25% white rim and layered shadows. Use 8–12 px for small chrome. A flat backdrop has nothing to blur; use a solid fill there.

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

**Janky hover? Stop tweening the blur radius first.** Refiltering a moving photo can dominate the frame. Hold blur fixed and compare three recordings over the same scroll: motion off, transform alone, then transform with background tint and box-shadow as below. Tint and shadow can repaint. If they miss budget, fade a prepainted shadow and tint layer via opacity instead. If scrolling still stalls, shrink the filtered area or use the opaque fallback. Clip only the sheen, not focus outlines. For a one-shot scroll reveal, use an IntersectionObserver, unobserve after entry and keep the base content visible.

```css
.sheen { display:block; height:100%; transform:translateX(-110%);
  background:linear-gradient(110deg, transparent 34%, #fff5, transparent 66%); }
@media (prefers-reduced-motion:no-preference) {
  .glass { transition:transform .2s ease-out, opacity .2s, background-color .2s, box-shadow .2s; }
  .sheen { transition:transform .7s ease-in-out; }
  .glass:is(:hover,:focus-within), [data-state=hover] .glass {
    transform:translateY(-3px); box-shadow:0 18px 36px rgb(0 0 0 / 28%), inset 0 1px #fff7;
  }
  @supports ((backdrop-filter:blur(1px)) or (-webkit-backdrop-filter:blur(1px))) {
    .glass:where(:hover,:focus-within), :where([data-state=hover]) .glass { background-color:#ffffff30; }
  }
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

Also provide a manual solid setting using the same rules for browsers without the transparency preference. Under reduced motion pause SVG animation in JS and remove offsets, not just transitions. For a longer, repeating loop supply a visible pause control. Compare the same scroll with filters on/off; reduce covered area or radius if necessary. Avoid permanent `will-change`.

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

Deliver a **motion specification**, not an implementation. Show the requested component first if useful, then its place in the system.

- One campaign or site: principles, tokens and a short library with accessible alternatives. Add mark and state rules where relevant.
- Product app or web product: the full seven-part document; tokens are mandatory. Record both directions, interruption and reduced motion for each pattern.
- Product, marketing and broadcast together: also choose one named personality from the approved brief or bundled `craft:motion-art-direction`. For example, Corporate uses deliberate landings with little or no overshoot. A Premium treatment can lengthen a signature reveal without delaying input. Translate intent into a focal action, supporting response and quiet background; `craft:animation-principles` covers layering and stagger. Don't require a separate skill install.

For an app plus a marketing site, deliver one full seven-part standard even if the immediate request is just a modal. Use shared tokens; list the approved marketing exceptions rather than forking the product timing. Attach this line to the modal spec:

> Product handoff: [version] · [app and site owners] · [mandatory token table] · [modal open / close / reversal] · [reduced-motion and focus checks] · [exceptions with expiry] · [approver] · [date].

### Worked critique: turn a vague guideline into a menu rule

**Before:** “Menus should feel polished and lively without slowing anyone down.”

**Problem:** there are no named tokens, no duration values or easing curves, and no directional rules for entrance or exit. Two engineers could build a 600 ms bounce and a 100 ms fade and both claim compliance. There is no reproducible acceptance test.

**Rewrite:** replace the adjectives with a token table and **one numeric rule per principle**. For example, responsiveness limits a menu entrance to 250 ms. Open with `duration-base` (250 ms) and `ease-decelerate`; close faster with `duration-fast` (150 ms) and `ease-accelerate`. Use the curves below. Verify both timings, reverse the action mid-open and check that reduced motion shows the final state without travel.

### Reusable specification

Fill the brackets and insert the actual token and pattern rows, not links to an unavailable design file. The owner maintains one vocabulary; designers cite patterns and engineers bind the same names to their platform's theme or animation settings.

```text
MOTION STANDARD [brand / surfaces] · owner [team] · version [ID] · reviewed [date]
Purpose [what the user should understand] · personality [name / evidence / excluded trait]
1. Principles [three to five names, each with one numeric rule and its reason]
2. Tokens [semantic name / value or curve / units / use / exceptions]
3. Library [pattern / trigger / start and end / in and out tokens / interruption / reduced motion]
4. Logo [approved artwork / permitted occasion / reveal and maximum ms / never do / static mark]
5. States [loading threshold / progress / success / error / hover / focus / non-motion cues]
6. Accessibility [reduced motion / contrast / focus / photosensitivity / pause or skip / test]
7. Examples [do with measured value / don't with counterexample / consequence]
Acceptance [reviewer / full and reduced checks / interrupted action / exceptions / version]
```

### 1. Make principles testable

- **Orient:** allow at most 1 focal change at a time. Remove a flourish if the reviewer can't say what it explains.
- **Respond:** start feedback on input; keep routine transitions at or below 250 ms. Never lock the control until a timer completes.
- **Settle:** a surface arriving in 400 ms leaves in 250 ms. Let it slow as it lands and accelerate away.
- **Repeat:** use 1 shared pattern per action across screens. Reuse the same menu tokens, not a new curve for each menu.
- **Respect choice:** limit nonessential travel to 0 px under reduced motion; keep the task, status and keyboard path intact.

### 2. Define once, tune by purpose

Use semantic names such as `duration-base`, not a literal like `duration-250`. These are starting values, not platform requirements. Select one value per token across the system, not a fresh value within the range on every screen. Longer travel or a larger surface can move up a step.

| Token | Example value | Tuning range or use |
|---|---|---|
| `duration-instant` | 100 ms | 80–120 ms; tap or toggle feedback |
| `duration-fast` | 150 ms | 120–200 ms; hover and small exits |
| `duration-base` | 250 ms | 200–300 ms; default component transition |
| `duration-slow` | 400 ms | 350–500 ms; larger panels |
| `duration-slower` | 600 ms | 500–800 ms; reserved for a signature moment |
| `ease-standard` | cubic-bezier(0.4, 0, 0.2, 1) | Reposition a visible item |
| `ease-decelerate` | cubic-bezier(0, 0, 0.2, 1) | Enter at speed, settle in place |
| `ease-accelerate` | cubic-bezier(0.4, 0, 1, 1) | Shorter exit |
| `ease-emphasized` | cubic-bezier(0.2, 0, 0, 1) | Stronger arrival for a modal or mark |
| `ease-linear` | linear | Continuous rotation only, not a menu or discrete jump |
| `ease-spring` | mass 1, stiffness 300, damping 24, initial velocity 0 | Optional playful accent; verify settling in the target engine, not a fixed-duration cut |
| `move-sm` | 8 px | Local offset |
| `move-md` | 16 px | Panel offset |
| `move-lg` | 32 px | Large surface only |
| `scale-enter` | 0.96 → 1 | Small proportional settle, never distort a mark |
| `stagger-offset` | 40 ms | 30–50 ms between starts |

### 3. Specify what moves in both directions

Opacity in means 0 → 1; out means 1 → 0. On a reversal, retarget from the current visual state and cancel stale completion work. The latest requested state wins, including when motion is skipped.

| Pattern | In or forward | Out or reverse | Reduced motion |
|---|---|---|---|
| Fade hint | Opacity in, `duration-base` + `ease-decelerate` | Opacity out, `duration-fast` + `ease-accelerate` | Show or hide immediately |
| Scale menu | `scale-enter` and fade in, `duration-base` + `ease-decelerate` | Reverse scale and fade out, `duration-fast` + `ease-accelerate` | No scale; instant state |
| Slide panel | Y from `move-md` to zero and fade in, `duration-slow` + `ease-decelerate` | Return to `move-md` and fade out, `duration-base` + `ease-accelerate` | No travel; immediate |
| Modal | `scale-enter` (0.96 → 1), panel and backdrop fade in, `duration-slow` + `ease-emphasized` | Reverse scale and both fades, `duration-base` + `ease-accelerate` | Instant panel and scrim; same focus transfer and return |
| Section switch | Crossfade old to new, `duration-base` + `ease-standard` | Crossfade back, `duration-base` + `ease-standard` | Replace instantly; preserve reading position |
| List | Fade in per item, `duration-fast` + `ease-decelerate`, delayed by index × `stagger-offset` | Fade out together, `duration-instant` + `ease-accelerate` | Reveal all together, no delay |

A section swap is a symmetric change in place, not a pair of independent entrances. For a cascade, check total time: four rows take 150 + 3 × 40 = 270 ms. Cap the cascade at the visible group; never make someone wait through a long list to interact.

### 4–6. Protect the mark, state and user

**Logo — allowed:** one approved mask reveal on the opening title, `duration-slower` + `ease-emphasized`, settled within 600 ms in this example. Use a static lockup elsewhere and in reduced mode. **Never:** stretch, skew, free-rotate, recolour beyond the palette, obscure clear space, replay on every screen or exceed the agreed cap.

**State:** reserve layout with a static skeleton. A short unknown wait can use a spinner with `ease-linear` and a status label. Around one second, show measured progress if available, otherwise an honest status, not an invented percentage. Success can draw a check with `duration-base` + `ease-decelerate` alongside “Saved”. Error shows a persistent explanation and recovery action immediately; no shake required. Hover and ancillary focus styling use `duration-fast` + `ease-standard` in both directions. The focus indicator itself is immediate and must never animate out of view.

**Accessibility:** honour `prefers-reduced-motion` on entry and on change. Stop parallax, decorative loops and large transforms; use the settled state or a short fade. Offer pause for continuing autoplay. Check text and focus contrast during transitions, not just at rest. Pair every state with text or a meaningful icon, never only colour or movement. Avoid flashes; no more than three flashes per second and no full-screen strobing. Test with keyboard, reduced motion and rapid open–close–open input. Don't depend on an animation-end event to complete an action.

### 7. Review with concrete contrasts

| Do | Don't | Why |
|---|---|---|
| Open all menus on the same 250 ms deceleration | Assign a 600 ms bounce to one screen | Identical actions should have identical feedback. |
| Close a 400 ms modal with a 250 ms accelerating exit | Drift off linearly for 500 ms | The dismissed surface shouldn't hold attention. |
| Offset list starts by 40 ms | Wait 200 ms between rows | The tail delay compounds. |
| Give an error message with 0 ms delay | Flash red for 150 ms and erase it | Recovery must remain readable. |
| Show real progress or status after 1,000 ms | Leave a silent spinner for 5,000 ms | Progress is information, not decoration. |
| Use the approved 600 ms reveal once | Spin a fresh logo for 800 ms on each route | Protect recognition and proportion. |
| Preserve focus immediately and skip travel at 0 ms in reduced mode | Slide the focused control away for 400 ms | The task must remain operable. |

Before sign-off, have another person reconstruct an entry from its tokens alone. Check both directions, final focus, interruption and reduced behaviour against the documented examples. Resolve any one-off value or unspecified fallback before handing it off.
