<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Screen runs and phone-first web

## Screen runs and phone-first web

Read this before the first screen of a phone, touch or game target. `100x shots` finds these defects after the fact; this list prevents them.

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

### Sizes to check

`100x shots --matrix phone` runs 320x568, 360x640, 390x844, 430x932 and the landscape sizes 844x390 and 640x360. `--matrix all` adds a 280 px folded phone, two tablet sizes and six desktop sizes up to 3440x1440. `all-rotate` is `all` plus a rotate test with no reload. The must-not-break `screen-sizes` kind runs `all-rotate`.

### Labels

Use the stage as the label: `core`, `build`, `pass-1`, `pass-2`, `pass-3`, `must-not-break`, `final`. `100x finish` reads the best label in that order and reports its counts.

### Matrices

- `standard`: phone, small phone, phone landscape, tablet, desktop, desktop HD. Polish passes and quick checks.
- `phone`: 320x568 up to 430x932, both landscape sizes. Touch-first apps.
- `tablet`, `desktop`: the named group, for focused checks.
- `all`: 15 viewports from 280x653 to a 3440x1440 ultrawide. The review and `final`.
- `all-rotate`: `all` plus a rotate test with no reload.

Pass your own list with `--viewports 390x844@3,844x390@3`. Touch emulation switches on when the short side is 820 px or less.

### Reaching states

A page that looks right only on its first screen is untested. Reach each state with `--steps` (JSON array or file):

```
100x shots http://localhost:5173 --label must-not-break --matrix all-rotate --resize-test \
  --steps '[{"waitFor":"#game"},{"shot":"idle"},{"click":"text=Upgrade"},{"wait":400},{"shot":"shop"},{"press":"Escape"},{"shot":"after-close"}]'
```

- Actions: `goto click tap dblclick hover fill press type wait waitFor scroll eval viewport shot`.
- A failing step is a broken finding named `stepFailed`. Each step waits 10 s for its target in every viewport; try new steps on one viewport first with `--viewports 390x844@3`.
- The run saves each state's path (steps with typed values left out, init script name and hash, `--wait`) in `matrix.json` and `matrix.md`, so a judge can replay it.
- Two states with one name get a number: `initial` and `initial-2`.
- Before each check and shot, the run waits up to 2.5 s for finite CSS animations to end; endless loops are ignored.
- With a modal open (`aria-modal="true"` or `<dialog open>`), the overlap check compares only controls inside it.
- Never give a clickable control an endless `transform` animation (a click times out at 10 s). Pulse with `box-shadow` or `opacity`.
- A viewport that cannot be captured is one broken finding, `viewportFailed`. Other viewports still report.

### Late game and awkward data

- `--init-script` runs before load. Seed `localStorage` with a late-game save, an empty account, a very long name or a huge list. Start from `seed-localstorage.js` (must-not-break check). Run once per extreme, with its own label.
- Make the seed hit every number the page can show at its longest: coins at 1e45, every row owned in the hundreds, the largest stack of the permanent currency, most achievements done.
- Open every sheet and dialog with `--steps`. Look at the narrowest viewport (280 px) first.

### Reading the result

- Broken is a real defect: overflow, clipped text, text sticking out of its chip or button (`spill`), a stretched or blurry canvas, a broken image, a console error, a failed step, a blank page. Fix all of them.
- Weak is a guideline miss: tap target under 44 px, text under 12 px on a phone, overlap, no viewport meta. Fix each, or write one line saying why it stays.
- Info is context, such as safe-area use.
- Counts need totals. `matrix.md` states elements looked at; zero over very few means the check saw little.
- Open `contact-sheet.png` (every shot with its counts), then single screenshots of the smallest phone, the landscape phone and the widest desktop. Mechanical checks miss a layout that is intact but plainly wrong.
- A folder opened from disk blocks scripts, fonts and data, so a module-built page shows blank; `shots` says so. Shoot the dev server or serve the folder.
- Alternate looks (dark theme, high contrast) are not in the matrix; switch each on with a step and look once.

### Speed

Six sizes with a few states take under a minute. Use `--matrix standard` in polish passes, and `all` or `all-rotate` once at the must-not-break stage. Start the dev server once per stage and stop it at the end.
