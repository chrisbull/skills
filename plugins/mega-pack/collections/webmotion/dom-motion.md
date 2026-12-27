<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Motion in the page

## Keep page motion on transform and opacity

**Start from the final card layout.** For a size change use transform scale rather than interpolating width and height. A 300→320 px hover has a horizontal ratio of 1.0667; scaling the whole card also stretches glyphs and icons. For sharp content use FLIP: measure the first and last boxes, commit the real final layout once, invert the shell to the first box and animate back to identity. Keep the actual text outside that scale or counter-scale it continuously. Compare the endpoints and mid-frame at normal text size; profile layout work rather than declaring 60 fps from CSS alone.

Animating width and height forces layout and paint on each frame. Warn explicitly that directly scaling a text-bearing card stretches glyphs. For sharp copy, use FLIP on the shell and translate the inner text or compensate the scale at every frame; FLIP alone is not a text correction. For resizing sharp text, measure the first and last boxes, invert the position change and play the transform back to identity (FLIP). Keep the content crisp with a separate, unscaled inner layer or counter-scale it. Do not stretch glyphs to fit.

Use this to find and remove the cause of janky web motion: a property that forces the browser to redo layout or paint every frame. Route here when an animation stutters, a hover or scroll effect feels heavy, a size, position or shadow must animate, a layout change (a card moving to a new grid slot) must animate, `height: auto` must animate, or the request asks for 60 fps.

The browser renders in three stages: layout, paint and composite. Animating `width`, `height`, `top`, `left`, `margin`, `padding`, `box-shadow` or `filter` re-runs layout or paint every frame, and blocks the main thread. Animating `transform` and `opacity` runs on the compositor and skips both. That is what holds 60 or 120 fps.

**Replace each expensive property**

| Animating | Cheap replacement |
|---|---|
| `width` or `height` | `transform: scaleX()` or `scaleY()`. It stretches text, so use FLIP when content must stay sharp. |
| `top`, `left`, `margin` | `transform: translate()` |
| `box-shadow` | Paint the shadow once on a `::after` pseudo-element, and animate that element's `opacity` |
| `filter: blur()` or `backdrop-filter` | Cross-fade two layers with `opacity`. Never animate the blur radius, which re-blurs every frame. |
| `background-position` | `transform: translate()` on a child layer |

For `height: auto`, animate the grid track: `grid-template-rows` from `0fr` to `1fr`, with the child set to `overflow: hidden; min-height: 0`. Add `interpolate-size: allow-keywords` where the target browsers support it.

**FLIP for layout changes.** FLIP (First, Last, Invert, Play) animates a layout change with only `transform`:

1. First: read `getBoundingClientRect()` for the element.
2. Last: apply the DOM change, then read the rect again.
3. Invert: set a `transform` that puts the element back at its old position and size.
4. Play: animate that transform to `none` with `element.animate()`.

**Batch reads before writes.** Reading a layout property such as `offsetWidth`, `getBoundingClientRect`, `scrollTop` or `getComputedStyle` after a write forces a synchronous reflow. Read every rect first, then write any style. For many elements, batch all the reads before any mutation.

**`will-change` just in time.** Set `will-change: transform` just before an animation starts, and remove it when the element goes idle. Layers left on cost GPU memory. Never blanket-apply it to many elements, and avoid a `translateZ(0)` hack, which is harder to undo.

**Gotchas**

- `transform` percentages are relative to the element's own box, not the parent. This differs from `left: %`.
- Overusing `will-change` or `translateZ(0)` creates too many layers and hurts performance. Promote only what animates.
- `filter` and `backdrop-filter` are still expensive. Fade their presence with `opacity` instead of animating the blur radius.
- A grid `1fr` to `0fr` collapse needs `overflow: hidden` and `min-height: 0`, or it will not collapse.

**Reduced motion.** Gate non-essential motion behind the media query, and keep the feedback itself:

```css
.reveal { transition: transform 300ms ease-out, opacity 300ms; }
@media (prefers-reduced-motion: reduce) {
  .reveal { transition: opacity 300ms; transform: none; }
}
```

**One HTML file with a freeze harness.** The deliverable is one self-contained `.html` that opens in a browser, with the markup, the CSS or JS animation and a freeze harness in one file. For CSS `@keyframes`, `?t=N` sets `el.style.animationDelay = (-N) + 's'` and `el.style.animationPlayState = 'paused'`. For a Web Animations API animation, keep the animation object and call `anim.pause(); anim.currentTime = N * 1000`:

```js
const t = new URLSearchParams(location.search).get("t");
if (t !== null) {
  for (const el of document.querySelectorAll(".reveal")) {
    el.style.animationDelay = -parseFloat(t) + "s";
    el.style.animationPlayState = "paused";
  }
  window.__ready = true;
}
```

Open the file at `?t=0`, the middle and the end, and screenshot each one. Check that the text is not stretched, that FLIP lands on the real layout, and that the shadow and height transitions look right, for example with `./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/anim.html?t=0.3" frame.png`. For a reviewed page with a `?t=N` harness, wait for `window.__ready = true` after drawing. Use `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.5 1` with the actual file and times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.5.png frame-1.png`.

**Confirm the frames are compositor-only.** This is the point of the skill, so check it in two ways:

- In DevTools → Performance, record the animation. Each frame should show only Composite Layers, with no Layout or Paint band. The Frame Rendering Stats overlay should hold at 60 fps; dropped frames mean an expensive property slipped back in.
- In a headless run, read the Chromium layout counter over the animation window through the DevTools protocol, and assert that it does not move:

```js
const cdp = await page.context().newCDPSession(page);
await cdp.send("Performance.enable");
const count = async () => Object.fromEntries((await cdp.send("Performance.getMetrics")).metrics.map(m => [m.name, m.value]));
const before = await count();
await page.waitForTimeout(1500);                                  // the animation window
console.log("LayoutCount delta:", (await count()).LayoutCount - before.LayoutCount);   // expect 0
```

**Patterns and examples.** Profile a real accordion or list reorder with CPU throttling. Record first and last rectangles once, invert deltas, then animate back to identity. Inspect the timeline for layout work on every frame. Test variable-height text, focus order and reversal mid-transition with and without reduced motion.

**Done when**

- Only `transform` and `opacity` change per frame, with no Layout or Paint in the profile.
- The motion holds 60 fps with no dropped frames.
- The start, middle and end frames are correct, with no stretched text or misplaced FLIP.
- No `will-change` is left on an idle element.
- Reduced motion is honoured.

## Tier motion for reduced-motion users

A zero-duration animation or transition can suppress completion events. Never make completion of an action depend solely on those events. Where an older listener still needs to fire, use a tiny positive duration as a safety net and complete the state change independently.

Honour `prefers-reduced-motion: reduce` as graceful degradation, not as a kill switch. Removing all motion can be more disorienting, because elements teleport, and it removes useful cues such as focus rings and progress spinners.

Sort every animation into one of three tiers:

- Tier 1, remove: parallax; large slides across the viewport; scale or zoom of large elements; 3D rotation or spin; auto-playing carousels and marquees; smooth-scroll hijacking such as Lenis; scroll-pinned scenes; motion along a path.
- Tier 2, soften: replace movement with an opacity fade of 200 ms or less. Cut the distance and the duration. A 600 ms slide-in becomes a 150 ms cross-fade.
- Tier 3, keep: opacity fades, colour and background transitions, focus-ring transitions, loading indicators, and any motion that is essential to the meaning.

Gate CSS like this:

1. Write motion as the default, then override it under the query.
2. Add a safety net under the query for `*, *::before, *::after`: `animation-duration: 0.01ms`, `animation-iteration-count: 1`, `transition-duration: 0.01ms`, `scroll-behavior: auto`. Prefer a tiny nonzero duration to `0s` to avoid breaking code awaiting `transitionend` or `animationend`.
3. Layer targeted rules above the reset: remove Tier 1 transforms, restore a short opacity transition for Tier 2 and retain Tier 3 cues. Check computed styles; an `!important` reset can defeat ordinary exceptions.
4. For elaborate effects, prefer the opt-in query `(prefers-reduced-motion: no-preference)`.

Gate JavaScript-driven motion in code. CSS cannot reach GSAP timelines, Framer Motion, Lenis, canvas or WebGL.

- Read the query with `matchMedia`, and subscribe to its `change` event. Users flip the OS setting while a page is open, and a page without the listener keeps its old state.
- With `const mm = gsap.matchMedia()`, register `mm.add({full: '(prefers-reduced-motion: no-preference)', reduce: '(prefers-reduced-motion: reduce)'}, callback)`. In the callback choose a 150 ms opacity fade instead of travel when `context.conditions.reduce` is true. Call `mm.revert()` on teardown.
- Do not create Lenis in reduced mode. On a live change, destroy any existing instance and cancel nonessential canvas or WebGL loops; draw the settled state.
- For React SSR, use `false` on the server and first client render, then sync after hydration. With React's `useState` and `useEffect` imported:

```js
function useReducedMotion() {
  const [reduce, setReduce] = useState(false);
  useEffect(() => {
    const preference = window.matchMedia('(prefers-reduced-motion: reduce)');
    const sync = () => setReduce(preference.matches);
    preference.addEventListener('change', sync);
    sync();
    return () => preference.removeEventListener('change', sync);
  }, []);
  return reduce;
}
```

For Framer Motion, use `const reduce = useReducedMotion()` to choose `initial` (opacity 0 alone if reduced, otherwise opacity 0 and y 24) and `transition` (duration 0.15 or 0.45 s, ease out). Animate to opacity 1 and y 0. Keep the server view static until preference sync to avoid a first-paint slide.

**Check the controls separately.** Users must be able to disable nonessential motion triggered by interactions such as scroll or hover (WCAG 2.3.3, AAA; CSS technique C39 uses the preference query). Give autoplay lasting over five seconds a visible pause or stop control regardless of preference (WCAG 2.2.2, A), including carousels and marquees.

**Prove both paths.** Deliver a demo as one directly openable HTML file with inline markup, CSS and JS for full motion and the tiered overrides. Check the console and any CDN loads. Make `?reduce=1` force the reduced JS branch in addition to the OS signal. For `?t=N`, pause the selected timeline and seek to N seconds, including zero; pause CSS animations at the same instant. Set `window.__ready = true` after drawing.

Capture both paths at the same mid-animation instant, early enough to see the short fade:

```sh
./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/demo.html?t=0.08" normal.png
./node_modules/.bin/playwright screenshot --reduced-motion=reduce --wait-for-timeout=500 "file://$PWD/demo.html?t=0.08&reduce=1" reduced.png
```

If the CLI lacks that flag, use Playwright `page.emulateMedia({reducedMotion: 'reduce'})` before navigation; the URL alone cannot change the CSS query. With the reviewed local page ready at each requested time, sample additional frozen times via `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" demo.html 0 0.08 0.2`, then tile with `"$media/scripts/contact-sheet.sh" sheet.png normal.png reduced.png frame-*.png`.

Compare the frames and toggle the preference during playback without reloading. Tier 1 must disappear, Tier 2 must fade in ≤200 ms without teleporting, and Tier 3 must survive. Check easing and duration in both paths; reject unintended linear motion and test the pause control.

## Orchestrate scroll and timelines with GSAP

Use GSAP 3.12 or later for code-driven motion: sequenced timelines, scroll-driven sections, text reveals and layout changes. Every plugin is free, including for commercial use. Route here when the request names GSAP, ScrollTrigger, a pinned or scrubbed scroll section, SplitText, Flip, Lenis or Locomotive, or a standalone hero timeline.

**Register and build one timeline**

1. Register plugins once at app entry: `gsap.registerPlugin(ScrollTrigger, SplitText, Flip)`. An unregistered plugin silently does nothing.
2. Build one master timeline rather than many separate tweens: `const tl = gsap.timeline({ defaults: { ease: "power3.out", duration: 0.6 } });`. Overlap with `"-=0.3"` (relative to the end), `"<"` (start of the previous tween), `">"` (its end), `"<0.2"`, or a label from `tl.addLabel()`.
3. Use `.from()` for entrances, `.to()` for exits and `.fromTo()` when both ends must be explicit, which is the most robust on re-runs. Use `autoAlpha` instead of `opacity`, because it also sets `visibility: hidden` at zero. Use `gsap.set()` for instant changes and `gsap.quickTo()` for fast pointer follow.

**Scroll with ScrollTrigger**

```js
gsap.to(".panel", { xPercent: -100, ease: "none",
  scrollTrigger: { trigger: ".wrap", start: "top top", end: "+=2000", pin: true, scrub: 1 } });
```

- `pin: true` freezes the section, and `end: "+=2000"` sets the scroll distance.
- `scrub: true` locks progress to the scrollbar, and a number adds smoothing lag. Use `ease: "none"` on scrubbed tweens and remove debug markers before production.
- For non-scrubbed triggers, `toggleActions: "play pause resume reverse"` sets what happens on enter, leave, enter-back and leave-back.
- Batch many reveals with `ScrollTrigger.batch()`, not one trigger per element. After a layout or viewport change, call `ScrollTrigger.refresh()`.

**Smooth scroll: Lenis or Locomotive**

Lenis and ScrollTrigger run on separate clocks unless you join them:

```js
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((t) => lenis.raf(t * 1000));     // GSAP passes seconds; Lenis takes milliseconds
gsap.ticker.lagSmoothing(0);
```

Do not add a second `requestAnimationFrame` loop, and do not set `scrollerProxy` under Lenis. Locomotive is different: it needs `scrollerProxy`, `pinType` and `scroller:` on every trigger. Route anchor links through `lenis.scrollTo()`, and mark native scroll areas with `data-lenis-prevent`. In React, wire this in `useGSAP` or `useEffect`.

Symptom fixes: jitter means a leftover rAF loop or a missing `lagSmoothing(0)`. Markers that drift mean `ScrollTrigger.update` is not subscribed to Lenis. Broken pins under Lenis mean a `scrollerProxy` was set. A stuck or reversed scroll means the × 1000 conversion is missing.

**Easing**

- `power2.out` or `power3.out` for entrances, and `power2.inOut` for moves between two on-screen states.
- `back.out(1.7)` for an overshoot pop, and `elastic.out(1, 0.3)` sparingly.
- `steps(n)` for stepped sprite motion, `none` for scrubbed scroll, and `CustomEase.create("x", "M0,0 C0.2,0 0,1 1,1")` for a custom curve.
- Avoid `linear` on spatial motion by accident.

**Text and layout**

```js
document.fonts.ready.then(() => {
  const split = SplitText.create(".headline", { type: "lines, words", linesClass: "line", autoSplit: true });
  gsap.from(split.lines, { yPercent: 100, opacity: 0, stagger: 0.08, duration: 0.7 });
});
```

Split only after the fonts load. Put `overflow: hidden` on each line wrapper for a mask reveal. `autoSplit` (GSAP 3.13 or later) re-splits on font load and resize. Call `split.revert()` before re-splitting and on unmount. For a layout change, use Flip: `Flip.getState(".item")`, change the DOM, then `Flip.from(state, { absolute: true })`.

**Performance.** Animate only `transform` (`x`, `y`, `xPercent`, `scale`, `rotation`) and `opacity`. Avoid `top`, `left`, `width` and `height`. Set `will-change: transform` on heavy or pinned elements, and remove it afterwards.

**Clean up.** Wrap component code in `gsap.context()` (or `useGSAP`), and call `ctx.revert()` on unmount. If the page owns every trigger, use `ScrollTrigger.getAll().forEach(t => t.kill())` at teardown. In a single-page app, also remove the ticker callback and call `lenis.destroy()`, or the loops stack on every navigation.

**Standalone file and seek harness.** The deliverable is one HTML file: GSAP and its plugins from a CDN if authorised (or an approved inline build for offline use), the markup, and one master timeline in an inline script. No build step is needed. The harness freezes any moment:

```html
<script>
  // build the master timeline as `tl`
  const t = new URLSearchParams(location.search).get("t");
  if (t !== null) { tl.pause(); tl.seek(parseFloat(t)); }   // frozen at t seconds
  window.__ready = true;
  console.log("duration", tl.duration());
</script>
```

Open `anim.html?t=0`, `?t=<dur/2>` and `?t=<dur>` (read `tl.duration()` from the console). Use the bundled `runtime/media/gsap-web/examples/standalone-template.html` with a trusted local `gsap.min.js` beside it for offline checks. Read `runtime/media.md` first. After reviewing all scripts, capture with `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" anim.html 0 1.2 2.4` (substitute the real midpoint and end), then tile with `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.2.png frame-2.4.png`. Check the fidelity against the brief, then check for clipped text, elements off-canvas, a flash of unstyled text before the fonts load, and jank at the seams.

**Before you finish.** The file opens with no console errors and no missing CDN. All motion is on one master timeline, and `?t=N` freezes it correctly. The start, middle and end frames match the brief. `prefers-reduced-motion` skips the timeline or simplifies it, and Lenis is not loaded. The easing is intentional.

**Done when** the scroll sync shows no drift, jitter or stuck pins, the frozen frames match the brief, and the timeline and Lenis are torn down on unmount.

**Reduced motion:** skip Lenis and let the browser scroll natively, and shorten or skip the timeline.

## Move between routes in the Next.js App Router

**Test the lifetime of the boundary.** Log mount and unmount while navigating siblings and back. An `AnimatePresence` inside the departing page cannot observe its own removal. Place the client presence wrapper under a shared persistent layout and key the direct motion child by the routing unit. A Next.js `app/template.tsx` remounts on its segment change: use it for entry transitions, not as the sole persistent exit boundary. Verify the outgoing content actually remains through its exit; otherwise use an entry-only transition or a supported snapshot transition and say which behavior is missing.

Check the lifecycle before choosing a wrapper. `app/template.tsx` remounts on navigation through its segment, useful for entry motion, but a remounting boundary cannot itself wait for a departing child. Keep the presence owner in a persistent client wrapper in the shared layout when the template is replaced. Key its direct child on the pathname. Check a real navigation and prefer the supported transition API over private router internals.

Use this for an animated page or route transition in the Next.js App Router, a crossfade between views, the View Transitions API, or an `AnimatePresence` exit that does not fire on navigation. Route here when the request names a route transition, a page crossfade or an App Router exit.

**Why the exit does not fire.** `AnimatePresence` animates an exit only when a direct keyed child is removed while the wrapper stays mounted. On App Router navigation, Next.js swaps the route almost at once, so the outgoing tree would render the new route's data. Three things fix this: a persistent wrapper, a key per route, and a frozen router context.

**Solution A: template, keyed AnimatePresence and FrozenRouter**

This example is for entries and for keyed children replaced while the wrapper survives. A template remount is not an exit guarantee. For exits, move the wrapper to the persistent boundary described above:

```tsx
// app/template.tsx
'use client';
import { AnimatePresence } from 'framer-motion';
import { usePathname } from 'next/navigation';
import { FrozenRouter } from './frozen-router';
import { PageTransition } from './page-transition';

export default function Template({ children }: { children: React.ReactNode }) {
  const pathname = usePathname();
  return (
    <AnimatePresence mode="wait" initial={false}>   {/* initial={false}: no enter animation on first load */}
      <PageTransition key={pathname}>               {/* a key per route: old removed, new added */}
        <FrozenRouter>{children}</FrozenRouter>     {/* the outgoing page keeps its own content while it exits */}
      </PageTransition>
    </AnimatePresence>
  );
}
```

```tsx
// app/page-transition.tsx
'use client';
import { motion } from 'framer-motion';

export function PageTransition({ children }: { children: React.ReactNode }) {
  return (
    <motion.div
      initial={{ opacity: 0, y: 12 }}
      animate={{ opacity: 1, y: 0, transition: { duration: 0.3, ease: [0.16, 1, 0.3, 1] } }}  // entrances ease out
      exit={{ opacity: 0, y: -12, transition: { duration: 0.2, ease: 'easeIn' } }}            // exits ease in, and are shorter
    >
      {children}
    </motion.div>
  );
}
```

```tsx
// app/frozen-router.tsx
'use client';
import { useContext, useRef } from 'react';
import { LayoutRouterContext } from 'next/dist/shared/lib/app-router-context.shared-runtime';

// Snapshots the router context, so the exiting page keeps rendering its own content.
export function FrozenRouter({ children }: { children: React.ReactNode }) {
  const context = useContext(LayoutRouterContext ?? {});
  const frozen = useRef(context).current;
  return <LayoutRouterContext.Provider value={frozen}>{children}</LayoutRouterContext.Provider>;
}
```

- `mode="wait"` finishes the exit before the new page mounts. Use the default mode if the enter and exit should overlap.
- Without FrozenRouter, the exit either skips or shows the new route's content.
- `LayoutRouterContext` is a Next.js internal, and its import path can change between versions. Check it first after an upgrade.

**Solution B: the View Transitions API**

The browser captures before and after snapshots, so no per-element exit components are needed:

```css
::view-transition-old(root) { animation: fade 0.25s both reverse; }
::view-transition-new(root) { animation: fade 0.25s both; }
@keyframes fade { from { opacity: 0; } to { opacity: 1; } }
/* a shared element: give the same element the same name on both pages */
.hero-image { view-transition-name: hero; }
```

```ts
if (document.startViewTransition) document.startViewTransition(() => router.push(href));
else router.push(href);   // the guard matters: support is uneven
```

For the App Router, the `next-view-transitions` library wraps this. Put `<ViewTransitions>` in the root layout, and use its `Link` in place of `next/link`:

```tsx
import { ViewTransitions, Link } from 'next-view-transitions';
// app/layout.tsx: <ViewTransitions><html lang="en"><body>{children}</body></html></ViewTransitions>
// <Link href="/about">About</Link>
```

Use View Transitions for simple fades, morphs and shared elements. Use Framer Motion when the exits must be interruptible, staggered or orchestrated.

**Debug checklist**

1. The wrapper stays mounted. `AnimatePresence` lives above the segment that unmounts, not in the departing page or a template replaced with it.
2. The key changes. Use `key={pathname}`.
3. The exiting element is a direct `motion.*` child of `AnimatePresence`.
4. `mode="wait"` is set if the old and new pages must not overlap.
5. FrozenRouter is present if the outgoing page shows new content.
6. Every file that uses `AnimatePresence`, `usePathname` or motion starts with `'use client'`.
7. Under `mode="wait"`, there is one keyed child at a time.

**Standalone harness and verify.** The real target is a Next.js app. To prove the transition shape (curve, direction, crossfade) first, ship one HTML file with two stub views and a toggle, animated with `motion` from a CDN or with `document.startViewTransition`. Then freeze a phase:

```html
<script>
  const p = new URLSearchParams(location.search);
  document.documentElement.dataset.view = p.get("view") || "a";   // CSS keys off this
  // ?phase=exit holds the outgoing view mid-animation for a Framer Motion run
  window.__ready = true;
</script>
```

Screenshot the source, the middle and the destination (`?view=a`, `?phase=exit`, `?view=b`) with `./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/transition.html?view=b" dest.png`. Use `"$media/scripts/contact-sheet.sh" sheet.png source.png exit.png dest.png` with your actual phase filenames. The time sampler cannot select arbitrary named views. Check the fidelity: the exit runs, and its direction matches the brief. Check the artifacts: the outgoing page flashing new content, a double mount, a flash of unstyled content and jank. With View Transitions, screenshot the end state, because the snapshots are transient.

**Before you finish.** The file opens with no console errors, and any CDN `motion` or React module resolves. `startViewTransition` is guarded. The `?view=` freeze lands a deterministic phase. The source, middle and destination match the brief, with no content flash or skipped exit. Entrances ease out, exits ease in, and durations are about 0.2 to 0.4 s, so `mode="wait"` does not feel laggy. Reduced motion turns the slide into a short crossfade.

**Done when** the exit fires on every navigation, the outgoing page keeps its own content, and the frozen phases match the brief.

## Give feedback with micro-motion

Micro-interactions are small motions that give feedback and continuity: a press, a toggle, a like button, a toast, a drawer or a list reorder. Their job is to respond and to connect states, not to decorate. Route here when the request names a hover or press effect, a toggle or switch, a like button, a toast, a drawer or modal, a list reorder, or a shared-element transition.

**Timing and easing**

- Keep UI micro-interactions between 100 and 250 ms. Anything over about 400 ms feels laggy for a click.
- Animate only `transform` and `opacity`. Use `scale` or layout animation instead of `width` or `height`.
- Give press feedback at once: `scale: 0.96` on tap, with a fast spring.
- Enter with ease-out and exit with ease-in, and make the exit shorter.
- Curves: entrance `cubic-bezier(0.16, 1, 0.3, 1)`; standard move `cubic-bezier(0.4, 0, 0.2, 1)`; overshoot `cubic-bezier(0.34, 1.56, 0.64, 1)`, used sparingly.

**Springs.** Higher `stiffness` is faster, and higher `damping` gives less bounce. `stiffness: 400, damping: 30` is the snappy UI default. Lower the damping to about 12 for a visible bounce.

**Framer Motion (`motion/react`)**

```jsx
<motion.button whileHover={{ scale: 1.03 }} whileTap={{ scale: 0.96 }} whileFocus={{ boxShadow: "0 0 0 3px rgba(59,130,246,.5)" }}
  transition={{ type: "spring", stiffness: 400, damping: 30 }} />
```

- Focus styling: use `whileFocus`, so keyboard users see the same state as the pointer.
- Variants and stagger: define `variants` with `hidden` and `show` states, and set `staggerChildren` on the parent, so children animate in sequence from one state change.
- Enter and exit: wrap conditional children in `AnimatePresence`, give each a stable `key`, and set an `exit` prop. For toasts and lists, use `mode="popLayout"`, so a removed item stops holding space while it leaves.
- Layout: the `layout` prop animates any change of position or size. Use `<motion.li layout transition={{ type: "spring", stiffness: 500, damping: 40 }} />` for reordering, expanding cards and grid-to-list. For a magic move, give two elements the same `layoutId`. A plain `layout` element distorts `border-radius` and text when it scales, so add `layout` to the children that must counter-scale, or use `layout="position"`.
- Reorder and drag: use `Reorder.Group` and `Reorder.Item` for drag-to-sort, and set `dragConstraints` to keep the item inside its list.

**Pure CSS.** `@starting-style` defines the before-open values, and `transition-behavior: allow-discrete` lets `display` and dialog overlays take part, so an exit runs before the element is removed. Give older browsers a no-animation fallback. For a keyframe spinner or toggle, animate a custom property registered with `@property`, so it can transition.

**States.** A loading, success and error flow should morph one element, for example a spinner into a checkmark. Keep the element mounted and animate between states, so the eye tracks the same object. Do not jump-cut it. Pair every state with text or an icon, never with colour or motion alone.

**Pin a deterministic state for screenshots.** A micro-interaction's frames are its states: idle, hover, pressed and open. This harness applies a state from the query string, so a screenshot captures it settled:

```html
<script>
  const s = new URLSearchParams(location.search).get("state");
  if (s) document.documentElement.dataset.state = s;     // CSS keys off [data-state="open"]
  // Framer Motion: set the controlled prop from `s`, e.g. useState(s === "open")
  // For a CSS @keyframes loop, freeze it: el.style.animationDelay = (-N) + "s"; el.style.animationPlayState = "paused";
  window.__ready = true;
</script>
```

Deliver a single HTML file with no bundler. Pure-CSS interactions ship as they are. For a Framer Motion demo, load React and `motion` from a CDN (esm.sh) into one inline module.

**Verify.** Open each state (`?state=idle`, `?state=hover`, `?state=open`) and screenshot it with `./node_modules/.bin/playwright screenshot --wait-for-timeout=400 "file://$PWD/demo.html?state=open" open.png`. Check the fidelity: press feedback reads as instant, and an exit finishes before the element unmounts. Check the artifacts: `layout` distorting the radius or text, a toast holding space after it leaves, and a flash of unstyled content. Capture named states individually, then tile the equal-height stills with `"$media/scripts/contact-sheet.sh" sheet.png idle.png hover.png open.png`. A numeric time is not a named state.

**Before you finish.** The file opens with no console errors, and any CDN module resolves. The `?state=` freeze lands a deterministic, settled state. Every interaction has a visible state.

**Done when** every interaction has a visible state, stays within 250 ms, has a deterministic frozen state, and respects reduced motion.

**Reduced motion:** keep the opacity changes and the feedback itself, and drop large movement. Guard the CSS with `prefers-reduced-motion: reduce`, set the durations to 0.01 ms, and in React use `useReducedMotion`.