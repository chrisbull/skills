<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Delivery specs

## Deliver one master to each platform

Decide the master before you animate. Re-cropping afterwards is where deliveries break.

1. List the ratios the distribution needs. If there is only one, animate natively to it. If there are several, build a 16:9 master with a centre 1:1 title-safe spine, and expect to re-layout, not merely crop, for 9:16.
2. Check each target's specification against the platform's current rules before you export.
3. Plan the cutdowns. Keep the hook and the payoff for a 6 or 15 second edit. Re-time the edit rather than just trimming it, and keep the brand and call to action.

Platform specifications:
- Instagram Reels: 9:16, 1080×1920, up to 90 s (3 minutes allowed), H.264 MP4 or MOV. Keep the action in the centre; the UI sits at the bottom and right.
- Instagram Feed: 4:5, 1080×1350 (or 1:1 at 1080×1080), up to 60 s. 4:5 gives the most screen space.
- Instagram Story: 9:16, 1080×1920, up to 60 s per card. Reserve about 250 px at the top and bottom.
- TikTok: 9:16, 1080×1920, 15 s to 10 min. Reserve the right column (about 120 px) and the bottom.
- YouTube: 16:9, 1920×1080 (or 3840×2160 for 4K), H.264 or H.265, high bitrate, with a .srt sidecar.
- YouTube Shorts: 9:16, 1080×1920, up to 60 s. The bottom holds the title and controls.
- Broadcast HD: 16:9, 1920×1080. Deliver ProRes 422 HQ unless the broadcaster specifies otherwise. Keep titles inside 90 percent (title-safe) and action inside 93 percent (action-safe). Meet the loudness target (R128 or A85), and include a textless master and a slate.
- Out-of-home or digital screen: match the vendor's pixel map exactly. Silent, with large type. Loops are often 10 to 15 s.
- Web hero: MP4 (H.264) plus WebM, a muted autoplay loop, compressed hard, with a poster frame and a fallback.

Bitrates: 1080p social, 8 to 12 Mbps H.264; 1080p high quality, 16 to 20 Mbps; 4K, 35 to 45 Mbps. Audio AAC at 320 kbps stereo, 48 kHz. Use ProRes 422 HQ, not H.264, for broadcast or archive.

Safe areas: on 9:16, keep titles out of the top 250 px and the bottom 250 to 400 px, and keep essential text inside the central 1080 × 1080. On broadcast, nothing critical goes outside the 90 percent title-safe area. If a platform overlays UI, the safe-area map decides the layout before the spec decides the export.

Repurposing a 16:9 master:
- To 1:1: crop the sides to the central 1080 px. Check for text near the left and right edges.
- To 9:16: crop to the centre and re-stack the elements vertically. Wide compositions break, so reflow the text and logos.
- To 4:5: a light side crop works if the action is centred.

Captions: for social, burn captions in, because most people watch muted and platform auto-captions are unreliable. Place them inside the caption-safe zone, above the bottom UI band, in high contrast, one or two lines, about one to two seconds per line, synced to speech. For YouTube long-form and broadcast compliance, supply a .srt or .vtt sidecar.

Accessibility: no meaning by colour alone, and no more than three flashes per second.

QC before handover: check the dimensions, ratio and duration of each target. Check that the first and last frames are clean, with no black flash. Check audio and loudness. Spell-check all text, and hold the legal text long enough to read. Check the logo and colours. Make sure nothing critical sits under platform UI. Check the captions for accuracy. Match the codec and bitrate. Play each file on a machine that has never seen the project. Follow the file-naming convention, and flag the final version.

Handover folder: final exports; captioned versions with .srt or .vtt files; textless masters; stills; and a README that lists every deliverable, its spec, and each font, music and stock licence with its usage scope.

Check: each target's dimensions, codec and bitrate are verified; the first and last frames are clean; the safe areas are respected; captions are accurate and inside the caption-safe zone; the file plays on a fresh machine; the handover folder is complete, with licences.

Done when every target is verified against its platform spec, and the handover folder is complete.
