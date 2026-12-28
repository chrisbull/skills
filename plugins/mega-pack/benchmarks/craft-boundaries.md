# Craft operator checks · 0.28.0

These are the eleven zero-based [scenarios](../collections/craft/cases.json) with misses at `579790a` (0.28.0). See the [current trial records](workflows.json) separately. The checks exercise specific operations, not a new judge run. The historical 46/57 stands.

| Index | What to do | What the local proof cannot establish |
| --- | --- | --- |
| 2 | For the bounce add one damped half-wave to `value`. For the slide keep `value` through the last key, then **replace** it with `loopOut("cycle")`. That function already samples keys; adding the position again doubles it. | Host doubles catch wrong samples, not native expression or interpolation errors. Run the guide’s before/after probe in AE. |
| 6 | Use an opaque master → AME H.264 VBR two-pass, 1080×1920/30, target 12–14, max 20 Mbps. Deliver ProRes 4444 RGB + Alpha separately. AE 22.x lacked queue H.264; compatible 23.0+ builds can offer it. | Decoding checks frames and alpha, not the installed Adobe encoder, target or pass count. Inspect the job settings. |
| 9 | Preserve the specified navy `#090d16`. With repaint approval use `#060f0f`; tint both editable neutrals to teal 190°, chroma 0.005–0.02. Reject malformed components before retinting. | Chrome’s sRGB pixels and opaque contrast do not approve a changed plate or prove contrast throughout a composited fade. |
| 10 | Use an OKLCH shorter-hue gradient and a registered color for the 200 ms button transition. Alternate the wash with ease-in-out, 12 s each way (8–20 s per leg). Fast motion competes with the headline like a screensaver. | Chrome timing and pause checks reject a 1.2 s leg. They do not establish a universally comfortable speed or other engines’ interpolation. |
| 23 | Spin linearly every 1.4 s; ease opacity 0.85 → 1 → 0.85 over 2.8 s. At 30 fps key 0°, 360°, 720° at 0, 42, 84 but encode only 0–83. Reduced: still unless the viewer chooses a 0.96–1 pulse, never rotation. Keep the 48-frame splash separate and play once. | Identical end **keys**, not duplicate video samples. CSS and sample checks are not a native app or Lottie player test. |
| 30 | Split each dot in two and drive the live count from the same exponent. A tree or sprout shows generic growth, not doubling. Inspect 32 → 64 split origins and the final 1,024 distinct centers. | Draw calls and pixels prove the mechanism, not how an audience interprets it. No generation service needed. |
| 31 | Identify the backing visually; remove only that reviewed shape. Size alone would also select the full-width near-white canopy. Preserve it and the white glint; check the bird pivot and hold. | This is a reproducible counterexample, not evidence of a past incident or clearance for an unseen SVG. |
| 32 | Seek frames 0–374 at 30 fps. Check 1080×1350 and 12.5 s after mixing; pad the ducking control, not the voice. For a cleared saved stream, reconstruct `delta.audio.data` in order and verify the MP3. | The browser scene, synthetic video with silent inputs and saved-stream import are separate proofs. No provider request, recorded narration or listening test. |
| 40 | Use one cleared 40 s take; leave `window.SCORE` undefined for an external mix. Measure actual onsets. Move editable picture hits, not the music, regenerate cues and check sync again. Flag locked conflicts. | Local import, silent HTML and a 40 s noise-tail check only. A credential is not permission. No provider, model, live stream, key handling or final musical sync verified. |
| 49 | Group the selected blur batch in one Undo with `finally`. Before a direct JSX file write, verify **Allow Scripts to Write Files and Access Network**; stop on unknown or off. Do not grant it for selection edits or assume every native save or render needs it. | Mock preferences and layers do not prove the internal key, disk access, native Undo or render results on an AE build. |
| 52 | Compare the same raised cup from front, three-quarter and profile. Choose three-quarter to separate wrist from face; profile directs gaze. Keep the bun, curved locks and thumb over the grip. | The sheet checks a constant cup height and changing facial projection, not a universal best pose. Inspect the silhouette at delivery size. |

## Current audio checks

The table above records the 0.28.0 boundary. From the plugin root, with the video prerequisites below plus the local macOS Samantha voice, run:

```sh
python3 -IB benchmarks/check_workflows.py --case craft-32 --case craft-40 --run
```

- **32:** The same 375-frame master now gets a second mix with spoken narration and a locally composed instrumental. Compare decoded speech and music in active speech windows, then check that music returns to half gain after the voice ends. Reject silent, unducked and switched beds. This is an offline alternative to requesting a live stream.
- **40:** Check the local 80 bpm score over 1,200 video frames at 30 fps. Measure both fades and the plateau. Reject flat fades and a shifted score. The separate calibration film checks moving a picture cut, not automatic beat detection for arbitrary music.

Both local mixes check stream starts and unchanged video packets. Neither proves a provider call or replaces listening. Original source holds and historical grades still apply.

## Run the proofs

From `plugins/mega-pack/runtime` use a writable `TMPDIR`, Python 3, Node, FFmpeg/ffprobe with libx264, AAC and MP3 encoding, installed Chrome and `MEGAPACK_TEST_PLAYWRIGHT` set to the absolute approved Playwright package directory. A skip is **not** a pass. The Node filters intentionally select only local fixtures.

```sh
python3 -B -m unittest -v \
  test_motion_work.MotionWork.test_complete_expressions_preserve_keys_then_replace_or_add_once \
  test_motion_evidence.MotionEvidence.test_rig_probe_detects_replaced_keys_and_double_counting  # 2
python3 -B -m unittest -v \
  test_motion_work.MotionWork.test_editor_alpha_round_trip_and_flattened_upload \
  test_motion_evidence.MotionEvidence.test_portrait_check_separates_probed_frames_from_operator_evidence  # 6
python3 -B -m unittest -v \
  test_craft_boundaries.CraftBoundaries.test_swatch_validation_precedes_retinting \
  test_craft_boundaries.CraftBoundaries.test_chrome_swatch_pixels_drift_and_false_pulse \
  test_motion_work.MotionWork.test_chrome_paints_color_feedback_drift_idle_and_reduced_states  # 9, 10, 23
python3 -B -m unittest -v \
  test_craft_boundaries.CraftBoundaries.test_spin_keys_preserve_direction_and_pulse_requires_consent \
  test_motion_evidence.MotionEvidence.test_chrome_painted_drift_pause_and_opt_in_loader \
  test_motion_work.MotionWork.test_lottie_vector_lockup_is_self_contained_and_symbol_leads  # 23
python3 -B -m unittest -v \
  test_art_evidence.Portraits.test_offline_pixels_actual_draws_timing_and_reverse_seeks \
  test_art_evidence.Portraits.test_independent_silent_portraits_preserve_reviewed_canopy_and_highlight  # 30, 31, 32, 40
python3 -B -m unittest -v test_craft_boundaries.CraftBoundaries.test_portrait_timeline_with_silent_stand_ins  # 32
node --test --test-name-pattern='^(preserves exact MP3 and WAV bytes|one complete SSE recording only)' ../tests/local-delivery.test.js  # 32, 40
node --test --test-name-pattern='^short narration does not discard' ../tests/animation-recipes.test.js  # 40
python3 -B -m unittest -v \
  test_motion_work.MotionWork.test_selection_batch_changes_pixels_setting_and_closes_one_undo \
  test_motion_evidence.MotionEvidence.test_write_guard_fails_closed_and_never_changes_preferences  # 49
python3 -B -m unittest -v test_craft_boundaries.CraftBoundaries.test_held_cup_changes_view_not_action  # 52
```
