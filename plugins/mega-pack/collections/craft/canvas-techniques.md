<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Drawing techniques for a canvas film

## Choose a drawing technique and set its parameters

Pick a material, light source and focal action. Derive the ground and dominant colour from the subject; spend one contrasting accent on the change. A loose pen suits a travel diary; machine parts need clean planes and registration marks, not a wobbling outline on every edge. Make one representative still before committing to motion.

**Delivery note:** name the technique, settings and what you inspected on this job. Separate prior use from current verification. The original `references/techniques.md` at `iart-ai/javascript-animation-skills@096fc18` records two full ink films and one picture-book film. Flat plus blueprint ran in one full film (“fix one line”); otherwise the evidence was stills. Spot print, engraving, type and gouache had still evidence only.

- Film note: “Ink, two pen passes, 1.6 px wobble, hatching every 9 px at 0.3 alpha. Playback checked at [size/rate]; [remaining issues].” Fill in only performed checks.
- Still note: “Flat plus blueprint, unoutlined shadow and dashed guide. Still inspected at [size]; fade and readability in motion unverified.”

### Build the mark

Before using the starter, require a permitted `playbook_read({"id":"craft:javascript-animation"})`. If disabled or unavailable, skip its tools, never bypass via files. In a working copy replace `world(t)`'s demo, timings and caption. Use stable object seeds and local coordinates.

- **Ink:** set `LOOK.wobble=1`, amplitude 1–2.5 px, two passes for pen or one for marker. Resample each stroke at even spacing: `drawOn` advances by point count, not length. With `p=prog(t,.5,2)` feed `drawOn(pts,p,{amp:1.6,passes:2,seed:31})`; at 0.5, 1.25 and 2 s verify hidden, half-drawn and complete. Hatch a closed mass with `hatch(pts,{gap:9,alpha:.3})` (gaps 6–12 px, alpha .2–.4). `LOOK.boil=4` redraws 7.5 times/s at 30 fps; use 0 to stop shimmer.
- **Flat plus blueprint:** fade the dashed construction line as the fill and flat shadow arrive, leaving no outline. In `world(t)` use world-sized dashes for a close-up; the starter's hairline `guide` can disappear at phone size. Freeze this example at 1.25, 1.425 and 1.6 s: check guide alone, crossfade and no residual dashes.

```js
const panel = roundRect(-130,-200,260,160,12);
if (t >= 1) {
  const p = prog(t,1.25,1.6);
  ctx.save(); ctx.globalAlpha = 1-p; ctx.strokeStyle = '#345468';
  ctx.lineWidth = 3; ctx.setLineDash([10,7]);
  tracePath(panel,true); ctx.stroke(); ctx.restore();
  flatMass(panel,'#617d8c',{alpha:p,shade:.18});
}
```

- **Picture book:** `shape(panel,'#6f947d',{shade:true,tex:true,lw:3})` gives a tinted edge and rim. Check cheeks and hands still separate at thumbnail size.
- **Spot print:** paint opaque paper first. Overlap `printPlate(panel,'#258790',{seed:17,shift:3})` with `printPlate(circle(260-220*prog(t,0,2),-120,80),'#ef8558',{seed:33,shift:2})`. Check the darker overlap and stable flecks, not random flashes.
- **Engraving:** `engrave(0,-120,140,(x,y)=>clamp((x-y+100)/480),{turns:34})` varies line weight with local brightness. Reduce turns if the final encode shimmers.
- **Type:** `typeMask(panel,'POST',{size:24,drift:60*p})` clips moving rows; `typeRoute(pts,'POST',{size:18,offset:40*p})` turns glyphs along a path. Check spacing at bends. Keep necessary copy separately legible.
- **Gouache:** `brushFill(panel,'#a75939',{width:28,angle:-.4,seed:9})` lays clipped bristles. Build gradients after the transform, restore masks and composite mode, and keep grain fixed.
- **Depth:** for `N` road marks use `q=((i/N+t*speed)%1)**2`; interpolate y, width and scale together from horizon to foreground. Wrap out of sight. Ease a camera push, not constant travel.

Inspect the start, midpoint and finish, then seek back to the midpoint. Reject changing grain, stray guides, clipped type or a visible wrap. Fix one cause, re-render and check at delivery size and speed. Return the requested still or sequence with settings, inspected times and any untested motion.
