<!-- Changed from iart-ai/tiktok-video-skills@51e1a78 (MIT) -->
# Short-form retention and countdowns

## Edit a short-form video for retention

Use this for a 9:16 short of 7–60 seconds for Reels, TikTok or YouTube Shorts: hooks, retention editing, pattern interrupts, loops, and a repeatable short-form template with one design and many topics. It is a retention machine, not a small launch film. Do not use it for a product launch film (use the launch section) or for caption timing (use the captions section).

**The contract.** Every second must earn the next one. Shape the narrative backwards from the retention curve, not forwards from an intro. Lock these before touching the timeline:

- One idea per video. A short carries one payoff; a second idea splits attention and the curve sags, so make a second video instead. If you cannot name the takeaway in one sentence, the short is not ready.
- Open a loop in the first three seconds and close it last. The hook poses a question or a gap; the payoff answers it. Never answer early, and never bury the payoff under set-up.
- No dead air. Every beat advances the idea or resets attention. Silence, slow ramps and "hey guys, in this video" intros are where viewers swipe.
- Edit the retention curve, not the cut. Platforms distribute whatever keeps the per-second curve flat. Fix the hook first, because it gates everything after it.

**The one metric.** Average view-through decides distribution. Aim for about 70% or more. Benchmarks for reference are about 73% on Shorts, 78% on TikTok and 65% on Reels.

**Budget the arc** (for a 20-second short; scale the body, never the hook):

| Beat | Job | Budget | If it fails |
|---|---|---|---|
| Hook | One frame and one line that opens a loop | 0–1 s | Nobody stays, so the rest never plays |
| Set-up | Why watch: the promise, the stakes or the gap | 1–4 s | Viewers wait for value and leave mid-drop |
| Body | Deliver value in beats, one idea per beat | 4–17 s | Dead air and a flat curve |
| Payoff or loop | Close the loop, a clear CTA, or feed it back to the first frame | 17–20 s | No re-watch, so no loop credit |

**Write the hook.** Choose one pattern and commit to it. Open-loop hooks ("the reason your X keeps Y…") suit most content. Direct promises ("3 ways to do X in 30 seconds") suit educational content. Pattern interrupts (a snap zoom or a whip pan in frame one) suit entertainment. Negations ("stop doing X") suit strong opinions. Put the hook line on screen as text by frame one, because most viewers watch muted, and require on-screen captions throughout. Make the strongest visual the first frame, and never fade up from black.

**Interrupt every 2–4 seconds.** Any change that resets attention counts: a hard cut, a zoom punch, a b-roll insert, a sound effect, a caption pop or an angle change. Vary the intervals, because a metronome reads as boredom. Drive every interrupt from the frame number. A punch-in is the cheapest interrupt that needs no new footage: snap the scale to about 112% on the beat with a spring. Never build the body from low-energy takes.

**Keep captions short.** Use four to seven words per line, high contrast, inside the safe area. Word-level caption animation belongs to the captions section; this section only places the caption track on the timeline.

**Loop it.** A seamless loop counts each re-watch as new watch time, so a clean eight-second loop watched three times reads as 300% view-through. Use one of two techniques. Match the last frame to the first (same composition, position and colour) so the cut is invisible. Or write a sentence loop, where the payoff feeds back into the first frame ("…and that's why I never —" leads back to the start). Re-watch length works best at about 7–15 seconds. A clear CTA is the alternative closing move when the loop does not fit.

**Compose inside the safe zone (1080×1920)**

| Zone | Pixels | Keep |
|---|---|---|
| Universal safe area | Centre 900×1400 | All critical content |
| Top | About 120 px clear | Profile and sound UI |
| Bottom | About 320 px clear | Captions, CTA, hashtags, audio bar |
| Right | About 120 px clear | Like, comment and share rail |

Per-platform safe zones differ, so check the zone for the target platform before export. Keep the bottom 320 px empty even when it looks blank in the editor, because the platform paints its own captions and buttons there.

**Build it as a Remotion composition.** Register it with `<Composition>`, a zod `schema` and `defaultProps`, with the topic as the props. Drive every cut, punch and interrupt from the frame number and a list of uneven cut times in seconds, with no timers or randomness. Deliver the `out/*.mp4` plus the project, so each topic can be re-rendered. Use a single list of rounded cumulative cut frames for the punch-ins and hook overlay. Keep the safe-area overlay on during setup and off for delivery. Compare the last visible frame with frame zero, including the caption position.

**Verify with stills**

1. Read the frame count and fps with `./node_modules/.bin/remotion compositions`, so the last frame is `durationInFrames - 1`. Render stills at the hook (about frame 10, where the first three seconds should read at once), at a mid-body frame and at the last frame, with the real topic's props: `./node_modules/.bin/remotion still Short out/f-hook.png --frame=10 --props=topic.json`.
2. Check the hook: the line is on screen as text, the strongest visual is already up, and there is no fade-up.
3. Compare the first and last frames for the loop seam: the same composition, position and colour.
4. Check that the hook, the subject and the captions sit inside the centre 900×1400 box, and that nothing falls in the top, bottom or right zones.
5. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Encode only after the stills pass with `./node_modules/.bin/remotion render Short out/short.mp4 --props=topic.json`, and add `--codec=gif` for an optional README proof clip. Verify one topic before rendering the batch.

**Retention debugging.** When the analytics show the second where viewers drop, render the still at that frame, find the beat that stalls, and cut or tighten it before re-rendering.

**Done means** the hook is on screen as text in the first frame, with no fade-up; one open loop is set in the first four seconds and paid off; a visual interrupt lands every two to four seconds at uneven intervals, with no flat middle; captions are four to seven words, in the safe area; the loop closes with a matched first and last frame, or a sentence that feeds the start; and everything sits inside the 900×1400 box, with the bottom 320 px, top 120 px and right 120 px clear.

## Animate a countdown that lands on zero

Use this for a countdown video: a "starting soon" stream screen with a five- to ten-minute timer, a launch or sale countdown to a date, a mm:ss timer for urgency, or a looping background behind a counter. The countdown must land on zero on the exact intended frame. The default output is 1080×1920 vertical, for social; use 16:9 only when the page needs it.

**The one rule.** Derive the remaining time from the frame number (or a monotonic clock), then format and animate that number. Never count down with an interval. A `setInterval` of one second drifts, because the callback fires at least a second later and the error builds up when the tab is throttled or a frame is slow. Computing the remainder from the clock self-corrects on the next frame. Never store the remaining time in state and decrement it.

**Pick the clock for the context.**

| Context | Clock | Remaining time |
|---|---|---|
| Rendered video | The frame number | Total seconds minus frame ÷ fps |
| Live web page | `performance.now()` | Duration minus elapsed milliseconds |
| Fixed target date | `Date.now()` | Target timestamp minus now |

For a fixed date, store the target as an ISO 8601 timestamp with its timezone (for example `2027-01-01T00:00:00+11:00`), and compare absolute timestamps, so every viewer sees the same zero.

**Build the render.** Register the timer as a Remotion `<Composition>` with a zod `schema` and `defaultProps`. In the frame-driven composition, compute the remaining seconds as the total minus the elapsed time, clamp at zero, and round up (ceiling), so each number shows for its full second. Take the total duration as a prop, not a constant, so one composition can make a five-minute timer or a thirty-second one. Set the countdown span to duration × fps frames, add only an explicitly requested end hold, and use no timers, `Date.now()` or `Math.random()`.

**Build the web timer.** On a live page, run a requestAnimationFrame loop from `performance.now()`, and repaint only when the displayed second changes. For a fixed date, use the target minus `Date.now()`, clamped at zero.

**Format the digits.** Split the remaining seconds into fields with division and modulo, and zero-pad each field. Pick the format for the span, and never show empty units that do not matter.

| Format | Use | Drop |
|---|---|---|
| mm:ss | Stream "starting soon" and timers under an hour | Nothing |
| hh:mm:ss | Flash sale or same-day event | Days while zero |
| dd:hh:mm:ss | Launch or multi-day countdown | Leading zero units, for a cleaner read |

Use tabular figures or a monospace digit face, so the digits keep equal width and the layout does not jitter.

**Animate digit changes.** Use the same clock for the static value, the odometer and the split-flap. Compute the old and new formatted strings for each whole-second boundary; compare columns, not the whole number. At 01:00 → 00:59 change three columns together. Keep the colon and unchanged columns still. Preserve the correct current value in accessible text and honour reduced motion with an instant swap.

For a whole-second countdown at constant fps, the first frame of second `s` is `B = Math.ceil(s * fps)` (use exact rational rates when available). Finish a transition **at** B, never after it. Choose `k` frames no longer than the interval since the previous boundary. During `[B-k,B]`, `u = (frame - B + k) / k` runs from 0 to 1. Outside that interval show the exact clock value. Use a static swap if `k` is zero. For a 60-second timer at 30 fps with `k=6`, frames 24, 27, 30 give 0, 0.5, 1 for the first change. The final zero still needs a frame at or beyond the end boundary.

- **Rolling digits:** clip one cell of height H. Draw the old glyph at `u * H` and the next at `(u - 1) * H`. This moves exactly one row even for 0 → 9 or 0 → 5, without scrolling through intermediate numbers.
- **Split-flap:** align four half-height masks on the same baseline. Behind the flaps expose the new top and old bottom. Fold the old top around its bottom edge from 0° to −90° over the first half; unfold the new bottom around its top edge from 90° to 0° over the second. Hide back faces. At the boundary replace all layers with the new static glyph.
- Recompute the pose from the frame on every draw. Sample before, halfway and after the carry, then seek backwards and compare the same frames. Do not depend on CSS transitions, prior frames or decrement callbacks.

**Lay out the stream screen.** Place the timer at the centre, a brand block with the logo and social handles at the top or bottom, clear of the platform UI, and keep the rest quiet.

**Loop the background.** A stream screen can hold for minutes, so the background must loop with no seam. Build its motion on a cycle that divides evenly into the timeline, and read it as the frame modulo the loop length. Keep it low-contrast and slow. The number is the subject; the background is ambience.

**Hold the end state.** When the timer reaches zero, hold 00:00 (or the end message) still for the rest of the composition, with no drift.

**Verify the digits, not just the look**

1. Read the frame count and fps with `./node_modules/.bin/remotion compositions`, then render stills at the start, a middle frame and the last frame, using the real duration you will ship: `./node_modules/.bin/remotion still Countdown out/f-mid.png --frame=4500 --props=timer.json`.
2. At frame N, the displayed value must equal the ceiling of the duration minus N ÷ fps. For example, a 300-second timer at 30 fps shows 02:30 at frame 4500. Check this at several frames.
3. Do not special-case the final frame. Use `Math.max(0, Math.ceil(duration - frame / fps))` throughout. At five minutes and 30 fps: 0 → 05:00, 4500 → 02:30, 8999 → 00:01, 9000 → 00:00. A 9,000-frame file ends at 8999. For visible zero, append a hold starting at 9000 (e.g. 30 extra frames for one second) or let the following scene show zero. Never steal time from 00:01.
4. Check that the layout does not shift as the digits change, and that the timer and brand block sit clear of the top, bottom and right platform UI.
5. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Encode only once the digits are verified: `./node_modules/.bin/remotion render Countdown out/countdown.mp4 --props=timer.json`. For a proof clip, add `--codec=gif`. Confirm the shipped duration renders, not only the defaults.

**Done means** the remaining time is recomputed from the clock each frame, with no interval; the first zero is at the boundary, visible only if included; the duration is a prop; the digits use tabular figures and the format fits the span; the loop period divides the timeline evenly with no seam; and the composition length is exactly the countdown span plus any agreed hold.
