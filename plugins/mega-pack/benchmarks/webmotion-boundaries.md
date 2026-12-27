# Web motion: five decisions to verify in the browser

Numbers are zero-based positions in [the original scenarios](../collections/webmotion/cases.json). These checks exercise the bundled recipes, not an upstream skill or a model answer. They do not change any historical grade.

## Reproduce

From the repository root, set `MEGAPACK_TEST_PLAYWRIGHT` to the absolute directory of a trusted, already installed `playwright-core` or `playwright` package. Use a local Chrome with WebGL 2 and same-document View Transitions. No downloads, web server or live site are needed. The tests use isolated offline contexts. A skipped browser test is **not** evidence for a browser result.

```sh
node --test --test-concurrency=1 \
  plugins/mega-pack/tests/webmotion-boundaries.test.js \
  plugins/mega-pack/tests/web-effects.test.js \
  plugins/mega-pack/tests/web-evidence.test.js \
  plugins/mega-pack/tests/gpu-evidence.test.js
```

Each case below names its [boundary test](../tests/webmotion-boundaries.test.js) prefix. For a single check use, for example, `node --test --test-name-pattern='webmotion-17:' plugins/mega-pack/tests/webmotion-boundaries.test.js`. The companion tests provide the controls named below. Compare counts and outcomes; timings are observations, not pass thresholds.

## webmotion-2: keep the feedback, stop automatic travel

- **Do:** Remove parallax and carousel rotation under reduce (Tier 1). Keep the brief opacity-only headline and readable loading indicator (Tier 3), not an obligatory spinning loop. Retain manual navigation and a real stop control. Don't start a timer under a reader at hydration or resume automatically after a hidden tab.
- **Prove:** [DOM recipes](../collections/webmotion/dom-motion.md#tier-motion-for-reduced-motion-users), `mountQuotes` and `traceCssEnds`. The boundary check mounts under an existing hover and focus, then exercises explicit Play and a simulated visibility change. [Web evidence](../tests/web-evidence.test.js), `loading remains useful`, tests actual CSS events: in Chrome the `0.01ms` case dispatches both ends; zero duration and delay lose the transition end, **not** necessarily the keyframe end. Cancellation can lose both. Commit state independently of events. These tiers are design choices, not WCAG levels.

## webmotion-6: keep the owner alive, not a private router snapshot

- **Do:** Put `AnimatePresence` in a surviving client wrapper beneath the nearest shared layout and key its direct motion child by the changing pathname or segment. A template can remount on a segment-key change; it is not a guaranteed persistent owner or a guaranteed remount on every navigation. Keep app-owned outgoing data immutable. Use a supported commit-aware snapshot or entry-only fallback for mutable router content.
- **Prove:** [Route recipes](../collections/webmotion/dom-motion.md#move-between-routes-in-the-nextjs-app-router), `SectionShell`, `routePreview`, `swapView`. The boundary check deliberately duplicates a snapshot name: Chrome rejects `ready`, but the update commits once and focus survives. [Web effects](../tests/web-effects.test.js), `a committed caption` and `real FLIP`, exercise interrupted exits. These are DOM and browser proofs, **not** a Next.js integration test. Verify sibling navigation, back, streaming and owner identity in the actual app; don't import private router context to force an exit.

## webmotion-15: validate links before timing them

- **Do:** At a 120 CSS px radius use 120 px cells, compare neighbouring cells once per unordered pair and fade by `1 − distance / 120`. Run [the particle recipes](../collections/webmotion/webgl.md#simulate-particles), `verifyLinks` then `profileLinks`. The boundary check rejects equal-count substitutions, duplicates and wrong alpha. [GPU evidence](../tests/gpu-evidence.test.js) separates directed, unique-pair and grid scans.
- **Prove:** Seed 42, 2,000 points: at 320×540 the grid tests 901,628 pairs and emits 397,551 links; at 1280×540 it tests 287,525 and emits 113,459. The O(n²) unique-pair scan tests 1,999,000 at either size. A crowded cell still tests all 44,850 pairs at 300. In one Chrome 159 run (DPR 1, 20 samples per size, 16.67 ms budget), even the directed scan missed 0/20 at 300 but 20/20 at 2,000. The grid missed 0/20 at both counts. That's search only, not a universal failure count. Measure strokes and frame delivery separately on the target device.

## webmotion-17: black pixels do not identify the failed stage

- **Do:** Inspect the vertex and fragment compile statuses, generated source logs and link status first. Then check buffer dimensions, coverage, uniforms and overlays. Use [the shader recipes](../collections/webmotion/webgl.md#write-fragment-shaders), `checkProgram` and `probeQuad` on a dedicated canvas.
- **Prove:** `gpu-evidence.test.js` distinguishes a syntax failure, a varying mismatch and linked opaque black. The boundary check changes the clear from green to magenta: discard tracks the clear, while solid green and black stay fixed. A single green read alone cannot distinguish discard from green output. This tests raw WebGL 2 at selected pixels, not Three.js preprocessing or the entire composited scene.

## webmotion-22: isolate the backdrop before attributing cost

- **Do:** Protect body text with a scrim or opaque plate at 4.5:1 across actual crops. Offer a solid mode with filters disabled. Keep one fixed blur; compare solid, fixed frost, transform, then optional tint and shadow. Repainting a shadow or tint is not free.
- **Prove:** [Glass recipes](../collections/webmotion/design.md#build-glass-surfaces-that-stay-legible), `chooseScrim` and `compareFrost`. The boundary check rejects extra filters on the header, inner plate and pseudo-element. `web-evidence.test.js` rejects clipped or moving samples; `web-effects.test.js` makes a white plate fail the same contrast check that the opaque dark plate passes. Frame callback intervals are not GPU timings. Neither a universal bottleneck nor quadratic scaling in nesting depth follows from these controls. Trace the real photo and phone.
