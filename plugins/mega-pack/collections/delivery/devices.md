# iOS checks on a simulator or device

These sections need a Mac with Xcode. Without it, work from supplied screenshots, recordings and code, and mark every live check as not run. Use a test account and a build that cannot reach production. Never replace or delete an installed App Store or TestFlight copy; give the test build its own bundle identifier. A simulator does not prove camera, push, payments, performance or touch feel.

## Test an iOS app on a simulator or device

Name the chosen target (device or simulator name), iOS version and build in the answer, not as later notes. If none is picked yet, pick one now and name it. Before anything else, check the tools exist: `xcodebuild -version` and `xcrun --version`, with a Swift toolchain of at least 5.9. If they are missing, mark every live check as not run.

1. **Choose the target.** Run `xcrun simctl list devices available` for simulators and `xcrun devicectl list devices` for phones. If several fit, name the one you picked. If an App Store or TestFlight build is already on the phone, leave it installed and never replace it: run the test build under its own bundle identifier, or ask first. Record model, iOS version, build and commit.
2. **Prefer the project's UI tests.** Run them with `xcodebuild test -scheme <Scheme> -destination 'id=<UDID>' -resultBundlePath <new path>`. Read the result bundle, not only the last lines.
3. **Explore what they miss** with the host's own device tool, if it has one. On a simulator, `xcrun simctl openurl` opens a deep link, `xcrun simctl io <UDID> screenshot <file>` captures the screen, and `xcrun simctl ui <UDID> appearance dark` and `content_size` change appearance and text size. `simctl` cannot tap; without a device tool or a UI test, taps are not covered.
4. **For every screen in scope:** act once, look at the result, then compare it with the stored data. A lost reply is not a failed tap. Look before repeating.
5. **Try what phones do:** leave the app, return, lock, rotate, lose the network halfway during a save, refuse a permission, follow a deep link while signed out, get a call, and quit during a save.

Custom drag views may ignore synthetic touches even when the tool reports success. Confirm that the content moved. If it did not, list the gesture as untested, not broken. On iOS 26, SwiftUI drag gestures often ignore synthetic touches, and the accessibility tree can come back empty; cover those flows on a phone or with UI tests, and say so. A refused connection, a blank screenshot or more than one connected device is a blocker to report, not a pass: name the target device, and check the app is in the expected state before a screenshot is judged.

Report target, coverage, reproduction steps, expected and actual results, and evidence for each finding. State which results came from invented data and which from a real service.

## Fix an iOS bug from a captured failing state

Do not edit Swift until you can make the bug happen on demand.

1. **Capture it.** Write the starting data, account state, device, iOS version and shortest steps in the answer itself, using the details given and marking each missing one as an open question. Save a screenshot. Then turn it into a failing test at the lowest level that shows it: the model for wrong state, a UI test for wrong navigation or focus.
2. **Trace back** from the wrong pixel: view, the state it reads, who last wrote that state, and on which actor. Check for a stale task finishing late, a view recreated with fresh state, an identifier that changes between updates, and work outside the main actor. Name one observation that separates a stale task from a view identity change, such as whether the old task's result arrives after the view was recreated. If two causes fit, find an observation that separates them. If none does, ask the user which to fix. Do not fix both.
3. **Make the smallest change** and rebuild for the same target.
4. **Verify from the captured start,** not from wherever the app happens to be. Run the new test, the original steps, the next screen, and leaving and returning. Compare before and after screenshots. After native UI edits, run the pack's required pixel audit or inspect manually and report the gap.
5. **Stop after three failed attempts.** Undo only your own edits, keep the failing test out of the main suite or marked as expected to fail, and report the best remaining theory with what would test it.

If it happens only on a phone, say so and keep the device steps with the test. A simulator pass does not close a device bug. Once the fix is verified, keep the failing test in the main suite as the regression test, with the captured start state saved beside it as a fixture. No commit without permission.

## Review iOS design on the running app

Review only. Look at real screens, not the code's intentions. Ask for the screen list, or build one from navigation and say which states you could not reach. For each screen, record touch target size, contrast ratio and text scaling as checked values or as not checked. Also mark dark mode, VoiceOver and motion as checked or not checked for each screen.

Look at each screen in light and dark, at default and largest accessibility text size, and on the smallest supported phone. Then check:

- **Purpose:** is the main action obvious within a few seconds, and is there only one?
- **Type and spacing:** system text styles that scale, a repeated spacing step, nothing under the notch or home indicator.
- **Touch:** targets at least 44 × 44 points, with room between them. Destructive actions are distinct and can be undone or confirmed.
- **Contrast:** 4.5:1 for normal text and 3:1 for large text, in both appearances. Test the palette for red-green colour blindness, the most common kind.
- **States:** loading, empty, error, offline and full each say what to do next.
- **VoiceOver:** every control has a name, role and sensible order. Colour is never the only signal.
- **Motion:** short, explains a change, and respects Reduce Motion. At most two animations at once, with feedback at 200 to 300 ms.
- **Generic look:** no stock layouts, leftover placeholder text, imported Android patterns or AI-looking gradients.
- **Platform habits:** back swipe, sheets, menus, keyboard type and pull to refresh behave as iPhone users expect. A custom control must earn its place.

Measure where you can and label the rest as judgement. For each issue give screen, state, evidence, effect and smallest change. Lead with the three that matter most. If asked for scores, rate each screen from 0 to 10 per dimension and state what would raise each one to 10; ask the user about any score under 7 rather than changing anything. Do not redesign or edit during the review; matters of taste go to the user as a choice.

## Remove debug-only code from an iOS release

Use this to take out a test bridge, debug menu or inspection server, or to prove one never ships.

1. **List what exists:** the package, its target links, imports, start-up calls, `#if DEBUG` blocks, `Info.plist` entries such as local network or loose transport rules, extra entitlements, launch arguments and generated files. Show the list and which items are only for debugging. Ask before removing any.
2. **Check it is really debug-only.** A file inside `#if DEBUG` can still link its package into Release. Look at build settings per configuration, and at a custom configuration that also defines `DEBUG`.
3. **Remove from the outside in:** start-up call, imports, target links, package, then generated files. Leave nearby app code alone. Require a clean tree first, so the removal is one readable diff.
4. **Prove it on the built product.** Build Release, then search the app binary and its frameworks for the tool's names with `nm` and `strings`, and read the built `Info.plist` and entitlements. Search for something you know is present too, so an empty result means absent and not a failed search. Stripped symbols can hide Swift names, which is why both searches are needed.
5. **Run the app's tests** and open the Release build once.

A successful Release build alone does not prove removal. To keep the tool for daily work, leave it in Debug and add step 4 to the release checks. Report what went, what stayed and what was not checked. Do not archive, upload or commit.
