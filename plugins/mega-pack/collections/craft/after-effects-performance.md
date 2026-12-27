<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Speed up and stabilise After Effects

## Fix slow previews, slow renders and crashes in After Effects

Separate throughput from stability. A slowdown calls for checking available memory per active core; a crash that occurs only with MFR calls for disabling MFR on that project and isolating incompatible plugins before trying again.

Diagnose by symptom, cheapest fix first, and stop when it clears. Most settings live in Edit → Preferences (Windows) or After Effects → Settings (Mac). Choose the flow by symptom: slow RAM preview is Flow A, slow final output is Flow B, crashes, freezes and hangs are Flow C.

### Make one observation repeatable

Record host/build, hardware, RAM pressure, free cache/output space, effect versions and the exact failing timecode. Compare the **same frame range** (e.g. 48 frames spanning the slowdown), settings and output destination after changing one variable. Log seconds for a cold render, a warm repeat and achieved preview fps. After a purge, the first pass must rebuild frames; compare like with like. Fast warm playback but a slow cold pass suggests generation cost. If a cheap intraframe proxy fixes both, test decoding or storage before tuning effects. Use Composition Profiler's layer render times where available, then disable half the suspected stack per trial, preserving dependencies. Check for repeated CPU/GPU transfers and expensive nested continuous rasterization.

Treat menu paths and resource numbers as version-dependent starting points, not mandatory settings. Use reversible project tests first. Don't reset preferences, empty shared caches, relocate plugins, install drivers or roll back software without the operator's authorization. Record what changed and restore unrelated settings.

### Flow A: slow previews, in order

1. Set Resolution to Half or Third, or use Adaptive Resolution for fast previews.
2. Try Multi-Frame Rendering (Memory & Performance) only if memory allows; compare with it off.
3. Set RAM for After Effects to total RAM minus about 6 GB for the system. Too little RAM shows as a tiny green preview bar.
4. Purge caches: Edit → Purge → All Memory & Disk Cache. A stale cache stalls previews.
5. Put the disk cache on an internal SSD or NVMe drive, 50 to 150 GB. Never on a slow USB disk or network drive; a bad cache drive is worse than none.
6. Solo or switch off the heavy layers: blurs, glows, Mocha, particles, dense expressions and large 3D.
7. Turn on hardware-accelerated decoding for H.264 and HEVC sources (Preferences → Import).
8. Pre-render a finished, slow precomp at matching duration, pixel aspect, fps and profile. Use ProRes 422 for opaque media or 4444 with RGB + Alpha when transparency matters. Set Proxy → File in the Project panel, confirm the proxy indicator, and compare an edge and a fast frame with the proxy toggled both ways. Invalidate it after source edits. For final output, turn it off and explicitly check Render Settings → Proxy Use (no proxies), not just the viewer.
9. Trim the work area to the section in progress so RAM preview fills faster.

### Flow B: slow renders, in order

1. Benchmark Multi-Frame Rendering (MFR) both on and off. On a memory-starved host or one where effects stall, start with MFR off. Keep the faster stable setting.
2. Use the Render Queue for masters and AME for delivery. Do not run heavy work in AE while AME renders.
3. Turn on hardware decoding for H.264 and HEVC sources.
4. Pre-render slow precomps once and reuse them. Heavy effect stacks and time remapping gain most.
5. Replace effects with cheaper ones where possible: Fast Box Blur for Gaussian, native effects for plugins.
6. Convert long-GOP footage to ProRes or DNxHR first; decoding H.264 every frame is slow.
7. Check Composition Settings → 3D Renderer. Classic 3D is fastest; Cinema 4D and ray-traced renderers are far slower.
8. Keep the disk cache on NVMe, so repeated frames are not recomputed. Close other apps, especially Adobe apps and browsers.

### Flow C: crashes, freezes and hangs, in order

**If the crash blocks access:** start the app without opening the failing project. Can you reach an empty workspace? Clear only the approved application cache there. If even startup fails, defer project-only steps. Use the host’s startup repair or Safe Mode if offered, check the approved driver and isolate incompatible plug-ins with the application closed. Obtain approval for a preference reset or rollback. Once the application opens, return to the sequence below. If just the project fails, import it into an empty project without opening the failing composition, change the renderer in that test project if supported and preserve the original. Stop on repeated crashes and retain the crash report.

1. Purge the cache and empty the disk cache (Preferences → Media & Disk Cache). Corrupt cache files cause crashes on open.
2. Update the GPU driver. On NVIDIA, use the Studio driver, not Game Ready.
3. If the installed version offers Mercury Software Only (Project Settings → Video Rendering and Effects), compare the same frames there. If the crash disappears, isolate GPU-accelerated effects and decode settings before blaming hardware. If unavailable, bypass suspected effects one group at a time.
4. Reset preferences by holding Cmd+Opt+Shift (Mac) or Ctrl+Alt+Shift (Windows) at launch. Corrupt preferences cause many crashes.
5. Move third-party plugins out of the plug-ins folder, then restore them one at a time. Old plugins are a leading cause after an update.
6. Free space on the cache and output drives. A full disk freezes a render mid-way.
7. Turn off Multi-Frame Rendering for the project if the crash happens only during multi-frame rendering. Some plugins are not MFR-safe.
8. If the crash started right after an update, install the previous version from Creative Cloud (Other Versions) and report the regression.
9. Import comps and footage one at a time to find a corrupt asset.

### Tune the resources behind these flows

- **Multi-Frame Rendering** needs several gigabytes of free RAM per active core. With many cores and little RAM it stalls. On a dedicated machine with sufficient memory, reserving the equivalent of 0 to 2 CPUs for other apps is a starting point, not a solution to memory pressure. With 32 cores and 16 GB, even before the OS and effects, the average is only 0.5 GB per core. Reduce parallelism where supported or leave MFR off. Test suspect plug-ins individually and compare elapsed time and swapping.
- **GPU:** the Studio driver is the stable choice on NVIDIA; keep AMD drivers current. Mercury GPU speeds some effects, but a Mercury crash on launch or playback points to the driver.
- **Disk cache:** an unhealthy cache shows as hangs on open, garbage frames or refusal to play. Empty it and purge. Keep the cache drive from filling.
- **Pre-compose versus pre-render:** pre-composing groups layers and can add overhead. Pre-rendering a finished, slow precomp is the real speed-up.
- **Heavy culprits:** Gaussian Blur, Camera Lens Blur, Glow, Particular, Form, Element 3D, Plexus, Mocha, Warp Stabilizer, and expressions that read many layers every frame.
- **Plugins after an update:** a sudden crash wave after a major update usually means a plugin is not yet updated. Update it or remove it to test.

### Done when

The symptom has cleared after one step, the steps tried are recorded, and the same project opens and renders without crashes at full quality.
