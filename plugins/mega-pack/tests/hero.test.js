'use strict';
// Exercise the shipped module with two independent hero trees, not a page or a CDN.
const test = require('node:test');
const assert = require('node:assert/strict');
const intro = () => import('../runtime/media/gsap-web/examples/hero.mjs');
const tick = () => new Promise(resolve => setImmediate(resolve));

function fixture() {
  let load, split, failAt;
  const ready = new Promise(resolve => { load = resolve; });
  const listeners = new Set(), timelines = [], plugins = [];
  const preference = {
    matches: false,
    addEventListener(name, fn) { assert.equal(name, 'change'); listeners.add(fn); },
    removeEventListener(name, fn) { assert.equal(name, 'change'); listeners.delete(fn); },
    reduce() { this.matches = true; for (const fn of listeners) fn(this); },
  };
  const doc = {nodeType: 9, fonts: {ready}, defaultView: {matchMedia: () => preference}};
  function hero(name) {
    const nodes = new Map();
    for (const selector of ['.hero__title', '.hero__eyebrow', '.hero__sub', '.hero__actions .btn', '.hero__art']) {
      nodes.set(selector, [{name, selector, visible: true}]);
    }
    nodes.get('.hero__actions .btn').push({name, selector: 'second button', visible: true});
    return {
      nodeType: 1, ownerDocument: doc, nodes,
      querySelectorAll(selectors) { return selectors.split(/,\s*/).flatMap(key => nodes.get(key) || []); },
      querySelector(selectors) { return this.querySelectorAll(selectors)[0] || null; },
    };
  }
  const first = hero('first'), other = hero('other');
  doc.querySelector = selector => selector === '.hero' ? first : null;
  const gsap = {
    registerPlugin(plugin) { plugins.push(plugin); },
    timeline(options) {
      const targets = new Set();
      const animation = {
        targets, options,
        from(nodes) {
          assert.notEqual(typeof nodes, 'string', 'never let the host resolve global selectors');
          for (const node of Array.from(nodes)) {
            node.visible = false; targets.add(node);
            if (node.selector === failAt) throw Error('bad tween');
          }
          return this;
        },
        revert() { for (const node of targets) node.visible = true; },
        complete() { options.onComplete(); },
      };
      timelines.push(animation);
      return animation;
    },
  };
  const SplitText = {
    create(title, options) {
      assert.ok(title.visible);
      assert.equal(options.mask, 'lines');
      assert.equal(options.autoSplit, true);
      split = {
        title, restores: 0,
        reflow(count) {
          // SplitText reverts the returned timeline before supplying fresh lines.
          this.animation?.revert();
          this.lines = Array.from({length: count}, () => ({name: title.name, selector: 'line', visible: true}));
          this.animation = options.onSplit(this);
          return this.animation;
        },
        revert() { this.restores++; this.animation?.revert(); },
      };
      split.reflow(1);
      return split;
    },
  };
  return {doc, first, other, load, listeners, preference, plugins, timelines, gsap, SplitText,
    get split() { return split; }, failAt(selector) { failAt = selector; }};
}

const visible = root => [...root.nodes.values()].flat().every(node => node.visible);

test('import is inert; default document and globals animate only the first hero after fonts', async t => {
  const f = fixture();
  const before = Object.getOwnPropertyDescriptor(globalThis, 'document');
  t.after(() => {
    if (before) Object.defineProperty(globalThis, 'document', before);
    else delete globalThis.document;
  });
  globalThis.document = f.doc;
  Object.assign(f.doc.defaultView, {gsap: f.gsap, SplitText: f.SplitText});
  const {playHeroIntro} = await intro();
  assert.equal(f.listeners.size, 0);
  const run = playHeroIntro();
  assert.equal(f.split, undefined);
  assert.ok(visible(f.first));
  f.load(); await tick();
  assert.deepEqual(f.plugins, [f.SplitText]);
  assert.equal(f.split.title, f.first.querySelector('.hero__title'));
  const [initial] = f.timelines;
  assert.equal(f.split.animation, initial);
  assert.equal(initial.targets.size, 6); // eyebrow, line, sub, two buttons, art
  assert.ok(visible(f.other));
  const fresh = f.split.reflow(3);
  assert.equal(fresh.targets.size, 8);
  for (const line of f.split.lines) assert.ok(fresh.targets.has(line));
  initial.complete(); await tick();
  assert.equal(f.split.restores, 0, 'a stale completion must not cancel the new lines');
  fresh.complete();
  assert.equal(await run, 'finished');
  run.cancel();
  assert.equal(f.split.restores, 1);
  assert.ok(visible(f.first));
  assert.equal(f.listeners.size, 0);
});

for (const pending of [true, false]) {
  for (const stop of ['cancel', 'abort', 'reduce']) {
    test(`${stop} ${pending ? 'while waiting for fonts' : 'during animation'} restores scoped content`, async () => {
      const {playHeroIntro} = await intro();
      const f = fixture(), controller = new AbortController();
      const run = playHeroIntro(f.other, {...f, signal: controller.signal});
      if (!pending) {
        f.load(); await tick();
        assert.ok(visible(f.first)); assert.ok(!visible(f.other));
      }
      if (stop === 'cancel') run.cancel();
      if (stop === 'abort') controller.abort();
      if (stop === 'reduce') f.preference.reduce();
      assert.equal(await run, stop === 'reduce' ? 'reduced' : 'cancelled');
      f.load(); await tick();
      assert.equal(f.timelines.length, pending ? 0 : 1);
      assert.equal(f.listeners.size, 0);
      if (pending) {
        assert.equal(f.split, undefined, 'late font readiness must not rewrite the heading');
        assert.equal(f.plugins.length, 0);
      } else {
        f.timelines[0].complete(); await tick();
        assert.equal(f.split.restores, 1);
      }
      assert.ok(visible(f.other));
    });
  }
}

test('static markup stays visible without libraries, a heading, or permission to animate', async () => {
  const {playHeroIntro} = await intro();
  const f = fixture();
  assert.equal(await playHeroIntro(f.first), 'static');
  assert.equal(await playHeroIntro(f.first, {...f, reduceMotion: true}), 'reduced');
  f.first.nodes.delete('.hero__title');
  assert.equal(await playHeroIntro(f.first, f), 'static');
  f.preference.matches = true;
  assert.equal(await playHeroIntro(f.other, f), 'reduced');
  assert.equal(f.listeners.size + f.timelines.length, 0);
  assert.ok(visible(f.first) && visible(f.other));
});

test('restarting a hero cancels only its previous owner, never a sibling', async () => {
  const {playHeroIntro} = await intro();
  const f = fixture();
  const pending = playHeroIntro(f.first, f);
  const sibling = playHeroIntro(f.other, f);
  const latest = playHeroIntro(f.first, f);
  assert.equal(await pending, 'cancelled');
  f.load(); await tick();
  assert.equal(f.timelines.length, 2);
  latest.cancel();
  assert.ok(visible(f.first) && !visible(f.other));
  sibling.cancel();
  assert.equal(f.listeners.size, 0);
});

test('partial startup failure restores both split text and already animated nodes', async () => {
  const {playHeroIntro} = await intro();
  const f = fixture();
  f.failAt('.hero__sub');
  const run = playHeroIntro(f.first, f);
  f.load();
  await assert.rejects(run, /bad tween/);
  assert.ok(visible(f.first));
  assert.equal(f.listeners.size, 0);
  assert.equal(f.split.restores, 1);
});
