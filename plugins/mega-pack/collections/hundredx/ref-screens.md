<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Screen runs and phone-first web

## Screen runs and phone-first web

Read this before the first screen of a phone, touch or game target. Use this list to prevent defects, then inspect real screen captures; the bundled checker cannot judge visual quality.

### Layout

1. Viewport meta on every page: `<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">`. Never `user-scalable=no`.
2. Full-height screens use `100dvh` with a `100vh` fallback. Plain `100vh` hides content behind phone browser bars.
3. Fixed bars pad with `env(safe-area-inset-top)`, `-right`, `-bottom` and `-left`, so notches never cover controls.
4. Size in `rem`, `%`, `fr` and `clamp()`; use `px` for hairlines and borders only. Fluid type: `font-size: clamp(1rem, 0.9rem + 1vw, 1.25rem)`.
5. Design portrait and landscape. If one is unsupported, show a designed rotate screen, never a broken layout.

### Touch

6. Tap targets at least 44 by 44 CSS px, 8px apart; padding may extend a smaller visible shape's hit area.
7. Body text and inputs at 16px or more on phones. Nothing under 12px.
8. Use pointer events, not mouse and touch pairs. `touch-action: manipulation` on buttons; `touch-action: none` on game canvases.
9. Nothing important lives behind hover. Give every hover state a press equivalent.
10. Games and full-screen tools set `overscroll-behavior: contain`.

### Canvas and pixels

11. Size the backing store, not only the CSS box: `canvas.width = Math.round(cssWidth * dpr)` with `dpr = Math.min(devicePixelRatio, 3)`, then `ctx.scale(dpr, dpr)`.
12. Use `ResizeObserver` on the canvas parent; re-layout on rotation and resize, without reload.
13. Pixel art: `image-rendering: pixelated`, at integer scales only.

### Behavior

14. One `requestAnimationFrame` loop. Animate `transform` and `opacity`. Cap particles and work per frame.
15. Save on `visibilitychange` and `pagehide`, not only on a timer. Keep a version key and migrate on load. Catch quota errors.
16. Honor `prefers-reduced-motion` by shortening or removing large motion.
17. Installable when the brief asks: a manifest, `theme-color`, 192 and 512 icons, and an `apple-touch-icon`.

### Labels and matrices

Label each capture by stage (`core`, `build`, `pass-1`, `pass-2`, `pass-3`, `must-not-break`, `final`) in its own fresh private output folder. A label is evidence metadata, not a separate folder or an automatic journal entry. Record your judgment and counts in the build record after reviewing every image.

`--matrix phone` covers 320x568, 360x640, 390x844, 430x932 and landscape 844x390 and 640x360. Use `standard` (six sizes) during polish. `all` includes a 280 px folded phone, two tablets and six desktops up to 3440x1440: 15 viewports. `all-rotate` adds one resize from 390x844 to 844x390 without reloading. Phone and tablet sizes emulate touch, not actual devices. Use `mockup` for 390x844@3 and 1440x900@1. Preview with `python3 -IB "$HX/100x.py" shots --plan --matrix all-rotate --resize-test`, where `$HX` is the trusted absolute bundled `toolkit/hundredx` path.

### Reaching states

Use a reviewed, self-contained local HTML fixture with synthetic data. Inspect the HTML, scripts, dependencies and inputs before setting trust for this command only. Offline Chromium is not a sandbox. Do not use live apps, browser profiles, sign-ins, URLs or consequential actions. Set `$PLAYWRIGHT` to a trusted absolute Playwright or playwright-core package directory. First try `--matrix pilot` (one 390x844@3 viewport) without `--resize-test`; use `all-rotate` at must-not-break and final review.

For the **100x shots** shop check, use `--steps steps.json` with a JSON array. Verify the button’s unique ID **and** rendered label. For `<button type="button" id="upgrade">Upgrade</button>` with a mounted, initially hidden sheet, use this replay:

```json
[["hidden","shop"],["click","text=Upgrade","upgrade"],["wait",400],["visible","shop"],["shot","open"],["press","Escape"],["hidden","shop"]]
```

Pilot at 390x844@3 before running `--label must-not-break --matrix all-rotate --resize-test` (commands below). The third click field pins the ID; `text=Upgrade` checks its normalized, case-sensitive label, not a selector. Do not substitute a different control. Each target gets up to 10 seconds to attach on each viewport. Missing targets and label mismatches are broken `stepFailed` findings. Save both `matrix.json` and `matrix.md`: they map each state to its ordered steps so a judge can replay it. Review before sharing; the label is recorded too.

The plan clicks Upgrade, waits 400 ms, verifies and captures the open sheet, presses Escape and verifies the closed state before the final shot. Substitute your verified IDs. A plain `["click","upgrade"]` is still supported for ID-only checks. For a sheet removed on close replace both `hidden` assertions with `collapsed` on the trigger if it exposes `aria-expanded`; otherwise use the approved live driver. Use 1–16 steps. To catch a canvas clipped by its container, add `["fits","board"]` to the trailing assertions for the visible, untransformed HTML element `id="board"`. This checks geometry without scrolling, not painted content or hit testing. Targets must attach within 10 s per step per viewport, within a 60 s replay budget per viewport; visibility and ARIA assertions then check immediately. A missing ID fails even `hidden`. `click` requires an enabled button with explicit type button. Use `visible`, `hidden`, `expanded` or `collapsed` before each named `shot` and at the end. Only Escape, bounded waits (1–2500 ms, 5 s total) and up to four unique lowercase shot labels; no arbitrary expressions, typing or selectors. Rotation rechecks only final assertions without replaying clicks. For Tab, screen readers and animation timing run separate manual checks. Verify a modal contains focus, returns it on close and has no overlapping controls. Avoid an endless moving transform on a clickable target.

**Test both rotations separately.** That plan rotates the closed page. `shot` saves a checkpoint, not the state to restore on rotation. To rotate with the sheet still open, use this second `steps.json` in a different folder. End on the assertion, **not** the shot:

```json
[["hidden","shop"],["click","text=Upgrade","upgrade"],["wait",400],["visible","shop"]]
```

**If Escape unmounts the sheet**, `hidden` on the absent element fails. When the persistent Upgrade button accurately exposes `aria-expanded`, this alternative checks its collapsed state, clicks the same control as the old `text=Upgrade` step, waits, captures the open sheet and closes it:

```json
[["collapsed","upgrade"],["click","upgrade"],["wait",400],["expanded","upgrade"],["visible","shop"],["shot","open"],["press","Escape"],["collapsed","upgrade"]]
```

That Escape plan rotates the **closed** page. For an unmounted sheet, also run this **open** rotation in a separate folder. Start with the mounted trigger, not `hidden` on the absent sheet. After resize the replay must recheck both `expanded` and `visible` without clicking again:

```json
[["collapsed","upgrade"],["click","upgrade"],["wait",400],["expanded","upgrade"],["visible","shop"]]
```

Require both open and closed rotation checks for the actual lifecycle. Check the image and keyboard focus as well: a collapsed attribute alone cannot prove the sheet disappeared. Without a reliable persistent state indicator, use the authorized host test and report that this offline check is insufficient.

For each applicable plan, pilot from one reviewed private folder, inspect the screenshots, then repeat with **the same** page and steps in a fresh folder. `--plan` previews viewport sizes only; it cannot validate `--steps` or prove an interaction. Keep the page, steps and any seed file with that run’s evidence.

```sh
MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots page.html --matrix pilot --label shop-pilot --steps steps.json --playwright "$PLAYWRIGHT"
# In the fresh full-matrix folder, only after that pilot succeeds:
MEGAPACK_TRUST_PAGE=1 python3 -IB "$HX/100x.py" shots page.html --matrix all-rotate --resize-test --label must-not-break --steps steps.json --playwright "$PLAYWRIGHT"
```

For either Escape plan, look for `shot-390x844-open.png` with the sheet open and `shot-390x844.png` with it closed. Compare `shot-rotated.png` with `shot-844x390.png` in **each** full run: closed after Escape, open for the plan ending at `visible`. Check focus return after Escape and that the sheet controls remain reachable in landscape. Both Escape plans have a named checkpoint and produce `matrix.json` and `matrix.md`; neither open-only plan does. In every full run verify `stepsSha256` against the saved input and `recheckedOnly: true` on the rotated receipt in `shots.json`.

For example, `stepFailed at 390x844: Step 2: missing target.` means the click could not find the button. Log that viewport and step as broken, check the fixture and ID, and retry the pilot in a fresh folder. A generic incomplete replay is not proof the selector was wrong. Do not remove an assertion to get an image.

### Late game and awkward data

For `localStorage` add `--seed seed.json` alongside `--steps`. Supply data, never a script: e.g. `[["coins","1e45"],["owned","999"]]` for a fixture reading those keys as strings. Adapt to the fixture's actual schema. Use 1–32 unique key/string pairs, max 64 KiB, with simple keys starting with a letter. A fresh isolated page gets the values before its first script on every viewport; rotation preserves page state. Assert a visible state unique to the seed, then deliberately change the fixture value and require the same assertion to fail before accepting your result. Keep a separate run per extreme: empty account, late save, long unbroken name, huge list, completed achievements. Check each sheet and dialog at 280 px first. Only synthetic data: values may appear on screen.

### Reading the result

- `shots.json` records the source and step hashes in replay mode, a seed hash when used, and the PNG paths and dimensions. Keep inputs for replay. With named shots, `matrix.json` and `matrix.md` record the ordered steps and which images to replay. Inspect the plan before sharing; it can contain IDs and checked labels, not typed data. A missing target or failed assertion is a broken finding (`stepFailed`, exit 1); it invalidates the run, so no earlier checkpoints are published. Report the failure, fix and rerun. Exit 2 preserves overflow evidence. Exit 0 still requires visual review. No automatic contact sheet or element counts. Inspect **every** image, including the narrowest phone, rotation and widest desktop. Compare the initial, open and closed states using named checkpoints or separate runs. Record how many states and controls you inspected.
- Broken: overflow, clipped or spilling text, stretched or blurry canvas, broken image, script error, failed step or blank page. Fix and retest. A module missing a resource needs a reviewed self-contained build, not a bypass of the offline guard.
- Weak: tap target below 44 px, text below 12 px on a phone, overlap or missing viewport meta. Fix or justify individually. Note safe-area use. Test normal motion, alternate themes, forced colors, physical rotation and browser zoom separately; none is proved by this reduced-motion matrix.
