<!-- Changed from iart-ai/map-animation-skills@b612231 (MIT) -->
# Maps

## Animate a map with pins, routes and highlights

Use this for an editorial, explainer-style animated map: a camera that zooms, orbits or pans while pins drop, routes draw on, regions highlight and labels call out. Use it for a place-establishing beat, a movement across geography (route, supply chain, migration, flight), a highlighted region, or a coordinate list turned into a repeatable sequence.

**Pick the path first**

| Need | Path | Output |
|---|---|---|
| Photoreal terrain, satellite or 3D buildings, a cinematic camera | Earth-imagery camera keyframes, composited in After Effects | An image sequence and a camera script |
| A clean editorial vector look, full control, data-driven | Vector shapes from GeoJSON or SVG, in a frame-driven composition | A rendered MP4 or GIF, or a web SVG |
| Pins, routes, highlights and labels on top of either | An overlay layer | After Effects shape layers, or React or SVG components |

Most pieces combine them: an imagery camera for the base move, vector overlays for pins, routes and labels.

**The signature look: the 12 fps stutter.** Animate the graphic layer at 12 frames per second inside a 24 fps edit. Base footage and audio stay at 24 fps; the graphics (camera-driven pins, route draw-on, label pops) step at 12, reading as hand-built infographic motion.

- At 24 fps, hold each graphic value for two frames; at 30 fps, two to three.
- In After Effects, apply time posterising at 12 fps to the overlay, or nest the graphics in a 12 fps pre-composition inside the 24 fps master.
- In code, quantise with `step = round(fps ÷ 12)` and `f = floor(frame ÷ step) × step`. Use `f` for graphic motion and the raw frame for the base camera.
- Stutter only the overlay; stuttering the base footage looks like dropped frames.

**Project to one coordinate space.** Fit the base map with a real projection (a Mercator fit to the GeoJSON bounds), and convert every latitude and longitude with that same projection, so pins, routes and labels share one space as the camera moves.

**Move the camera in vector.** Compute the target's projected point and apply a scale and translation about it, keeping it centred. Ease the scale from 1 to about 4 over about 36 frames, with the transform origin at the target. Keep moves slow and deliberate: establish, do not whip.

**Build the overlays**

- Pin drop: stagger the pins by a small step. Each drops with a spring that overshoots and settles, and stays hidden before its start frame.
- Route draw-on: project each point, join them into one path, set `pathLength="1"`, and drive the stroke offset from one progress value from 0 to 1, with a travelling dot at the leading end. For a flight arc, sample the great circle with `d3.geoInterpolate`.

```tsx
const p = interpolate(frame, [start, start + 60], [0, 1], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
<path d={routeD} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - p} />
```

- Region highlight: match the feature by name, light it with the accent fill at full opacity, and dim the rest to about 35%. Animate it in by fill opacity or a clip mask. Keep colour meaning one thing.
- Label callout: anchor each label to its projected point so it tracks the camera. Fade or slide it in after its pin lands. Keep labels horizontal and inside the safe area; never let them rotate with the map.

**Drive the sequence from one array.** Put the walkthrough in one ordered list of beats, each with coordinates, a label, a hold in frames and an optional route flag. Each beat flies the camera to its point, drops the pin, pops the label and draws any route. Compute the total duration from the holds in `calculateMetadata`, and swap the data for a new map with no re-keying:

```ts
const beats = [
  { lat: 51.5, lon: -0.12, label: "London", hold: 48, route: false },
  { lat: 40.71, lon: -74.0, label: "New York", hold: 48, route: true },
];
export const calculateMetadata = ({ props }) => ({
  durationInFrames: props.beats.reduce((sum, b) => sum + b.hold, 0),
});
```

Register the walkthrough as a Remotion `<Composition>` with a zod `schema` and `defaultProps`. Drive everything from `useCurrentFrame()`, with no timers, `Date.now()` or `Math.random()`, so the beats array renders the same every time.

**Verify with stills before encoding**

1. Render the first frame, the middle of each beat and the last frame, using the shipped beats array: `./node_modules/.bin/remotion still MapWalk out/f-mid.png --frame=N --props=beats.json`. Read the frame count with `./node_modules/.bin/remotion compositions`.
2. Spot-check a known city's pin against its latitude and longitude, and check that each route joins the right cities, the highlight is the intended region and the labels are spelled correctly.
3. Render two adjacent frames inside a camera move. The overlay should be identical on both, while the base camera has advanced.
4. Check for labels off-canvas or clipped, a pin drifting off its coordinate, a route overshooting, missing tiles or fonts, and a projection cut-off at the antimeridian.
5. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Then render with `./node_modules/.bin/remotion render MapWalk out/map.mp4 --props=beats.json`, and add `--codec=gif` for a GIF. For a batch of datasets, verify one beats array first.

**Imagery path (Google Earth Studio and After Effects)**

1. Keyframe the camera: latitude, longitude, altitude, tilt, heading and field of view, with an eased curve on every keyframe and slow moves.
2. Export the frames as an image sequence with the 3D camera export option enabled, which also ships a camera script and track-point files.
3. In After Effects, import the sequence and run the camera script. It builds a comp with a 3D camera and null layers whose keys match the move frame for frame.
4. Parent the pin and label nulls to the track nulls, so they stay on their locations.
5. Apply the 12 fps stutter to the overlay pre-comp only, grade the base footage, then render. Verify by scrubbing the master composition, not by stills from a code render. For a camera export, match frame rate, resolution, frame range and projection before importing the track points. For vectors, verify the map registration at both extremes of the zoom and at the cut; do not hand-adjust a pin in just one frame.

**Done means** every pin, route and label sits on its projected coordinate; the camera moves slowly on eased keyframes; the overlay steps at 12 fps while the base camera runs at full rate; routes draw in reading order; highlights use focus and context; labels are legible; and the sequence runs from one beats array with a duration computed from its holds.