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

For a fixed deadline solve for the largest usable whole-millisecond step first. This returns **spacing**, not duration. If it approaches zero, split the group into waves or reveal rows together, not a blur of barely staggered items.

```js
function cascade(count, duration, preferredStep, deadline) {
  if (!Number.isInteger(count) || count < 1 ||
      ![duration, preferredStep, deadline].every(x => Number.isFinite(x) && x >= 0) ||
      duration > deadline) throw new RangeError('Change the reveal budget');
  if (count === 1) return 0;
  return Math.floor(Math.min(preferredStep, (deadline - duration) / (count - 1)));
}
```

Five 240 ms reveals starting 60 ms apart finish at 480 ms. With a 600 ms cap and 21 items the step falls to 18 ms. For radial order, group equal-distance items into rings and use the **ring count**. Round absolute start and end times to frame boundaries only once. For reduced motion show the resolved state immediately; never delay interaction until a cascade finishes.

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

Use a spring (stiffness, damping, mass) for interactive, interruptible motion such as drag-and-release. Use duration and easing for timeline-locked sequences. In a physical spring model at mass 1, try stiffness/damping 300/30 for fast, 400/17 for lively and 120/20 for gentle. Critical damping is `2 × sqrt(stiffness × mass)`; at 500 it's about 44.7, so 50 is overdamped. Carry the current position **and velocity** into an interrupted spring instead of restarting from rest. If a platform exposes tension/friction or response/damping ratio, don't transfer raw values by name. Match the measured first peak and time to stay within 1% of the target, or choose a fixed curve when the deadline matters.

**Match spring presets across hosts.** For react-spring's physical presets, take stiffness `k` from tension, damping `c` from friction and mass `m` from the preset (1 here). SwiftUI's response is the undamped period `2π√(m/k)` in seconds, **not** the settling time. Its damping fraction is `c/(2√(km))`. These are starting matches; confirm the preset values in the installed version and compare actual motion, especially after interruption.

| react-spring | Tension | Friction | SwiftUI response (s) | dampingFraction | Use |
|---|---|---|---|---|---|
| `config.default` | 170 | 26 | 0.482 | 0.997 | Almost no overshoot |
| `config.gentle` | 120 | 14 | 0.574 | 0.639 | Softer arrival |
| `config.wobbly` | 180 | 12 | 0.468 | 0.447 | Playful rebound |
| `config.stiff` | 210 | 20 | 0.434 | 0.690 | Compact feedback |

**React web:** in an approved `@react-spring/web` project, render `SpringPin` with the live reduced-motion preference as `reduce` (default true until known). Change the pressed state immediately; scale only the label so the hit target stays fixed. Switching to reduce returns it to rest without clearing the selection.

```js
import { createElement as h, useState } from 'react';
import { animated, config, useSpring } from '@react-spring/web';

export function SpringPin({reduce = true}) {
  const [pinned, setPinned] = useState(false);
  const motion = useSpring({scale: pinned && !reduce ? 1.06 : 1,
                            config: config.stiff, immediate: reduce});
  return h('button', {type:'button', 'aria-pressed':pinned,
    style:{minWidth:112, minHeight:44, color:'CanvasText', backgroundColor:'Canvas',
           border:'1px solid currentColor', borderRadius:4},
    onClick:() => setPinned(value => !value)},
    h(animated.span, {style:{display:'inline-block', ...motion}},
      'Pin', h('span', {'aria-hidden':true}, pinned ? ': on' : ': off')));
}
```

**SwiftUI:** give the parent `@State private var pinned = false` and use `SpringPin(pinned: $pinned)`. The same firm spring applies only to selection changes; `blendDuration` controls blending between spring responses, not travel time.

```swift
import SwiftUI

struct SpringPin: View {
    @Environment(\.accessibilityReduceMotion) private var reduce
    @Binding var pinned: Bool

    var body: some View {
        Button { pinned.toggle() } label: {
            Text(pinned ? "Pin: on" : "Pin: off")
                .scaleEffect(pinned && !reduce ? 1.06 : 1)
                .animation(reduce ? nil : .spring(response: 0.434, dampingFraction: 0.690, blendDuration: 0), value: pinned)
                .frame(minWidth: 112, minHeight: 44)
                .contentShape(Rectangle())
        }
        .accessibilityLabel("Pin")
        .accessibilityValue(pinned ? "On" : "Off")
    }
}
```

For hand keys, inspect the Speed Graph: use a short outgoing handle then a long incoming handle for an early peak and controlled stop. In `craft:after-effects-rigging` the same move has a Keyframe Velocity recipe. For cubic Bézier controls `(x1,y1,x2,y2)`, x is normalized time and must lie in [0,1]; y may overshoot. Keep opacity bounded even when scale overshoots.

### Diagnose the failure

- Stiff or robotic: linear or symmetric easing on an enter. Switch to ease-out.
- Floaty or sluggish: duration too long or the ease too soft. Cut the duration about 30% and sharpen the curve.
- Cheap or janky: everything appears at once, or every element shares one duration. Add stagger and scale durations to size.
- Mechanical despite good easing: no anticipation, no follow-through, straight paths. Add arcs and overlap.

### Use the twelve principles with restraint

Slow-in and slow-out, timing, follow-through, anticipation, staging and arcs deliver most of the quality in screen motion. Squash and stretch, exaggeration and secondary action add personality where the brand calls for it. For squash and stretch, keep the product of the scales near 1: scaleY 1.2 with scaleX 0.85 at the apex; scaleY 0.8 with scaleX 1.15 on landing.

- **Pose-to-pose or straight-ahead:** block anticipation, contact and rest first for a precisely timed reveal. For smoke or particles, advance a seeded simulation step by step; cache states or replay fixed steps so a seek matches playback.
- **Solid drawing:** check the pivot, foreshortening and contact shadow in the least flattering in-between. A rotating card should keep its hinge attached and cast a shadow on the same plane.
- **Appeal:** silhouette-test the key poses at thumbnail size. If the response needs trails and glow to be legible, fix its spacing or rhythm before adding effects.

### Done when

Each move has a named curve or a recorded value, its duration sits in its element band, lists stagger inside the total cap, and one frame at each major keyframe has been checked for overshoot, arc and hold.
