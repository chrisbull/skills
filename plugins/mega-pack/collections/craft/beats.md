<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Cut to the beat

## Cut and build an arc to the beat

**Mark the downbeat before numbering.** Record each cue as elapsed time, number of completed intervals, frame and optional musical label. When someone says “beat 32”, distinguish the production grid marker at 32 beats elapsed (at 128 BPM, 30 fps and offset zero: 15 s → frame 450) from the one-based 32nd onset (31 intervals → frame 436). Listen for the actual drop, use its timestamp if it differs, and state which convention the edit follows. Never align a cut by repeatedly adding a rounded frame count.

**Diagnose the cut rhythm before changing the music.** A strip of identical shot lengths gives every beat the same weight; mechanical uniform pacing is often what makes a reveal feel flat. Mark the reveal as a fixed sync point. Cut a second version with longer establishing shots, shorter cuts building toward the marker, a brief moment of space before it and a longer read immediately after. Compare both versions muted, then with the approved track. Reject a recut that hits the beat but makes the product unreadable.

**Edit decision record:** list the incoming and outgoing image, beat frame, sound onset, cut type and reason. Start with a hard cut. For every exception require motivation: a J-cut lets the next voice interrupt a reaction; an L-cut lets the outgoing words land on the response. If the answer is only “it matches the beat”, keep the hard cut. Compare both versions muted, then check the approved audio at speed.

Keep the approved master clock unchanged. Use supplied timing marks or authorized local media only. With no source, provide a provisional picture plan from the given timestamps, not a claim that sync was checked. For variable tempo or a live performance, use confirmed onsets as anchors and interpolate only inside a measured steady segment. Re-anchor when the residual grows; a constant offset at every marker suggests a start-time error, while a growing offset suggests rate or tempo drift.

Editing is temporal design: when a cut lands matters as much as what is on screen. Turn the music and the story into cut points, transitions and retimes, then express them as frame numbers so the plan works in an NLE, Remotion or After Effects.

**Generate an edit list from reviewed markers.** `python3 -IB "$kit/grid.py" < markers.json` uses the bundled `runtime/media/beat-sync-editing` kit, not an audio detector. At constant tempo give `{"fps":"30000/1001","bpm":120,"offset":"0.125","intervals":[0,4,8,16]}`. For a live performance use the measured, absolute `{"fps":24,"seconds":["0.1","0.9","1.02","3.752"]}` instead. Include the end, not an extra shot. The second example yields `[2,22)`, `[22,24)` and `[24,90)`. The program rounds half frames forward, reports exact seconds and signed error in frames and refuses colliding or reversed cuts. Move a marker only after checking the actual intended hit. Check the incoming frame and previous frame on the rendered edit; never quantize narration to the picture grid.

### 1. Find the grid

Get BPM, fps and the beat-1 offset. The grid rarely starts at 0:00; detect the offset as well as the tempo (aubio, a beat detector, or tap tempo).

```
frames_per_beat = (60 / BPM) × fps
```

At 120 BPM and 30 fps that is 15 frames per beat (500 ms). Cut on phrases, every 2, 4 or 8 beats, not every beat. Subdivisions give accents without leaving the grid: a half beat is 7.5 frames at 30 fps, and a bar of four beats is 60 frames. Accents go on the eighth grid sparingly; structural cuts stay on the beat or bar.

Round each cumulative beat, not each step, so fractional frames do not drift: `cut(i) = Math.round((offsetSeconds + i * 60 / bpm) * fps)` where i counts **elapsed intervals**. At 128 BPM and 30 fps one beat is 14.0625 frames. With offset zero a drop 32 intervals in is frame 450 (15 s). If the editor labels the first onset “beat 1”, the 32nd onset is instead i=31, frame 436. State both readings if the cue sheet is ambiguous. Compare `frame / fps` with the detected timestamp before locking the cut; do not move the audio to fit the numbering.

Choose the cut interval by energy. Frantic or climax: 1 to 2 beats. Energetic: 4 beats. Moderate: 8 beats. Calm or establishing: 16 beats.

Match the rhythm to the motion personality you set in the direction work: playful uses 4-beat syncopated phrases with match cuts and whips; premium uses 8 to 16 beat holds with hard cuts and occasional dissolves; corporate uses steady 8-beat cuts with clean hard cuts; energetic uses 1 to 2 beats at the climax with hard cuts, whips and aggressive ramps on beats.

### 2. Hide the seam with motion

A cut disappears when motion carries the eye across it. Cut mid-action, roughly one third into a movement, and continue the same action and direction in the next shot. Match screen direction (a subject leaving left enters from the right) and velocity. In motion graphics, cut while a shape is mid-travel, not when it has settled.

### 3. Default to a hard cut; motivate everything else

- **Hard cut:** the default for most cuts.
- **Match cut:** the outgoing and incoming frames share a shape, position or motion vector, so the cut reads as a transformation. Align size, position and orientation on the cut frame. A 1 to 2 frame mismatch breaks it. Add a 1 to 3 frame motion-blur bridge if needed.
- **J-cut:** the next shot's audio starts 4 to 12 frames before its picture. Use it for dialogue and reveals.
- **L-cut:** the current shot's audio runs 12 to 24 frames under the next picture. Use it for scene changes and ambient sound.
- **Whip or motion-blur transition:** about 6 to 10 frames of blend with matched blur direction. Use for energy.
- **Dissolve or wipe:** only to signal time passing or to soften mood. Overuse reads as amateur.

Specify J and L offsets in frames in the plan.

### 4. Ramp speed into the hit

A speed ramp adds impact. Example at 30 fps with the drop on frame 28: frames 0 to 20 at 100%; frames 20 to 28 ease down to 25%; frame 28 is the impact on the beat; frames 28 to 34 ease back up; 34 onward at 100%. Land the slowest frame on the beat.

For a picture editor, set smooth temporal Bezier interpolation on the time-remap keys. Match the incoming and outgoing slopes to the requested speeds; inspect the speed graph for an unintended freeze or reversal. At quarter speed on normal-rate footage, compare optical flow and frame blending on both sides of the hit; reject torn edges or double outlines. Use a hard cut by default. Motivate every exception with a change in action, viewpoint, emotion or sound. Preview once muted and once with the sound lead; a J-cut changes audio timing without requiring a visual dissolve.

Speed is the **slope** of source time. Don't multiply the current timeline frame by a changing playback rate; the image may run backwards. Integrate a smooth Bezier speed change (`3u² − 2u³`) over each interval. This example takes an output frame relative to the shot start and returns a fractional source position at the same fps:

```js
function sourceFrame(f) {
  const travel = (length, u, a, b) => length * (a*u + (b-a)*(u**3 - u**4/2));
  if (f < 20) return f;
  if (f < 28) return 20 + travel(8, (f-20)/8, 1, 0.25);
  if (f < 34) return 25 + travel(6, (f-28)/6, 0.25, 1);
  return 28.75 + (f-34);
}
```

For the desired action at source frame 90, start at `90 − sourceFrame(28) = 65`. The hit is at output frame 28, not at the beginning of the ramp. For different rates scale the traveled distance by `sourceFps / outputFps` before adding the source in-point. Check both ends for available handles. In After Effects set Time Remap values in source seconds and match incoming/outgoing slopes; in code sample the mapped time, not a CSS ease on the player. Test optical flow (Pixel Motion) against frame blending around crossings, edges and text at 25% speed. Reject warping; use higher-rate source or a gentler ramp if neither works. Keep synthetic shutter angle consistent, e.g. 180°. Do not retime dialogue with the picture.

### 5. Shape the arc

A piece needs a shape, not one constant intensity. Shorten the average shot length toward the climax, put the biggest visual on the drop, then hold after it.

| Phase | Cut every | Shot length | Tension |
|---|---|---|---|
| Establish | 8 to 16 beats | longest | low; set place and mood |
| Develop | 8, then 4 beats | shortening | rising |
| Climax | 1 to 2 beats | shortest | peak: the drop, with a speed ramp |
| Resolve | one long hold | longest | release; logo or CTA breathes |

For a 30-second social spot at 30 fps (about 900 frames): establish 0 to 120, develop 120 to 540 with shots shortening from 1.5 s to 0.8 s, climax 540 to 720 with 0.3 to 0.5 s cuts and the drop near 600, resolve 720 to 900 as one long hold.

### 6. Put the plan in frames

Every cut, transition and retime must be a frame number so it ports between tools. The plan contains:

- **Track spec:** BPM, fps, beat-1 offset, drop frame, frames per beat.
- **Arc:** each phase with its frame range and target shot length.
- **Cut list:** every cut as an absolute frame, the clip at that cut and the cut type.
- **Transitions:** type, and for J and L cuts the audio offset in frames.
- **Retimes:** each ramp as eased time-remap keys (from % to %, frames, optical flow on).
- **Beat markers:** the on-beat and eighth-grid frame array, for verification.

**Example decision list** at 30 fps with supplied onset at 0.2 s, 120 BPM: markers `6, 21, 36, 51, 66, …`. Use half-open ranges; convert an exclusive end to an inclusive last frame only if the editor requires it.

| Picture span | Action on first frame | Separate sound or source instruction | Why a hard cut fails (required for every exception) |
|---|---|---|---|
| `[6,66)` | Establish for four intervals | Keep the master in place | Opening shot |
| `[66,96)` | Hard cut on action, no picture effect | J-cut the voice to frame 58 (−8); require eight frames of usable head | The viewer needs the warning while the dial is still visible, not after the image changes. |
| `[96,126)` | Match the dial to a circular detail moving the same way | L-cut the explanation through frame 111 (+16); check the next line stays clear | Matching geometry connects cause to result. Cutting the voice with the image would lose the last word. |
| `[126,186)` | Hard cut to the result, hold for recognition | Check the final displayed frame 185, not 186 | No exception needed |

A **hard cut is the default**, including at a drop or speed ramp. Require a specific narrative, spatial or sound motivation for each exception in the delivered list. If the only justification is tempo, energy or a preset, remove the transition. Keep picture and sound decisions separate: a motivated J-cut doesn't justify a visual wipe.

For `[a,b)` set picture `from=a` and `durationInFrames=b-a` in a Remotion Sequence; put audio in a **separate Sequence** starting at its timeline position. An audio source trim is not a timeline start. In an NLE or After Effects split picture and sound edits, then recheck handles and relink intentionally. A dissolve of D frames requires D frames of overlap and usable handles: two 60-frame clips overlapped by 8 occupy 112 frames, not 120. For one transparent fade over an opaque outgoing clip, fade the incoming layer only to avoid a luminance dip. Keep the hard cut when no story reason survives the comparison.

### Common mistakes

- Cutting every beat: busy and fatiguing by beat 8. Cut on phrases and accent sparingly.
- Grid started at 0:00 and the track offset ignored: every cut lands a few frames early and feels almost right. Capture the beat-1 offset and anchor the frame math to it.
- Frame-rounding per step: drift over a long edit. Round cumulative beats.
- Cuts placed at rest: they feel jarring. Cut on action at mid-motion.
- Slow motion without interpolation: strobing. Enable optical flow or frame blending.
- Uniform pacing makes a piece feel flat because every cut has the same weight: nothing accelerates towards the reveal or holds to let it register. Compare the cut intervals before and after the peak. Shape Establish, Develop, Climax and Resolve.
- Dissolves as a crutch: fix the cut timing first.

### Done when

- BPM, fps and beat-1 offset are recorded, and frames per beat are computed and cumulatively rounded.
- Cuts land on 2, 4 or 8 beat phrases, with the biggest visual on the drop.
- The arc has four phases, and shot length shortens toward the climax.
- Hard cuts are the default, and each other transition has a reason.
- Speed ramps land their slowest frame on the beat, with interpolation on.
- With actual media, compare `frame / fps` to the supplied or detected cue; nearest-frame quantization allows up to `0.5 / fps` seconds. Check both the first and final anchor against the decoded result and note any deliberate lead or trail. Without media, report sync as unverified.
- Every cut, transition and retime is expressed as a frame number or a from-and-duration pair.
