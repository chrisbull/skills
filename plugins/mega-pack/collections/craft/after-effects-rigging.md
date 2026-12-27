<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Rig and ease motion in After Effects

## Rig and ease keyframes in After Effects

**Choose a base before adding secondary motion.** An enabled expression supplies the property’s result, so a constant or an oscillation by itself masks the keyed motion. `value` reads the pre-expression value at this time. Start the bounce at that value, add a bounded displacement only for the first lobe after the last key, then return exactly `value`. Scrub a frame before, at, and beyond the last key to catch snaps or an accidental permanent offset. For an endless keyed slide, apply `loopOut("cycle")` to the keyed property instead. A cycle uses the original keys; do not add `value` again and double the motion.

An expression replaces the underlying keyframed result unless it reads or incorporates it. Add offsets to `value` rather than a hard-coded position. A timing loop samples the underlying keys itself; do not add a second copy of the base motion.

Expressions are JavaScript on the property they sit on. `value` is the property's current value, `time` is comp time in seconds, and `index`, `thisLayer` and `thisComp` are in scope. A slider-only expression replaces the keyed opacity. To preserve that property’s keyframes use `value` as the baseline: for a 0–100 master fade multiply `value` by the sampled slider percentage divided by 100. For absolute control return the slider reading instead. Keyframe-aware methods such as `loopOut()` already sample the property; adding `value` again doubles the motion.

### Inertial bounce

Use this after the last keyframe. Tune `amp` from 0.05 (subtle) to 0.2 (bouncy), `freq` in wobbles per second, and `decay` for how fast it settles.

```js
amp = 0.10; freq = 3.0; decay = 5.0;
n = 0;
if (numKeys > 0) { n = nearestKey(time).index; if (key(n).time > time) n--; }
if (n === 0) { value; } else {
  t = time - key(n).time;
  v = velocityAtTime(key(n).time - thisComp.frameDuration / 10);
  value + v * amp * Math.sin(freq * t * 2 * Math.PI) / Math.exp(decay * t);
}
```

### Loops

- `loopOut("cycle")` repeats the keyframes; `"pingpong"` bounces back and forth.
- `"offset"` keeps accumulating, for conveyor motion; `"continue"` extends the final velocity with no loop.
- `loopOut("cycle", 3)` loops only the last three keyframes; `loopOutDuration("cycle", 2)` loops the last two seconds.
- `loopIn` gives the mirror before the first keyframe.

### Wiggle and randomness

`wiggle(2, 30)` gives noise at 2 per second with amplitude 30 in property units. The full form is `wiggle(freq, amp, octaves, amp_mult, t)`. Call `seedRandom(index, true)` before `random()` or `wiggle()`, so each layer differs but stays constant between renders. Use `seedRandom(index, false)` only for flicker. Wiggle is not loopable; for a seamless loop, use sin and cos over a period.

### Echo and time offset

Sample a lead layer in the past with `thisComp.layer("Lead").transform.position.valueAtTime(time - delay)`, with `delay = 0.08 × (index − 1)` for a trailing stagger. Convert with `framesToTime(n)` and `timeToFrames(t)`.

### Rig with controls

Add a Controls null with Slider, Checkbox, Color, Angle or Point effects, and read them by name. `ctrl.effect("Intensity")("Slider")` returns a number; a Checkbox returns 1 or 0; a Color returns `[r,g,b,a]` from 0 to 1. Parent layers to a null so one move drives many. Stagger one master slider across N layers with `valueAtTime(time - framesToTime(per × (index − 1)))`. Convert between spaces with `toComp()` and `fromComp()` whenever layers are parented or in nested comps.

### Shape keys in the Graph Editor

`F9` (Easy Ease) is only a symmetric 33% starting point. Open the Speed Graph and make the move asymmetric. Set exact values with right-click → Keyframe Velocity.

- **Snappy UI:** outgoing influence 15 to 25% on the first key; incoming influence 80 to 90% on the last key; velocity 0 at both stops.
- **Smooth float:** 50 to 65% on both sides.
- **Overshoot:** add a key 6 to 10 frames before the final one with the value past the target (100% to 112%), then return to 100%. Use incoming influence 85 to 95% on the settle.
- **Anticipation:** a small reverse move before the main key, then a fast move with low outgoing influence.
- **Bounce, hand-keyed:** impacts at 0, then peaks that shrink and come closer together, for example 0 to −200 to 0 to −90 to 0 to −35 to 0 to −12 to 0. Three or four decaying bounces read as natural.

### Expose controls for editors (MOGRT)

In Window → Essential Graphics, expose the sliders, checkboxes, colours and text sources. Group and rename them, then Export Motion Graphics Template. Keep the driving expressions pointed at the exposed controls, so editors touch only those.

### Gotchas

- An expression error disables it with a yellow banner. Check effect names exactly.
- `index` changes when layers are reordered; prefer named lookups in a stable rig.
- Position has a spatial path and a temporal speed curve. A floaty arc may be a spatial-handle problem.
- Auto-Bezier roving smooths across keys but removes per-key timing.
- Overshoot needs room past the target, or clamping hides it.

### Done when

Each move has a named curve or a recorded influence value, every expression reads its controls by exact name, and a frame at each major keyframe has been checked for overshoot, arc and hold.
