<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Characters and forms for a canvas film

## Design characters and forms that hold across scenes

**Private reference to public character.** No images in hand means no claim to have adapted a particular family. Use invented characters for the draft. Offer a photo pass only at delivery for a real-person piece with the user present. If references are offered, first confirm permission to inspect locally. Separately confirm permission for a recognizable likeness to appear in the intended public work; if absent, keep features fictional. Do not upload the originals, even for analysis.

Keep a private, offline reference log, not a photo album. Reconcile the row count to the authorized inputs. One row per authorized image: local ID → permitted use → visible cue → sampled colour → familiar object → drawing parameter → exaggerated silhouette → recognition check. Do not include paths, image bytes or identifiers in the delivered work. For example, turn an observed round rim into an oversized pair of arcs; a small tabby patch can become a bold wedge. Without observations, use only the invented draft. Compare views. **Exaggerate three to five signatures; simplify the rest.** For example, a bun becomes overlapping ovals, glasses become rim arcs, an apron keeps its sampled fill and a cat's marking becomes a clipped patch. These are examples, not observations. Near-real faces can look uncanny to family; check recognition from the silhouette and room details instead.

Run a separate local release review. Inspect the pose sheet, HTML and network log for photo links, embedded bytes, names and metadata. Check each visible detail against the reference log and obtain approval of the stylized result for its actual audience. Missing approval means use the fictional draft or withhold the page. Deliver the page, not the photos or private mapping.

For a working picture-book scene, request the permitted `craft:javascript-animation` kit and open `templates/explainer.html`. Its baker and cat are invented, not based on anyone's photos. The local `baker(time,shot)` and `cat(time,shot)` functions expose their silhouettes, signature accessories and reactions. Customize only approved details, with distinct poses on the pose sheet. Keep photos out of the HTML and obtain permission for online likeness use before replacing fictional placeholders. Deliver a reviewed local file, not a publishing action.

For a returning character, make **one actor function and one isolated contact sheet of every pose and expression** before building scenes. A background extra can be drawn in place.

### Find what makes this character recognizable

Start from the brief. Do not solicit photos up front. Only at delivery, for a real-person piece with the user present, offer an optional local photo pass for people or significant props.

For references already supplied, confirm consent from the subject or appropriate guardian for this use before opening. If unclear, work from a fictional description instead. Photos stay local: never upload, embed or publish them, even in HTML. Omit private names, paths and metadata. Permission to inspect is not permission to publish a likeness.

Pick **three to five signature features**, exaggerate those and simplify everything else. For example, if the references show a high bun, swept hat brim, striped cuff and habitual wrist tilt, keep those four even in silhouette or close-up. Sample actual room colours and reproduce a familiar object such as the chipped enamel pot. Prefer stylization: near-real facial matching can feel uncanny to someone who knows the person.

### Prove the pose and the grip

1. Compare front, profile and three-quarter silhouettes at thumbnail size; choose the view that carries the pose. For tummy time a side profile can merge arms and body; a front view shows the raised head and both planted forearms. For a cup, try three quarters: keep the handle outside the torso, brim above the eyes and bun visible beyond the rear brim. If the cup reads as part of the face, lower the wrist or turn the pose before adding detail.
2. Paint back to front: rear hair, body, neck, face, front locks, held object and gripping thumb. Seat each head on a neck or shoulders. Sweep curved, tapering hair locks of uneven lengths in a shared direction, not a row of identical spikes. Make a mitt from a rounded rectangle or ellipse, then a smaller rotated ellipse for the thumb. Layer palm → handle → thumb; no angular polygon hands.
3. Keep eyes, mouth, facing, rotation and reach as options on one function. Expose a named local hand or paw anchor; attach the prop there, not at fixed screen coordinates.

### Make a runnable pose study

First get a permitted exact `playbook_read({"id":"craft:javascript-animation"})`. If disabled, excluded or unavailable, skip that toolchain; don't open files to bypass it. Use its bundled zero-asset `runtime/media/javascript-animation/templates/starter.html` as a **new** `actor.html` in a private workspace. This editable, self-contained canvas already plays locally; `?render` stops the clock for `window.draw(frame)` (0…179, `window.FRAMES=180`, `window.FPS=30`). No images or private references belong in the file.

Add these functions above `world(t)` in the starter. Insert `if (t===0) return poseSheet();` first inside `world` for a temporary frame-zero shot. Here one local transform moves the courier, wrist and package:

```js
function courier(x,y,{tilt=0,face=1,reach=0,blink=false}={}) {
  const palm = [48+18*reach,-46-20*reach];
  ctx.save(); ctx.translate(x,y); ctx.rotate(tilt); ctx.scale(face,1);
  fill(circle(0,-42,36,43),'#52726d');
  fill(circle(0,-91,33,30),'#edb882');
  fill(circle(14,-95,3,blink?1:4),'#243b44');
  ink(line(15,-52,...palm),{w:16,col:'#52726d',passes:1});
  ctx.save(); ctx.translate(...palm);
  fill(circle(0,0,13,10),'#edb882');
  ink(line(4,-10,4,23),{w:5,col:'#263945'});
  fill(roundRect(-11,20,30,22,5),'#c7512e');
  fill(circle(4,-3,8,5),'#edb882');
  claim('parcel','keep',-11,-10,30,52);
  ctx.restore();
  claim('courier','keep',-36,-121,72,122);
  ctx.restore();
}
function poseSheet() {
  courier(-235,-65);
  courier(-25,-65,{blink:true,reach:.5});
  courier(225,-65,{face:-1,reach:1,tilt:.12});
}
```

For a hanging object, transform the grip point but counter-rotate the body so it hangs down. At release start its world track exactly at the last grip position.

### Inspect before staging

Extend the grid to actual story poses, including release. Follow `runtime/media.md` for reviewed pages. Render `MEGAPACK_TRUST_PAGE=1 node "$media/javascript-animation/scripts/render.mjs" actor.html poses --stills 0` with `$media` the absolute bundled `runtime/media` path.

Open the still at delivery size. Check silhouettes, weight, gaze, hands, prop contact and continuity when mirrored. Redraw failing cells and inspect again. For a stand-alone pose demo replace the live preview block with `window.draw(0)` so the grid stays visible. Deliver that editable HTML, the still and source credit. For a film delete the temporary shot, stage the actor in place of the demo world, restore timing and check both sides of each cut. Include the actor, anchor names and tested states; disclose missing checks.
