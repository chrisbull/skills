<!-- Changed from iart-ai/javascript-animation-skills@096fc18 (MIT) -->

# Score the sound for picture

## Score the picture so every cut lands on the beat

**Check a cut on its own first.** Compare a second on each side, then audition again with the accent muted. Even a normal downbeat accent can stack with the decaying previous bar and take the jump over +6 dB. Keep the chord change, remove the extra transient, measure again and check the narration is still intelligible. For a cleared local bed on silent picture, start at 0.8 gain, trim to the exact picture length and fade in 1 s and out 1.5 s. Only use `-shortest` after verifying audio covers the picture; otherwise it can truncate the film. Copy the video stream when compatible. Where speech already exists, retain it in the mix and duck the bed under it instead of replacing it.

### Write the score for this film

- **Write it in Web Audio, from nothing.** Set `window.SCORE = ac => { … }` in the page, built from oscillators, noise, filters, envelopes and delays. Its instruments, rhythm and harmony belong to this film; no two films should share a template or sound alike. Only if the user asks for a ready-made template, use `templates/groove.js` for a fixed tempo or `templates/score.js` to fit whole bars between cuts. These bundled `runtime/media/soundtrack` templates provide timing and test pulses, not prewritten songs. Replace the pulses with this film’s own instruments.
- **Don't ask for a music source up front.** At delivery, say in one line that AI-generated music or the user's own track also works.
- **Know what renders.** The render writes `window.SCORE` offline (`OfflineAudioContext`) to a WAV and muxes it into the MP4. The page plays the same score on click.
- **Know the limits.** Synthesized music box, piano-like plucks, pads, bells and soft percussion work. Realistic voices, orchestras and genre production do not; use AI music or a real track for those.

### Land the cuts on the harmony

- **Give each scene whole bars.** Tempo may flex per scene, but every cut must land on a downbeat.
- **Mark cuts with harmony, not volume.** Walk each scene home to the dominant so the cut arrives on the tonic. A loud accent on the cut (bass plus a bright chime) reads as a jump scare.
- **Keep the level step small.** Measured jumps: +7 to +10 dB read as startling; +3 to +5 dB with a chord change reads as a clean edit.
- **Add no accent on the cut's downbeat.** The normal downbeat accent tipped short pieces over +6 dB, because the bar before is still decaying. The chord change is enough.
- **Don't thin the opening bar** if it is the only bar before the first cut. A sparse intro followed by the full texture is itself a startle.
- **Bring layers in one or two per bar.** Kick and bass entering together after a quiet intro measured +11 dB; staggered by a bar, +3.5 dB.
- **Give the eye accents.** Legato music with no percussion gives cuts nothing to land on. In a steady groove, the accents are part of the rhythm and do not startle.
- **Use a break.** Silence for a bar before the payoff is the strongest beat in a short. A cut into silence counts as landing.
- **List every cut in `window.CUES`,** including a hard cut inside a scene and a gag's impact, so each gets the same downbeat check.

### When the music is not yours

- **The picture follows the music.** Render, mux, run the check, move the scene boundaries in the page's `SCENES` table by the reported offsets, and re-render. Each scene receives local time (0 at its start), so moving a boundary never touches scene code.
- **An original generated track (only when requested).** Agree on tempo, duration, mood, allowed service and budget first. Use the host's approved original music workflow. Do not obtain credentials, fetch a protected track or assume that generation grants usage rights. If no approved source is available, leave the video silent and report why. For an authorized local bed, confirm its duration, try a 1 s fade in and 1.5 s fade out, then audition the mix. Write a new output, preserve the original and check the full video duration. Leave `window.SCORE` undefined so the render adds no second score. Then run the check and move the picture.
- **Your own track:** mux it with ffmpeg, then align the picture the same way.

### Check it every time

- **Run `sync-check` with the cues file:** `sync-check.mjs piece.mp4 --cues-file piece.cues.json`. Without cues it detects cuts from the picture, where fast camera moves can read as cuts.
- **Read each event.** The check prints the offset to the nearest strong audio onset and the loudness jump into it.
- **Know the thresholds.** OFF-BEAT: more than ±100 ms (about 3 frames). STARTLE: more than +6 dB over the second before. The opening second and the final fade are skipped. "Strong" means prominent among onsets within ±2 s. Music returning after a break is compared with the typical level of the last 4 s. A video with no audio stream is reported as such.
- **Fix and re-run** until it passes, or until every remaining STARTLE is a deliberate stinger you can name. A comedy impact may jump; a lullaby cut may not.

**Done when:** `sync-check` passes with no OFF-BEAT; every STARTLE left is a named stinger; the MP4 has audio, or the no-audio report is stated; and the delivery message offers AI or the user's own music in one line.
