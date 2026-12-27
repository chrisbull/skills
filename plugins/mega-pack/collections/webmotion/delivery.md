<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Delivery specs

## Deliver one master to each platform

Start with the approved placements. Return a delivery schedule, a cutdown plan and a dated handover manifest with QC results. Make one row per actual file, including textless, sidecar, language and still variants. Reuse the output ID from the brief and quote. Treat all presets as planning examples, **not current platform limits**. Obtain the destination's dated spec and overlay before committing; flag missing limits or unconfirmed ad slots rather than certifying a pass.

```text
DELIVERY ROW [output ID] · [placement / paid or owned / region / language / version]
Spec [issuer / revision / checked date] · slot [exact duration or max] · size limit [bytes]
Source [master / edit] → [crop or rebuild / cut beats / estimate / owner / due date]
Picture [pixels / ratio / fps / scan / frame count / colour / container / codec / bitrate]
Audio [absent or channels / rate / codec / bitrate / loudness / peak limit]
Safe areas [overlay / margins / legal hold] · captions [burned or sidecar ID / language]
Extras [poster / slate / textless / other IDs] · rights [scope / expiry] · approval [who / date]
```

### Choose the master before animation

For one shape work natively. For several shapes, treat the central 1:1 square of the 16:9 layout as a title-safe spine for the message, subject, logo and CTA. It is a starting composition, not a guarantee against overlays. Price the reflow and caption pass as work. Use the tighter of the measured overlay and the project safety margins.

| Conversion | Work and review at target size |
|---|---|
| 1920×1080 → 1:1 | Preview the middle 1080 px (x=420–1500); allow at least 54 px inside each square edge. Check logos throughout the move. |
| Wide → 4:5 feed | A full-height HD crop keeps only 864×1080. Recompose from high-resolution layers for 1080×1350; allow about 5% side padding and inspect the feed crop. |
| Wide → 9:16 | Rebuild at 1080×1920. Stack the heading above the enlarged subject, wrap the line, move the corner logo and CTA inwards, retime holds and check on mute. |
| Wide → 2.39:1 | Reframe top and bottom; check faces, legal lines and titles before adding any requested letterbox. |
| Long → 15 s / 6 s | At 15 s hook in the first 1–2 s, retain proof and payoff, recut transitions. At 6 s choose one beat with brand and readable CTA. Don't truncate a disclaimer. |

### Fill the placement sheet

These are example edits and encoding starting points, not guaranteed upload windows. Verify the current length and file-size limits for each ad or organic placement. For 1080p social start with H.264 MP4 at 8–12 Mbps, AAC stereo 48 kHz at 320 kbps where accepted. Match the approved cadence, e.g. 24, 25 or 30 fps; don't silently convert. Confirm any MOV alternative with the destination.

| Placement | Example edit and frame | Check before export |
|---|---|---|
| Instagram Reels | 15 s vertical, 9:16 at 1080×1920 | Caption, account and action overlays; check the cover crop separately. |
| Instagram Feed | 30 s, 4:5 at 1080×1350 or 1:1 at 1080×1080 | Prefer the taller frame when allowed; preview both feed and grid crops. |
| Instagram Stories | 15 s card, 9:16 at 1080×1920 | Confirm card boundaries. Keep brand and CTA clear of top and bottom controls. |
| TikTok | 15–60 s vertical, 9:16 at 1080×1920 | Protect the right-hand icon strip and bottom captions, including the paid CTA. |
| YouTube Shorts | 30 s vertical, 9:16 at 1080×1920 | Try 10–15 Mbps and review the bottom title and controls over the last beat. |
| YouTube long form | 16:9 at 1920×1080 or 3840×2160 | Try high-quality H.264 MP4 at 16–20 Mbps for HD or 35–45 Mbps for 4K. Confirm H.265 or ProRes acceptance if used. Supply corrected closed captions (.srt or .vtt as accepted), a descriptive title and transcript. |
| Broadcast HD | Exact contracted slot; 16:9 at 1920×1080 if specified | Request the station sheet. Match cadence (e.g. 25 or 30000/1001 fps), scan, field order and codec (often ProRes 422 HQ, sometimes XDCAM/IMX). Confirm the caption delivery method, slate, bars/tone and textless requirements. |
| Out-of-home signage | Vendor pixel map and bleed; e.g. a 10 s loop | Match the display controller's exact format, such as H.264 MP4 or ProRes. Check large type at viewing distance. Omit audio unless specified. |
| Web hero | Responsive crop; e.g. an 8 s muted loop | Try a compressed H.264 MP4 plus VP9 WebM at 2–6 Mbps. Provide a poster and pause control. Show the still for reduced motion or blocked autoplay. |

**HD broadcast master.** Prefer ProRes 422 HQ over H.264 for the master. Keep the compressed social encode separate. Use a provisional 90% title-safe / 93% action-safe template at 1920×1080: inset titles 96 px horizontally and 54 px vertically; allow at least 68 and 38 px for action. The station's current sheet overrides both format and margins. Verify channel mapping and measure true peak and loudness against the supplied limits, e.g. EBU R128 −23 LUFS or ATSC A/85 −24 LKFS.

**Caption carriage.** Include a corrected, language-labelled .srt or .vtt sidecar for each captioned broadcast cut in the client handover, paired by output ID and version. This does not establish station compliance. Confirm the station's required separate file or embedded captions, service, language, frame rate and starting timecode, including any slate offset. Decode the actual delivery file with the required caption service selected, or load the required sidecar against that file. Check text and sync at the first, middle and final cues. Record evidence per ID; if the spec, decoder or verification is missing, mark carriage unverified and hold broadcast release. Only the station can confirm acceptance.

**Check the size budget.** Video plus audio Mbps × seconds ÷ 8 estimates decimal MB before overhead. An 8 s silent web loop at 4 Mbps is about 4 MB. Measure the actual file. Check any authorised transcode for softness and colour shifts; never upload just to test without consent.

### Check overlays and captions

On 1080×1920 reserve about 250 px above and 250–400 px below, plus roughly 120 px on TikTok's right. Intersect the centre square (y=420–1500) with that mask: a word ending at x=1000 can still hit the rail starting at x=960. Check bounding boxes at motion extremes. For muted social feeds, burn open captions above the controls in one or two high-contrast lines, timed to speech and tested for reading time. Start around one to two seconds for a short line and extend for dense copy. Don't stack platform captions over a burned-in version.

For a repeatable overlay check, draw a guide rectangle in output pixels, origin at top left. Scale the guides to the destination and compare the full bounds of moving text, not just its centre. Examples before tighter placement-specific insets:

| Guide | Left, top → right, bottom (exclusive) |
|---|---|
| Vertical centre square minus the 120 px right rail | (0, 420) → (960, 1500); add side padding |
| Feed, 5% side inset | (54, 0) → (1026, 1350); also reserve measured top/bottom controls |
| Square, 5% inset | (54, 54) → (1026, 1026) |
| HD broadcast titles, inner 90% | (96, 54) → (1824, 1026) |

### QC and handover

Check the delivered encode, not just the timeline. Report pass, fail or unverified per ID with evidence. Hold failed or required-but-unverified outputs. The shared helpers in `runtime/media.md` can sample frames and probe MP4 dimensions and approximate fps; they do not certify the file.

- [ ] Compare actual bytes, stream properties, frame count, cadence and duration with the row. Play start to end, including the loop seam: no stray black, repeated or missing frames, frozen layers or compression damage. Check colour/gamma outside the editor and play on a second machine.
- [ ] Confirm expected silence or listen for clipped peaks, buried dialogue and sync. Measure required loudness. Check spelling, prices, URLs, legal holds, brand colours, lockup and clear space against the approved version. No temporary assets.
- [ ] Review captions for accuracy, sync, contrast and clipping with overlays on. Watch muted. Keep meaning independent of colour. Avoid flashes; never exceed three in a second. Verify each sidecar opens with its intended cut.
- [ ] Build a clean dated package with only approved versions in exports, captioned/sidecars, textless masters and stills. Use e.g. `workshop_reel_9x16_15s_en_v03_20260518_captioned.mp4`; distinguish clean, textless and broadcast files. Match each final filename to the manifest and leave earlier drafts outside it.
- [ ] Include sources only if contracted. Collect used dependencies into the handoff, not the working project; list application and plug-in versions, non-transferable fonts and acquisition instructions. Don't redistribute restricted assets. Reopen on another machine, relink from the package and test a render. Check rights, release authority and agreed payment conditions before transfer.

```text
HANDOVER [project / date / approved version / contact] — README
[output ID] → [final filename / folder / placement / actual spec / caption ID / notes]
QC [ID / checks / evidence / exceptions / reviewer / date / release status]
Final usage [media / territory / term / exclusivity / renewal contact]
Licence [asset / font, stock, voice or music / holder / permitted use / territory / expiry / transfer limits]
Source [excluded or path / versions / dependencies / relink test / outstanding items]
Receipt [recipient / version / confirmation date]
```
