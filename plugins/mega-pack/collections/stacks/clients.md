# Client implementation and render checks

Use the owning guide's required pixel audit after every UI edit batch, or inspect renders manually and report gaps if unavailable. A plan is not render evidence. Include keyboard, motion preference, scale and loading, empty, error and recovery states.

## Resolve web state ownership and stale reads

Put shareable filters in the URL, remote results in a scoped query cache and uncommitted edits in the component. Derive display values rather than synchronizing duplicate state. On a filter change create a new request identity, cancel old I/O where possible and only commit a result if the identity still matches. Render loading for the new query without relabeling stale data. Test A → B with B resolving first and unmount during A.

- React: keep effects for external synchronization, return cleanup and use stable item IDs. Profile commits before memoizing; separate expensive list work from input feedback.
- Vue: map a mockup to props, emitted actions and slots. Use computed values for derivation and scoped watcher cleanup for I/O. In Nuxt ensure server and client data keys agree and request state is not shared across users.
- Angular: keep derived state in computed signals or an observable projection, switch to the latest read and bind subscription lifetime to the view. Do not cancel durable writes as if they were searches.

Compare initial server markup with the first client render: isolate time, locale, randomness and browser-only APIs. Measure request count, stale updates and interaction latency before and after, not component count alone.

## Separate bundler failure from application failure

Minimize to one import and one render. Fix the lockfile, runtime and case-sensitive path, then compare development server, clean build and served output. Record whether the import resolves to a component, URL or raw source. Check Vite alias and plugin ordering, base URL and emitted asset path. For Next.js identify the server/client boundary and verify the active bundler supports the configured transform; a Webpack-only loader does not prove Turbopack parity.

If a direct URL works but the component import fails, compare the transformed exports before changing rendering code. Verify a nested route after refresh, a cold start, hot updates and a production build. Reject fixes that expose server-only values to the client or simply disable the failing check.

## Make controls and translations operable

Diff translation keys, placeholders, plural branches and fallback behavior against the source locale. Keep variables reorderable and avoid building sentences by concatenation. Test long strings, a missing translation and user names with combining marks. For Yoruba compare equivalent Unicode forms under a documented normalization policy, preserve tone and underdots, and check font fallback, line height and grapheme-safe truncation with a fluent reviewer.

Prefer native controls with persistent labels. Associate help and errors programmatically, announce new status without repeatedly interrupting typing and move focus to an error summary when submission fails. Verify keyboard order, visible focus under sticky elements, non-color cues, contrast, reflow at zoom and screen-reader output. A screenshot cannot verify announcement order. Report the tested input method and locale plus any missing human review.

## Protect native lifecycle and persistence

Give each draft a durable ID and monotonically increasing revision. Separate view state from a repository that serializes writes and atomically replaces complete snapshots. In SwiftUI bind UI mutations to the main actor, isolate file access and recheck the revision after every suspension: actor reentrancy permits newer work to finish first. Confirm actual compiler isolation settings; async alone does not guarantee background execution. Persist incrementally rather than relying on a final background callback.

In Flutter cancel subscriptions and controllers on disposal, check mount and request identity after awaits and keep expensive work out of build. In React Native separate JS-thread stalls from native animation and recycle rows by stable IDs. Simulate offline edits, background, forced termination, corrupt snapshot and two saves finishing backwards. Never silently replace a newer local draft. Check large text, safe areas, contrast with transparency reduced and recognizable icon silhouettes at installed sizes; inspect real device output when available.

For app icons, take the glyph from SF Symbols or an Iconify set and render it at the sizes the asset catalog needs (1x, 2x and 3x). Match the dimensions and colour of the existing icons in the project, write the result into the asset catalog as an image set, and confirm the project still builds. Do not drop loose PNGs into the bundle. Preview the glyph at installed sizes before accepting it.

For Liquid Glass surfaces, apply the system glass effect to navigation and control layers only. Group nearby glass elements in one container so they blend and morph together, and use the platform's glass button styles rather than hand-drawn translucency. Let scroll edge effects handle content that passes under bars. In widgets, support accented rendering so the glass tints correctly. Avoid glass on content and stacked glass on glass, and check each screen with reduce transparency turned on.

## Keep simulation independent of rendering

Identify the authoritative clock and unit. Run physics-dependent movement at fixed ticks, presentation interpolation at draw time and elapsed-time logic against the intended scaled or monotonic clock. Apply delta once. Give one node ownership of round state and emit changes to labels; do not count rendered frames as seconds. Disconnect scene-local listeners on exit and avoid mutating a shared resource for per-instance state.

Replay a scripted input trace at two render rates with the same simulation step. Compare positions and remaining time at the same elapsed instant, then pause, resume and reload. A timer firing twice after reload suggests duplicate connections rather than drift. Verify pause semantics before choosing whether background time counts.
