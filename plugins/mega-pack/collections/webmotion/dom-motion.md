<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Motion in the page

## Keep page motion on transform and opacity

Start by finding what the browser redoes each frame. It renders in three stages: layout, paint and composite. Animating `width`, `height`, `top`, `left`, `margin`, `padding`, `box-shadow` or `filter` re-runs layout or paint on every frame and blocks the main thread. Animating `transform` and `opacity` runs on the compositor and skips both, which is what holds 60 or 120 fps.

Replace each expensive property with a cheap one:

- `width` or `height`: use `transform: scaleX()` or `scaleY()`. Scaling stretches text and children, so when the content must stay sharp, use FLIP instead.
- `top`, `left`, `margin`: use `transform: translate()`.
- `box-shadow`: paint the shadow once on a `::after` pseudo-element and animate that element's `opacity`.
- `filter: blur()` and `backdrop-filter`: cross-fade two layers with `opacity`. Do not animate the blur radius; it re-blurs every frame.
- `background-position`: move a child layer with `transform: translate()`.

For a layout change, such as a card moving to a new grid slot, use FLIP:

1. First: read `getBoundingClientRect()` for the element.
2. Last: apply the DOM change, then read the rect again.
3. Invert: set a `transform` that puts the element back at its old position and size.
4. Play: animate that transform to `none` with `element.animate()`.

Read every rect before you write any style. Interleaved reads and writes force a reflow on each iteration.

For `height: auto`, use the grid track as the default: animate `grid-template-rows` from `0fr` to `1fr`, with the child set to `overflow: hidden; min-height: 0`. Add `interpolate-size: allow-keywords` where the target browsers support it.

Set `will-change: transform` just before an animation starts, and remove it when the element goes idle. Layers left switched on cost GPU memory.

Freeze the animation at a known time (for example, `?t=0.3`) and screenshot the start, the middle and the end. Check that the text is not stretched and that FLIP lands on the real layout.

Reduced motion: wrap non-essential motion in `@media (prefers-reduced-motion: reduce)`. The next section sets the tiers.

Done when:
- Only `transform` and `opacity` change per frame. In DevTools Performance, each frame shows Composite Layers and no Layout or Paint.
- The motion holds 60 fps with no dropped frames.
- The start, middle and end frames are correct.
- No `will-change` is left on idle elements.

## Tier motion for reduced-motion users

Honour `prefers-reduced-motion: reduce` as graceful degradation, not as a kill switch. Removing all motion can be more disorienting, because elements teleport, and it removes useful cues such as focus rings and progress spinners.

Sort every animation into one of three tiers:

- Tier 1, remove: parallax; large slides across the viewport; scale or zoom of large elements; 3D rotation or spin; auto-playing carousels and marquees; smooth-scroll hijacking such as Lenis; scroll-pinned scenes; motion along a path.
- Tier 2, soften: replace movement with an opacity fade of 200 ms or less. Cut the distance and the duration. A 600 ms slide-in becomes a 150 ms cross-fade.
- Tier 3, keep: opacity fades, colour and background transitions, focus-ring transitions, loading indicators, and any motion that is essential to the meaning.

Gate CSS like this:

1. Write motion as the default, then override it under the query.
2. Add a safety net under the query: `animation-duration: 0.01ms`, `animation-iteration-count: 1`, `transition-duration: 0.01ms`, `scroll-behavior: auto`. Use 0.01ms, not 0s. At 0s, code waiting on `transitionend` or `animationend` never fires.
3. Layer deliberate overrides on top so Tier 3 survives. The global reset alone removes too much.
4. For elaborate effects, prefer the opt-in query `(prefers-reduced-motion: no-preference)`.

Gate JavaScript-driven motion in code. CSS cannot reach GSAP timelines, Framer Motion, Lenis, canvas or WebGL.

- Read the query with `matchMedia`, and subscribe to its `change` event. Users flip the OS setting while a page is open, and a page without the listener keeps its old state.
- In GSAP, use `gsap.matchMedia()` with separate `motionOK` and `motionReduce` conditions.
- Do not create Lenis at all when the query matches.
- In React, start the state as `false` on the server, then sync it in `useEffect`, so hydration does not mismatch.

Auto-playing motion that runs longer than five seconds needs a pause or stop control even when reduced motion is off (WCAG 2.2.2, Level A). Carousels and marquees fail this regardless of the query.

Check both paths. Screenshot each one mid-animation, emulating the preference (for example, Playwright's `--reduced-motion=reduce`). Tier 1 must be gone, Tier 2 must be a short fade, and Tier 3 must still run. This covers WCAG 2.3.3 (AAA) and technique C39.

Done when both paths look deliberate and nothing teleports.

## Orchestrate scroll and timelines with GSAP

Use GSAP 3.12 or later for code-driven motion: sequenced timelines, scroll-driven sections, text reveals and layout changes. All its plugins are free, including for commercial use.

1. Register plugins once at app entry: `gsap.registerPlugin(ScrollTrigger, SplitText, Flip)`. An unregistered plugin silently does nothing.
2. Build one master timeline rather than many separate tweens. Position overlaps with `"-=0.3"`, `"<"` (start of the previous tween), `">"` (end of it), or a label.
3. Use `.from()` for entrances, `.to()` for exits, and `.fromTo()` when both ends must be explicit, because it is the most robust on re-runs. Use `autoAlpha` instead of `opacity`, since it also sets `visibility: hidden` at zero.
4. For scroll, use `scrub` with `ease: "none"` so progress tracks the scrollbar. `scrub: 1` adds a one-second catch-up. Use `pin: true` to freeze a section, and `end: "+=2000"` to set the scroll distance. Batch many reveals with `ScrollTrigger.batch()`.
5. For pointer follow, use `gsap.quickTo()`.
6. Split text only after `document.fonts.ready`. Call `split.revert()` before re-splitting and on unmount. Put `overflow: hidden` on the line wrapper for a mask reveal.
7. For a layout change, capture with `Flip.getState()`, change the DOM, then call `Flip.from(state, { absolute: true })`.

Lenis and ScrollTrigger run on separate clocks unless you join them. Use this wiring:

```js
lenis.on("scroll", ScrollTrigger.update);
gsap.ticker.add((t) => lenis.raf(t * 1000));
gsap.ticker.lagSmoothing(0);
```

`gsap.ticker` passes seconds and `lenis.raf` takes milliseconds, so multiply by 1000. Do not add a second `requestAnimationFrame` loop. Do not set `scrollerProxy` under Lenis; only Locomotive needs it.

Symptoms and causes:
- Jitter: a leftover rAF loop, or `lagSmoothing(0)` missing.
- Markers drift from their triggers: `ScrollTrigger.update` is not subscribed to Lenis.
- Pins break: a `scrollerProxy` was set under Lenis.
- Scroll stuck or direction flipped: the ×1000 conversion is missing, or two loops run out of order.

Easing: `power3.out` for entrances, `power2.inOut` for moves between two on-screen states, `none` for scrubbed scroll tweens. Do not use `linear` on spatial motion by accident.

Clean up: wrap component code in `gsap.context()` (or `useGSAP`), and call `ctx.revert()` on unmount. In a single-page app, also remove the ticker callback and call `lenis.destroy()`, or the loops stack on every navigation.

Reduced motion: skip Lenis and let the browser scroll natively. Shorten or skip the timeline.

Check: turn on markers in development and confirm each trigger sits where it should. Freeze the master timeline at its start, middle and end with `tl.pause()` and `tl.seek()`, and check for clipped text and flashes of unstyled text.

Done when the scroll sync shows no drift, jitter or stuck pins, and the timeline is torn down on unmount.

## Move between routes in the Next.js App Router

Framer Motion's `exit` prop never fires on App Router navigation. The router swaps the old page out almost at once. An `AnimatePresence` exit needs the outgoing element to stay mounted under a persistent wrapper, so the fix is structural.

Choose one approach:

- Framer Motion. Put `AnimatePresence` in `app/template.tsx`, not `layout.tsx`. A template remounts on every navigation; a layout persists. Set `mode="wait"` so the old page finishes its exit before the new one mounts (drop it for an overlapping crossfade). Key the motion element on `usePathname()`. Wrap the children in a FrozenRouter, which snapshots `LayoutRouterContext`, so the outgoing page keeps its own content during the exit. Keep exits to about 0.2 to 0.4 s; longer exits make `mode="wait"` feel laggy. `LayoutRouterContext` is a Next.js internal, so check its import path first after an upgrade.
- View Transitions API. Set the CSS `::view-transition-old(root)` and `::view-transition-new(root)` animations, then wrap navigation: `document.startViewTransition(() => router.push(href))`. Always guard `document.startViewTransition`, and fall back to a plain `router.push`. For a shared element, give it a `view-transition-name`.

Pick View Transitions for simple cross-page fades and shared-element morphs. Pick Framer Motion when the exits must be staggered, orchestrated or interruptible.

When an exit does not run, check these in order:
1. The wrapper persists. `AnimatePresence` lives in `template.tsx` or a layout-level client component, not in the page that unmounts.
2. The animated child has a `key` that changes per route (`key={pathname}`).
3. The element with the `exit` prop is a `motion.*` element and a direct child of `AnimatePresence`.
4. `mode="wait"` is set if the old and new pages must not overlap.
5. FrozenRouter is present if the old page shows the new route's content during the exit.
6. Every file that uses `AnimatePresence`, `usePathname` or `motion` starts with `'use client'`.
7. Only one keyed child exists at a time under `mode="wait"`.

Reduced motion: drop slides and translations, and keep a short crossfade.

Check: screenshot the source page, the outgoing page held mid-exit, and the destination. The exit must run, the direction must match the brief, and no new-page content may flash during the exit.

Done when the exit animates, nothing flashes, and the View Transitions path has a working fallback.

## Give feedback with micro-motion

Micro-interactions are small motions that give feedback and continuity. Their job is to respond and to connect states, not to decorate.

Timing and easing rules:
- Keep UI micro-interactions between 100 and 250 ms. Anything over about 400 ms feels laggy for a click.
- Animate only `transform` and `opacity`. Use `scale` or layout animation instead of `width` or `height`.
- Give press feedback at once: `scale: 0.96` on tap, with a fast spring.
- Enter with ease-out and exit with ease-in, with the exit shorter.
- Default curves: entrance `cubic-bezier(0.16, 1, 0.3, 1)`; standard move `cubic-bezier(0.4, 0, 0.2, 1)`; overshoot `cubic-bezier(0.34, 1.56, 0.64, 1)`, used sparingly.

Framer Motion (`motion/react`):
- Gestures and springs: `whileHover={{ scale: 1.03 }}`, `whileTap={{ scale: 0.96 }}`, and a spring of `stiffness: 400, damping: 30` as the snappy default. Lower the damping, to about 12, for a visible bounce.
- Enter and exit: wrap conditional children in `AnimatePresence`, give each a stable `key`, and set an `exit` prop. For toasts and lists, use `mode="popLayout"`, so a removed item stops holding space while it leaves.
- Layout: the `layout` prop animates any change of position or size. For a magic move, give two elements the same `layoutId`. A plain `layout` element distorts `border-radius` and text when it scales, so add `layout` to the children that must counter-scale, or use `layout="position"`.

Pure CSS: `@starting-style` defines the before-open values, and `transition-behavior: allow-discrete` lets `display` and dialog overlays take part, so an exit runs before the element is removed. Give older browsers a no-animation fallback.

States: a loading → success → error flow should morph one element, for example a spinner into a checkmark. Do not jump-cut it. Pair every state with text or an icon, never with colour or motion alone.

Reduced motion: keep opacity changes and the feedback itself, and drop large movement. Guard the CSS with `prefers-reduced-motion: reduce` and set the durations to 0.01 ms. In React, use `useReducedMotion`.

Check: screenshot each state (idle, hover, pressed, open). Press feedback must read as instant, an exit must finish before the element unmounts, no toast may hold space after it leaves, and `layout` must not distort the radius or the text.

Done when every interaction has a visible state, stays within 250 ms, and respects reduced motion.
