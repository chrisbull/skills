// Keep the HTML visible by default. Do not pre-hide the hero or its action wrapper.
// GSAP + SplitText 3.13+ are supplied by the host; importing this file starts nothing.
const owners = new WeakMap();

/**
 * const run = playHeroIntro(element, {gsap, SplitText, signal});
 * Call run.cancel() on unmount. Await run for finished, reduced, cancelled or static.
 * Setup errors reject after cleanup. Setting reduceMotion:true also skips all travel.
 * With no arguments, use the first .hero in document and the page's own globals.
 */
export function playHeroIntro(root = globalThis.document, options = {}) {
  const doc = root?.ownerDocument ?? root;
  const host = doc?.defaultView ?? globalThis;
  const {gsap = host.gsap, SplitText = host.SplitText, signal, reduceMotion} = options;
  const scope = root?.nodeType === 9 ? root.querySelector('.hero') : root;
  const title = scope?.querySelector('.hero__title') ?? scope?.querySelector('h1');
  const media = host.matchMedia?.('(prefers-reduced-motion: reduce)');
  let split, current, done = false, resolve, reject;
  const run = new Promise((yes, no) => { resolve = yes; reject = no; });
  run.cancel = () => finish('cancelled');

  function onPreference(event) {
    if (event.matches) finish('reduced');
  }

  function finish(status, error) {
    if (done) return;
    done = true;
    if (owners.get(scope) === run) owners.delete(scope);
    signal?.removeEventListener('abort', run.cancel);
    if (media?.removeEventListener) media.removeEventListener('change', onPreference);
    else media?.removeListener?.(onPreference);
    try {
      // A tween can fail before SplitText takes ownership of the returned timeline.
      try { current?.revert(); } finally { split?.revert(); }
      if (status === 'error') reject(error);
      else resolve(status);
    } catch (cleanupError) { reject(cleanupError); }
  }

  function reveal(parts) {
    if (done) return;
    split = parts;
    try {
      const timeline = gsap.timeline({
        defaults: {ease: 'power3.out', duration: 0.48},
        onComplete() {
          // Reflow can replace a timeline before its completion callback runs.
          queueMicrotask(() => { if (timeline === current) finish('finished'); });
        },
      });
      current = timeline;
      function enter(selectors, vars, at) {
        const targets = scope.querySelectorAll(selectors);
        if (targets.length) timeline.from(targets, {autoAlpha: 0, ...vars}, at);
      }
      enter('.hero__eyebrow, [data-intro]', {y: 8}, 0);
      timeline.from(parts.lines, {yPercent: 100, stagger: 0.09}, 0.1);
      enter('.hero__sub, [data-copy]', {y: 10}, '>');
      enter('.hero__actions .btn, [data-action]', {y: 6, stagger: 0.06}, '<0.1');
      enter('.hero__art, [data-art]', {scale: 0.96}, '<');
      return timeline; // SplitText reverts and synchronizes this on the next reflow.
    } catch (error) { finish('error', error); }
  }

  owners.get(scope)?.cancel();
  if (signal?.aborted) run.cancel();
  else if (reduceMotion || media?.matches) finish('reduced');
  else if (!title || !gsap?.timeline || !SplitText?.create) finish('static');
  else {
    owners.set(scope, run);
    signal?.addEventListener('abort', run.cancel, {once: true});
    if (media?.addEventListener) media.addEventListener('change', onPreference);
    else media?.addListener?.(onPreference);
    Promise.resolve(doc?.fonts?.ready).then(() => {
      if (done) return;
      if (media?.matches) return finish('reduced');
      gsap.registerPlugin?.(SplitText);
      split = SplitText.create(title, {type: 'lines', mask: 'lines', autoSplit: true, onSplit: reveal});
    }).catch(error => finish('error', error));
  }
  return run;
}
