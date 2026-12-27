<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->
<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Surfaces and brand motion

## Build glass surfaces that stay legible

**Frosted nav over a photo.** Put a scrim or opaque plate under the text. Check the brightest and darkest scroll positions, hover, focus and open states: WCAG AA requires 4.5:1 for body text and 3:1 for large text against the composited result. Default to solid; under reduced transparency turn **both** filter properties off and restore an opaque fill. Keep the text layer separate from animated reflections.

**Use one filter.** Don't stack `backdrop-filter` elements. Filter one shared panel, not each link, inner card or dropdown. Use a solid or tinted inner scrim, not another blur. Overlapping surfaces may require separate backdrop captures, intermediate textures and compositing passes. The cost of nested filters is not a universal quadratic function of layer count. A naive square blur samples `(2r + 1)²` pixels per output pixel, but browsers can use separable passes, tiles, downsampling and caching. Profile the actual device rather than extrapolating from that formula.

**Why the grey box looks flat.** `backdrop-filter` samples the scene *behind* the panel; a uniform grey field stays grey after blur. Give it a gradient with visible variation, or a photo. Compose four cues: frost (16 px blur and 160% saturation, including the WebKit prefix), translucency (12% white fill), a brighter edge (25% white) and layered shadows for depth. Use 8–12 px for small chrome. Over a plain background skip filtering and use an opaque surface.

**Working photo-nav stand-in.** This local gradient deliberately puts light and dark areas behind the panel. Replace it with your actual photo to test its brightest crop. The label and links each have their own opaque backing; the transparent rim carries the effect. A keyboard-operable solid option works even where the transparency preference is unavailable. Keep the checkbox and nav siblings and change both ID references and the CSS selector together if repeating this example.

```html
<header class="photo-nav">
  <input id="solid-nav" type="checkbox"><label for="solid-nav">Solid navigation</label>
  <nav class="glass" aria-label="Field guide">
    <div class="effects" aria-hidden="true"><span class="sheen"></span></div>
    <div class="copy">
      <a href="#map">Map</a><a href="#tides">Tide times</a><a href="#safety">Water safety</a>
    </div>
  </nav>
</header>
```

For a login or preview card use this structure instead. Keep critical fields and labels in `.copy`; use the first CSS block for either example. Solid mode must work without the optional lens or hover code.

```html
<section class="glass">
  <div class="effects" aria-hidden="true"><span class="sheen"></span></div>
  <div class="copy"><h2>Preview</h2><button>Open</button></div>
</section>
```

```css
.photo-nav {
  padding:clamp(1rem, 5vw, 4rem); font:1rem/1.5 system-ui;
  background:radial-gradient(ellipse at 75% 15%, white, transparent 48%),
             linear-gradient(115deg,#062136 10%,#008378 52%,#fff6c7 92%);
}
.photo-nav label { background:#15202e; color:white; border-radius:.25rem; padding:.25rem .5rem; }
.photo-nav input { width:1.25rem; height:1.25rem; vertical-align:middle; margin:0 .5rem 0 0; }
.photo-nav .glass { max-width:42rem; margin:1rem auto 0; }
.photo-nav .copy { display:flex; flex-wrap:wrap; gap:.25rem 1rem; }
.photo-nav a { color:inherit; overflow-wrap:anywhere; padding:.625rem .125rem; }
.photo-nav :focus-visible { outline:3px solid white; outline-offset:2px; box-shadow:0 0 0 6px #15202e; }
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
#solid-nav:checked ~ .glass {
  background:#172331; -webkit-backdrop-filter:none; backdrop-filter:none; transition:none;
}
#solid-nav:checked ~ .glass::before, #solid-nav:checked ~ .glass .effects { display:none; }
@media (prefers-reduced-transparency:reduce), (forced-colors:active) {
  :root .glass { background:#172331; -webkit-backdrop-filter:none; backdrop-filter:none; transition:none; }
  .glass::before, .glass .effects { display:none; }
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

**Choose a scrim from evidence.** The opaque `.copy` backing is the robust default for an unknown or moving image. If more of the photo must show through, test both directions: white text over a dark scrim, and dark text over a light one. Hide only the lettering and backing in an isolated test, keep the frost, rim and grain, and sample the rendered pixels behind the text at every crop, including bright highlights and dark shadows. Don't sample the unfiltered source image or average the whole card. Restore the controls before verification.

This helper tries integer percentages from transparent to solid. It models ordinary source-over compositing of a flat scrim on opaque 8-bit sRGB samples, then linearizes the resulting colour for the contrast ratio. It assumes solid ink; mixed colour spaces, translucent text, reflections above the plate and antialiasing need a separate rendered check. It returns `null` if the proposed ink/plate cannot meet the target on all the samples.

```js
function chooseScrim(ink, plate, samples, target = 4.5) {
  const rgb = value => Array.isArray(value) && value.length === 3 &&
    value.every(n => Number.isInteger(n) && n >= 0 && n <= 255);
  if (!Array.isArray(samples) || !samples.length || ![ink,plate,...samples].every(rgb)) {
    throw TypeError('Expected RGB samples, ink and plate');
  }
  if (!Number.isFinite(target) || target < 1 || target > 21) throw RangeError('contrast');
  function luminance(channels) {
    return channels.reduce((sum, byte, i) => {
      const c = byte / 255;
      const linear = c <= .04045 ? c / 12.92 : ((c + .055) / 1.055) ** 2.4;
      return sum + linear * [.2126, .7152, .0722][i];
    }, 0);
  }
  const text = luminance(ink);
  for (let percent = 0; percent <= 100; percent++) {
    const alpha = percent / 100;
    let ratio = Infinity;
    for (const sample of samples) {
      const bg = luminance(sample.map((c, i) => Math.round(c*(1-alpha) + plate[i]*alpha)));
      ratio = Math.min(ratio, (Math.max(text,bg)+.05) / (Math.min(text,bg)+.05));
    }
    if (ratio >= target) return {alpha, ratio};
  }
  return null;
}
```

With `const white = [255,255,255], black = [0,0,0]`, `chooseScrim(white, black, [black,white])` starts passing at 54% black. Reversing ink and plate starts at 46% white. Allow headroom: for example use `color:white; background:rgb(0 0 0 / 60%)` or `color:black; background:rgb(255 255 255 / 60%)` on `.copy`, never `opacity:.6` on a text ancestor. Keep opaque equivalents under the manual solid setting, reduced transparency and unsupported filters; keep system colours in forced colours. Recheck actual text, active links and focus at 320 px and desktop, over the full scroll. Reject a rounded 4.49:1 result for ordinary text.

**Janky hover? Stop tweening the blur radius first.** Refiltering a moving photo can be the most expensive part of the frame. Keep the radius constant. Animate `transform`, and add `background-color` and `box-shadow` only if measurement allows. Tint and shadow can repaint. Even moving a filtered panel over stationary content can change the backdrop it must sample. For a sticky bar on a scrolling photo, keep the filtered shell stationary and move or fade an unfiltered inner decoration instead. Never use `transition: all` here.

**Make the trade-off measurable.** Record the same hover and scroll on a target phone with (1) solid mode, (2) fixed blur, (3) fixed blur plus transform, then (4) the tint and shadow below. Compare dropped frames, paint, raster and composite time; 60 Hz leaves 16.7 ms for the *whole* page. If the last step regresses, fade a static tint and shadow layer via opacity. If fixed blur alone stalls, shrink its bounds, reduce radius or ship solid. A 390 × 80 CSS-pixel strip at DPR 3 already covers 280,800 physical pixels, before blur margins and intermediate passes. Clip only the sheen, not focus outlines. For a one-shot scroll reveal use an IntersectionObserver, unobserve after entry and keep base content visible.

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

**Measure a repeatable A/B, not a universal blur multiplier.** On an isolated copy of the gradient header above, add this test-only CSS and JS. Enable motion, leave the pointer and focus outside the nav, close unrelated busy tabs and run `console.table(await compareFrost(document.querySelector('.photo-nav')))`. The first pass forces the solid checkbox; the second restores one fixed blur. The same enlarged gradient advances by the same fractions in both. Keep the entire panel visible and leave CSS dimensions, position, viewport, DPR and target refresh rate constant. The probe checks viewport bounds, ancestor clipping and a shared geometry baseline across both passes. It rejects interruptions, unavailable filters and disabled motion. Keep overlays out of the fixture: geometric intersection alone cannot detect another window or element covering the panel.

```css
.photo-nav[data-frost-test] { background-size:150% 100%; }
.photo-nav[data-frost-test] .glass,
.photo-nav[data-frost-test] .sheen { transition:none; }
```

```js
function frameSummary(times, budgetMs) {
  if (times.length < 2 || !Number.isFinite(budgetMs) || budgetMs <= 0) throw RangeError('frame budget');
  const gaps = times.slice(1).map((t,i) => t - times[i]);
  if (gaps.some(n => !Number.isFinite(n) || n <= 0)) throw RangeError('frame order');
  gaps.sort((a,b) => a-b);
  return {intervals:gaps.length, p95ms:gaps[Math.ceil(.95*gaps.length)-1],
    overBudget:gaps.filter(ms => ms > budgetMs).length};
}
async function compareFrost(root, frames = 90, budgetMs = 1000/60) {
  const media = matchMedia('(prefers-reduced-motion: reduce)');
  if (media.matches) throw Error('motion disabled');
  if (!Number.isInteger(frames) || frames < 2 || frames > 600) throw RangeError('frames');
  if (root.hasAttribute('data-frost-test')) throw Error('probe already active');
  const panel = root.querySelector('.glass'), check = root.querySelector('#solid-nav');
  const original = check.checked;
  let baseline;
  // This small fixture should have only one possible filter owner. Keep the audit out of timed frames.
  function checkIsolation() {
    for (const node of [root, ...root.querySelectorAll('*')]) {
      for (const pseudo of [null, '::before', '::after']) {
        if (node === panel && !pseudo) continue;
        const style = getComputedStyle(node, pseudo);
        if (pseudo && (style.content === 'none' || style.content === 'normal')) continue;
        const filter = style.backdropFilter || style.webkitBackdropFilter || 'none';
        if (filter !== 'none') throw Error('extra backdrop filter in test fixture');
      }
    }
  }
  function measure(solid) {
    const style = getComputedStyle(panel);
    const filter = style.backdropFilter || style.webkitBackdropFilter || 'none';
    if (check.checked !== solid || (solid ? filter !== 'none' : !filter.includes('blur('))) {
      throw Error('filter unavailable or mode changed');
    }
    const rect = panel.getBoundingClientRect(), scene = root.getBoundingClientRect();
    const view = window.visualViewport;
    const left = view?.offsetLeft ?? 0, top = view?.offsetTop ?? 0;
    const width = view?.width ?? innerWidth, height = view?.height ?? innerHeight;
    const pixels = Math.round(rect.width * rect.height * devicePixelRatio ** 2);
    if (!pixels || document.hidden || !panel.isConnected || style.visibility !== 'visible' ||
        panel.checkVisibility?.({opacityProperty:true, visibilityProperty:true, contentVisibilityAuto:true}) === false ||
        rect.left < left || rect.top < top || rect.right > left+width || rect.bottom > top+height) {
      throw Error('panel not fully visible');
    }
    const bounds = [rect.left,rect.top,rect.width,rect.height, scene.left,scene.top,scene.width,scene.height,
      innerWidth,innerHeight,scrollX,scrollY,left,top,width,height,view?.scale,devicePixelRatio];
    baseline ??= bounds;
    if (bounds.some((value,i) => value !== baseline[i])) throw Error('geometry, viewport or DPR changed');
    return {filter,pixels};
  }
  function sample(solid) {
    check.checked = solid;
    checkIsolation();
    const {filter,pixels} = measure(solid);
    return new Promise((resolve,reject) => {
      const times = [];
      const clipping = new IntersectionObserver(entries => {
        if (closed) return;
        if (entries.some(entry => !entry.isIntersecting || entry.intersectionRatio < 1)) {
          fail(Error('panel not fully visible'));
        } else if (frame === undefined) frame = requestAnimationFrame(tick);
      }, {threshold:1});
      const pan = root.animate([{backgroundPosition:'0% 50%'}, {backgroundPosition:'100% 50%'}],
        {duration:1000, fill:'both'});
      pan.pause(); pan.currentTime = 0;
      let frame, closed = false, step = -3; // warm up before timing
      function cleanup() {
        closed = true; clipping.disconnect();
        cancelAnimationFrame(frame); pan.cancel();
        media.removeEventListener('change', abort);
        document.removeEventListener('visibilitychange', abort);
      }
      function fail(error) { cleanup(); reject(error); }
      function abort() { fail(Error('visibility or motion setting changed')); }
      function tick(time) {
        try {
          if (measure(solid).filter !== filter || pan.playState === 'idle') throw Error('sample interrupted');
          if (step >= 0) times.push(time);
          if (step === frames) { cleanup(); resolve({filter,pixels,times}); return; }
          step++;
          pan.currentTime = Math.max(0, step) * 1000 / frames;
          frame = requestAnimationFrame(tick);
        } catch (error) { fail(error); }
      }
      media.addEventListener('change', abort);
      document.addEventListener('visibilitychange', abort);
      clipping.observe(panel); // Start only after the first full intersection.
    });
  }
  root.setAttribute('data-frost-test','');
  try {
    const results = {};
    for (const key of ['solid','frost']) {
      const {filter,pixels,times} = await sample(key === 'solid');
      checkIsolation();
      results[key] = {filter,pixels,...frameSummary(times,budgetMs)};
    }
    return results;
  } finally {
    check.checked = original;
    root.removeAttribute('data-frost-test');
  }
}
```

`extra backdrop filter` means the comparison is contaminated. Inspect the header, inner scrim, links and generated `::before`/`::after` layers; remove their filters and rerun. The check is conservative about hidden nodes and samples the light DOM at pass boundaries, not the entire page or every intermediate frame. Use a standalone fixture without unrelated animation, shadow roots or filtered ancestors. This check does **not** estimate how layering scales.

`pixels` estimates covered physical pixels before extra surfaces or blur padding. `p95ms` is the 95th percentile of animation-frame **callback intervals**, not GPU time. `overBudget` counts intervals above the supplied threshold, not dropped frames; even refresh jitter can cross it. Pass `1000/120` on a 120 Hz target. Repeat, swap the order in a second run to expose warm-cache bias, and pair it with a Performance trace. If solid and frost both stall, inspect paint from the moving gradient or main-thread work before blaming blur. If frost alone regresses, reduce the filtered area or use the solid treatment. Neither result establishes the cost of a different photo, GPU or nested filter stack.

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
```

Check both preferences independently. With solid mode enabled **while hovered**, inspect the computed fill (alpha 1), both filters (none) and the effects layer (hidden). No transition should briefly expose the photo. With reduced motion alone keep the resting frost if it passes contrast but remove the hover travel. For the optional ripple, pause SVG animation in JS and remove offsets, not just transitions. For a longer, repeating loop supply a visible pause control. Compare the same scroll with filters on/off; reduce covered area or radius if necessary. Avoid permanent `will-change`.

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
