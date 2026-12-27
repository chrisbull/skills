<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Time and ease motion

## Time and ease a move

Before you pick a number, answer three questions: what should the viewer feel (emotional intent), what is the micro-story from setup to resolution (visual narrative), and what makes it believable (motion craft). Easing, duration and overshoot follow from the first; sequencing from the second; physics from the third.

Build every move from three layers. The **primary** layer is the hero action the eye follows. The **secondary** layer reacts to it, such as a shadow shifting or a label settling late. The **ambient** layer is background life that never asks for attention. A move that is only primary looks flat.

### Choose the easing by the action

1. Use `linear` only for continuous loops: spinners, marquees, infinite scroll.
2. Enter or appear: ease-out, such as `cubic-bezier(0.16, 1, 0.3, 1)`.
3. Exit or disappear: ease-in, such as `cubic-bezier(0.7, 0, 0.84, 0)`.
4. Reposition while on screen: ease-in-out, `cubic-bezier(0.65, 0, 0.35, 1)`.
5. Playful or branded: slight overshoot, `cubic-bezier(0.34, 1.56, 0.64, 1)`. A `y` above 1 makes the overshoot; below 0 makes the anticipation.
6. When in doubt, decelerate into rest. The eye forgives a slow start far more than a slow end.

Named curves: easeOutCubic `0.33, 1, 0.68, 1` (balanced default); easeOutQuint `0.22, 1, 0.36, 1`; easeInCubic `0.32, 0, 0.67, 0`; easeInQuart `0.5, 0, 0.75, 0` (sharp exit); easeInOutQuart `0.76, 0, 0.24, 1`; easeInBack `0.36, 0, 0.66, -0.56` (anticipation dip); easeInOutBack `0.68, -0.6, 0.32, 1.6`. Material standard `0.2, 0, 0, 1`; decelerate `0, 0, 0, 1`; accelerate `0.3, 0, 1, 1`.

### Set duration by size and distance

Starting bands: micro-interaction 100 to 200 ms; UI transition 200 to 400 ms; hero or full-screen 400 to 800 ms; cinematic camera 800 to 2000 ms.

Scale with travel: `duration_ms ≈ base_ms × (distance_px / base_distance_px)^0.5`. For example, 300 ms at 200 px becomes about 600 ms at 800 px. A 20 px icon and an 800 px panel must not share one duration. Heavy objects start slowly and overshoot less; light ones snap and may bounce.

Per element: hover or tap highlight 100 to 150 ms (easeOutQuad); toggle 150 to 200 ms; tooltip or dropdown 150 to 250 ms; button press 80 to 120 ms down, about 200 ms back up; modal enter 300 to 400 ms (easeOutExpo); modal exit 200 to 250 ms (easeInQuart); route region 300 to 500 ms (easeInOutCubic); card reveal 400 to 500 ms each; count-up 600 to 1200 ms (easeOutExpo).

### Stagger groups

Never reveal a list or grid in one frame. Use 40 to 80 ms between list items and 20 to 40 ms in dense grids. Check `total = (count − 1) × offset + per_item_duration`, and keep it under about 600 to 800 ms. If it runs longer, shrink the offset or stagger by distance from a focal origin. Stagger in the direction the eye travels: top to bottom, or radiating from the focal point.

### Apply the two one-third rules

- **Distance:** no element travels more than about a third of the screen without an intermediate keyframe or a scale or opacity change.
- **Simultaneity:** with three or more elements, keep no more than about a third in active motion at once. The rest hold or move as ambient.

### Add anticipation, follow-through and arcs

- **Anticipation:** a counter-move of 60 to 120 ms before the action, such as a button dipping to `scale 0.95` before it pops.
- **Follow-through:** attached parts settle 40 to 80 ms after the lead. Do not stop everything on one frame.
- **Arcs:** give organic objects a slight curve or a path. Straight-line travel looks mechanical.

### Land impacts on the beat

Land impact keyframes on the beat, not between beats. At 120 BPM a beat is 500 ms and an eighth-note grid is 250 ms. Without music, give the piece one major event every 500 to 800 ms so it breathes.

### Pick spring or duration on purpose

Use a spring (stiffness, damping, mass) for interactive, interruptible motion such as drag-and-release. Use duration and easing for timeline-locked sequences. Snappy default: stiffness 300, damping 30, mass 1. Bouncy: 400 and 17. Gentle, for large elements: 120 and 20. Stiff and critically damped: 500 and 50. More damping means less bounce; more mass means more sluggish.

### Diagnose the failure

- Stiff or robotic: linear or symmetric easing on an enter. Switch to ease-out.
- Floaty or sluggish: duration too long or the ease too soft. Cut the duration about 30% and sharpen the curve.
- Cheap or janky: everything appears at once, or every element shares one duration. Add stagger and scale durations to size.
- Mechanical despite good easing: no anticipation, no follow-through, straight paths. Add arcs and overlap.

### Use the twelve principles with restraint

Slow-in and slow-out, timing, follow-through, anticipation, staging and arcs deliver most of the quality in screen motion. Squash and stretch, exaggeration and secondary action add personality where the brand calls for it. For squash and stretch, keep the product of the scales near 1: scaleY 1.2 with scaleX 0.85 at the apex; scaleY 0.8 with scaleX 1.15 on landing.

### Done when

Each move has a named curve or a recorded value, its duration sits in its element band, lists stagger inside the total cap, and one frame at each major keyframe has been checked for overshoot, arc and hold.
