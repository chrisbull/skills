<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Export from After Effects

## Work in After Effects: rig, export, speed up and organize

**Choose by what must survive export.** Lock the frame range, rate, aspect, color and sound. If the editor needs editable text or layers, deliver a template or collected project, not a flattened video.

- **Transparent overlay:** Render Queue → QuickTime → ProRes 4444 → **RGB + Alpha**, or PNG sequence. Check over white and black in the receiving editor. Standard H.264 MP4 output cannot carry alpha: transparent pixels flatten, often to black. Change codec and channels; changing the matte cannot restore missing alpha.
- **Opaque upload:** master to ProRes first. Composite over the intended background for the upload, never bake it into the editor's overlay. Queue the master in **Adobe Media Encoder (AME) → H.264 → VBR, 2 pass** (software encoding if needed). Set Reels to **1080×1920 at 30 fps, 12–14 Mbps target / 20 max**; for YouTube **1920×1080 at 30 fps, 10–16 / 20 Mbps**, leaning toward 16. Reframe, don't stretch. Never start the MP4 from another H.264 encode.

**Which engine?** Check the installed version and Render Queue → Output Module → Format. Adobe removed native H.264 from the queue for a period and restored it in **After Effects 23.0**. Don't confuse the presence of H.264 with support for a particular pass count.

| AE version | H.264 in the native Render Queue? | Route for this two-pass MP4 |
|---|---|---|
| 22.x | No. Render the master, not an MP4, in the queue. | Open the opaque master in AME. |
| 23.0+ | Yes, where available in the installed build. Direct output can suit a one-pass review. | Still use AME for VBR, 2 pass; inspect the summary. |

For both deliveries, keep a single lower-third precomp. Render it alone with alpha for the editor. Nest it above the intended background in a portrait comp for the opaque master. In AME confirm **1080×1920**, square pixels, progressive scan, the approved rate, H.264 and VBR, 2 pass. Try Software Encoding if the pass control is missing; if still unavailable, disclose the actual mode rather than calling it two-pass. At 13 Mbps video plus 256 kbps audio a 15 s upload is about 24.86 MB before overhead; use the decoded file to check dimensions, duration and caption clearance.

For other work, open the permitted playbook with `playbook_read`: `craft:after-effects-rigging` for expressions, Graph Editor, MOGRT and Lottie; `craft:after-effects-performance` for previews, renders or crashes; `craft:after-effects-project` for relinking, Collect Files and selection scripts. Respect disabled results. Before using bundled tools read `runtime/media.md`; inspect `batch-rename.jsx`, `sequential-offset.jsx` or `apply-effect-to-layers.jsx` in `$media/after-effects/scripts/` before running one.

### Sign off the two outputs separately

For the 30 fps portrait job record **AE major version / H.264 visible in Output Module / actual engine / encoding mode / target and maximum / expected frames**. Example: `22 / no / AME / VBR, 2 pass / 13 and 20 Mbps / 450`. On 22.x H.264 was absent from Render Queue, so make the MP4 in Adobe Media Encoder. On 23.0+ confirm the local Format menu before offering a direct review MP4. Still send the master to AME for this final two-pass recipe. Save the encoder summary: pass count, target bitrate and engine **cannot** be proven by decoding the file.

For a local MP4, inspect `ffprobe -v error -select_streams v:0 -count_frames -show_streams -of json reel.mp4`. Pass its first `streams` entry and the operator record to this Python check. It tests this delivery contract, not all valid H.264 files. `review=True` permits a clearly labeled review encode, not final approval.

```python
from fractions import Fraction

def check_reel(stream, frames, *, ae_major, native_h264, engine, two_pass, review=False):
    if type(review) is not bool or type(two_pass) is not bool or type(native_h264) is not bool:
        raise ValueError('Confirm the encoder settings as booleans, not text')
    if engine == 'RQ':
        if ae_major < 23 or native_h264 is not True or review is not True:
            raise ValueError('Use the verified master in AME for this job')
    elif engine != 'AME':
        raise ValueError('Record the actual encoder')
    if not review and two_pass is not True:
        raise ValueError('Check VBR, 2 pass in the AME summary')
    if (stream['codec_name'] != 'h264' or (stream['width'], stream['height']) != (1080, 1920)
            or stream['sample_aspect_ratio'] != '1:1' or stream['field_order'] != 'progressive'
            or Fraction(stream['avg_frame_rate']) != 30 or frames < 1
            or int(stream['nb_read_frames']) != frames):
        raise ValueError('Check codec, portrait framing, cadence and range')
    return frames / 30
```

For example, `check_reel(stream, 450, ae_major=22, native_h264=False, engine='AME', two_pass=True)` should return 15 seconds. Missing fields or invalid numbers are not a pass. Play the result to check cadence, crop and captions; an average rate doesn't prove uniform frame timing. For the editor's separate ProRes 4444 file, inspect the decoded alpha as described below. An opaque MP4 passing this check says nothing about the overlay.

### One source of truth for every delivery

If “lossless” means a **production master**, use Render Queue → QuickTime → **ProRes 422 HQ** for opaque editorial or **ProRes 4444** for a colorist, fine chroma detail or alpha. Select the profile, not an upload bitrate. These are high-quality mezzanines, **not** mathematically lossless picture compression.

**Identical samples required?** Instead deliver a lossless sequence at the agreed precision and working space. For linear 32-bit float plates use full-float OpenEXR with ZIP, not half-float or a lossy EXR mode. Compare decoded channels, including alpha, against the reference before any display transform. Lossless compression cannot undo quantization, premultiplication or a prior color conversion. Keep the upload on a separate branch from the original comp or verified master.

Use Composition → Add to Render Queue (RQ) for the master. Set Render Settings to the intended range, full resolution, approved frame rate and proxy policy. Check **Output Module** separately for format, codec, channels, depth, color conversion and audio. Add a second output module to the same item for a parallel frame sequence if useful. Choose fresh destinations; a sequence needs an empty folder, a numbering convention and the intended import fps.

| Request | Starting point | What to check |
|---|---|---|
| Offline / lightweight edit | ProRes 422 Proxy / LT | Replace drafts before mastering. Regular 422 or ProRes 422 HQ suits an opaque edit master; no 422 variant carries alpha. |
| Grade, fine colored edges or transparent overlay | QuickTime ProRes 4444; ProRes 4444 XQ for a demanding high-dynamic-range pipeline | Confirm depth, transfer and channels with the colorist. ProRes picture compression is not mathematically lossless. |
| Lossless frames / VFX | PNG or 16-bit TIFF with lossless compression, or half/float OpenEXR for a specified linear workflow | Agree precision, compression, primaries, alpha association and frame numbering. Do not bake the viewing LUT into the plates. Deliver audio separately if required. |
| Broadcast | Follow the broadcaster's sheet, e.g. 422 HQ with PCM 48 kHz | Check field order, levels, channel assignments, loudness and duration. A web preset isn't a substitute. |
| Review or platform upload | A single H.264 MP4 encode from the master in Adobe Media Encoder (AME) | Preserve cadence and crop, tag SDR Rec.709 where specified; for sound use the requested track, e.g. stereo AAC 48 kHz at 256 kbps. Disable audio for silent output. |

If linking the composition to AME fails, queue the verified master file instead. For an overlay derived from the same master, keep the transparent original and flatten only the delivery copy.

### Black rectangle or halo? Separate missing alpha from misread alpha

1. Toggle the comp transparency grid. Hide any unintended solid or baked background. Put a half-opacity, soft-edged test shape at one edge. If the comp is opaque already, no codec will fix it.
2. Ordinary H.264 MP4 delivery discards transparency. **MP4 is a container**, not a guarantee of channel support. If the output lost alpha, switch codec and channels, not matte color. For an editor choose QuickTime → Format Options → Apple ProRes 4444, Channels **RGB + Alpha**, a depth with alpha such as **Millions of Colors+** or a supported higher depth. A PNG sequence with RGB + Alpha is an alternative.
3. Agree the interpretation. **Straight (Unmatted)** keeps foreground RGB separate. **Premultiplied (Matted)** includes the matte contribution; report its color and match it on import. Half-transparent white over black stored against a black matte has RGB about half strength. Reading that as straight attenuates it twice. If the silhouette is present but has dark or light edges, correct footage interpretation before re-rendering.
4. Re-import and examine the alpha channel at an empty pixel, the feather and the opaque center. Composite over both black and white in the destination app; a player showing black alone proves nothing. Compare text and transparent edges at 100%.

### Transparent web loop

Make a ProRes 4444 or PNG master. From a verified straight-alpha input use an alpha-capable local encoder for VP9/WebM. For example, in a fresh working folder with reviewed local media and an installed libvpx build:

```sh
ffmpeg -nostdin -n -protocol_whitelist file -i master.mov -map 0:v:0 -an -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 overlay.webm
```

For Safari/iOS also make an HEVC **with alpha** MOV using an encoder that explicitly exposes alpha; ordinary HEVC is not enough. Try this pair with an approved transparent poster for the static state. Start playback only when motion is allowed. On reduced motion or decode failure, show the still instead.

```html
<video controls muted loop playsinline poster="overlay.png">
  <source src="overlay.mov" type='video/quicktime; codecs="hvc1"'>
  <source src="overlay.webm" type='video/webm; codecs="vp9"'>
</video>
```

Start from the poster; use the native controls to play and pause with keyboard or pointer. Do not start motion automatically. Check the actual codec tags and served MIME types. Source order and `canPlayType` cannot prove transparency. Test the selected source on Safari/iOS and Chrome/Firefox over a moving checker, including the loop seam. If a player chooses an opaque decode, serve the tested variant explicitly or use the poster. Don't approve web output in QuickTime alone.

### Size the compressed deliverable

Set the frame rectangle explicitly; inspect the export summary instead of trusting Match Source. Try VBR two-pass when available for final H.264 uploads. Some encoders require software mode for two passes. These are starting target / max rates in Mbps, not platform requirements:

| Output | Target / max |
|---|---|
| 720p30 | 5–8 / 10 |
| 1080p30 / 1080p60 | 10–16 / 20 or 16–24 / 30 |
| 3840×2160 at 30 / 60 | 35–45 / 55 or 50–68 / 80 |
| Reels or similar portrait, 1080×1920 at 30 | 12–14 / 20; reframe, don't stretch |
| Square 1080×1080 or 4:5 feed 1080×1350 at 30 | 10–12 / 16; recheck caption margins |

Lean high for grain, action or a YouTube/Vimeo transcode, low for flat graphics. For a file cap estimate `MB ≈ seconds × (video Mbps + audio Mbps) / 8`, then allow for overhead. For tiny animations compare WebM with a reduced-palette GIF; GIF cannot preserve a feathered alpha edge. Compare Maximum Render Quality on a scaled detail and Maximum Depth on gradients rather than enabling expensive options blindly.

Play the encode at delivery size. With the bundled guide's prerequisites, `"$media/scripts/probe-mp4.sh" review.mp4 1920x1080 30` checks size and approximate rate; **read** the codec and duration too. Inspect the first and last frames, action, levels, sync and color tags separately. Report the master, derivatives, settings, actual checks and any untested device or missing encoder.
