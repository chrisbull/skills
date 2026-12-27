<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Motion in the page

## Keep page motion on transform and opacity

**Measure the actual interaction.** Record the card hover, filter reorder or scroll on a target device in DevTools Performance. Separate initial layout/raster from steady playback. At 60 Hz a refresh interval is about 16.7 ms; at 120 Hz it is 8.3 ms, and the whole page shares it. Compare dropped frames, long tasks, layout, paint, compositing and GPU work against a motion-off run. In Rendering turn on paint flashing, layer borders and Frame Rendering Stats; check texture memory in Layers. Composite Layers without repeated Layout/Paint is the goal for a promoted transform, not proof of a frame rate.

**Pick the cheapest change that means the same thing.** Width, height, padding, margin, border width and offsets can force layout and paint on every frame. A `transform` or `opacity` animation is often composited, not guaranteed. Replace movement by `translate` (percentages refer to the moving box, not its parent); pan a clipped child instead of animating `background-position`. Colours, shadows, clip paths and filters can repaint; reduce the affected area. Keep blur fixed or cross-fade pre-rendered alternatives. Check hit areas and stacking after creating a transformed layer.

For a 300→320 px visual expansion, `scaleX(1.0667)` doesn't reflow neighbours but stretches glyphs and icons. Scale a decorative shell only, or counter-scale content by the **current** reciprocal scale at each frame. For crisp text with real reflow, commit final dimensions once and use FLIP for position; animate background size separately. Paint the hover shadow once, not a changing `box-shadow`:

```css
.card { position: relative; isolation: isolate; }
.card::after {
  content: ''; position: absolute; inset: 0; border-radius: inherit;
  box-shadow: 0 12px 28px rgb(0 0 0 / 35%); pointer-events: none;
  opacity: 0; transition: opacity 160ms ease-out;
}
.card:is(:hover,:focus-within)::after { opacity: 1; }
@media (prefers-reduced-motion: reduce) { .card::after { transition: none; } }
```

Keep overflow visible around the shell. If profiling justifies `will-change: transform`, apply shortly before play, restore its previous value on finish **and** cancellation/unmount (also cover intent that never becomes a transition). Don't promote every card with `translateZ(0)`.

**Remove a temporary promotion even if interrupted.** For a single-owner Web Animations move, restore the old inline value on finish, cancel or setup failure. Call the returned animation's `cancel()` on unmount or a reduced-motion change. Cancel and clean up the old owner before replacing it. For CSS transitions handle both `transitionend` and `transitioncancel`, filter by target and property, and also clear the hint on teardown or abandoned pointer intent; neither event is guaranteed when no transition starts.

```js
const promotions = new WeakMap();
function hintedMove(node, offset) {
  promotions.get(node)?.stop();
  const previous = node.style.willChange;
  let restored = false;
  function restore() {
    if (restored) return;
    restored = true;
    promotions.delete(node);
    node.style.willChange = previous;
  }
  node.style.willChange = 'transform';
  try {
    const move = node.animate([{transform:`translateX(${offset}px)`}, {transform:'none'}], 180);
    move.onfinish = move.oncancel = restore;
    promotions.set(node, {stop() { move.cancel(); restore(); }});
    return move;
  } catch (error) { restore(); throw error; }
}
```

**Sharp text is a separate requirement from FLIP.** A full-box FLIP using `scale(first.width / last.width, first.height / last.height)` also scales descendants. For a resizing card use the position-only FLIP below on the text wrapper and animate the background shell separately. At mid-frame check stem widths and line wrapping, not just the endpoint.

**FLIP a reorder.** First, read all visible boxes, including an interrupted animation's current transform. Cancel only your own animations. Commit the new order synchronously, then read all Last boxes before any style writes. Invert each position difference and Play it to identity with the Web Animations API. Pass surviving nodes on otherwise untransformed wrappers, not a live collection indexed by the new order. For React, split the two reads around the real React commit using a layout effect.

```js
const moving = new WeakMap();
function reorder(nodes, change, reduce) {
  const items = Array.from(nodes);
  const read = () => items.map(node => node.getBoundingClientRect());
  const first = reduce ? null : read();
  for (const node of items) moving.get(node)?.cancel();
  change();
  if (reduce) return;
  const last = read();
  items.forEach((node, i) => {
    const x = first[i].left - last[i].left, y = first[i].top - last[i].top;
    if (!x && !y) return;
    const a = node.animate([{transform:`translate(${x}px, ${y}px)`}, {transform:'none'}],
      {duration:240, easing:'cubic-bezier(.2,.7,.25,1)'});
    moving.set(node, a);
    a.onfinish = a.oncancel = () => { if (moving.get(node) === a) moving.delete(node); };
  });
}
```

**Accordion: actually move the content below.** This needs layout; use a grid wrapper by default rather than a fake height ceiling. Its single direct child has `min-height: 0; overflow: hidden`; put padding on a grandchild. Scope `interpolate-size: allow-keywords` to a supported alternative that transitions `height: 0` to `auto`. Neither path is compositor-only.

```css
.panel { display:grid; grid-template-rows:0fr; }
.panel[hidden] { display:none; }
.panel > div { min-height:0; overflow:hidden; }
.panel:not([inert]) { grid-template-rows:1fr; }
@media (prefers-reduced-motion: no-preference) {
  .panel { transition:grid-template-rows 210ms ease-out; }
}
```

Start collapsed. On initialization choose **one** mechanism: with native inert, remove `hidden` and toggle `inert` to animate the grid. Otherwise remove the inert attribute once so the grid can expand and toggle `hidden` alone. The explicit `[hidden]` rule wins over `display:grid`; this fallback opens and closes instantly.

```html
<button id="details-toggle" type="button" aria-controls="detail" aria-expanded="false">Details</button>
<div class="panel" id="detail" hidden inert><div><a href="#more">More</a></div></div>
```

```js
function wirePanel(button, panel) {
  const supportsInert = 'inert' in panel;
  if (supportsInert) panel.hidden = false;
  else panel.removeAttribute('inert');
  let open = false;
  function setOpen(next) {
    if (!next && panel.contains(document.activeElement)) button.focus();
    open = next;
    if (supportsInert) panel.inert = !open;
    else panel.hidden = !open;
    button.setAttribute('aria-expanded', String(open));
  }
  const toggle = () => setOpen(!open);
  setOpen(false);
  button.addEventListener('click', toggle);
  return {setOpen, dispose: () => button.removeEventListener('click', toggle)};
}
```

After the markup loads call `const details = wirePanel(document.getElementById('details-toggle'), document.getElementById('detail'))`. Check long text, rapid reversal and `details.setOpen(false)` with focus on the link. Call `details.dispose()` on teardown. Prefer native `<details>` when expansion must work without JS.

**Scroll without thrashing.** Cache layers and speeds. A passive scroll listener schedules at most one pending `requestAnimationFrame`; read `scrollY` once there, then write each `layer.style.transform = 'translateY(' + y * speed + 'px)'`. Don't interleave writes with `offsetWidth`, computed styles or rect reads. Run once initially. On teardown or reduced motion remove the listener, cancel the pending callback and restore the static styles.

**Verify the demo separately from performance.** Ship standalone examples as one HTML file. Await fonts and image decode. For `?t=N` pause the generated keyframes/WAAPI animations, set `a.currentTime = N * 1000` (zero included) and signal `window.__ready = true` after paint. For transitions, actually change state first or recreate both endpoints with WAAPI. Preserve authored delays. Read `runtime/media.md`; with a reviewed page run `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 0.12 0.24`, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-0.12.png frame-0.24.png`. Check sharp copy and real final layout. For a live Chromium check use `page.context().newCDPSession(page)`, `Performance.enable` then `Performance.getMetrics` immediately before and after the active interval. Compare `LayoutCount` and `LayoutDuration` with idle and the original run. A zero delta doesn't rule out paint or expensive compositing. Check the trace again, including under CPU throttling, before claiming a fix.

## Tier motion for reduced-motion users

**Audit by purpose, not library.** For each effect list trigger, area, duration, essential information, alternative, and how to stop it. Test the fallback with JS disabled and after toggling the OS setting while a page is already playing.

- Tier 1, remove: panoramic travel, parallax and pinned scroll, zooms, spin, large slides, path motion, Lenis smoothing, auto-rotating carousels, marquees and decorative background loops. Return to native scrolling; reveal content that pins or entrance styles hid.
- Tier 2, soften: replace a small entrance or panel slide with a short in-place opacity change, e.g. 150 ms instead of 600 ms of travel. Keep displacement at zero.
- Tier 3, keep the cue: focus rings, text, colour changes, short headline fades and loading status. A progress label or static icon can preserve meaning without an endless spinner. Don't rely on colour alone. Check flashing separately; reducing travel won't fix flashes.

**CSS.** Start static and readable. Under `(prefers-reduced-motion: no-preference)` opt into motion. In existing CSS, a low-specificity safety net under `@media (prefers-reduced-motion: reduce)` can set `animation-duration: 0.01ms; animation-iteration-count: 1; transition-duration: 0.01ms; scroll-behavior: auto` on `*, *::before, *::after`. Remove long delays too and restore the tier exceptions later in the cascade. Avoid a blanket `!important`. Zero-duration transitions can suppress `transitionend`; cancellation or removal can also prevent `animationend`. A tiny duration is a compatibility aid, not a guarantee. Commit state independently of end events.

**Keep a minimal functional loading indication.** Put a persistent `role="status"` label outside the busy region. Use an `aria-hidden="true"` spinner as an optional cue. Call this on request start, completion and live preference changes; use an explicit error message on failure. A zero-duration CSS transition with zero delay won't dispatch transition events. A zero-duration CSS animation can still dispatch animation events, but `animation:none` or cancelling mid-flight can remove the expected end. Never wait for either event to publish status.

```js
function showActivity(region, label, spinner, busy, reduce) {
  region.setAttribute('aria-busy', String(busy));
  label.textContent = busy ? 'Loading' : 'Loaded';
  spinner.hidden = !busy || reduce;
}
```

**One reversible JS subscription.** Supply a media query and a function returning cleanup. `watchMotion(matchMedia('(prefers-reduced-motion: reduce)'), mount)` runs the current mode immediately. Dispose the previous owner **before** building its replacement. In reduced mode render the settled canvas/GL frame, skip Lenis creation and leave content visible. In full mode return a function that cancels RAF, destroys the scroller, stops autoplay and restores any changed inline styles. Return the subscription cleanup from the component effect.

```js
function watchMotion(media, mount) {
  let dispose;
  function sync() { dispose?.(); dispose = mount(media.matches); }
  sync();
  media.addEventListener('change', sync);
  return () => { media.removeEventListener('change', sync); dispose?.(); };
}
```

For GSAP use `const mm = gsap.matchMedia()` and `mm.add({motionOK:'(prefers-reduced-motion: no-preference)', motionReduce:'(prefers-reduced-motion: reduce)'}, ctx => { /* branch on ctx.conditions.motionOK */ })`. Create triggers only in the full branch; in reduce use `gsap.from(cards,{opacity:0,duration:0.15})` or no entrance. Return cleanup for non-GSAP listeners; `mm.revert()` on unmount also reverts tracked tweens. Don't simultaneously build the same effect through two subscriptions.

For React SSR render a static server view **and the same first client view**. Do not start animation on a guessed preference. A hook with `useState` and `useEffect` imported can expose both flags:

```js
function useMotionMode() {
  const [reduce, setReduce] = useState(false);
  const [ready, setReady] = useState(false);
  useEffect(() => {
    const media = matchMedia('(prefers-reduced-motion: reduce)');
    const sync = () => { setReduce(media.matches); setReady(true); };
    media.addEventListener('change', sync); sync();
    return () => media.removeEventListener('change', sync);
  }, []);
  return {reduce, allowTravel:ready && !reduce};
}
```

Wrap Motion components in `<MotionConfig reducedMotion="user">` to suppress nonessential layout/transform animations; explicitly adjust opacity duration, autoplay and custom JS using the preference (or Motion's `useReducedMotion`). Avoid a first-paint slide via `initial={false}`.

**Provide an actual pause control.** For auto-starting movement lasting over five seconds alongside other content provide pause, stop or hide unless essential (WCAG 2.2.2 A); auto-updating information has a separate rule without that five-second grace period. Ensure nonessential interaction-triggered animation can be disabled (2.3.3 AAA, CSS C39). Respect manual pause across preference changes. Use a native button outside a CSS marquee whose track starts paused. Here `button` and `track` are scoped element references; this example deliberately disables automatic travel under reduce. Keep visible content readable when stopped.

```js
let userPaused = false;
const media = matchMedia('(prefers-reduced-motion: reduce)');
function render() {
  const stopped = media.matches || userPaused;
  track.style.animationPlayState = stopped ? 'paused' : 'running';
  button.disabled = media.matches;
  button.textContent = media.matches ? 'Motion off' : stopped ? 'Resume' : 'Pause';
}
function toggle() { userPaused = !userPaused; render(); }
button.addEventListener('click', toggle);
media.addEventListener('change', render); render();
// On teardown: remove both listeners and cancel the track animation.
```

For a carousel stop its timer too, retain Previous/Next, pause on focus or hover and don't restart after user interaction without explicit intent. For repeating text hide duplicate copies from assistive technology. Check keyboard and accessible names.

**Verify both branches.** In a standalone HTML demo make `?reduce=1` an extra JS override, never a substitute for the CSS query. In a reviewed local browser call `page.emulateMedia({reducedMotion:'reduce'})` before navigation, then repeat with `no-preference`. Freeze `?t=0`, `?t=0.08` and `?t=0.2` after fonts load by pausing CSS/WAAPI at milliseconds and seeking JS timelines at seconds; mark `window.__ready = true` after drawing. Tile equal-height stills with `"$media/scripts/contact-sheet.sh" sheet.png normal.png reduced.png` (see `runtime/media.md`). Check that travel disappears but feedback survives. In a separate **live** run switch the OS preference both ways, pause manually, tab away and return; look for leaked listeners, duplicate loops, displaced focus, or an action still waiting for an animation event.

## Orchestrate scroll and timelines with GSAP

**Start with one owner.** Use approved local GSAP modules and check the installed version and licensing. Register the plugins you actually load (`gsap.registerPlugin(ScrollTrigger, SplitText, Flip)`). Give the component a root; `gsap.context(setup, root)` scopes work created inside setup. Return `ctx.revert()` on unmount, or use `useGSAP` with `scope` and `revertOnUpdate` when dependencies rebuild. Late callbacks need context binding or explicit cleanup. Avoid global `killAll` in a shared app.

For a component-local entrance, pass the actual DOM node as scope. In React take `const {allowTravel} = useMotionMode()` from the preference hook (`webmotion:accessible-animation`). Then call `useEffect(() => mountCards(root.current, !allowTravel), [allowTravel])`. Until the client reads the preference, leave the cards visible and still. The returned cleanup runs before a preference rebuild and on unmount, restoring inline styles and removing this context's GSAP work, not sibling timelines.

```js
function mountCards(root, reduce) {
  const ctx = gsap.context(() => {
    if (!reduce) gsap.from('.card', {y:12, opacity:0, duration:.24, stagger:.04});
  }, root);
  return () => ctx.revert();
}
```

**A responsive hero, not a stale set of nodes.** Supply a heading (`h1`), optional `[data-intro]` kicker, `[data-copy]` paragraph, `[data-action]` buttons and `[data-art]` illustration inside the root. Use SplitText 3.13+ line masks (a separate clipping wrapper with overflow hidden), and leave readable markup when JS is off. Call this function after DOM ready. It returns teardown immediately, including if the route leaves before fonts load. Return the animation from `onSplit` so a font swap or resize retargets the **new** lines. Do not revert the text while a scrub or seek still needs those lines.

```js
function mountHero(root) {
  let disposed = false, media;
  document.fonts.ready.then(() => {
    if (disposed) return;
    media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      const heading = root.querySelector('h1');
      const split = SplitText.create(heading, {
        type:'lines', mask:'lines', autoSplit:true,
        onSplit(parts) {
          const tl = gsap.timeline({defaults:{duration:.48, ease:'power3.out'}});
          function add(selector, vars, at) {
            const targets = root.querySelectorAll(selector);
            if (targets.length) tl.from(targets, vars, at);
          }
          add('[data-intro]', {autoAlpha:0, y:8}, 0);
          tl.from(parts.lines, {yPercent:100, stagger:.09}, .1);
          tl.addLabel('copy', '>');
          add('[data-copy]', {autoAlpha:0, y:10}, 'copy');
          add('[data-action]', {autoAlpha:0, stagger:.06}, 'copy+=.1');
          add('[data-art]', {autoAlpha:0, scale:.96}, 'copy+=.05');
          return tl;
        }
      });
      return () => split.revert();
    });
  });
  return () => { disposed = true; media?.revert(); };
}
```

Use `split.revert()` before a **manual** re-split or on unmount. Under reduced motion skip the split and show the final layout. Test wrapping at narrow width and tab to actions during replay. For first-paint flash, scope a temporary enhancement class to successful bootstrap; reveal on failure too. Never ship permanently hidden copy.

**Compose a timeline.** `.from()` ends at current styles, `.to()` starts there and `.fromTo()` pins both endpoints. For overlaps use `'-=0.2'` relative to the timeline end, `'<'` for previous start and `'>'` for previous end. `autoAlpha` includes visibility, unlike opacity; use `gsap.set` to initialize state. Reuse `const move = gsap.quickTo(dot, 'x', {duration:.2})` on pointer input rather than allocating a tween per event. Use power-out for entrances, `power2.inOut` between states, `back.out(1.4)` for restrained overshoot, `elastic.out(1,.3)` only for deliberate spring, `steps(n)` for sprites, registered `CustomEase` for an authored curve. For layout capture `const before = Flip.getState(items)`, mutate the DOM, then `Flip.from(before, {duration:.32, absolute:true})`; check the leaving item still has a positioned containing block.

**Build scroll scenes in document order.** For a pinned story put `scrollTrigger:{trigger:section, start:'top top', end:()=>'+='+section.clientHeight*3, pin:true, scrub:true, invalidateOnRefresh:true}` on one timeline. Animate its children, not the pin. Scrub `true` follows progress; a number adds seconds of catch-up. Keep scrubbed translation linear (`ease:'none'`). Label major beats and use `snap:'labelsDirectional'` on the trigger, or `snap:1/(count-1)` only for equally spaced stops with count > 1. Non-scrub entrances can use `toggleActions:'play pause resume reverse'` for enter, leave, enter-back, leave-back. Avoid snapping on reading or reduced-motion paths.

**Horizontal panels with child triggers.** Inside a responsive `gsap.matchMedia()` branch for wide screens with no motion preference, use a clipped wrapper and a flex track with nonshrinking panels. Leave a stacked, readable layout outside the branch. Here `wrap`, `track`, `panel` and `title` are nodes. Rebuild if content changes from zero to positive overflow or vice versa.

```js
const distance = () => Math.max(0, track.scrollWidth - wrap.clientWidth);
if (distance() > 0) {
  const pan = gsap.to(track, {
    x: () => -distance(), ease:'none',
    scrollTrigger:{trigger:wrap, start:'top top', end:()=>'+='+distance(),
      scrub:true, pin:true, invalidateOnRefresh:true}
  });
  gsap.from(title, {opacity:0, scrollTrigger:{trigger:panel,
    containerAnimation:pan, start:'left 80%', end:'left 45%', scrub:true}});
}
```

No nested pin or snap on a `containerAnimation` child. For per-layer parallax map `start:'top bottom'` through `end:'bottom top'` on the parent to a modest negative `yPercent` per decorative layer. For many cards `ScrollTrigger.batch(cards, {start:'top 85%', onEnter:group => gsap.fromTo(group, {opacity:0,y:12}, {opacity:1,y:0,stagger:.05,overwrite:'auto'})})` groups callbacks, **not** trigger instances. If adding `onLeaveBack`, explicitly manage the reverse state; don't leave focusable content invisible. Revert batch-created animations as well as triggers.

**One clock with Lenis.** In a full-motion branch construct `new Lenis({autoRaf:false})` once, pass it to `driveScroll(lenis, gsap.ticker, ScrollTrigger.update)` and return that disposer. GSAP supplies seconds and Lenis expects milliseconds. Delete competing RAF drivers. Keep ordinary document scrolling native to ScrollTrigger; a custom scroll wrapper needs the matching `scroller`.

```js
function driveScroll(lenis, ticker, update) {
  const step = seconds => lenis.raf(seconds * 1000);
  lenis.on('scroll', update);
  ticker.add(step);
  return () => {
    ticker.remove(step);
    lenis.off('scroll', update);
    lenis.destroy();
  };
}
```

- **Jitter or reversed progress:** log ticker timestamps, actual scroll position and trigger progress. Check units, duplicate mounts/drivers, smoothing on both scrub and scroller, and long frames. If catch-up is the cause, test `gsap.ticker.lagSmoothing(0)` at application level; it changes the global ticker, not just this scene. Compare before keeping it.
- **Drifting markers:** turn on `markers:true` temporarily. Verify the correct scroller and update subscription. `update()` samples scroll; `refresh()` recomputes geometry. After fonts, image decode, tabs, accordions or a resize settle, call `lenis.resize()` if needed then `ScrollTrigger.refresh()`. Don't refresh every scroll event.
- **Pin jumps:** inspect transformed or clipping ancestors and spacer height. Prefer an untransformed outer pin. Reserve `pinSpacing:false` for deliberate overlap, `anticipatePin:1` for a measured one-frame lag, and `pinReparent:true` as a last resort (ancestry selectors can break).
- **Anchors and islands:** for valid same-page fragments only, resolve the target by ID and use `lenis.scrollTo(target, {offset:-headerHeight})`; preserve link history, focus and modified clicks. Use `data-lenis-prevent` on independently scrollable dialogs/code panes. Skip Lenis entirely under reduce.
- **Legacy transform-based Locomotive:** not all versions transform. If content moves virtually, mirror its reported Y in a variable, forward scroll to `ScrollTrigger.update`, and call `ScrollTrigger.scrollerProxy(wrap, {scrollTop(value){if(arguments.length) loco.scrollTo(value,{duration:0,disableLerp:true}); else return currentY}, getBoundingClientRect(){return {top:0,left:0,width:innerWidth,height:innerHeight}}, pinType:'transform'})` for a transformed full-viewport wrapper. Set `scroller:wrap` on **each** trigger. Use actual bounds for an embedded viewport, fixed pins for a suitable non-transformed one, and the installed adapter's immediate-set API. Refresh after setup and call `loco.update()` from a named refresh listener. Remove that listener, scoped triggers, scroll subscription and proxy on disposal; destroy only your own instance. Native versions usually need no proxy.

**Deliver and check.** For a standalone, start from `runtime/media/gsap-web/examples/standalone-template.html` with the approved local GSAP build beside it (see `runtime/media.md`). For a self-contained file inline permitted dependencies. After load and fonts, expose the master duration, then `const t = new URLSearchParams(location.search).get('t'); if (t !== null) tl.pause(Number(t)); window.__ready = true` after rendering. For a scroll rig, disable the live trigger while seeking its timeline or drive a real scroll to the matching progress instead. Capture a reviewed local demo with `MEGAPACK_TRUST_PAGE=1 "$media/scripts/seek-shot.sh" scene.html 0 1 2` using real start/mid/end times, then `"$media/scripts/contact-sheet.sh" sheet.png frame-0.png frame-1.png frame-2.png`. Check clipping, font flash, seams, console, a fast reverse, resize, live reduced motion and route-away/back with no duplicate tickers or stale pins.

## Move between routes in the Next.js App Router

**First prove which component survives.** Log setup/cleanup in a client component at the shared `app/layout.tsx`, at the changing segment and in the page. Compare sibling navigation, back/forward and a production build (development Strict Mode can replay effects). A page or `app/template.tsx` can remount with its segment: useful for entry motion, **not** a persistent exit owner. Changing a deeper child or query need not remount that template. Crossing distinct root layouts can load a new document. A key cannot rescue an owner that unmounts.

**For a simple cross-page fade or product morph prefer supported View Transitions.** The browser snapshots the old and new DOM. Give only the selected card image and its detail image the same unique `view-transition-name`, e.g. `cover-42`; don't name every thumbnail `cover`. Keep dimensions stable and opt out for reduced motion. In an App Router project use a supported router integration that synchronizes the destination **commit**, not a timer. If the project already uses a compatible `next-view-transitions`, wrap the HTML in `<ViewTransitions>` in the root layout and navigate with its `Link`. Test streaming, interruption, history, fallback and current framework support. Without an integration let a normal Next `Link` or `router.push(href)` navigate; use an entry animation if useful.

```css
@media (prefers-reduced-motion: no-preference) {
  [data-selected-cover] { view-transition-name: selected-cover; }
  ::view-transition-old(root), ::view-transition-new(root) { animation-duration: 220ms; }
}
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none; }
}
```

For a **controlled same-document swap**, `commit` must synchronously change the DOM or return a promise resolving **after** it changes. Calling App Router `router.push()` inside the snapshot callback does not wait for React to commit. Don't retry navigation when a transition is skipped; its update can still have run. Use this helper only where that commit contract is available:

```js
function swapView(doc, reduce, commit) {
  if (reduce || typeof doc.startViewTransition !== 'function') return commit();
  const transition = doc.startViewTransition(commit);
  // A skipped animation need not mean a failed update. Report update errors once.
  transition.finished.catch(() => {});
  return transition.updateCallbackDone;
}
```

For example `swapView(document, reduce, () => { product.replaceChildren(detail); })`. For same-origin full document navigation, consider `@view-transition { navigation: auto; }` on both pages where supported; this is not a client router hook.

If the project's integration supports the routing features in use, the root layout and link look like this (use normal Next links instead when that integration isn't available):

```tsx
// app/layout.tsx
import type { ReactNode } from 'react';
import { ViewTransitions } from 'next-view-transitions';
export default function RootLayout({children}: {children:ReactNode}) {
  return <ViewTransitions><html lang="en"><body>{children}</body></html></ViewTransitions>;
}
// In a product list: import { Link } from 'next-view-transitions';
// <Link href="/items/42"><img data-selected-cover src="/42.jpg" alt="Desk lamp" /></Link>
// Render one matching data-selected-cover image in the detail page.
```

For a gallery use a unique name per product instead of repeating `selected-cover` on every image. Test whether the new image is actually decoded at the snapshot boundary.

**For staggered or interruptible motion use persistent presence.** A client component under the shared layout (not a changing template) owns `AnimatePresence`. Keep the direct child keyed to what actually changes, e.g. `usePathname()` for path-level changes, or a selected segment for one pane. Use `initial={false}` for no first-load animation. The following example is for views whose rendering data **you own**: pass immutable view data keyed by path, or a local tab model with the same API. Do not assume that wrapping Next's mutable `children` slot will retain the departing content.

```tsx
'use client';
import { AnimatePresence, motion, useReducedMotion } from 'motion/react';
import { useEffect, useRef, type ReactNode } from 'react';

export function Stage({path, order, view}: {path:string; order:string[]; view:ReactNode}) {
  const previous = useRef(path);
  const before = order.indexOf(previous.current), after = order.indexOf(path);
  const reduce = useReducedMotion();
  const direction = reduce || Math.min(before, after) < 0 ? 0 : Math.sign(after - before);
  useEffect(() => { previous.current = path; }, [path]);
  const states = {
    arrive: (d:number) => ({x:24*d, opacity:0}),
    leave: (d:number) => ({x:-24*d, opacity:0, transition:{duration:.14, ease:'easeIn' as const}})
  };
  return <AnimatePresence initial={false} mode="wait" custom={direction}>
    <motion.div key={path} custom={direction} variants={states} initial="arrive" exit="leave"
      animate={{x:0, opacity:1}} transition={{duration:reduce ? .12 : .24, ease:'easeOut'}}>
      {view}
    </motion.div>
  </AnimatePresence>;
}
```

Use `custom` on presence so the departing child also sees the new direction. `order` defines hierarchy, not browser history; unknown pairs get a fade. For simultaneous crossfade use `mode="sync"`, a grid parent and `grid-area:1 / 1` on both motion children, with no translation. Prevent clicks or tab stops in the departing view (`useIsPresent` plus inert); after commit restore focus to the main heading if the router hasn't already done so. Preserve scroll restoration and avoid duplicate IDs. `mode="wait"` needs one child and postpones the incoming view.

**Interruptions and fallback navigation.** For an app-owned forward action that must finish an exit **before** routing, keep the old route mounted until the exit resolves. Use one owner across intents and invalidate stale completions. This is an alternative to snapshot transitions, not an extra click handler on a link that already navigates. Pass trusted internal destinations only. Preserve native links, modified clicks, download and history behaviour.

```js
function exitNavigator(router) {
  let request = 0, active;
  function cancel() { request++; active?.cancel(); active = null; }
  async function go(href, startExit) {
    cancel();
    const mine = request;
    if (startExit) {
      try {
        active = startExit();
        await active.finished;
      } catch { /* Cancelled or unavailable effect: only a current intent may proceed. */ }
    }
    if (mine !== request) return;
    try {
      await router.push(href); // adapter resolves only after the outgoing panel is replaced
    } finally {
      if (mine === request) cancel(); // also reveal the original panel after a failed commit
    }
  }
  return {go, cancel};
}
```

Use `exitNavigator({push: commitRoute})` **only** with an app adapter that resolves after replacement, rejects on failure or timeout, and handles superseded routing requests. An ordinary App Router `push` returns void: use an immediate link or a supported router transition there, not a pre-exit. In the controlled case use `await nav.go('/cart', !allowTravel || !panel.animate ? undefined : () => panel.animate([{opacity:1},{opacity:0}], {duration:140,fill:'forwards'}))`. Keep the filled panel noninteractive and expose an accessible loading state outside it until replacement; on rejection restore input, focus and a visible error. Call `nav.cancel()` on unmount or back/forward. It releases the animation, not a navigation already sent. Test A→B→C while B is still exiting: only C should be pushed. Never retry a committed update just because its snapshot animation was skipped.

**If the exiting view shows the new data:** verify identity with distinct text and a slow network. A historical FrozenRouter workaround snapshots private `LayoutRouterContext`; it can go stale, break across releases or interfere with nested routing and is not a public exit guarantee. Prefer a supported snapshot integration or preserve an app-owned immutable preview until exit. Otherwise ship entry-only motion and disclose the missing exit. Keep `loading.tsx` and Suspense fallbacks stable in the shared shell; avoid a second slide when data replaces a skeleton. Exercise error and interrupted routes too.

**Prove the shape, then prove the route.** For an offline HTML test use two stub views and a normal toggle. A query-controlled still should actually hold the transition, not just label it. Here `outgoing` and `incoming` are stacked panels in one grid cell; for this crossfade check `?view=a`, `?phase=exit` and `?view=b`:

```js
const q = new URLSearchParams(location.search);
const progress = q.get('phase') === 'exit' ? .5 : q.get('view') === 'b' ? 1 : 0;
outgoing.style.opacity = String(1 - progress);
incoming.style.opacity = String(progress);
window.__ready = true;
```

Capture each named state individually in a reviewed browser, then `"$media/scripts/contact-sheet.sh" sheet.png source.png exit.png destination.png` (see `runtime/media.md`). An HTML fixture proves neither App Router lifecycle nor a real exit. Record the actual navigation, confirm old content survives until exit, inspect the final snapshot and focus, and repeat forward, back, rapid double navigation and reduced motion. Check for unstyled flashes and client hydration errors.

## Give feedback with micro-motion

**Tie motion to state.** Identify the trigger, immediate acknowledgment, settling state and cancellation path. A useful starting range is 100–250 ms; a click that waits 400 ms for feedback often feels late. Respond on press, commit on activation, and never delay an action for an animation. Prefer transform and opacity over width/height. Try `cubic-bezier(.16,1,.3,1)` for entrance, a shorter ease-in for exit and `cubic-bezier(.4,0,.2,1)` for a move. Start a spring at stiffness 400, damping 30; increase stiffness for speed or damping to remove bounce at fixed mass.

**Separate animation duration from input latency.** A 400 ms button tween can feel sluggish even if it starts immediately; a 100 ms tween can still feel late if blocked for 300 ms. Record the interval from input to first visible response separately from time to settle. For example, apply a press scale on pointer-down, start the action on click without waiting, and ease back over 140 ms. Remove main-thread blocking work rather than merely shortening the tween.

**Press, focus, like and toggle.** Use a native button so Space/Enter work. For a like button keep a stable name, set `aria-pressed`, animate its icon from state, and roll back with a visible error if persistence fails. A switch uses role `switch` and `aria-checked` **instead**, with an adjacent label. Don't move its hit target. Hover alone is not feedback.

```jsx
<motion.button type="button" aria-pressed={liked} onClick={() => setLiked(v => !v)}
  whileHover={{scale:1.02}} whileTap={{scale:.96}}
  transition={{type:'spring', stiffness:400, damping:30}}>
  <motion.span aria-hidden="true" animate={{scale:liked ? [1,1.14,1] : 1}}>★</motion.span> Like
</motion.button>
```

```css
button:focus-visible { outline: 2px solid currentColor; outline-offset: 4px; }
[role=switch]::before { content:''; display:block; width:1rem; height:1rem; border-radius:50%;
  background: currentColor; transform:translateX(0); }
[role=switch][aria-checked=true]::before { transform:translateX(1.25rem); }
@media (prefers-reduced-motion:no-preference) {
  [role=switch]::before { transition:transform 160ms ease-out; }
  .press:active { transform:scale(.96); }
}
```

Size the switch track to contain both endpoints, mirror the travel for RTL and include a visible on/off cue. In Motion (`motion/react`) use `<MotionConfig reducedMotion="user">` plus `useReducedMotion` to skip decorative scale, gesture travel and stagger while retaining short fades and state text.

**CSS-only entrance and exit.** Use `<button popovertarget="tip">Details</button><div id="tip" popover>…</div>` or a real dialog opened with `showModal()` and closed with `close()`. Transition `display` to defer hiding and `overlay` to retain the top layer through exit. Browsers without discrete transitions should still show and hide instantly. Keep `@starting-style` after the matching open rule.

```css
@media (prefers-reduced-motion:no-preference) {
  dialog {
    opacity:0; transform:translateY(6px);
    transition: opacity 150ms, transform 150ms, display 150ms, overlay 150ms;
    transition-behavior:allow-discrete;
  }
  dialog[open] { opacity:1; transform:none; }
  @starting-style { dialog[open] { opacity:0; transform:translateY(6px); } }

  /* An unknown pseudo-class invalidates an entire selector list. Keep it separate. */
  @supports selector(:popover-open) {
    [popover] {
      opacity:0; transform:translateY(6px);
      transition: opacity 150ms, transform 150ms, display 150ms, overlay 150ms;
      transition-behavior:allow-discrete;
    }
    [popover]:popover-open { opacity:1; transform:none; }
    @starting-style { [popover]:popover-open { opacity:0; transform:translateY(6px); } }
  }
}
```

For a non-top-layer drawer switch `display:none` to `block` in its open state; keep it mounted, omit overlay and use the same starting style. For accordions try a `grid-template-rows` wrapper from `0fr` to `1fr` with a clipped child of `min-height:0`, or `interpolate-size:allow-keywords` plus height `0`→`auto` where supported. Test Escape, outside click, focus return and reversal. Use a named modal, focus containment and an inert background for modal drawers, not for simple popovers.

**Loading → success/error.** Keep the status element mounted, update text in a polite status region and mark the work area busy. A decorative spinner rotates one turn per cycle or a skeleton gently pulses opacity; stop on completion and under reduce. For an optional rotating gradient, register `@property --turn { syntax:'<angle>'; inherits:false; initial-value:0deg; }`, use `background:conic-gradient(from var(--turn), teal, white, teal)` on the indicator and transition `--turn` from `0deg` to `360deg`. This can repaint; provide a static indicator and retry control. Assert only the latest request updates the result.

**Stack and shared-element patterns.**

- For a drawer put `{open && <motion.aside key="filters" initial={{opacity:0}} animate={{opacity:1}} exit={{opacity:0}} />}` under an always-mounted `AnimatePresence`. Default `sync` overlaps, `wait` serializes a single swap. For stepped entrances put `transition:{delayChildren:.04, staggerChildren:.05, when:'beforeChildren'}` in the parent show variant, inherit state names on children, and use `staggerDirection:-1` and `when:'afterChildren'` on exit. Don't delay focus.
- For a toast stack use a positioned container, persistent live-region announcer and `mode="popLayout"` so departing items release space immediately. Custom direct children must forward their DOM ref. Use a stable ID, dismiss button, and pause expiry while focused or hovered.

```jsx
<AnimatePresence mode="popLayout" initial={false}>
  {toasts.map(t => <motion.div key={t.id} layout="position"
    initial={{opacity:0,y:8}} animate={{opacity:1,y:0}} exit={{opacity:0}}>
    {t.message}<button onClick={() => dismiss(t.id)}>Dismiss</button>
  </motion.div>)}
</AnimatePresence>
```

- For a gallery give a card image and its detail image the same `layoutId={'photo-' + id}`. Use a button to open and restore focus on close. A scaling `layout` wrapper can distort border-radius and text; specify radius in style, counter-scale by adding `layout` to children, or choose `layout="position"` and crossfade sizes. Keep high-frequency pointer coordinates in `useMotionValue` and smooth with `useSpring` rather than rendering React on every frame.

**Reorder without requiring drag.** Track stable IDs in `ids`. Put `<Reorder.Item key={id} value={id}>` children in `<Reorder.Group axis="y" values={ids} onReorder={setIds}>`. For a handle, create `const controls = useDragControls()` inside the row component, set `dragListener={false} dragControls={controls}` on the item and `onPointerDown={e => controls.start(e)}` with `touch-action:none` on the handle only. For a bounded free drag use a parent ref in `dragConstraints`, low `dragElastic` and `dragSnapToOrigin` for a noncommitting preview. Add Move up/down buttons invoking `setIds(old => moveRow(old,id,-1))` or `+1`, disable impossible moves and announce the new position.

```js
function moveRow(ids, id, step) {
  const i = ids.indexOf(id), j = i + step;
  if (i < 0 || j < 0 || j >= ids.length) return ids;
  const result = ids.slice();
  result.splice(j, 0, ...result.splice(i, 1));
  return result;
}
```

**Verify.** For an offline HTML fixture expose `?state=idle|hover|pressed|open|loading|success|error`. Select actual controlled state before animation starts, mirror hover CSS with a test attribute and disable transitions for settled captures. Pause any remaining WAAPI animation at `N * 1000` for `?t=N`. Signal `window.__ready = true` after layout. Capture named states individually, then `"$media/scripts/contact-sheet.sh" sheet.png idle.png pressed.png open.png` (see `runtime/media.md`). Also test real touch, keyboard, reduced motion, interruption, drag cancellation, duplicate submissions, sharp text and accessible status while effects are disabled.
