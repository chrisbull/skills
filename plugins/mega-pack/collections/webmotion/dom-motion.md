<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->

# Motion in the page

## Keep page motion on transform and opacity

**Choose by what moves.** Animating `width` and `height` in a grid forces layout and typically paint every frame; tweening `box-shadow` adds paint. Remove all three transitions.

- **Visual hover only:** scale the surface, not the copy. Here 320/300 = 240/225 ≈ 1.0667. Transform the background and fade in a prepainted `::after` shadow via opacity. Scaling the whole card stretches glyphs. Leave overflow visible and room around the unchanged hit box.
- **Filter reorders or resizes items:** commit the new layout once and use position-only FLIP for sharp text. Don't animate layout dimensions on top of FLIP.
- **Accordion pushes neighbours:** use the grid-track recipe below. This one really needs layout; don't promise compositor-only frames.

```css
.card { position:relative; isolation:isolate; }
.card::before, .card::after {
  content:''; position:absolute; inset:0; border-radius:inherit; pointer-events:none; z-index:-1;
}
.card::before { background:var(--surface, Canvas); }
.card::after { box-shadow:0 12px 28px rgb(0 0 0 / 35%); opacity:0; }
.card:is(:hover,:focus-within)::after { opacity:1; }
@media (prefers-reduced-motion:no-preference) {
  .card::before, .card::after { transition:transform 180ms ease-out, opacity 160ms; }
  .card:is(:hover,:focus-within)::before { transform:scale(1.0667); }
  .card:is(:hover,:focus-within)::after { transform:scale(1.0667); }
}
```

**When the actual card changes size, use two-layer FLIP.** A hover can use `transform: scale(1.0667)` alone on the decorative layer above, but that does not reserve a wider grid track. Scaling the whole button stretches and can soften the type. When the real footprint must change and text must stay sharp, **FLIP the surface and the caption separately**: scale only the empty skin, translate the text at its final font size. A naive FLIP that scales the parent still stretches every glyph. Use an explicit press rather than causing layout to move under the hovering pointer.

This standalone toggle changes the layout once from 300 × 225 to 320 × 240 when space permits. Both sizes shrink on phones. The caption is a sibling of the skin, never its child. Keep focus on the real button and let its outline and hit area follow the committed layout.

```html
<button type="button" class="fit-card" aria-pressed="false">
  <span class="skin" aria-hidden="true"></span>
  <span class="caption">Large map preview</span>
</button>
```

```css
.fit-card {
  position:relative; display:grid; place-items:center; box-sizing:border-box;
  width:min(92%,300px); aspect-ratio:4/3; padding:1rem; border:0;
  background:transparent; color:white; font:600 1rem/1.4 system-ui; cursor:pointer;
}
.fit-card[aria-pressed=true] { width:min(100%,320px); }
.fit-card .skin { position:absolute; inset:0; transform-origin:0 0; background:#164552; border-radius:1rem; }
.fit-card .skin::after { content:''; position:absolute; inset:0; opacity:0; transition:none;
  border-radius:inherit; box-shadow:0 12px 28px rgb(0 0 0 / 35%); }
.fit-card[aria-pressed=true] .skin::after { opacity:1; }
.fit-card .caption { position:relative; overflow-wrap:anywhere; }
.fit-card[aria-pressed=true] .caption { text-decoration:underline; text-underline-offset:.25em; }
@media (prefers-reduced-motion:no-preference) {
  .fit-card .skin::after { transition:opacity 160ms ease-out; }
}
```

```js
function wireCardSize(card, media) {
  const layers = [card.querySelector('.skin'), card.querySelector('.caption')];
  const measure = () => layers.map(el => el.getBoundingClientRect());
  const playing = new Set();
  function stop() {
    for (const animation of playing) animation.cancel();
    playing.clear();
  }
  function resize() {
    const animate = !media.matches && layers.every(el => typeof el.animate === 'function');
    const first = animate && measure(); // Read the rendered positions before interrupting a reversal.
    stop();
    card.setAttribute('aria-pressed', String(card.getAttribute('aria-pressed') !== 'true'));
    if (!animate) return;
    const last = measure();
    layers.forEach((el, i) => {
      const a = first[i], b = last[i];
      if (!a.width || !a.height || !b.width || !b.height) return;
      const move = `translate(${a.left-b.left}px, ${a.top-b.top}px)`;
      const scale = i === 0 ? ` scale(${a.width/b.width}, ${a.height/b.height})` : '';
      const animation = el.animate([{transform:move+scale}, {transform:'none'}],
        {duration:220, easing:'ease-out'});
      playing.add(animation);
      animation.onfinish = animation.oncancel = () => playing.delete(animation);
    });
  }
  card.addEventListener('click', resize);
  media.addEventListener('change', stop);
  return () => {
    card.removeEventListener('click', resize);
    media.removeEventListener('change', stop);
    stop();
  };
}
```

After the button mounts, call `const dispose = wireCardSize(document.querySelector('.fit-card'), matchMedia('(prefers-reduced-motion: reduce)'))`. Call `dispose()` on teardown. This assumes unscaled ancestors and a stable font. If the text rewraps, the new line breaks take effect at commit; translate each line or crossfade two static text layouts rather than distorting the old one. For a grid resize batch the measurements for all affected cards before playing any of them. Don't also animate a parent transform.

**Test the actual ink.** After `document.fonts.ready`, select the caption's text with a `Range` and compare its bounding width at rest and halfway through the move. With the same single line, that width should not grow even though the skin does. Inspect at device scale too: fractional translations can still soften text. Reverse mid-move and check the skin starts where the previous frame left it.

**Check the actual interaction in DevTools Performance.** Record hover and reorder separately. Look for Composite Layers without repeated Layout/Paint after setup. Compare dropped frames, long tasks, paint flashing and layer memory against a motion-off run. At 60 Hz the whole page shares 16.7 ms; at 120 Hz, 8.3 ms. Transforms and opacity often composite; verify rather than assuming. Replace offsets with `translate` (percentages refer to the moving box); pan a clipped child instead of changing background position. Keep blur fixed.

**FLIP a reorder, not an accordion.** **First** read every visible bounding rect, including any in-flight transform. Stop only the animations you own. Commit the new DOM order once. **Last** read every destination rect before writing even one style. **Invert** the position deltas into translations, then **Play** back to identity with the Web Animations API. Reading one box, writing its transform, then reading the next can force repeated layout. Pass the surviving elements (stable IDs, not indexes) on otherwise untransformed wrappers. In React put the two batches of reads on opposite sides of the actual commit, with the second in a layout effect.

**When to use `will-change`.** Start without it. If a recording shows a first-frame hitch, apply `will-change: transform` just before animating the affected tile, ideally one frame earlier when intent is known. Remove it at idle, restoring any prior inline value. That includes finish, cancel, supersession, abandoned intent, a motion-preference change and teardown. A permanent hint on every list item can exhaust layer memory; it cannot make grid layout compositor-only. For CSS listen for `transitionend` and `transitioncancel` on the intended element and property, with an explicit release if no transition starts. For Web Animations the optional fourth argument below picks **one** profiled target.

```js
const moves = new WeakMap();
function hintedMove(node, x, y = 0, hint = true) {
  moves.get(node)?.stop();
  const style = hint && node.style;
  const prior = style && style.willChange;
  const priority = style && style.getPropertyPriority?.('will-change');
  let animation;
  const owner = {stop() {
    if (moves.get(node) !== owner) return;
    animation?.cancel();
    release(); // Don't wait for a queued cancel event.
  }};
  function release() {
    if (moves.get(node) !== owner) return;
    moves.delete(node);
    if (priority) style.setProperty('will-change', prior, priority);
    else if (style) style.willChange = prior;
  }
  moves.set(node, owner);
  try {
    if (style) style.willChange = 'transform';
    animation = node.animate([{transform:`translate(${x}px, ${y}px)`}, {transform:'none'}],
      {duration:240, easing:'cubic-bezier(.2,.7,.25,1)'});
    animation.onfinish = animation.oncancel = release;
    return animation;
  } catch (error) { release(); throw error; }
}
function reorder(nodes, change, reduce, target = null) {
  const items = Array.from(nodes), stops = [];
  const read = () => items.map(node => node.getBoundingClientRect());
  const first = reduce ? null : read();
  for (const node of items) moves.get(node)?.stop();
  change();
  if (reduce) return () => {};
  const last = read();
  items.forEach((node, i) => {
    const x = first[i].left - last[i].left, y = first[i].top - last[i].top;
    if ((!x && !y) || !node.animate) return;
    hintedMove(node, x, y, node === target);
    stops.push(moves.get(node).stop);
  });
  return () => stops.forEach(stop => stop());
}
```

For an ordered list `list`, try `const row = list.firstElementChild; const stop = reorder(list.children, () => list.append(row), media.matches, row);` where `media = matchMedia('(prefers-reduced-motion: reduce)')`. Omit the last argument unless measured. Call `stop()` on teardown or when `media` changes to reduce. Reorder again **without** stopping first to start from the current visual position. Confirm the DOM order changes even without WAAPI; the returned cleanup cancels movement, not the data change. Separately handle entering/deleted items, move focus before deleting a focused item, and verify keyboard order afterwards.

For one horizontal move `hintedMove(tile, oldLeft - newLeft)` returns the animation; `moves.get(tile)?.stop()` releases it immediately. Measure `oldLeft` before stopping a previous move, `newLeft` after the layout commit. A full-box FLIP using `scale(first.width / last.width, first.height / last.height)` also scales descendants. Check mid-frame glyph widths; if text must share that transform, counter-scale it by the **current** reciprocal scale on each frame.

**Accordion:** cross-browser default: transition the wrapper's `grid-template-rows` from `0fr` to `1fr` so content below moves to its real position. Give its single direct child `min-height: 0; overflow: hidden`; put padding on a grandchild. Unsupported interpolation should snap open, not clip content. If supported, scoped `interpolate-size: allow-keywords` with `height: 0` to `auto` is an alternative, not a second animation.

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

**Classify the function separately from its movement.** Under `prefers-reduced-motion: reduce`, keep the headline fade and loading indicator in Tier 3. Neither requires travel or a loop. Drop the parallax and automatic slide changes (Tier 1), not the hero content or manual controls. These tiers are design choices, not WCAG levels.

| Effect | Tier | Result to verify |
|---|---|---|
| Parallax hero | 1 | Remove tracking and restore normal scroll. The headline is visible immediately. |
| Auto-rotating carousel | 1 | Stop the timer; keep manual Previous/Next. Offer pause or stop for continuous autoplay even without reduce (WCAG 2.2.2). |
| Headline opacity fade | 3 | Keep a brief in-place fade, e.g. 150 ms, without a slide or delayed reveal. |
| Loading indicator | 3 for status, 1 for spin | Keep the visible label and announced progress; replace the rotating graphic with a still or hide the graphic only. |

- Tier 1, remove: also stop pinned scroll, zooms, panoramic travel, large slides, path motion, Lenis smoothing, marquees and decorative loops. Reveal any hidden content.
- Tier 2, soften: replace a 600 ms panel slide with 150 ms of in-place opacity, zero displacement.
- Tier 3, keep: preserve focus rings, text and state colours. Don't rely on colour alone. Check flashing separately; reducing travel won't fix flashes.

**CSS safety net for legacy motion.** Prefer static defaults and opt in with `no-preference`. For existing animations, start with this global reduced-motion reset in a late cascade layer; keep essential exceptions after it. Check computed styles: more specific or unlayered rules can still win.

```css
@media (prefers-reduced-motion:reduce) {
  *, *::before, *::after {
    animation-duration:0.01ms; animation-iteration-count:1; animation-delay:0s;
    transition-duration:0.01ms; transition-delay:0s; scroll-behavior:auto;
  }
  .headline { transition:opacity 150ms ease-out; transform:none; }
}
```

**Why 0.01ms instead of 0s?** Use the tiny nonzero global safety net for legacy code expecting end events, not as the state machine. Changing a transition to `0s` with zero delay means it never starts, so `transitionend` is lost. A zero-duration CSS **animation** can still fire `animationend` for valid keyframes. Removing the node, cancelling the effect or setting `animation: none` can prevent completion. Neither duration guarantees an event. Reset delays and infinite iteration counts too. This CSS does not stop JS timers, Web Animations or SVG timelines.

**Prove the distinction.** Start with two mounted elements at opacity 1. Set `transition-property: opacity` on both, override the duration to `0s` on one, and flush the starting style before changing both to `.5`. With the reset active look for `transitionend` only on the tiny transition. Apply a named, single-run keyframe animation at the same time and log `animationend` separately. Never make a button usable, move focus or clear a loading label only in those listeners. Test cancelled and no-op changes as well as normal completion.

**Run an event probe instead of guessing.** In a visible test document with the reset above and reduced motion enabled, add this CSS and call `await traceCssEnds()`. The tiny case inherits the global durations. The zero case deliberately overrides both; the third starts two long effects and cancels them immediately. These are throwaway, noninteractive elements, not production controls. The two frame waits allow queued events to dispatch; they are not an application completion timeout.

```css
.end-probe { position:fixed; left:-10px; width:1px; height:1px; opacity:1; transition-property:opacity; }
.end-probe[data-test=zero] { transition-duration:0s; animation-duration:0s; }
.end-probe[data-test=cancel] { transition-duration:2s; animation-duration:2s; }
.end-probe.run { opacity:.5; animation-name:probe-colour; }
@keyframes probe-colour { from { color:black } to { color:white } }
```

```js
async function traceCssEnds() {
  const events = [], host = document.createElement('div');
  host.setAttribute('aria-hidden', 'true');
  document.body.append(host);
  try {
    for (const test of ['zero','tiny','cancel']) {
      const node = document.createElement('span');
      node.className = 'end-probe'; node.dataset.test = test;
      for (const type of ['transitionend','animationend']) {
        node.addEventListener(type, () => events.push(`${test}:${type}`));
      }
      host.append(node);
    }
    host.getBoundingClientRect();
    for (const node of host.children) node.classList.add('run');
    const effects = host.getAnimations({subtree:true});
    const finished = Promise.allSettled(effects.map(a => a.finished));
    const cancelled = host.lastElementChild.getAnimations();
    if (cancelled.length !== 2) throw Error('Expected both cancellable effects');
    cancelled.forEach(a => a.cancel());
    await finished;
    await new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve)));
    return events.sort();
  } finally { host.remove(); }
}
```

Expect `tiny:animationend`, `tiny:transitionend` and `zero:animationend` in Chrome, not `zero:transitionend` or either cancelled end event. Inspect computed durations and competing CSS if the results differ. Without the reset, `tiny` gets default zero durations. This is why a global `0.01ms` compatibility rule is preferable to assuming `0s` preserves every listener, and why neither replaces explicit state updates.

**Keep loading status functional.** The loading indicator and headline fade are **Tier 3**. Keep the status as readable text outside the busy region. Its decorative spin is optional, not the indicator itself. A genuine heading is always present; even the brief fade below starts legible. Motion settings never change the request outcome or start another request.

```html
<section data-activity>
  <h2 class="activity-title">Today's crossings</h2>
  <p><span role="status">Ready</span> <span class="activity-mark" hidden aria-hidden="true"></span></p>
  <div aria-busy="false">Ferry times appear here.</div>
</section>
```

```css
.activity-title { animation:heading-tone 150ms ease-out; }
@keyframes heading-tone { from { opacity:.8 } to { opacity:1 } }
@media (prefers-reduced-motion:no-preference) {
  .activity-mark:not([hidden]) { display:inline-block; width:.75em; height:.75em;
    border:.15em solid currentColor; border-right-color:transparent; border-radius:50%;
    animation:activity-spin .8s linear infinite; }
  @keyframes activity-spin { to { transform:rotate(1turn) } }
}
```

```js
function showActivity(region, label, spinner, busy, reduce, failed = false) {
  region.setAttribute('aria-busy', String(busy));
  label.textContent = busy ? 'Loading' : failed ? 'Loading failed. Try again.' : 'Loaded';
  spinner.hidden = !busy || reduce;
}
function activityFeedback(root, media) {
  const region = root.querySelector('[aria-busy]'), label = root.querySelector('[role=status]');
  const spinner = root.querySelector('.activity-mark');
  let busy = false;
  function preference() { spinner.hidden = !busy || media.matches; }
  media.addEventListener('change', preference);
  return {
    set(state) {
      busy = state === 'loading';
      showActivity(region, label, spinner, busy, media.matches, state === 'error');
    },
    dispose() { media.removeEventListener('change', preference); spinner.hidden = true; }
  };
}
```

Create `const feedback = activityFeedback(document.querySelector('[data-activity]'), matchMedia('(prefers-reduced-motion: reduce)'))`. Call `feedback.set('loading')` at request start, `feedback.set('loaded')` after committing data, or `feedback.set('error')` on failure. Ignore completions of superseded requests. On unmount cancel the request and call `feedback.dispose()`. For an app-wide no-animation setting, disable the title fade too; its base style is visible.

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

**A carousel that works before JS, during autoplay and after cancellation.** Keep all quotes readable and the controls hidden until setup. A single timer owns automatic rotation. Stop it on hover, focus entry, manual navigation or a live change to reduce. Don't silently restart when the pointer leaves, focus moves away or the OS preference flips back. Keep the Play button focusable but announce and enforce its unavailable state under reduce. This is plain text; for slides with links, move focus out of an outgoing slide before hiding it.

```html
<section data-quotes aria-label="Field notes">
  <div hidden>
    <button type="button" data-play>Play</button>
    <button type="button" data-pause>Pause</button>
    <button type="button" data-prev>Previous</button>
    <button type="button" data-next>Next</button>
  </div>
  <blockquote>Take the upper trail at low tide.</blockquote>
  <blockquote>The ferry returns before sunset.</blockquote>
</section>
```

```js
function mountQuotes(root, media, delay = 6000) {
  const slides = [...root.querySelectorAll('blockquote')];
  if (slides.length < 2) return () => {};
  const play = root.querySelector('[data-play]'), controls = play.parentElement;
  const listeners = new AbortController();
  const on = (node, event, fn) => node.addEventListener(event, fn, {signal:listeners.signal});
  const focused = slides.findIndex(slide => slide.contains(document.activeElement));
  const hovered = slides.findIndex(slide => slide.matches('blockquote:hover'));
  let timer, index = focused >= 0 ? focused : Math.max(0, hovered);
  function show(step) {
    index = (index + step + slides.length) % slides.length;
    slides.forEach((slide, i) => { slide.hidden = i !== index; });
  }
  function stop() { clearInterval(timer); timer = undefined; }
  function start() {
    if (!document.hidden && !media.matches && timer === undefined) timer = setInterval(() => show(1), delay);
  }
  function preference() {
    if (media.matches) stop();
    play.setAttribute('aria-disabled', String(media.matches));
    play.textContent = media.matches ? 'Play (motion off)' : 'Play';
  }
  on(play, 'click', start);
  on(root.querySelector('[data-pause]'), 'click', stop);
  on(root.querySelector('[data-prev]'), 'click', () => { stop(); show(-1); });
  on(root.querySelector('[data-next]'), 'click', () => { stop(); show(1); });
  on(root, 'pointerenter', stop);
  on(root, 'focusin', stop);
  on(document, 'visibilitychange', () => { if (document.hidden) stop(); });
  on(media, 'change', preference);
  // A user may already be reading the static section when hydration runs.
  const reading = root.matches('[data-quotes]:hover, :focus-within');
  controls.hidden = false;
  show(0); preference();
  if (!reading) start();
  return () => {
    stop(); listeners.abort(); controls.hidden = true;
    slides.forEach(slide => { slide.hidden = false; });
  };
}
```

After the section mounts, call `const dispose = mountQuotes(document.querySelector('[data-quotes]'), matchMedia('(prefers-reduced-motion: reduce)'))`. Call `dispose()` before replacing it. In a product, name the controls for their region and announce manual changes with a polite, dedicated status, not a live feed of autoplay. For repeating text hide duplicate copies from assistive technology. Check keyboard and accessible names.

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

**React headline with late fonts.** Give the component a root ref around an `h1` and call `useEffect(() => mountHero(root.current), [])`. Wait for `document.fonts.ready` **before** measuring. SplitText 3.13+ `mask:'lines'` clips each line in its own overflow-hidden wrapper. `yPercent:100` starts it below the mask. Return the timeline from `onSplit` so resize and font changes animate the new nodes. Under reduce leave the original heading visible.

```js
function mountHero(root) {
  let disposed = false, media;
  document.fonts.ready.then(() => {
    if (disposed) return;
    media = gsap.matchMedia();
    media.add('(prefers-reduced-motion: no-preference)', () => {
      let split;
      const ctx = gsap.context(() => {
        split = SplitText.create(root.querySelector('h1'), {
          type:'lines', mask:'lines', autoSplit:true,
          onSplit(parts) {
            const tl = gsap.timeline({defaults:{duration:.48, ease:'power3.out'}});
            const add = (selector, vars, at) => {
              const nodes = root.querySelectorAll(selector);
              if (nodes.length) tl.from(nodes, vars, at);
            };
            add('[data-intro]', {autoAlpha:0, y:8}, 0);
            tl.from(parts.lines, {yPercent:100, stagger:.09}, .1);
            tl.addLabel('copy', '>');
            add('[data-copy]', {autoAlpha:0, y:10}, 'copy');
            add('[data-action]', {autoAlpha:0, stagger:.06}, 'copy+=.1');
            add('[data-art]', {autoAlpha:0, scale:.96}, 'copy+=.05');
            return tl;
          }
        });
      }, root);
      return () => { ctx.revert(); split.revert(); };
    });
  });
  return () => { disposed = true; media?.revert(); };
}
```

Unmounting before fonts resolve does nothing. Otherwise `media.revert()` runs the active branch cleanup: revert the scoped GSAP work, then restore unsplit text. Also call `split.revert()` before a **manual** re-split. Test wrapping and tab order on resize, with JS disabled and on remount. Keep the optional kicker, copy, actions and art readable if enhancement fails.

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

**Exit disappears? Test ownership, identity and content separately.** Navigate between two sibling routes with visibly different headings. Record mounts and cleanups in production.

1. **Owner unmounts:** move `AnimatePresence` out of `page.tsx` into a persistent client wrapper beneath the nearest shared `app/layout.tsx`. Keep the layout itself stable. `app/template.tsx` remounts when its segment key changes: useful for entry, unreliable for owning an exit. Query-only or deeper changes need not remount it. Crossing root layouts may replace the document.
2. **Owner stays, no removal:** key its direct motion child by pathname (`usePathname()`) or the changing segment, not the owner. Verify one key leaves as another arrives. Use the `Stage` pattern below for app-owned content.
3. **Old wrapper shows the new heading:** stop attempting to animate the mutable router slot. Use a supported snapshot transition, immutable app-owned preview or entry-only motion. Don't pin private router context to simulate persistence.

**Choose the contract before writing a wrapper.** A shared layout persists across sibling navigations below it; a template gets a new instance when its own route key changes. Presence **inside** that discarded instance cannot notice a child leaving. A React key tells the surviving owner *which child* left; it cannot freeze the data that child reads. Put a stable client boundary alongside or around the changing slot in the shared layout. For a real outgoing page image use a supported snapshot integration. For a title or product preview keep an explicit copy of the previous public display data. If neither is possible, use an entrance in the remounting template and a normal link; don't delay navigation on an event that may never arrive.

**Simple crossfade and product morph: use View Transitions, not a Framer Motion exit.** Give the selected image the same unique `view-transition-name` on each page. Use a supported integration that waits for the destination DOM commit. For a programmatic client action, `router` is the ordinary App Router; `enhanced` is an optional commit-aware transition router already supported by the project. Use plain navigation if either support or motion preference rules it out:

```js
function openProduct(router, enhanced, href, reduce) {
  if (reduce || typeof document.startViewTransition !== 'function' || !enhanced) {
    return router.push(href);
  }
  return enhanced.push(href);
}
```

Use trusted internal destinations and keep normal links for modified clicks and browser history. Do not wrap `router.push()` in a snapshot callback: it does not promise to finish rendering. Reserve Framer Motion for staggered, orchestrated or interruptible exits.

```css
@media (prefers-reduced-motion: no-preference) {
  [data-selected-cover] { view-transition-name: selected-cover; }
  ::view-transition-old(root), ::view-transition-new(root) { animation-duration: 220ms; }
}
@media (prefers-reduced-motion: reduce) {
  ::view-transition-group(*), ::view-transition-old(*), ::view-transition-new(*) { animation: none; }
}
```

For a **controlled same-document swap**, `commit` must synchronously change the DOM or return a promise resolving **after** it changes. Don't retry navigation when a transition is skipped; its update can still have run. Use this helper only where that commit contract is available:

```js
function swapView(doc, reduce, commit) {
  if (reduce || typeof doc.startViewTransition !== 'function') return commit();
  const transition = doc.startViewTransition(commit);
  // ready rejects independently when capture fails, e.g. two elements share a snapshot name.
  transition.ready?.catch(error => {
    if (error?.name === 'InvalidStateError') console.warn('Snapshot skipped: check transition names');
  });
  transition.finished.catch(() => {}); // The caller still receives failures of the update itself.
  return transition.updateCallbackDone;
}
```

**Run a native snapshot with a real commit.** This small list/detail preview is wholly app-owned. Use the CSS and `swapView` above, the markup and this JS. There is exactly one rendered `selected-cover` in each snapshot. The persistent button keeps keyboard focus. Both destinations are in the document, so no router promises are assumed. Don't run two copies with the same transition name.

```html
<section data-reading aria-label="Route preview">
  <button type="button" aria-controls="crossing-info" aria-expanded="false">Crossing details</button>
  <p data-selected-cover>Harbour ferry</p>
  <article id="crossing-info" data-selected-cover hidden>
    <h2>Harbour ferry</h2><p>Board at the west pier. Bicycles travel on the lower deck.</p>
  </article>
</section>
```

```js
function wireReading(root, media) {
  const button = root.querySelector('button');
  const [summary, detail] = root.querySelectorAll('[data-selected-cover]');
  let desired = !detail.hidden, revision = 0;
  async function toggle() {
    desired = !desired;
    const mine = ++revision;
    await swapView(document, media.matches, () => {
      if (mine !== revision) return;
      summary.hidden = desired;
      detail.hidden = !desired;
      button.setAttribute('aria-expanded', String(desired));
    });
  }
  button.addEventListener('click', toggle);
  return () => { revision++; button.removeEventListener('click', toggle); };
}
```

Use `const dispose = wireReading(document.querySelector('[data-reading]'), matchMedia('(prefers-reduced-motion: reduce)'))`. Activate with Enter. Inspect the snapshot pair and verify the article, expanded state and focus after completion. Skip a transition during playback; it must not toggle back or duplicate the commit. Disable the API or enable reduce and confirm the exact same state without a snapshot. Call `dispose()` on teardown. For same-origin full document navigation, consider `@view-transition { navigation: auto; }` on both pages where supported; this is not a client router hook.

If the project already uses a compatible `next-view-transitions`, its `useTransitionRouter()` supplies the enhanced router. For links, use the provider and its `Link` instead of also handling the click:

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

**Wire the persistent boundary, not just the animation.** In a project already using Motion, save `Stage` above in `app/stage.tsx`. Here the server layout renders a stable client wrapper. The animated view is a decorative, app-owned section banner. Its outgoing JSX carries the old text, not a child reading the new router value. The live page stays outside presence, so its heading, links, errors, loading and scroll restoration remain the router's responsibility. This example assumes canonical sibling paths without rewrites; choose the corresponding committed key if the app uses segments or locales.

```tsx
// app/section-shell.tsx
'use client';
import type { ReactNode } from 'react';
import { usePathname } from 'next/navigation';
import { Stage } from './stage';

const titles = new Map([['/trails','Trail guide'], ['/crossings','Ferry guide']]);
const order = [...titles.keys()];
export function SectionShell({children}: {children:ReactNode}) {
  const path = usePathname() ?? '';
  const title = titles.get(path);
  return <>
    <div aria-hidden="true">
      <Stage path={path} order={order} view={title ? <strong>{title}</strong> : null} />
    </div>
    {children}
  </>;
}
```

```tsx
// app/layout.tsx — keep existing providers and document attributes in a real app
import type { ReactNode } from 'react';
import { SectionShell } from './section-shell';
export default function RootLayout({children}: {children:ReactNode}) {
  return <html lang="en"><body><SectionShell>{children}</SectionShell></body></html>;
}
```

Do not put `key={path}` on `SectionShell`, `Stage` or `AnimatePresence`; it belongs on the **direct motion child**. Test by retaining a DOM reference to the shell's banner element and navigating between the two paths via ordinary links. The banner parent must survive, the old text must remain during exit, then the new text must replace it. If a template wraps the owner and remounts, move the owner above that template. Use a supported snapshot for a whole-page exit, not a private router-context freeze. This banner example cannot preserve an arbitrary live server-component subtree.

**A working exit without a router hook into navigation.** For a section caption in a persistent masthead, keep the last *displayed* label, not a reference to the live page. On a committed pathname change fade out that label, then paint the latest one. The new route and its accessible heading are already usable. This exit is for a noninteractive visual preview only; it does not retain a live page. Don't clone forms, IDs, secrets or content that must disappear on logout. Use this **instead of** `Stage` for a small text-only transition; it needs no motion library.

```js
function routePreview(slot, media) {
  let shown, next, active;
  function stop() {
    const prior = active;
    active = null;
    prior?.cancel();
  }
  function settle() {
    stop();
    shown = next;
    slot.textContent = shown.label;
  }
  function preference() { if (media.matches && active) settle(); }
  media.addEventListener('change', preference);
  function commit(path, label) {
    next = {path, label};
    if (!shown || shown.path === path || !label || !shown.label || media.matches || !slot.animate) {
      settle(); return;
    }
    if (active) return; // Only replace next. Restarting would flash the old caption back to opacity 1.
    const exit = slot.animate([{opacity:1}, {opacity:0}], {duration:140, easing:'ease-in'});
    active = exit;
    const finish = () => { if (active === exit) settle(); };
    exit.finished.then(finish, finish); // Cancellation of the current effect must not strand old text.
  }
  return {commit, dispose() { stop(); media.removeEventListener('change', preference); }};
}
```

Put that function in the following client file (below the imports). Render `<RouteCaption />` once in `app/layout.tsx` next to `{children}`, not in `page.tsx` or inside a keyed template. Only this effect writes into the empty span. For richer content pass a stable view model into `Stage` instead; the exiting child must not call `usePathname()` to reconstruct its old props.

```jsx
'use client';
import { useLayoutEffect, useRef } from 'react';
import { usePathname } from 'next/navigation';

const captions = new Map([['/trails', 'Trails'], ['/crossings', 'Crossings']]);
export function RouteCaption() {
  const path = usePathname();
  const slot = useRef(null), stage = useRef(null);
  useLayoutEffect(() => {
    const media = matchMedia('(prefers-reduced-motion: reduce)');
    stage.current = routePreview(slot.current, media);
    return () => stage.current.dispose();
  }, []);
  useLayoutEffect(() => { stage.current.commit(path, captions.get(path) ?? ''); }, [path]);
  return <span ref={slot} aria-hidden="true" />;
}
```

Keep ordinary links and browser history. On A→B→C during A's exit, update only the pending destination. A must continue fading at the same opacity and on the same clock; when that exit ends show C, never a late B. To check, pause the A→B fade halfway and commit C. The old animation and opacity must be unchanged. Finish it and check that C is fully visible. Returning to A, clearing the caption or enabling reduced motion must settle immediately. A query-only change deliberately doesn't animate. If the title comes from data, subscribe to the **committed title and its associated key** together rather than pairing a pending response with the latest pathname.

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

**Slow likes or taps.** Replace a 600 ms width tween with an immediate press at `scale:0.96` and a fast spring (stiffness 400, damping 30). Aim for 100–250 ms for UI feedback; above about 400 ms a click animation often feels laggy even if it starts immediately. Measure input latency separately: a 100 ms tween won't fix a blocked main thread. Start the action on click, never after a tween. Animate transform and opacity, not width. Use `mode="popLayout"` on the toast stack below so a dismissing toast releases space immediately.

Use an ease-out entrance such as `cubic-bezier(.16,1,.3,1)` and use a shorter ease-in for departure. At fixed mass, increase spring stiffness for speed or damping to reduce bounce.

**Press, focus, like and toggle.** Use a native button so Space/Enter work. For a like button keep a stable name, set `aria-pressed`, animate its icon from state, and roll back with a visible error if persistence fails. A switch uses role `switch` and `aria-checked` **instead**, with an adjacent label. Don't move its hit target. Hover alone is not feedback.

```jsx
<motion.button type="button" aria-pressed={liked} onClick={() => setLiked(v => !v)}
  whileHover={{scale:1.02}} whileTap={{scale:0.96}}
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
