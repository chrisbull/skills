<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->
# Characters and forms for a canvas film

## Design characters and forms that hold across scenes

**Build a recognition sheet from the supplied references.** Sample the actual palette and list characteristic objects, hair shapes, posture and proportions rather than inventing generic substitutes. For a familiar person keep those cues but stylize the face: a nearly realistic likeness with slightly wrong eyes or mouth reads as uncanny. Try front, side and three-quarter silhouettes before detailing a pose. A baby in tummy time needs the belly-to-ground relationship and raised head visible, often clearer in profile than head-on. Choose the angle that explains the weight, hand contact and gesture; then check the filled silhouette at final viewing size.

**Pose sheet first.** Sketch the same pose in front, profile and three-quarter view without fine detail, then compare at the final display size. An infant in tummy time can resemble a caterpillar from the side and read as a person from the front. On a prop pose, keep enough negative space to distinguish hand, handle and face and check the silhouette midway through the action. For a familiar person use observed colours, clothing and gestures with deliberately simplified facial geometry. Near-realism that is just wrong can look uncanny to someone who knows them.

For a portrait use descriptions for development and defer any offer of local photo comparison to delivery with the user present. Include a side and front pose check: for example, tummy time can look caterpillar-like in profile but clearly human from the front. Pick the view that communicates the action.

Apply this section only when a character appears in more than one scene. For a single shot, draw the figure as part of the scene and skip the character steps.

### Design the character alone first

Put every expression and pose the storyboard needs on one sheet. Check the sheet as a still (`--stills 0`), then delete the temporary shot. Fix the character on the sheet before any scene depends on it.

### Build one function, many scenes

Write the character as one function with options, for example `hero(cx, cy, r, {eyes, mouth, lookX, lookY, rot, sway})`. Expose anchors such as `mouthOf(cx, cy, r, rot)`, and attach every prop to one of them. A lantern held by a hedgehog then follows the paw anchor in every scene instead of fixed coordinates.

### Optional private comparison at delivery only

- Only for a real-person piece, offer this once at delivery with the user present. Until then work from descriptions and pose sheets, even if files were attached. With permission at delivery, select three to five distinctive features. For each, write an observed detail, how to exaggerate it in silhouette and what to simplify. For instance, enlarge the arc of an observed bun rather than tracing every strand. Never invent details from unseen photos.
- Use real colours and objects from the photos.
- Stay stylized. Near-realism of someone the viewer knows reads as uncanny.
- Tell adults apart by hair, glasses, clothing or what they hold.
- Keep photos local. Never upload, embed or publish them, including in a web-page delivery. Offer to use photos of props or people only at delivery, on a real-person piece with the user present.

### Use rounded forms

Draw with ellipses and rounded rectangles. Build a hand from one rounded rectangle for the mitt and an overlapping, rotated ellipse for the thumb. For a grip, draw the palm first, the handle next and the thumb crossing the handle last. Few-point polygons read as signs. A baby in tummy time looks like a caterpillar from the side and like a baby from the front, so choose the view that carries the pose.

### Draw hair and heads properly

Hair is curved, tapering strands of uneven length; identical spikes read as a crown. Every head sits on a neck or shoulders.

### Done when

Every character is checked as a still on its sheet, every prop is attached to a named anchor, every head sits on a neck or shoulders, and no photo leaves the local machine.
