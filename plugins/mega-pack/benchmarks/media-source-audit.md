# Media source coverage ledger

Scope: the freelance, web and WebGL sources in [media-comparison.json](media-comparison.json). This is the retained subset of the 0.29.0 audit (starting revision `579790a`); the full pre-removal ledger is in Git at `04b88cf`. It is an input to [test_source_workflows.py](../runtime/test_source_workflows.py), **not** a new grade or permission to remove a source. Candidate means the working materials cover the named local job, not that the host or installation passed. [Independent holds still apply](README.md).

## Pinned inventory

| Repository | Revision | All paths | Guides | Refs | Skill tools/assets | Shared | Empty | Other | Material decision |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|
| `iart-ai/freelance-motion-skills` | `fbee875e94fd2c8cbc499b7d259a1d228220516a` | 36 | 5 | 16 | 0 | 4 | 5 | 6 | Proposed: replace the five drafting and delivery workflows together, subject to installed checks |
| `iart-ai/web-animation-skills` | `4aeef54b92e68befcc13c78474921daffb879e81` | 42 | 9 | 11 | 3 | 4 | 9 | 6 | Candidate: web techniques, hero and still conversion, not private router APIs |
| `iart-ai/webgl-animation-skills` | `e4430a8537dbc7427941ba717a6af4b5e9ca8d32` | 20 | 3 | 4 | 0 | 4 | 3 | 6 | Candidate: real pointer tracking, particle rendering and shader transitions; historical holds still apply |
| **Total** | | **98** | **17** | **31** | **3** | **12** | **17** | **18** | **63 nonempty workflow paths** |

**Freelance package decision.** The recorded comparisons and historical answers covered all ten requests for the five procedures. The paired ratings for the brand guidelines and creative brief predate the 0.35.0 handoff edits. Their four guide-only responses were reassessed separately. Do not use the historical ratings to authorize a new removal. The earlier intake hold covered conflicting claims: the short decision card and full brief now preserve the single-claim rule after filling the blanks, and the private register separates future assets. The pricing hold included previously unread quote and rate sheets. Checked the pinned sheets and worked example against the scoped notes and local forms. The rate floor, review cap, rights and rush bases, deposit credit and public/private split are exercised in [test_business_recipes.py](../runtime/test_business_recipes.py). The other three procedures cover brand tokens, revision decisions and delivery including caption and QC records. The shared scripts have independent copies in the kit; no sibling calls an original checkout.

**0.26.0 operating result:** On the release machine the manager removed the single freelance checkout at the recorded pin. All five installed routes, 21 scoped reads (including overviews) and shared helpers were checked again with the source absent. The installed suite passed all 318 checks after removal. The proposal row is still a gate for each other installation, not a claim about its local bindings. Verify all five routes, references, tools and independent manager ownership before removing anything. If any sibling fails, set the affected hold and change the row to `Hold:`. Keep the immutable pin and comparison inputs even after retirement. No client approval, sale, message or release was made by these checks.

Nonempty workflow paths, in table order: **25/36, 27/42, 11/20**. These are inventory counts, not pass rates. The audit counted `git ls-tree -rlz <pin>` leaves, not installations. It read source text as data with `git show <pin>:<path>`; it never ran upstream. All leaves were regular files. For each owner the set of guide/reference blob IDs matched its handbook record in [upstream-blobs.json](../tests/upstream-blobs.json). That identifies the inputs, **not** equivalent output. No provider or credential checks.

- **Empty:** 17 zero-byte `skills/<owner>/README.md` files. **Other:** each repo has `.claude-plugin/{plugin,marketplace}.json`, `README.md`, MIT `LICENSE`, `showcase.gif` and `showcase.html`. Descriptors carry catalog metadata, not extra hooks, agents or runtime services. Discovery is via MegaPack, not those manifests. Showcases are promotional, not inputs to the 17 procedures.
- **Shared:** three identical sets of `scripts/{README.md,seek-shot.sh,contact-sheet.sh,probe-mp4.sh}`. The guide becomes [runtime/media.md](../runtime/media.md); scripts keep their names under `runtime/media/scripts/`. All 17 exact reads expose them. Preserve the kit root, including `browser.mjs`, `local.mjs`, `seek.mjs`, not just a copied shell script.
- **Shared contract:** `?t=` seconds (default 0, 1.5, 3) → `frame-<t>.png`; use an approved offline browser and signal `window.__ready = true` after drawing instead of fetching a browser and sleeping. A legacy page without the signal needs adapting. The sheet copies one frame or stacks equal-height frames in order. MP4 probe reports codec, duration, size and rate; optional checks enforce dimensions and less than 0.5 fps difference, not a codec or duration guarantee. No overwriting an existing output. FFmpeg/ffprobe and, for capture, trusted local Playwright with Chrome/Chromium are host prerequisites.

## Exact reads and actions

`webmotion:X` resolves through `collections/webmotion/map.json`, not a whole-file read. Each `skills/X/SKILL.md` maps to the named primary section and `runtime/media/handbook/X.json` → `overview`; each listed key maps `skills/X/references/<key>.md` to that owner's scoped topic. Use `playbook --show --reference <key> webmotion:X`. File names below are relative to that collection or to `runtime/media/` for a kit. Reference notes are secondary to the active procedure. A missing or disabled sibling is a stop, not permission to read its files.

| Exact read | Reference keys | Replacement and boundary |
|---|---|---|
| `webmotion:brand-motion-guidelines` | dos-and-donts full-template token-reference | `design.md`: seven-part standard, duration/easing tokens, direction, reduced motion, numeric review. |
| `webmotion:client-revisions` | email-templates feedback-translator sow-clauses | `business.md`: distinguish corrections, rounds and new scope; five letters, cap, approval and change order. Drafts only. |
| `webmotion:creative-brief` | clarifying-questions vague-translator worked-example | `business.md`: 11-field intake, bounded tone choices, one message, unresolved metric stays pending. Hand off to pricing, revision terms and delivery. |
| `webmotion:motion-pricing` | quote-template rate-card worked-example | `business.md`: private costs vs client lines, day-rate floor, rush, usage, deposit credit and margin checks. Historical figures are not live rates. |
| `webmotion:video-delivery-specs` | platform-specs qc-checklist repurposing-matrix safe-areas | `delivery.md`: master, reframes, placement margins, caption carriage, naming and handover. Confirm current distributor specs; a passing file probe is not broadcast QC. |
| `webmotion:60fps-animation` | patterns-and-profiling | `dom-motion.md`: profile layout/paint, batch FLIP reads, protect type and restore layer hints on interruption. Measure on device. |
| `webmotion:accessible-animation` | patterns | `dom-motion.md`: live OS preference changes, stop/restart ownership, manual pause, preserved state and focus. Check keyboard and actual assistive tech. |
| `webmotion:ascii-animation` | rendering | `vector-and-text.md` + `ascii-animation/scripts/img-to-ascii.mjs`: still, video and 3D guidance; CLI is still-only. FFmpeg replaces Sharp; 120 columns, half-height cells, luminance, inversion and custom ramps. One bounded PNG/JPEG/WebP basename, no links. |
| `webmotion:glassmorphism` | glass-recipes | `design.md`: glass, refraction, grain, fallback, contrast and separate CSS/SMIL clocks. Check backdrop support and reduced transparency. |
| `webmotion:gsap-web` | scrolltrigger-cookbook scrolltrigger-lenis | `dom-motion.md`: one Lenis/ScrollTrigger clock, pin/refresh, legacy scroller proxy, SplitText cleanup. Two host-dependent examples below. |
| `webmotion:lottie-animation` | integration-and-export | `vector-and-text.md`: export limits, load before scrub, clamp last frame, themes, segments and teardown. Check real players and version-specific mobile output. |
| `webmotion:micro-interaction` | css-recipes framer-motion-recipes | `dom-motion.md`: press, focus, progress, shared motion, keyboard reorder and cancellation. State cannot depend on an animation finishing. |
| `webmotion:page-transition-animation` | full-examples | `dom-motion.md`: distinguish committed route changes, snapshot transitions and interruptible exits. Replaces private FrozenRouter assumptions with supported adapters or normal navigation. Verify in the app. |
| `webmotion:svg-animation` | svg-techniques | `vector-and-text.md`: measure strokes, reverse, morph, path travel and fallback. Handle zero length; verify actual renderer/plugin. |
| `webmotion:particle-system` | particle-recipes | `webgl.md` + `particle-system/{references/particle-recipes.md,examples/particles.mjs}`: seeded fixed steps, grid/curl/trails, button burst and single-cloud snow. Measure GPU cost separately. |
| `webmotion:shader-glsl` | glsl-cookbook | `webgl.md` + `shader-glsl/references/glsl-cookbook.md`: palette, noise, fbm, warp, SDF, three transitions, texture ownership and diagnostics. Test actual precision, maps and output color space. |
| `webmotion:threejs-animation` | r3f-and-perf resource-disposal | `webgl.md`: delta mixer, instances, scroll camera, DPR, effects, shared resource ownership and repeat-mount checks. The `useFrame` pointer example ran in offline Chrome with React Three Fiber 9.8.1 and Three.js r180 at widths 320 and 900. After reversal, the marker moved about 69 px left and 46 px down from center. Enabling reduced motion returned it to center at both widths. |

## Tool and asset exceptions

- **GSAP:** `gsap-web/examples/standalone-template.html` needs local `gsap.min.js` instead of a CDN. `hero-timeline.js` becomes `examples/hero.mjs` in that kit: scoped `playHeroIntro`, cancellable result, fonts and re-splitting, static/reduced fallback, not the original import path. Separate coordinator smoke evidence: offline Chrome with GSAP/SplitText 3.13.0, 320↔1280 reflow, restored heading, reduction initially and mid-flight, cancellation, 44 px button, Tab and overflow controls. This does not exercise app-specific scrolling or router lifetimes.

## Review of outstanding 0.28.0 cases

Use the [browser case index](webmotion-boundaries.md) to reproduce the local checks and see what each cannot establish. No passing document comparison can override a held sibling. In particular a software shader can link correctly and output black; a benchmark that insists black proves compilation failure cannot be satisfied reliably. Test the compiler and link log, then use the frame controls. Keep that historical assertion and its grade unchanged unless its input changes.

## Release probes for 0.29.0

- `tests/webmotion-boundaries.test.js` ran in offline Chrome at 320 and 1280 CSS px, height 540. The seeded grid returned 397,551 and 113,459 links respectively. The check rejects a duplicated edge even when the total is right. A discarded fragment followed two different clear colours; an opaque black fragment stayed black. Injecting an extra backdrop filter invalidated the comparison. The keyboard and pointer cases verify that attaching the example does not rotate away a quote already being read.
- Inspection covered the two widths at default zoom, including solid and transparent navigation, reduced motion and focus. This is not a measurement of other browsers, physical devices, zoom levels or graphics hardware. No native authoring application or remote generation service was used for these checks.

## Release probes for 0.28.0

- `tests/web-evidence.test.js` checks caption distortion, events, transitions, contrast and a visible, stationary test panel. The benchmark measures frame intervals, not GPU duration.
- `tests/gpu-evidence.test.js` compares equivalent link sets, accounting for warmup. In one Chrome fixture the directed search exceeded 16.7 ms in zero of 20 samples at 300 particles and all 20 at 2,000. This is not a universal threshold. Identical black pixels occurred for a compile failure, link failure and a successful draw. Diagnostics distinguished all three. Neither result justifies an absolute rule or changing an old grade.

## Recheck

From the plugin root run `python3 -IB -m unittest discover -s runtime -p test_source_workflows.py -v`. Use a private writable temporary directory (`TMPDIR`) outside a read-only install. For browser checks supply `MEGAPACK_TEST_PLAYWRIGHT` pointing at a trusted absolute local Playwright package **for that run only**. No package fetch. Skips mean unverified.

- The index check binds the three pins, 17 primary exact reads, 31 reference keys and shared tool paths. `test_reference_delivery.py` checks the comparison inputs and topic bodies. No live original is required.
- Synthetic probes cover an ordered contact sheet → ASCII and overwrite refusal, plus real WebGL compile/link and red/blue endpoint/replay pixels for three transitions. Patterned textures also check spatial behavior at 25%, 50% and 75%, rejecting a hard cut for each effect. These probes do not certify a production GPU.
- `test_business_recipes.py`, `test_web_recipes.py` and Node `tests/{hero,particles,ascii-native}.test.js` exercise forms, calculations, recipes and fixtures. In particular, the web Lottie test checks the loaded frame count and clamping at both ends. These checks do not attest to installed bindings, authorization, original execution, live provider behavior or clearance of historical holds.
