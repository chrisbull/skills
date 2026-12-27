<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Drawing techniques for a canvas film

## Choose a drawing technique and set its parameters

Decide what the marks represent before selecting tools: a stamped parcel can use overlapping print plates; a spotlight on brushed metal can be cut from one engraved line. Name the technique in the delivery note, even for a still. The source describes ink and illustration in full films, flat plus blueprint in one film, and spot colour, engraving, typographic shapes and broad brush fills as still studies. That is project history, not verification of the implementations below. Test the actual sequence before claiming motion quality.

### Try one study in the starter

Use `runtime/media/javascript-animation/templates/starter.html`. Put the following in a copy of `world(t)` **instead** of the demo. It is in world space near the starter camera centre. Remove the demo caption and event timings when changing the world. A second impression travels into register; the seed, not elapsed time, decides the ink flecks.

```js
const p = ease(prog(t, .5, 2));
const plate = circle(-90, -120, 175);
printPlate(plate, '#258790', {seed:17, shift:3});
printPlate(circle(340-250*p, -120, 175), '#ef8558', {seed:33, shift:2});
claim('print', 'keep', -265, -295, 780-250*p, 350);
```

`printPlate` multiplies each ink through a clipped mask with tiny unprinted holes. Put down opaque paper first. Vary seeds per ink; keep registration error small at the closest zoom. A dark overlap is intentional, not a black outline.

### Other marks, same clock

- **Ink:** set `LOOK.wobble` above zero. Use `drawOn(pts, p, {amp:1.6, passes:2, seed:31})`, where `p` runs from 0 to 1. Resample long segments first so revealing points approximates distance. Try 1–2.5 px `amp`, two passes for pen or one for marker. `hatch(pts,{gap:9,alpha:.3})` clips parallel strokes; try gaps 6–12 px and alpha .2–.4. Check the line at onset, halfway and completion. Change the seed only on planned boil frames.
- **Illustration:** `shape(plate,'#6f947d',{shade:true,tex:true,lw:3})` uses a tinted edge, a lower-right rim and short highlights. Use low wobble and a soft `blush` to turn a cheek. Check that the dark side stays consistent when the actor turns.
- **Engraving:** `engrave(0,-120,180,(x,y)=>clamp((x-y+100)/480),{turns:34})` asks for brightness in local coordinates, 0 dark to 1 light. One tapered spiral ribbon stays narrower than the radial pitch `radius/turns`. Reduce the turn count if gaps disappear at viewing size or shimmer after encoding.
- **Lettering as texture:** `typeMask(plate,'POST',{size:24,drift:60*p})` moves alternating rows through the silhouette. Use `typeRoute([[0,-140],[180,-180],[350,-100]],'RETURN',{size:30,offset:20*p})` for a baseline following a polyline. It centres grapheme clusters by measured advance, skips zero-length spans and returns how many fit. Check the tail and tight bends. For connected scripts use intact shaped words, not individually rotated letters. Keep essential captions separate from decorative lettering and claim their bounds.
- **Marker / gouache:** `brushFill(plate,'#a75939',{width:28,angle:-.4,seed:9})` clips overlapping curved strokes with about .82 opacity and varying pressure and tint. Use six-digit hex, radians and a width of at least one pixel. Inspect the corners on a contrasting ground.
- **Flat plus blueprint:** draw a dashed `guide(pts,1,t)` and introduce `flatMass(pts,'#617d8c')` at the same time. The dashed guide fades while an unoutlined mass and its shadow take over. Check the handoff in both seek directions. For a comparison split use `drawLayer(fn,'blur(3px) saturate(.4)',[0,0,W*p,H])` at screen level. For a growing paper tag use `label(text,x,y,{p,style:'tag'})` and measure the visible label.
- **Projected depth:** for each of `N` evenly spaced road marks, compute `d=(i/N+t*speed)%1`, `q=d*d`, `y=lerp(horizon,H,q)`, `scale=lerp(.08,1.6,q)`. Use the same `q` for road half-width and object scale. Keep the vanishing point fixed and wrap marks only while offscreen. Reserve `back` for a small overshoot; use `easeOut` for settling and `ease` for readable travel.

Revisit a frame after seeking elsewhere. Geometry, palette, texture and label placement should match. Record actual widths, seed, timing, zoom and whether the check covered a still, a motion sample or the entire film. See `craft:javascript-animation-review` for export and QA.
