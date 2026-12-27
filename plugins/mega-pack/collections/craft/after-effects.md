<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Export from After Effects

## Export an After Effects piece with the right codec and alpha

Choose the engine first. The Render Queue (Composition → Add to Render Queue) makes masters and intermediates: ProRes, image sequences, lossless and alpha. Adobe Media Encoder (Composition → Add to Adobe Media Encoder Queue) makes delivery files: H.264, H.265 and social presets. H.264 output was removed from the Render Queue, so make the MP4 in AME.

Work through this order:

1. Transparency for an editor: ProRes 4444 from the Render Queue. For a smaller file, a PNG or TIFF sequence.
2. Transparency on the web: ship two files, HEVC with alpha (`.mov`, for Safari and iOS) and VP9 with alpha (`.webm`, for Chrome and Firefox). Put both in one `<video autoplay loop muted playsinline>` element, with a `video/quicktime` source and a `video/webm` source.
3. No alpha, final delivery or upload: H.264 MP4 from AME, VBR two-pass.
4. No alpha, editorial handoff: ProRes 422 HQ from the Render Queue. For mastering or grading, ProRes 4444.

**A black background means the codec, not the matte.** H.264 cannot store alpha. Change the codec first; switching the matte does nothing.

### Render ProRes 4444 with alpha

In the Render Queue, click the Output Module, then set format QuickTime, codec Apple ProRes 4444, Channels RGB + Alpha, and Depth Millions of Colors+ (the `+` is the alpha). Use Color Premultiplied (Matted) unless the next app asks for Straight (Unmatted).

Premultiplied with black is the safe default for an NLE handoff. Straight alpha gives the cleanest edges on re-composite, but few apps import it correctly.

### Render a PNG or TIFF sequence with alpha

Set the format to PNG (or TIFF) Sequence, Channels RGB + Alpha, into an empty folder, because each frame is one file.

### Make a WebM with alpha

AME does not reliably write alpha WebM. Render ProRes 4444 or PNG from AE, then encode with `ffmpeg -i master.mov -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 out.webm`. Without `yuva420p`, the WebM has no transparency.

### Set bitrate for H.264 in AME

Use VBR two-pass. Target and maximum: 720p30 5 to 8 and 10 Mbps; 1080p30 10 to 16 and 20; 1080p60 16 to 24 and 30; 4K30 35 to 45 and 55; 4K60 50 to 68 and 80. Lean high for YouTube and Vimeo, which re-encode, and for high-motion or grainy footage. Lean low for flat motion graphics. For a tiny looping clip with few colours, prefer WebM over GIF: GIF is large, dithered and has no soft alpha. ProRes exports on Windows need no extra codec. Vertical social files at 1080×1920 run about 12 to 14 Mbps. Set that resolution explicitly; a 16:9 preset will not give you a vertical file.

Quick targets: editor handoff, ProRes 422 HQ; master or alpha, ProRes 4444; client review, H.264 at 10 to 16 Mbps; compositing frames, PNG or 16-bit TIFF; VFX pipeline, OpenEXR 32-bit float. Master to ProRes or lossless and make one H.264 from that master; never H.264 from H.264. Several outputs can come from one Render Queue item, with one Output Module each.

### Check before you queue

- Confirm VBR two-pass is set; presets sometimes default to one pass.
- Confirm Match Source has not downscaled the output or dropped the bitrate to the source clip's.
- For scaling-heavy comps, turn on Render at Maximum Depth and Use Maximum Render Quality.
- Do not render in AE and AME at once; they compete for RAM and cores.

### Export Lottie (Bodymovin)

Use only features Lottie supports reliably: shape layers, solids, transforms, masks, track mattes, parenting, basic gradients, trim paths and simple repeaters. Avoid or bake blend modes, most native effects, layer blurs, 3D layers and cameras, and time remapping. Test expressions on the target renderer, since lottie-web, lottie-ios and lottie-android differ.

Steps: open Window → Extensions → Bodymovin; select the comp; set the destination; enable Glyphs and Hidden only if needed; export images or base64 assets; render `data.json`. Preview it in a Lottie player and check the file size and that masks and mattes survived. On the web, load it with lottie-web: `renderer: 'svg'`, or `'canvas'` for heavy fills, with `loop` and `autoplay`.

### Done when

The engine, codec, channels and alpha match the target, and a test frame is checked in the destination player (Chrome for web, not QuickTime).
