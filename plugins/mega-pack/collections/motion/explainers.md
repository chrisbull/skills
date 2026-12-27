<!-- Changed from iart-ai/explainer-video-skills@9daaea4 (MIT) -->
<!-- Changed from iart-ai/data-animation-skills@49b0d47 (MIT) -->
# Explainers, sketches and isometric scenes

## Make a narrated explainer video

Use this for a 30–90 second narrated product, how-it-works, onboarding or concept video made from a raw idea or feature. Any request for an N-second explainer is a video, even without the word. For a narrated deck (pitch, webinar, course or bullet outline), use the deck section.

**Decide the story before the pipeline.** Write one core idea, a sentence the viewer can repeat. If you cannot state it in one line, cut scope until you can. Write the voiceover first and time it, because cutting a sentence costs far less than rebuilding a scene. Make the viewer feel the cost of the problem before the mechanism, so the solution has tension to resolve.

- Use this arc, one beat per stage: problem (the pain in the viewer's words), stakes (what it costs), solution (the idea as the fix, in one line), how it works (one to three concrete steps), payoff and CTA (the after-state and one next action).
- Open with a hook of about five seconds, and close on one action held still.
- Pick one analogy from the viewer's world, and keep it for both visuals and voiceover.

**Time the script.** Budget the runtime as: problem about 20%, solution about 15%, how about 45%, payoff about 20%. Speak at about 2.3 words per second (140 wpm), or about 2.0 for slow technical lines. A 60-second film is about 138 words. Estimate each scene as words ÷ 2.3 + 0.4 seconds. Give any scene with no narration at least one second.

**Let the narration own the clock.** Measure every voiceover clip's real duration and set each scene's length to that duration plus a handle of about 0.4 s. Compute these lengths in the composition's metadata step, not by hand. Schedule each reveal against the narration, so a bullet lands on its words. Mount each clip's audio inside its own sequence, so voice and picture cannot drift.

**Give it a film's look, not a template's.** Do not default to a dark navy ground with a neon glow, a small diagram in the centre, a caption under it and a step number in the corner. Choose a light or dark ground that suits this subject, and one accent from the subject or brand. Then:

- Make the subject fill the frame: about 80% of the width and 60–70% of the height. Labels sit beside it, small.
- Remove chrome: no step numbers, chapter labels, corner tags or progress bars.
- Keep about six words on screen per beat, set large beside the action.
- Use one stage for the whole film: keep the object the mechanism happens in on screen from first frame to last, and open its inner parts inside it.
- Carry motion across cuts: an element from one beat becomes the start of the next, rather than fading to a new layout.

**Check it as a whole.** Rebuild any beat that would work as a static slide, is mostly empty ground, where consecutive stills differ only in their text, or where the main object vanishes between beats. Without narration, the picture carries the explanation, with only the key term or number on screen.

**Build each scene as a function of the frame.** Name the key moments once, in frames, in a single event table, and drive every move, clock and sound cue from it, so retiming is one edit. Use no CSS transitions, timers or `requestAnimationFrame`. Keep one type scale, one colour grammar (a colour means one thing and never changes), one easing curve, and the same enter and exit across scenes.

**Reveal builds quietly.** Fade in labels and bullets with a 12–24 px rise over 0.25–0.5 s, staggered 0.15–0.4 s apart. Keep titles, logos and backgrounds static. Avoid fly-ins, spins, bounces and typewriter effects, which compete with the voice.

**Caption for muted viewers.** With narration, drive captions from the same timing array as the scene cuts. Keep them to two lines of at most 42 characters, on screen for at least 1.0 s and gone before the next line starts. Without narration, show no caption bar.

**Keep text legible.** Body text at least 28–32 px at 1080p, titles 56–80 px, contrast at least 4.5:1, and all content inside the centre 90%. Split a slide or scene rather than shrink its type. Put colours, fonts, logo and spacing in one theme object.

**Verify**
1. Render a still inside every beat, at least eight across the film, and tile them into a contact sheet. Look at the sheet as a whole, not three frames.
2. Render with the shipped props: frame 0, a frame inside each scene's settled hold, and the last frame (duration in frames minus 1).
3. At each sampled frame, check that the narration line and captions match the visual, and that text is exact, inside the safe area and not clipped.
4. Encode the MP4 with the narration baked in, only after the stills are right, and check that it plays with sound.

**Done means** one clear message runs through every scene; the voiceover is timed and each scene's length derives from it; each clip's audio is mounted in its own sequence; the type, colour and easing system holds across scenes; captions are within two readable lines (or absent without narration); the end card has one clear CTA; and nothing renders from timers, `Date.now()` or `Math.random()`.

## Make a narrated deck video

Use this for a narrated deck (a pitch, webinar, course or bullet outline) rebuilt as motion graphics that advance automatically with the voiceover. Rebuild the deck rather than recording a slideshow: the deck is the script, and the video is a new artifact. For a narrated explainer built from a raw idea, use the explainer section.

**Keep one throughline.** State it in one sentence. Each slide makes one claim, and its title is that claim. Cut or appendix any slide that does not advance the throughline.

**Follow the pitch order.** For a pitch, follow the acts in order: problem, insight, solution, proof, ask. Never reveal the solution before the problem has landed.

**Let the narration own the clock.** Measure each slide's voiceover and set the slide's length to that duration plus a handle of about 0.4 s. Compute these lengths in the composition's metadata step, not by hand. Mount each slide's audio inside its own sequence, so voice and picture cannot drift.

**Reveal bullets on their words.** Fade each bullet in with a 12–24 px rise over 0.25–0.5 s, staggered 0.15–0.4 s apart, so it lands on the word that names it. Keep titles, logos and backgrounds static, and avoid fly-ins, spins, bounces and typewriter effects, which compete with the voice.

**Transition and divide.** Use quiet fades or slides between slides, so each transition carries its logic: a quiet fade for "and also", a bigger push for a new act. Reserve the bigger push for section dividers. A divider is its own short beat: a large section word or number, its title, a hold of 1.5–2 s, and a clearer transition either side. A transition borrows frames from both neighbours, so add its length back into the budget when a slide's narration must play in full.

**Keep text legible in one theme.** Use video sizes, not deck sizes: body text at least 28–32 px at 1080p, titles 56–80 px, contrast at least 4.5:1, and all content inside the centre 90%. Split a slide rather than shrink its type. Put colours, fonts, logo and spacing in one theme object.

**Build as a function of the frame.** Name the key moments once, in frames, in one event table, and drive every move from it. Use no CSS transitions, timers, `requestAnimationFrame`, `Date.now()` or `Math.random()`.

**Verify**
1. Render a still for every slide and divider at its settled hold, and the last frame (duration in frames minus 1). Tile them into a contact sheet and look at it as a whole.
2. At each frame, check that the narration line matches the visual and that the text is exact, inside the safe area and not clipped. Captions follow the rule in the explainer section.
3. Encode the MP4 with the narration baked in, only after the stills are right, and check that it plays with sound.

**Done means** one throughline runs through every slide; each slide's length derives from its narration; bullets reveal on their words; the pitch acts run in order; the type, colour and easing system holds across slides; and nothing renders from timers, `Date.now()` or `Math.random()`.

## Animate a sketch or diagram in one HTML file

Use this for a VideoScribe-style scribe piece, where a hand draws art and handwriting while narration explains; for a logo or sketch drawn live; for an architecture, flow or sequence diagram that builds one step at a time; and for data flowing along a connector. The deliverable is one standalone HTML file that opens in a browser, with no build step. For a narrated export with baked voiceover, port the same animation into a frame-driven composition and verify it with stills, as the narrated explainer section describes.

**Draw a stroke.** Animate `stroke-dashoffset` from the path's full length to 0, so the stroke appears from start to end. Set `pathLength="1"` on each path, so one progress value from 0 to 1 draws any path. Use a linear or gentle ease, since ease-in-out lurches the marker on long strokes.

**Keep the marker hand on the tip.** At each moment, sample the path at the same progress that drives the dash (`getPointAtLength(len × k)`), and place the hand so its nib, not its corner, lands on that point. Measure the nib offset once and reuse it. Lift the hand between separate strokes so it never slides across blank board.

**Author the art for drawing.**

- Use single, open strokes in the order a hand would draw them, kept in document order. Filled compound shapes have no stroke to animate, so convert fills to centre-line strokes. For colour regions, draw the outline first, then grow the fill behind it.
- For handwriting, use a stroke font, convert glyphs to paths and draw them in reading order. Or mask the word and sweep a reveal left to right, with the hand riding the mask edge.
- Break a line only where a real pen would lift.

**Reveal diagrams in order: nodes, then edges, then labels.** Never show everything at once. Highlight the active element at full opacity and dim the rest to about 0.35. Hold each step 0.5–1.5 s. Animate a node in by scaling from 0.8 to 1 with a back-out ease, and draw each edge between the nodes already visible, over 0.4–0.7 s. Keep colour meaning one thing, and never reassign it mid-piece.

**Show flow.** Use a marching dash (a looping dash offset matching the dash pattern) with a dot travelling the path on `offset-path`, and turn both off under reduced motion. For charts, use the chart rules in the data section.

**Sequence the board in narration order.** Each drawing is one beat of the voiceover. Draw one element at a time, because one hand can follow only one tip. Hold 0.4–1.0 s after each element lands, then move the hand to the next start. Match draw time to the spoken line, at about 2.3 words per second plus a short hold, so a label finishes drawing as its word is spoken. Clear the board between sections with one consistent wipe, a reverse draw-on, or a cross-fade.

**Build the file.** Put the inline SVG, the hand asset (inline or as a data URI), and one inline driver script in one file. Run everything on one master timeline, so `strokeDashoffset` and the hand position share one progress value. Add a seek harness: `?t=N` pauses and seeks to N seconds, and sets a ready flag for the headless browser. Under reduced motion, show the completed board or diagram with no looping motion and the hand hidden.

**Verify**

1. Open the file at `?t=0`, at half the duration and at the end (read the duration from the console).
2. Pick a time in the middle of a stroke. That is where the hand-on-tip illusion is proven or broken.
3. Screenshot each frozen frame in a headless browser. For a sketch, check that the nib sits exactly on the leading tip, the path stops at the tip, every stroke is complete at the end, and strokes and fills appear in order. For a diagram, check that the reveal appears step by step, connectors land on the right nodes and numbers are exact.
4. Check artifacts: a hand sliding over blank board, a nib floating off the line, clipped or off-canvas drawings, and text shown before its font loads.
5. Adjust the nib offset, the stroke order and the durations, then re-screenshot until each frame reads as a hand mid-draw or a diagram mid-build.

**Done means** the file opens with no console errors and no missing assets; every stroke is one open path drawn in narration order; the hand lifts between elements and never idles over the board; diagrams reveal nodes, then edges, then labels, with the active element highlighted; the timeline is seekable; and reduced motion shows the finished piece.

## Build an isometric scene that assembles bottom-up

Use this for a 2.5D isometric scene in an explainer, product UI or "how it works" infographic: stacked layers or floors, a tower of layers that builds from the bottom, extruded blocks, an exploded-view diagram, or a static isometric illustration that needs gentle life. The deliverable is one standalone HTML file with no build step. Use a bundler only if one file cannot carry it.

**Get the projection right first, and never mix conventions.**

- True isometric: the three axes are 120° apart, and the ground axes sit at ±30° from horizontal on screen. Use this for CSS or Three.js.
- 2:1 dimetric (pixel-art style): tiles are 2 units wide for every 1 tall, so the axes sit at about 26.57°. Use this for tile or sprite scenes.

For DOM or SVG, rotate a flat plane onto the ground with `rotateX(60deg) rotateZ(45deg)` inside a container with `transform-style: preserve-3d`. Lift children toward the viewer with `translateZ`. For tiles placed by code in 2:1, map column and row to screen with `x = (col − row) × TILE/2` and `y = (col + row) × TILE/4`.

**Keep perspective off.** Iso is a parallel projection, so distant objects must not shrink. Even a small perspective reads as a tilted card. Never fake height by scaling; lift along Z instead.

**Shade every block from one fixed light.** Top face lightest, left face mid-tone, right face darkest. This is the single most important trick for believable depth. In SVG, draw the top rhombus and the two side parallelograms and fill them light, mid and dark.

**Build the structure.**

- Stacked layers: place the same flat shape at several Z heights. Stagger the reveal bottom-up by physical position, not DOM order.
- Exploded view: the resting state is pulled apart along Z. Share one gap variable, so the whole stack opens and closes together. Assembling tweens each layer to its seated height.
- Floor grid: draw two sets of parallel lines flat, then animate them drawing on with `stroke-dashoffset`.

**Motion rules**

- Layer reveal: fade in and lift from below, back-out ease, stagger about 0.12 s.
- Explode or assemble: power-3 in-out over 0.7–1 s.
- Camera drift: a slow, small sine drift of a few degrees or pixels over 6–12 s. Large moves expose that the scene is a flat plane.
- Hover lift: one block rises about 12 px with a soft shadow.
- Keep the light direction fixed for the whole scene.

**Three.js for true 3D.** Use it when blocks must occlude correctly, cast shadows or rotate. Use an `OrthographicCamera` (a perspective camera is not iso). With equal camera position components (for example 10, 10, 10), the view is the classic 30° iso angle.

**Verify the projection, not just the animation.** Open the file at the start, the middle and the end (`?t=0`, `?t=dur/2`, `?t=dur`) and screenshot each frame.

1. Axes: ground lines run at the intended angle (±30° true iso, or about 26.57° for 2:1); verticals stay vertical; nothing shrinks like perspective.
2. Depth: layers stack in the right Z order; blocks occlude correctly; per-face shading reads as volume; no z-fighting (flickering coincident faces) and no back block punching through a front one.
3. Build: at mid-frame the stack is partway assembled in physical order; at the end every layer sits exactly in place, with no tween left in motion.
4. Artifacts: skewed text on faces, off-canvas blocks, text before fonts load, jagged grid seams.

**Done means** the axes are correct; every block is shaded consistently; depth and Z order are right with no flicker; the build seats every layer exactly; the camera drift is small and slow; and with reduced motion enabled the final assembled scene shows with no looping drift.
