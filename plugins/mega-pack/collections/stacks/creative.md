# Design, publishing and media production

Use authorized source material and synthetic data. Stop at a draft unless release is separately authorized. For any UI implementation use the owning guide's pixel-audit requirement after each edit batch; never claim an unobserved render.

## Translate brand evidence into useful prose

Identify audience, moment, need and action. Compare approved examples for point of view, sentence length, vocabulary, specificity and how bad news is handled. Separate enduring voice from situational tone. Build a small do/avoid pair: “Export up to ten rows” instead of “Unlock limitless productivity.” Ask for evidence before promising speed or reliability.

Outline a real problem, a supported change, a short worked example, limitations and one next step. Trace each number or quote to approved evidence. Read aloud for rhythm and remove filler, then check whether a new reader can perform the action. Keep a canonical fact sheet so later formats preserve scope, dates and caveats. Flag claims awaiting review rather than inventing testimonials.

## Adapt a campaign without accidental publishing

Define one audience, promise, destination and primary event. Choose a baseline, trial period, denominator and guardrail such as opt-outs. Give each variant a campaign ID and channel tag without personal data. For email lead with the job and include the caveat; for a short post show one outcome and a link; for a thread put constraints before the call to action. Validate character budgets, image descriptions, preview crops, rights and time zones against current channel limits.

Track a unique conversion separately from channel touches. One subscriber clicking two links is not two signups. Specify a deduplication window and attribution rule before comparing rates. Keep a draft ledger with audience, version, approval state and any existing receipt. An uncertain delivery needs reconciliation, not automatic reposting. Return the drafts, calendar and measurement plan without contacting anyone.

## Define a visual system around a real task

Write the decision the interface must support and the most costly mistake. For inventory, put shortage quantity, date and proposed response before decorative trends. State the grain, unit, freshness and filter scope. Show an unknown value differently from zero. Define semantic tokens for surfaces, text, spacing and status, then exercise them in normal, focus, disabled, busy, error and success states. Avoid relying on color alone.

Sketch the narrow layout first. Preserve the primary action and row identity when columns collapse; keep comparison units visible. Specify keyboard sequence, feedback after activation and behavior on undo. Ask a reviewer to identify the next shortage and explain what happens on activation. Record annotations against a revision and viewport. Resolve contradictory notes before treating any preview as approved.

Run a canvas as a review loop: open it, wait for the reviewer's JSON feedback, then end the loop. An Approve verdict gates implementation, and Request changes sends the notes back for another pass. Answer comments in the canvas with a reply and show a typing indicator while working. Use Mermaid diagrams where a flow or state is clearer than a layout.

## Design motion from state transitions

List start, destination, trigger, emphasis and interruption for each transition. Derive a small style vocabulary from authorized examples: contrast, palette, texture, spatial depth and rhythm. Translate adjectives into constraints such as one accent, low parallax and short settling movement. Preserve the user's task rather than copying a reference composition.

For a drawer opening over 200 ms, reverse from the current position and velocity instead of resetting to fully open. Scale remaining duration by remaining distance or use a damped spring. Tie focus and interaction availability to logical state, not an animation-end callback that may never run. Test rapid toggles, resizes, dropped frames and navigation away. With reduced motion remove spatial travel and preserve immediate state cues. Verify no hidden layer intercepts input.

Make drag and swipe decisions from explicit thresholds: combine offset with velocity, never velocity alone, and test on a touch device. Run imperative sequences with useAnimate inside a mounted scope, and let a new call cancel the one in flight. Draw-on and morph need matching path command counts, or the shape snaps.

Wrap every conditional render in AnimatePresence with a key and an exit on its direct child. Use mode wait for page swaps and sync for stacked notices, keep stagger intervals between 0.05 and 0.10 s, and let scroll reveals run once. Give modals a focus trap, Escape to close, scroll lock, role dialog and aria-modal. Pause infinite loops while the page is hidden, and remove every event listener in cleanup.

## Produce a timed demonstration and inspect the export

Write a shot ledger with purpose, licensed asset, duration, narration, caption and transition. At 30 fps a 12-second timeline has 360 frames: use half-open ranges 0–60 for the problem, 60–270 for the action and 270–360 for the visible result. Keep titles readable without sound and show the actual state change. For slides use one claim per scene, clear navigation and a static fallback. For a UI demo mask private data and show failures honestly.

In Remotion derive each scene from frame and composition settings; in Manim budget animations and waits together. In Blender inspect active action, keyframes, constraints, parent transforms and evaluated pose at first, middle and final frames. Compare a rendered sample rather than assuming viewport playback is authoritative. For indexed media verify source timecodes against decoded frames; generated inserts need rights and continuity review.

Preview the vertical crop with caption safe areas, then decode the exported file. Check duration, final frame, audio peaks, lip or beat alignment, subtitle wrapping and color on representative screens. A 29.97/30 mismatch accumulates over long footage; use actual timestamps. Deliver a master and labeled variants with a release checklist, not a live post.

In Remotion drive every animation from useCurrentFrame(), since CSS and Tailwind animations do not render frame by frame. Load local media with staticFile(), premount sequences so they are ready on time, use TransitionSeries for scene changes, and set duration in metadata so the export length is known.
