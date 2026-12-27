<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Cut to the beat

## Cut and build an arc to the beat

**Mark the downbeat before numbering.** Record each cue as elapsed time, number of completed intervals, frame and optional musical label. When someone says “beat 32”, distinguish the production grid marker at 32 beats elapsed (at 128 BPM, 30 fps and offset zero: 15 s → frame 450) from the one-based 32nd onset (31 intervals → frame 436). Listen for the actual drop, use its timestamp if it differs, and state which convention the edit follows. Never align a cut by repeatedly adding a rounded frame count.

**Diagnose the cut rhythm before changing the music.** A strip of identical shot lengths gives every beat the same weight; mechanical uniform pacing is often what makes a reveal feel flat. Mark the reveal as a fixed sync point. Cut a second version with longer establishing shots, shorter cuts building toward the marker, a brief moment of space before it and a longer read immediately after. Compare both versions muted, then with the approved track. Reject a recut that hits the beat but makes the product unreadable.

**Edit decision record:** list the incoming and outgoing image, beat frame, sound onset, cut type and reason. Start with a hard cut. For every exception require motivation: a J-cut lets the next voice interrupt a reaction; an L-cut lets the outgoing words land on the response. If the answer is only “it matches the beat”, keep the hard cut. Compare both versions muted, then check the approved audio at speed.

Start with a hard cut. Depart from it only for a named change in time, location, attention or emotion. Specify the reason next to each transition, not just the preset name.

Editing is temporal design: when a cut lands matters as much as what is on screen. Turn the music and the story into cut points, transitions and retimes, then express them as frame numbers so the plan works in an NLE, Remotion or After Effects.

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

Use smooth Bezier interpolation on the time-remap keyframes; linear ramps look mechanical. For sub-100% speed enable optical flow or frame blending so slow motion does not strobe, and keep the motion-blur shutter consistent across the ramp (a constant 180° for synthetic motion). In After Effects, enable time remapping, keyframe the source time, ease the keys and set frame blending to Pixel Motion. In Remotion, drive the source time with an eased `interpolate`.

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

Map it by tool: a clip is `from` plus `durationInFrames` in Remotion, or in and out points in an NLE or After Effects; a back-to-back shot is `<Series>` in Remotion or adjacent clips in an NLE; a J or L cut is `<Audio from>` set apart from its picture sequence, or an offset audio layer in After Effects; a beat marker is `frame / fps` checked against detected beat seconds.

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
- Audio sync is verified: `frame / fps` matches the detected beat seconds (or the audio sits on a frame-accurate guide track in an NLE).
- Every cut, transition and retime is expressed as a frame number or a from-and-duration pair.
