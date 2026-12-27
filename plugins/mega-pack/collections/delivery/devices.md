# iOS checks on a simulator or device

These sections need a Mac with Xcode. Without it, work from supplied screenshots, recordings and code, and mark every live check as not run. Use a test account and a build that cannot reach production. Never replace or delete an installed App Store or TestFlight copy; give the test build its own bundle identifier. A simulator does not prove camera, push, payments, performance or touch feel.

## Test an iOS app on a simulator or device

Name the chosen target (device or simulator name), iOS version and build in the answer, not as later notes. If none is picked yet, pick one now and name it. Before anything else, check the tools exist: `xcodebuild -version` and `xcrun --version`, with a Swift toolchain of at least 5.9. If they are missing, mark every live check as not run.

Read the app source for observable state classes and the fields to expose, and check each field: file scope, writable variable, explicit type, JSON-native types and unique keys. Stop before wiring in a bridge if the project uses `ObservableObject` or an `.xcodeproj`/`.xcworkspace` setup the bridge cannot handle, and never replace an installed App Store or TestFlight build. Before adding a test-bridge package to `Package.swift`, ask the user. Generate the bridge code with its regenerator, and let the user choose whether it is committed or git-ignored. Wire the bridge into the `@main` app's entry point under `#if DEBUG` only. Reconnect to the bridge with its boot token; tokens are one-use, so fetch a fresh one when one is spent, and a saved session can warm-start the next run.

Grant each session only the tier the task needs (observe, interact, mutate or restore), mint access tokens only as needed, and log every mutating request. Handle each failure by its cause: a refused connection, 403 or 409, 503 or 504, several devices, an unavailable boot token, a relaunch, or 429 or 413 limits.

1. **Choose the target.** Run `xcrun simctl list devices available` for simulators and `xcrun devicectl list devices` for phones. If several fit, name the one you picked. Pin the target by UDID when several devices are connected, and report multiple devices as a blocker. If an App Store or TestFlight build is already on the phone, leave it installed and never replace it: run the test build under its own bundle identifier, or ask first. Record model, iOS version, build and commit. Build and install to the chosen device with `xcodebuild` (by UDID), then launch it with `devicectl`.
2. **Prefer the project's UI tests.** Run them with `xcodebuild test -scheme <Scheme> -destination 'id=<UDID>' -resultBundlePath <new path>`. Read the result bundle, not only the last lines.
3. **Explore what they miss** with the host's own device tool, if it has one. On a simulator, `xcrun simctl openurl` opens a deep link, `xcrun simctl io <UDID> screenshot <file>` captures the screen, and `xcrun simctl ui <UDID> appearance dark` and `content_size` change appearance and text size. `simctl` cannot tap; without a device tool or a UI test, taps are not covered.
4. **For every screen in scope:** act once, look at the result, then compare it with the stored data. A lost reply is not a failed tap. Look before repeating. Each loop: screenshot, read the elements and state, act, screenshot again, and record the finding. Drive taps, swipes, typing, state writes and restores through the test bridge's interface. In a demo, act only through visible taps, swipes and typing, never state writes, and capture about four frames per second.
5. **Try what phones do:** leave the app, return, lock, rotate, lose the network halfway during a save, refuse a permission, follow a deep link while signed out, get a call, and quit during a save.

Custom drag views may ignore synthetic touches even when the tool reports success. Confirm that the content moved. If it did not, list the gesture as untested, not broken. On iOS 26, SwiftUI drag gestures often ignore synthetic touches, and the accessibility tree can come back empty; cover those flows on a phone or with UI tests, and say so. A refused connection, a blank screenshot or more than one connected device is a blocker to report, not a pass: name the target device, and check the app is in the expected state before a screenshot is judged. Swipes only scroll `UIScrollView`s, and iPad Stage Manager is unverified: treat those as untested and locate by coordinate. Hold the device session lock around each action, so two runs never drive one device, and release it afterwards.

Report target, coverage, reproduction steps, expected and actual results, and evidence for each finding. State which results came from invented data and which from a real service. Before any Release build, remove the bridge wiring with the debug-code removal steps below.

Name the chosen target (simulator or device), the iOS version and the build number before running.

## Fix an iOS bug from a captured failing state

Do not edit Swift until you can make the bug happen on demand.

If an iOS QA finding exists, use its bug description, screenshot and suspect accessibility node as the starting input.

1. **Capture it.** Write the starting data, account state, device, iOS version and shortest steps in the answer itself, using the details given and marking each missing one as an open question. Reach the bug state with taps, swipes, typing or state writes. Save a snapshot of the app state that reproduces it, and a screenshot as before-evidence, before editing any Swift. Write a one-line bug description with the expected behaviour. Then turn it into a failing test at the lowest level that shows it: the model for wrong state, a UI test for wrong navigation or focus.
2. **Trace back** from the wrong pixel: view, the state it reads, who last wrote that state, and on which actor. Check for a stale task finishing late, a view recreated with fresh state, an identifier that changes between updates, and work outside the main actor. Name one observation that separates a stale task from a view identity change, such as whether the old task's result arrives after the view was recreated. If two causes fit, find an observation that separates them. If none does, ask the user which to fix. Do not fix both.
3. **Make the smallest change**, then rebuild and install with `xcodebuild` for the same device target and reconnect the state bridge.
4. **Verify from the captured start,** not from wherever the app happens to be. Restore the pre-bug snapshot to reach it again. Run the new test, the original steps, the next screen, and leaving and returning. Compare before and after screenshots, and keep the post-fix screenshot as regression evidence. After native UI edits, run the pack's required pixel audit or inspect manually and report the gap. Run the project's test command from its CLAUDE.md; if none is recorded, ask for it and record it there. If a restore is refused for a schema mismatch (409), regenerate the accessors and take a new snapshot.
5. **Stop after three failed attempts.** Undo only your own edits, keep the failing test out of the main suite or marked as expected to fail, and report the best remaining theory with what would test it.

If it happens only on a phone, say so and keep the device steps with the test. A simulator pass does not close a device bug. Once the fix is verified, keep the failing test in the main suite as the regression test, with the captured start state saved beside it as a fixture. The device regression test loads and restores that snapshot, and is skipped when no device is connected. If the device disconnects mid-fix, reconnect and resume from verification. Commit only with permission, and then include the snapshot fixture and test with the fix.

## Review iOS design on the running app

Review only. Run the start-up check before any screen, and honour session and degraded-mode defaults. Connect to the running app bridge, or start it through the iOS QA steps, with observe-only access so the review cannot change state. Look at real screens, not the code's intentions. Ask for the screen list, or build one from navigation or the accessibility tree, and say which states you could not reach. Capture a screenshot and element tree for each screen. For each screen, record touch target size, contrast ratio and text scaling as checked values or as not checked. Also mark dark mode, VoiceOver and motion as checked or not checked for each screen.

Look at each screen in light and dark, at default and largest accessibility text size, and on the smallest supported phone. Then check:

- **Purpose:** is the main action obvious within a few seconds, and is there only one?
- **Type and spacing:** system text styles that scale up to XXL without breaking layout, line height matched to size, and no body text at 12 point or smaller. A repeated 4 or 8 point grid with no magic paddings, and nothing under the notch or home indicator.
- **Touch:** targets at least 44 × 44 points, with room between them, and no tappable text under 24 points. Destructive actions are distinct and can be undone or confirmed.
- **Contrast:** 4.5:1 for normal text and 3:1 for large text, in both appearances. Test the palette for red-green colour blindness, the most common kind.
- **States:** loading, empty, error, offline and full each say what to do next.
- **VoiceOver:** every control has a name, role and sensible order. Colour is never the only signal.
- **Motion:** short, explains a change, and respects Reduce Motion. At most two animations at once, with feedback at 200 to 300 ms, and spring damping that suits serious flows.
- **Generic look:** no stock layouts, leftover placeholder text, imported Android patterns or AI-looking gradients.
- **Platform habits:** back swipe, sheets, menus, keyboard type and pull to refresh behave as iPhone users expect. A custom control must earn its place.
- **Density:** content fits without horizontal scroll, long screens have section anchors, and lists use real iOS patterns such as swipe to delete.

Measure where you can and label the rest as judgement. For each issue give screen, state, evidence, effect and smallest change. Lead with the three that matter most. Write any requested report as markdown with inline screenshots, per-screen scores and the biggest-leverage fix per dimension, saved outside the repo under the project's state path. If asked for scores, rate each screen from 0 to 10 per dimension and state what would raise each one to 10; ask the user about any score under 7 rather than changing anything. Do not redesign or edit during the review; matters of taste go to the user as a choice. If a capability is refused (403), a screenshot is blank, or the screen count differs from the list, stop and ask the user rather than guessing.

Check touch targets (at least 44 by 44 points), text contrast and text scaling with Dynamic Type on the screens visible in the review.

## Remove debug-only code from an iOS release

Use this to take out a test bridge, debug menu or inspection server, or to prove one never ships.

1. **List what exists:** the package, its target links, imports, start-up calls, `#if DEBUG` blocks, `Info.plist` entries such as local network or loose transport rules, extra entitlements, launch arguments and generated files. Search the source for those imports, `#if DEBUG` blocks, generator header markers and package entries. Show the list and which items are only for debugging. Ask before removing any.
2. **Check it is really debug-only.** A file inside `#if DEBUG` can still link its package into Release. Look at build settings per configuration, and at a custom configuration that also defines `DEBUG`.
3. **Remove from the outside in:** start-up call, imports, target links, package, then generated files: bridge directories, accessor files and generator marker comments on state classes. In `Package.swift`, remove the local package entry and every target dependency on its products. On a device, delete any leftover token file from the temporary directory, on a best-effort basis. Leave nearby app code alone. Require a clean tree first, so the removal is one readable diff.
4. **Prove it on the built product.** Build Release for the device; if it fails on a missing bridge symbol, stop and report: the removal was incomplete. For a Swift package, `swift build -c release` must also succeed. Then search the app binary and its frameworks for the tool's names with `nm -j` and `strings`, search the app source too, and read the built `Info.plist` and entitlements. Search for something you know is present too, so an empty result means absent and not a failed search. Stripped symbols can hide Swift names, which is why both searches are needed.
5. **Run the app's tests** and open the Release build once.

A successful Release build alone does not prove removal. To keep the tool for daily work, leave it in Debug and add step 4 to the release checks. Report what went, what stayed and what was not checked. Do not archive, upload or commit. Every change is a git edit the user can revert: never force-push, amend, or delete the package cache.
