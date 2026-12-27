<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Characters and forms for a canvas film

## Design characters and forms that hold across scenes

A single incidental figure can be drawn in place. For a returning character, design the silhouette and all anchors before building the scenes. In a story the expression must carry the reaction. In an explainer use the gaze and hand to connect cause to effect. For a loop check pose, contact and velocity across the seam; for an interactive page verify the same gesture by pointer and keyboard. See `craft:javascript-animation` for form-specific timing.

### Make recognition deliberate

Use descriptions unless local reference use is authorized. Confirm consent for this use from the subject or, for a child, their parent or guardian; permission to inspect a photo is not permission to publish a likeness. If unclear, use a fictional stand-in and leave the images unopened. When the user has explicitly supplied cleared references for this task, inspect them locally only. Choose three to five observed details: outline, posture, distinctive clothing or a carried object, palette and one familiar gesture. Write down what stays true, what gets exaggerated and what disappears. For example, keep the sweep of a brim and the repeated stripe on a sleeve, not every crease. Sample real colours and props rather than inventing a remembered room. Distinguish adults by silhouette, eyewear and belongings. A simplified face is often more recognizable than a near-realistic but slightly wrong likeness.

Never upload, embed or publish the photos, paths, private names or metadata, even in an HTML delivery. For a real-person piece only, if the user is present at delivery, that is when to offer an optional comparison with additional local photos of people or key objects, not an up-front requirement.

### Test the actor in isolation

Require an isolated contact sheet covering every pose and expression **before** staging any recurring character. List the storyboard states, put poses in rows and expressions in columns, and render the actor alone on a plain ground at constant scale. Include the grip, release, blink and midpoint of each gesture. Use one drawing function with options for gaze, eyes, mouth, angle and pose. After a permitted exact read of `craft:javascript-animation`, capture the temporary grid with `--stills 0`. If disabled, do not use that renderer. Check each cell at delivery size against the state list, correct missing or ambiguous poses on the sheet, then remove the temporary shot.

Compare solid silhouettes head-on, in profile and at three quarters. For tummy time, a side profile can flatten the torso and short limbs into one long shape; a foreshortened front view reveals both supporting forearms, shoulders and the raised head. For reaching across a table, profile may better separate hand, handle and face. Choose the angle that makes the weight and contact obvious.

Build shoulders, neck and head as overlapping rounded forms. Use a few tapered hair arcs of differing lengths rather than identical spikes. A younger stylized face can use a larger cranium and lower, wider-set features. Draw rear hair, torso, neck, face and front strands in that order. Build a mitten hand from a rounded rectangle for the palm and a smaller rotated ellipse for the thumb, not a few-point polygon. Paint the palm first, the handle across it and the thumb last so the grip closes. Check for gaps at the neck and contact with the floor, not just the outline.

### Attach props in the actor's coordinate system

Inside the starter's `world(t)`, call one actor function under `withCamera`. This small construction keeps the handle on the moving palm even after rotation, mirroring and a camera cut. The same rule applies to a mouth, foot or tool tip. Store key poses in global seconds so consecutive cameras never restart a gesture.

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
```

For an upright hanging prop, transform just its attachment point into world space with the parent matrix, then cancel the actor's rotation about that point; don't rotate the hanging weight with the wrist. Use screen coordinates for a following speech bubble: claim the actor and prop first, try free positions above, right, left and below, then claim the chosen text box. Review close-ups and the cut itself for slipping, an obscured face or unreadable grip.
