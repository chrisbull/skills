---
name: pixel-audit
description: Use for every HTML, CSS or React frontend change, even tiny fixes to existing pages, templates, styles, states, hooks, JSX/TSX or React JS/TS. Also use for new or changed UI components in any framework, pixel-level audits, visual regressions and requested UI matches or measured design specs from screenshots, live sites or recordings. No explicit audit request needed.
---

# Pixel audit

Check what actually renders after each batch of frontend edits, not on every save. Cover the affected pages, components and states even if the change is only to markup, a shared style, copy, state logic or a hook. Trace shared changes to their consumers. If you edit again after the audit, recheck the affected renders before sign-off.

## When the reference is the task

Only for a requested UI match or measured design spec from a screenshot, live site or recording, read [Reference matching](references/matching.md). Do not run that workflow for routine render checks, a style critique, a media edit or an incidental attachment. Preserve approved identity and exact content; no unsolicited restyling. The scope, report-only and evidence rules below still apply. Never turn an audit into permission to generate files.

## Set up a reproducible comparison

- Follow the repo's instructions. Use local previews and synthetic data, no production actions, credentials or uploads. If file writes are forbidden, keep captures and measurements in memory; never save them to disk.
- **Report only:** Inspect the existing render with transient browser probes. Don't write to the repo, add examples or tests, update baselines or run commands that mutate the checkout (including via caches or generated files). Recommend checks instead of installing them. If a read-only preview isn't available, report the limitation.
- **Implementation only:** Use the repo's fixtures and test runner. Keep permitted disk captures in a fresh, ignored job directory.
- List the components, sizes, variants and supported states in scope. For a full catalog audit reconcile the list against the catalog, not just the pages that rendered. Choose a reference: approved design, tokens, or a matching sibling. Record which; without a reference, test invariants rather than claiming a pixel match.
- **Implementation only, Darkmatter UI source repo:** Include new examples in the catalog and its pixel tests. Run `pnpm test:pixels` from the root. For permitted disk captures use `PIXEL_SHOTS="/absolute/path/to/ignored/job-directory" pnpm test:pixels`, substituting the real path. Verify the cases actually exercised. In consuming apps test the composed screen with the app's own tools.
- Wait for fonts, assets and rendering to settle. Fix data, time, viewport and device scale for comparisons. Capture motion endpoints deterministically, but exercise transitions separately to catch jumps.

## Exercise the component

1. Render it alone and in its real container, at desktop and narrow widths (include 320 CSS px) and around breakpoints. Try empty, typical, long localized and unbroken text. Check wrapping, intentional ellipsis, access to the full value and unintended scroll.
2. Use pointer and keyboard. Inspect default, hover, pressed, focus-visible, selected, disabled, loading, empty, error and open states where applicable. Check the spinner doesn't displace content. Verify hit targets, Tab order, arrow navigation, Escape and focus return.
3. Open overlays near viewport edges. Nest controls in constrained, scrolling parents and repeat after scrolling. Inspect portal content separately and in the full viewport: check anchoring, stacking, theme inheritance, focus containment where required and clipping through **every** ancestor. Reach the last action by keyboard.
4. Check light, dark, live system changes and forced colors/high contrast. Measure foreground contrast against the composited background, including hover and focus. Use the project's accessibility targets; by default check 4.5:1 for normal text and 3:1 for large text and essential UI indicators. Verify state cues survive without color.
5. Compare supported browsers (Chromium, Firefox and WebKit for web) and real browser zoom at 100%, 125%, 150% and 200%. Recheck reflow, native controls and overlays. Label simulations: changing viewport, CSS zoom or device scale alone isn't browser zoom. On native platforms use supported devices and display/text scaling.

## Measure the inside, not just the box

Open **each** in-scope capture individually at native resolution and magnify suspect edges without smoothing. Contact sheets are indexes, not evidence of inspection. Compare the full context and a crop with space for shadows and focus rings.

- Measure bounds, padding on all sides, sibling gaps, baselines, center offsets, borders, radii and hit areas. Compare with the reference and across states. Check overflow and overlap, including descendants hidden by clipping or covered by siblings.
- Measure visible ink as well as layout boxes. Count clear pixels from the last painted glyph to the first icon stroke and from the icon to the inner border; compare top/bottom clearance and optical centers. Divide by the measured screenshot-pixels-per-layout-unit ratio. A centered SVG box can contain off-center artwork. Check strokes, descenders, fallback glyphs, native arrows, checkmarks and carets. Don't infer native popup appearance from a closed control.

## Make failures repeatable

For implementation work, add each new component and regression to the repo's normal automated checks. Assert the intended state rendered and test specific invariants such as icon clearance, visible focus or reachable nested actions. Use stable visual diffs for paint that geometry misses. Justify tolerances from the reference and rendering variance; never auto-approve or overwrite baselines to make a failure pass.

Use a negative control: in an isolated local render temporarily shift an icon into the text or clip a focused child. Confirm **the same check** fails for that reason, remove the perturbation and rerun. In report-only mode use only an in-memory probe and report any blind spots. In implementation mode strengthen checks that miss the defect, fix the shared cause where authorized, retest affected consumers and inspect the fresh captures.

Report **pass, fail or incomplete** with cases inspected versus expected, browser/device, width, zoom, theme, state, measured versus expected values, reproduction steps and local evidence. Separate automated results from individual visual inspection. Include the negative-control result, fixes and outstanding gaps. Name anything skipped, simulated, unavailable or not applicable and why; don't turn partial coverage into a full pass.
