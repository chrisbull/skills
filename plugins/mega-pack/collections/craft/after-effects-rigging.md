<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Rig and ease motion in After Effects

## Rig and ease keyframes in After Effects

Alt/Option-click each property stopwatch. **Start both expressions from `value`**, the property's pre-expression value at the current comp time, including its interpolated keyframes. The last evaluated result **overrides** the keyed output; it doesn't erase the keys. Returning an offset alone replaces the animation. Put the cycle on Position and the bounce on Scale. They use that baseline differently:

- **Position:** return `value` through the last key, then **replace** it with the repeated keyed pose. `loopOut` already samples the keys. Adding `value` to it would translate the whole repeat by the final position.
- **Scale:** keep `value` throughout and **add** only the brief overshoot after the last key. If there's no incoming motion, the original scale should not change.

**Repeat a two-second slide:** set just two linear Position keys, `[40,80]` at 0 s and `[100,80]` at 2 s. Paste the function and its call together on Position.

```js
function repeatKeys() {
  var result = value;
  if (numKeys >= 2 && time > key(numKeys).time) result = loopOut("cycle");
  return result;
}
```

```js
repeatKeys();
```

Check 0.5, 2.5 and 4.5 s: all should read `[55,80]`. The last key at 2 s stays `[100,80]`. `loopOut("cycle")` alone also reads the keys; `value` is not a syntactic requirement. The example deliberately resets from right to left. For a seamless repeat match position and direction, hide the reset offscreen or choose `"pingpong"` to reverse. A cycle spans the keyed range, not necessarily the layer or comp duration.

### One overshoot after the final key

Paste both parts together on numeric Position, Rotation or Scale with the JavaScript expression engine. The first function adds a single damped half-wave in the incoming direction. This is not a repeating bounce on every intermediate key.

```js
function settle(base, speed, elapsed) {
  var amp = 0.065, freq = 3, decay = 6;
  if (elapsed <= 0 || elapsed >= 0.5 / freq) return base;
  var gain = amp * Math.sin(2 * Math.PI * freq * elapsed) * Math.exp(-decay * elapsed);
  if (typeof base === 'number') return base + gain * speed;
  return base.map(function (x, axis) { return x + gain * speed[axis]; });
}
```

```js
var result = value;
if (numKeys >= 2) {
  var end = key(numKeys).time;
  var before = Math.min(thisComp.frameDuration / 4, (end - key(numKeys - 1).time) / 2);
  if (time > end) result = settle(value, velocityAtTime(end - before), time - end);
}
result;
```

`amp` scales the displacement in proportion to the approach speed. Halve it for restraint; greater `decay` damps sooner. With `freq = 3` it returns to base after 1/6 s; lowering the frequency stretches that interval. If the approach already eases to a stop, there may be almost no velocity to carry through. Hand-key the overshoot rather than arbitrarily amplifying a nearly zero sample. Check the frame before each key, the peak and the first frame back at rest. Do not overshoot bounded quantities like opacity or exact figures.

### Check the keyed and evaluated poses separately

An expression overrides keyframes in the **output**, even though the keyframe diamonds remain. Keep `value` as the starting pose in both recipes. To see the difference, try `0` on a keyed Rotation: the layer ignores those keys until you replace it with `value` or disable the expression. On vectors use a matching dimension. For a cycle don't add the final keyed position to the sampled pose.

**Read-only AE check.** Use a 3 s, 30 fps comp starting at zero. Select one 2D layer with the two linear Position keys above (dimensions together) and linear Scale keys `[60,60]` at 0 s and `[100,100]` at 2 s. Apply the default expressions above. Run this separately via File → Scripts → Run Script File, **not** on a stopwatch. `valueAtTime(t,true)` reads the pre-expression keys; `false` reads the result. It neither changes keys nor writes a file.

```jsx
(function () {
  var comp = app.project && app.project.activeItem;
  if (!(comp instanceof CompItem) || comp.frameRate !== 30 || comp.duration < 3 ||
      comp.selectedLayers.length !== 1) throw Error("Check the test comp and selection");
  var group = comp.selectedLayers[0].property("ADBE Transform Group");
  var pos = group.property("ADBE Position"), scale = group.property("ADBE Scale");
  function check(prop, frame, keyed, shown) {
    if (!prop.expressionEnabled || prop.expressionError) throw Error("Check expression at " + frame);
    var before = prop.valueAtTime(frame / 30, true);
    var after = prop.valueAtTime(frame / 30, false);
    for (var i = 0; i < 2; i++) {
      if (!(Math.abs(before[i] - keyed[i]) < 0.01 && Math.abs(after[i] - shown[i]) < 0.01))
        throw Error("Pose mismatch at frame " + frame + ": " + before + " -> " + after);
    }
  }
  check(pos, 15, [55,80], [55,80]);
  check(pos, 75, [100,80], [55,80]);
  check(scale, 60, [100,100], [100,100]);
  check(scale, 62, [100,100], [100.83,100.83]);
  check(scale, 66, [100,100], [100,100]);
  alert("Keyed slide, single overshoot and return match at the sampled frames");
})();
```

At frame 62, `0.83` instead of `100.83` means the offset replaced the baseline. At frame 75, `[155,160]` means Position was added twice. If the keyed reading itself differs, fix the test keys and interpolation first.

### Repetition, procedural movement and source time

- `"offset"` accumulates displacement each cycle; `"continue"` extends the end velocity. `loopIn` extends before the first key. `loopOut("cycle", 2)` repeats **two key intervals** (three keys); `loopOutDuration("cycle", 2)` repeats two seconds.
- For only vertical noise on 2D Position use `var w = wiggle(1.5, 8, 2, 0.4); [value[0], w[1]];`. The extra octave adds smaller detail. For a closed 3 s orbit use `var a = 2*Math.PI*(time-inPoint)/3; [value[0]+6*Math.cos(a), value[1]+2*Math.sin(a)];`. Wiggle alone does not promise a seam.
- For a different but stable scale multiplier per tile, add a unique numeric Slot slider and use `seedRandom(Math.round(effect("Slot")("Slider")), true); value * random(0.96, 1.04);`. Timeless affects random draws, not the clock driving wiggle. Use a time-varying seed only for deliberate flicker.
- Echo a Lead's position in the **same parent space** with `thisComp.layer("Lead").transform.position.valueAtTime(time - framesToTime(4));`. For a 2D follower with another parent, sample the leader's anchor at the delayed time, convert it to comp coordinates there, then into the follower parent's space **now**:

```js
var lead = thisComp.layer("Lead");
var at = time - framesToTime(4);
var screen = lead.toComp(lead.anchorPoint.valueAtTime(at), at);
hasParent ? parent.fromComp(screen) : screen;
```

- For footage with Time Remapping enabled, map two timeline seconds to the usable source range: `linear(time, inPoint, inPoint + 2, 0, Math.max(0, thisLayer.source.duration - thisLayer.source.frameDuration));`. This assumes an untrimmed movie. Substitute the actual source in and last readable frame for a trim. Check the last frame for a blank and the next frame for a hold, not an extra source frame.

### One control, multiple followers

On a null named **Controls**, key a **Reveal** slider from 0 to 100. Choose the delay rule **before** adding more controls. For contiguous followers starting at layer 1, keep Controls below them and use `index - 1` (zero delay on the first). For interleaved, reordered or differently numbered layers, use a per-follower **Slot** slider numbered 0, 1, 2… independently of stack order. Slot zero is valid. Paste this function and the appropriate call together on Opacity:

```js
function revealOpacity(master, slot, absolute) {
  var per = 3;
  var rank = slot === null ? index - 1 : Math.max(0, Math.round(slot));
  var sampled = master.valueAtTime(time - framesToTime(per * rank));
  var amount = clamp(sampled, 0, 100);
  return absolute ? amount : value * amount / 100;
}
```

```js
var master = thisComp.layer("Controls").effect("Reveal")("Slider");
revealOpacity(master, null, false);
```

For explicit slots replace the last line with `revealOpacity(master, effect("Slot")("Slider"), false);`. In both variants `false` preserves each layer's keyed `value` as the baseline. Set the last argument to `true` only for absolute assignment: the sampled slider replaces that layer's opacity keys. Check an intermediate point where the baseline is neither 0 nor 100 to tell the two apart.

For contiguous followers beginning at layer 1, `rank = index - 1` is enough: `master.valueAtTime(time - framesToTime(per * (index - 1)))`. But `index` changes when layers move. Named layers and explicit slots survive reordering. At 30 fps slot 2 trails by six frames; a keyed opacity of 70 with a sampled master of 50 should give 35, not 50. Pick-whip a Checkbox for a 0/1 gate, a Color Control for RGBA, Angle for degrees, Point for a 2D target. Parent shared transforms once; do not also add the null's position. Troubleshoot an expression warning by matching layer/effect names, property dimensions, engine and parent space, then checking for circular references.

### Hand-shape a move

Select keys, apply Easy Ease (`F9`), open Graph Editor and choose the graph type deliberately. **Value Graph** height is the property value; slope shows direction and rate. **Speed Graph** height shows rate, not which side of the target Position occupies. Edit the spatial arc in the comp viewer separately. Lengthen a temporal handle for influence, change its speed for the stop. In Keyframe Velocity enter exact per-side numbers; keep important beats pinned rather than using roving keys.

| Goal | Key treatment | Check |
|---|---|---|
| Decisive arrival | First outgoing influence 15–25%, last incoming 80–90%, velocity 0 at both stops | Early speed peak with a long approach, not the default symmetric ~33% |
| Float | 50–65% on both sides | Smooth hill, no flat spot in the middle |
| Anticipation | Brief reverse key before launch, short outgoing handle | Small dip in value, not a detour in the spatial path |
| Overshoot | Insert a key 6–10 frames before the final key, e.g. scale to 112% then settle at 100% with 85–95% incoming influence | No clipping at maximum; don't add the expression as well |
| Repeated impacts | Put zero speed at each apex; split the incoming/outgoing slopes at contact and reduce both height and flight time after each hit | A sharp reversal at the floor, never an eased pause there |

### Editable vs portable delivery

**Premiere template:** In Window → Essential Graphics pick the master comp. Expose only supported properties: Source Text, bounded sliders, colors, switches and eligible Media Replacement footage. Name groups for editor tasks, document units and aspect limits, and protect intro/outro regions if the template must stretch. Hide internal rig layers without removing dependencies. Export Motion Graphics Template to a fresh local `.mogrt`. In the intended Premiere version, import it, substitute long text and a differently shaped asset, change duration, scrub both extremes and render. Report required fonts/plugins and licensing; do not assume fonts are embedded.

**Lottie:** Prefer shape groups, simple transforms, opacity and Trim Paths. On a separate export comp bake unsupported expressions to keyframes and simplify redundant samples. Test masks, gradients, mattes and repeaters in the specific target renderer; replace unsupported effects, 3D cameras, adjustment layers and remaps rather than trusting the preview. With a reviewed local Bodymovin extension, select the comp, choose a new destination, decide text vs glyphs and linked vs embedded images, then render JSON. Open it offline with its assets on the intended web/native player. Compare frame count, first/peak/settle, lettering, matte edges and loop seam against AE; missing parity calls for a simpler rig or a disclosed raster fallback, not a silent format change.
