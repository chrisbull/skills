<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Drawing techniques for a canvas film

## Choose a drawing technique and set its parameters

Pick a material, light source and focal action. Derive the ground and dominant colour from the subject; spend one contrasting accent on the change. A loose pen suits a travel diary; machine parts need clean planes and registration marks, not a wobbling outline on every edge. Make one representative still before committing to motion.

**Name the technique and evidence in the delivery note.** The original `references/techniques.md` at `iart-ai/javascript-animation-skills@096fc18` records two full ink films, one picture-book film and one full flat-plus-blueprint film (the “fix one line” example). Spot print, engraving, type and gouache had still evidence only. Report a blueprint still as “one prior film; here, only this still inspected” unless you actually checked motion. Never present prior results as tests of this render.

### Build the mark

Before using the starter, require a permitted `playbook_read({"id":"craft:javascript-animation"})`. If disabled or unavailable, skip its tools, never bypass via files. In a working copy replace `world(t)`'s demo, timings and caption. Use stable object seeds and local coordinates.

- **Ink:** `LOOK.wobble=1`; use amplitude 1–2.5 px, two passes for pen, one for marker. Reveal a resampled stroke with `drawOn(pts,p,{amp:1.6,passes:2,seed:31})`, `p=prog(t,.5,2)` from 0 to 1. Clip `hatch(pts,{gap:9,alpha:.3})` to a closed mass; tune gaps 6–12 px, alpha .2–.4. For intentional line boil use `LOOK.boil=4` (7.5 redraws/s at 30 fps); freeze it if details shimmer.
- **Flat plus blueprint:** fade a dashed construction line as the fill and flat shadow arrive, leaving no outline. In `world(t)` use world-sized dashes for a close-up; the starter's hairline `guide` can disappear at phone size. Inspect the guide alone, halfway and fully gone.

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
