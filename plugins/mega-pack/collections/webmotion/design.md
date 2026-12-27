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

Deliver a **motion specification**, not an implementation. Show the requested component first if useful, then its place in the system.

- One campaign or site: principles, tokens and a short library with accessible alternatives. Add mark and state rules where relevant.
- Product app or web product: the full seven-part document; tokens are mandatory. Record both directions, interruption and reduced motion for each pattern.
- Product, marketing and broadcast together: also choose one named personality from the approved brief or bundled `craft:motion-art-direction`. For example, Corporate uses deliberate landings with little or no overshoot. A Premium treatment can lengthen a signature reveal without delaying input. Translate intent into a focal action, supporting response and quiet background; `craft:animation-principles` covers layering and stagger. Don't require a separate skill install.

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
