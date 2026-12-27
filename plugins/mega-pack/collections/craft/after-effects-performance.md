<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Speed up and stabilise After Effects

## Fix slow previews, slow renders and crashes in After Effects

Separate throughput from stability. A slowdown calls for checking available memory per active core; a crash that occurs only with MFR calls for disabling MFR on that project and isolating incompatible plugins before trying again.

Diagnose by symptom, cheapest fix first, and stop when it clears. Most settings live in Edit → Preferences (Windows) or After Effects → Settings (Mac). Choose the flow by symptom: slow RAM preview is Flow A, slow final output is Flow B, crashes, freezes and hangs are Flow C.

### Flow A: slow previews, in order

1. Set Resolution to Half or Third, or use Adaptive Resolution for fast previews.
2. Turn on Multi-Frame Rendering (Memory & Performance).
3. Set RAM for After Effects to total RAM minus about 6 GB for the system. Too little RAM shows as a tiny green preview bar.
4. Purge caches: Edit → Purge → All Memory & Disk Cache. A stale cache stalls previews.
5. Put the disk cache on an internal SSD or NVMe drive, 50 to 150 GB. Never on a slow USB disk or network drive; a bad cache drive is worse than none.
6. Solo or switch off the heavy layers: blurs, glows, Mocha, particles, dense expressions and large 3D.
7. Turn on hardware-accelerated decoding for H.264 and HEVC sources (Preferences → Import).
8. Pre-render a finished, slow precomp to ProRes 422 and set it as a proxy (right-click → Set Proxy → File). Keep the proxy for drafts. Switch it off for a final full-quality render.
9. Trim the work area to the section in progress so RAM preview fills faster.

### Flow B: slow renders, in order

1. Confirm Multi-Frame Rendering is on. It is the largest render speed-up on multi-core CPUs.
2. Use the Render Queue for masters and AME for delivery. Do not run heavy work in AE while AME renders.
3. Turn on hardware decoding for H.264 and HEVC sources.
4. Pre-render slow precomps once and reuse them. Heavy effect stacks and time remapping gain most.
5. Replace effects with cheaper ones where possible: Fast Box Blur for Gaussian, native effects for plugins.
6. Convert long-GOP footage to ProRes or DNxHR first; decoding H.264 every frame is slow.
7. Check Composition Settings → 3D Renderer. Classic 3D is fastest; Cinema 4D and ray-traced renderers are far slower.
8. Keep the disk cache on NVMe, so repeated frames are not recomputed. Close other apps, especially Adobe apps and browsers.

### Flow C: crashes, freezes and hangs, in order

1. Purge the cache and empty the disk cache (Preferences → Media & Disk Cache). Corrupt cache files cause crashes on open.
2. Update the GPU driver. On NVIDIA, use the Studio driver, not Game Ready.
3. Test with Mercury Software Only (Project Settings → Video Rendering and Effects). If it stops crashing, the GPU or driver is at fault.
4. Reset preferences by holding Cmd+Opt+Shift (Mac) or Ctrl+Alt+Shift (Windows) at launch. Corrupt preferences cause many crashes.
5. Move third-party plugins out of the plug-ins folder, then restore them one at a time. Old plugins are a leading cause after an update.
6. Free space on the cache and output drives. A full disk freezes a render mid-way.
7. Turn off Multi-Frame Rendering for the project if the crash happens only during multi-frame rendering. Some plugins are not MFR-safe.
8. If the crash started right after an update, install the previous version from Creative Cloud (Other Versions) and report the regression.
9. Import comps and footage one at a time to find a corrupt asset.

### Tune the resources behind these flows

- **Multi-Frame Rendering** needs several gigabytes of free RAM per active core. With many cores and little RAM it stalls. On a dedicated machine, reserve 0 to 2 CPUs for other apps.
- **GPU:** the Studio driver is the stable choice on NVIDIA; keep AMD drivers current. Mercury GPU speeds some effects, but a Mercury crash on launch or playback points to the driver.
- **Disk cache:** an unhealthy cache shows as hangs on open, garbage frames or refusal to play. Empty it and purge. Keep the cache drive from filling.
- **Pre-compose versus pre-render:** pre-composing groups layers and can add overhead. Pre-rendering a finished, slow precomp is the real speed-up.
- **Heavy culprits:** Gaussian Blur, Camera Lens Blur, Glow, Particular, Form, Element 3D, Plexus, Mocha, Warp Stabilizer, and expressions that read many layers every frame.
- **Plugins after an update:** a sudden crash wave after a major update usually means a plugin is not yet updated. Update it or remove it to test.

### Done when

The symptom has cleared after one step, the steps tried are recorded, and the same project opens and renders without crashes at full quality.
