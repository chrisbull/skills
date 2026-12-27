<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Export from After Effects

## Work in After Effects: rig, export, speed up and organize

**One master, two deliverables.** Make a Render Queue master first. Use ProRes 4444 for a grading handoff or RGB + alpha, or ProRes 422 HQ for editorial without alpha. Neither is mathematically lossless; ask the colourist to confirm a true lossless codec or image sequence if bit-exact recovery is required. Feed that master to Adobe Media Encoder for H.264 MP4, not an earlier H.264 delivery file. Avoid a second lossy generation. Check frame rate, aspect, colour and the transparent file over a contrasting plate. Older After Effects versions removed Render Queue H.264; modern versions can offer it. Do not misdiagnose a working exporter as missing.

Make the mezzanine master first in Render Queue, normally ProRes 4444 for a grading handoff or alpha. It is a high-quality intermediate, **not** mathematically lossless. Agree a true lossless format with the colourist if exact preservation is required. Feed the master to AME once for the upload, never re-encode a review MP4.

After Effects is GUI software, so this section gives ready-to-paste expressions, rig setups, export checklists, diagnostic flows, naming schemes and ExtendScript. Route the request first:

| If the user wants to | Do this |
|---|---|
| Write or debug an expression, rig sliders and nulls, build a MOGRT, export to Lottie | Expressions and rigging below |
| Choose a codec or container, export with alpha, fix a black background, set bitrate | Export below |
| Fix slow previews, slow renders, crashes, freezes or out-of-memory | Performance below |
| Organize the project, relink missing footage, set naming or folders, batch-automate | Project hygiene below |

**Expressions and rigging.** Expressions are JavaScript evaluated on the property they are pasted on. `value` is that property's value, `time` is comp time in seconds, and `index`, `thisLayer` and `thisComp` are in scope. An expression overrides keyframes unless it incorporates `value`.

```js
wiggle(2, 30);            // 2 wiggles a second, amplitude 30 (property units)
loopOut("cycle");         // repeat the keyframed range forever; "pingpong", "offset" or "continue"
seedRandom(index, true);  // stable but unique per layer, before random() or wiggle()
thisComp.layer("Lead").transform.position.valueAtTime(time - 0.2 * index);  // staggered echo
```

Add an inertial bounce (overshoot and settle after the last keyframe) with the same pattern. Rig controllable motion by adding a null with Slider, Checkbox, Color, Angle or Point control effects, then referencing them from other layers and parenting transforms, so one null drives many layers:

```js
ctrl = thisComp.layer("Controls");
amt  = ctrl.effect("Intensity")("Slider");   // Checkbox gives 1 or 0, Color gives [r,g,b,a]
value * amt;
```

Expose the controls with Window → Essential Graphics, then Export Motion Graphics Template (.mogrt) for Premiere or AE editors.

**Export.** Two engines, and choosing the wrong one causes most export confusion:

- Render Queue (RQ): masters and intermediates, such as ProRes, image sequences, lossless and alpha.
- Adobe Media Encoder (AME): delivery, such as H.264 MP4, H.265 and social presets. Older CC releases removed native H.264 from Render Queue; newer releases restored it. Check the installed version. Use AME here for consistent delivery settings.

H.264 and MP4 cannot store alpha, so a transparent comp exported to H.264 fills with black. That is the classic "black background" complaint, and the fix is the codec, not the matte.

1. Transparency for an editor: ProRes 4444 from the RQ, or a PNG or TIFF sequence for a smaller file.
2. Transparency on the web: ship HEVC with alpha (`.mov`, for Safari and iOS) and VP9 with alpha (`.webm`, for Chrome and Firefox) in one `<video autoplay loop muted playsinline>` element.
3. No alpha, final delivery or upload: H.264 MP4 from AME, VBR two-pass.
4. No alpha, editorial handoff: ProRes 422 HQ from the RQ. For mastering or grading, ProRes 4444.

For ProRes 4444 with alpha, set the Output Module to QuickTime, codec Apple ProRes 4444, Channels RGB + Alpha, and Depth Millions of Colors+ (the `+` is the alpha). Use Color Premultiplied (Matted) unless the next app asks for Straight (Unmatted). For a PNG or TIFF sequence, set the format and Channels RGB + Alpha into an empty folder. AME does not reliably write alpha WebM, so render ProRes 4444 or PNG from AE, then encode with `ffmpeg -i master.mov -c:v libvpx-vp9 -pix_fmt yuva420p -b:v 0 -crf 30 out.webm`. Without `yuva420p`, the WebM has no transparency.

For H.264 in AME, use VBR two-pass, target and maximum: 720p30 5–8 and 10 Mbps; 1080p30 10–16 and 20; 1080p60 16–24 and 30; 4K30 35–45 and 55; 4K60 50–68 and 80. Lean high for YouTube and Vimeo, which re-encode, and for high-motion or grainy footage. Lean low for flat motion graphics. Vertical social files at 1080×1920 run about 12 to 14 Mbps; set that resolution explicitly, since a 16:9 preset will not give a vertical file. For a tiny looping clip with few colours, prefer WebM over GIF, which is large, dithered and has no soft alpha.

Quick targets: editor handoff, ProRes 422 HQ; master or alpha, ProRes 4444; client review, H.264 at 10 to 16 Mbps; compositing frames, PNG or 16-bit TIFF; VFX pipeline, OpenEXR 32-bit float. Master to ProRes or lossless and make one H.264 from that master, never H.264 from H.264.

Before you queue: confirm VBR two-pass is set, since presets sometimes default to one pass. Confirm Match Source has not downscaled the output or the bitrate. For scaling-heavy comps, turn on Render at Maximum Depth and Use Maximum Render Quality. Do not render in AE and AME at once, because they compete for RAM and cores.

**Performance.** Work top-down by symptom, cheapest fix first, and stop when it clears. Most settings are in Edit → Preferences (Windows) or After Effects → Settings (Mac).

- Slow previews: half or third resolution, then Multi-Frame Rendering, then raise RAM allocation (leave about 6 GB for the OS), then adaptive fast previews, purge the cache, put the disk cache on SSD or NVMe, solo heavy layers, and proxy heavy comps.
- Slow renders: confirm MFR is on, use the RQ for masters and AME for delivery, hardware-decode H.264, pre-render slow precomps, cheapen effects, and transcode long-GOP footage to ProRes.
- Crashes and freezes: purge the cache and empty the disk cache, update NVIDIA Studio (not Game Ready) drivers, reset preferences on launch, remove third-party plugins, free disk space, toggle MFR if it is the cause, and roll back AE after a bad update.

**Project hygiene.** Keep projects organized, portable and automatable.

- Folders: numbered bins (`01_Comps`, `02_Precomps`, `03_Footage` and on to `99_Old`) for a stable sort order.
- Naming: `PROJECT_section_descriptor_v01`; precomps start `PRE_`; rename solids and nulls to their role (`CTRL_master`). Avoid spaces and special characters, for farm and cross-OS safety.
- Broken links: AE references footage by path, so moving files breaks links. Double-click a missing item and choose Replace Footage → File to relink a whole folder at once; list them with File → Dependencies → Find Missing Footage. Always hand off with File → Dependencies → Collect Files, never a bare `.aep`.
- ExtendScript (`.jsx`): wrap batches in `app.beginUndoGroup()` and `app.endUndoGroup()`, and apply effects by matchName (for example `"ADBE Gaussian Blur 2"`), not the display name. Ready scripts are `scripts/batch-rename.jsx`, `scripts/sequential-offset.jsx` and `scripts/apply-effect-to-layers.jsx`.

**Done when** the engine, codec, channels and alpha match the target; a test frame is checked in the destination player (Chrome for web, not QuickTime); each expression or rig reads its control from one null; and the project hands off with Collect Files.
