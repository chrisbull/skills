<!-- Changed from iart-ai/motion-design-skills@1af5229 (MIT) -->
# Compose the frame and the camera

## Stage one focal point and one camera move per beat

Lay out all gaps on an 8 px rhythm, without half steps. Reserve negative space around the focal point. When content arrives, bring it from the right or below and specify which edge in the shot plan.

Use this to lay out a frame, place its focal point, split depth into layers and plan one camera move. Settle the motion personality and the three pillars (emotional intent, visual narrative, motion craft) before you number any move. Premium wants slow pushes; energetic wants whip-pans.

Done when the frame has one focal point, every element has a depth layer and parallax speed, one camera move is numbered, and every critical element sits inside its safe area for every target aspect.

### 1. Choose the path

- Static layout: set the grid, place one focal point on a power point, rank hierarchy, reserve negative space.
- Entries and exits: follow the reading direction and leave through the nearest edge.
- Depth or camera: split into background, midground and foreground, then give the beat one move: push, pan, follow or parallax.
- Several aspects: design the master in 16:9 with the focal point in the centre band, then restack for 9:16 instead of cropping.

### 2. Set the grid

Default to 12 columns for landscape web or video, with an 8 px baseline. Keep spacing on multiples of 8 (8, 16, 24, 32, 48, 64, 96) and type on the scale (16, 20, 24, 32, 48, 64, 96). For portrait 1080×1920 try six columns, 48 px margins and 16 px gutters: `(1080 − 96 − 80)/6 = 150.67 px` per column, `650.67 px` for four. Retain fractional edges until rasterization. A grid margin is not a safe area: inset critical content further around controls.

- content_width = frame_width − 2 × margin
- column_width = (content_width − (cols − 1) × gutter) ÷ cols
- column_x(i) = margin + i × (column_width + gutter), counting i from 0
- span_width(n) = n × column_width + (n − 1) × gutter

Check: 1920×1080, margin 100, gutter 24, 12 columns gives content 1720 and a column of 121.3 px. Thirds lines sit at W/3, 2W/3, H/3 and 2H/3; for 1920×1080 that is x 640 and 1280, y 360 and 720.

### 3. Place and rank the focal point

- Put the one primary subject on a power point (about 33% or 67% along each axis), not dead centre. Centre it only for deliberate symmetry, such as stillness or formality.
- Rank hierarchy: size, then contrast, then colour, then position. The biggest, highest-contrast element wins attention first.
- Keep every secondary element supporting. Never let two elements compete at equal size and contrast.
- Reserve negative space around the focal point. Empty space reads as premium and gives motion room.

### 4. Split depth into layers

Each layer takes a motion tier and a parallax speed that follow its role.

| Depth | Motion tier | Parallax speed | Contrast | Holds |
|---|---|---|---|---|
| Background | Ambient | 0.1–0.3× | Low; often desaturated or blurred | Sky, gradient, texture, set dressing |
| Midground | Secondary | 0.5–0.7× | Mid; supports the subject | Subject's environment, supporting elements |
| Foreground | Primary | 1.0–1.5× (above 1.0 reads as very close) | Sharp on the subject; blur props as they cross | Hero subject, closest props |

Never give two layers competing primary motion. For code, use scroll-driven translation by a depth-scaled distance, or pointer parallax with a shift of −x × depth × 30 px. In Three.js, place planes at z −8, −2 and 1.5 with the camera at z 5.

### 5. Pick one camera move per beat

Choose the single move that serves the beat. Never stack push, pan and rotate; combined moves read as chaos.

- Push or pull (dolly), 800–2000 ms, ease-in-out. Push builds focus and intimacy; pull reveals context.
- Pan or move reveals space or follows action. Follow keeps a moving subject framed, slightly off-centre and leading the motion.
- Ease in-out with `cubic-bezier(0.65, 0, 0.35, 1)`. Never `linear` except for continuous loops. Slower reads as more cinematic.
- Frame a moving subject about a third from its trailing edge, so open space lies ahead.

Starting values:

- Push-in: scale 1.0 → 1.12 over 1600 ms, origin at the focal point; optionally ramp background blur 0 → 3 px.
- Pull-out: scale 1.15 → 1.0 over 1800 ms, origin centre.
- Whip-pan: translateX 0 → −120% over 280 ms, ease-in, with directional blur. The incoming scene goes 120% → 0 over 280 ms, ease-out, overlapping.
- Pan: translateX 0 → −300 px over 1500 ms, ease-in-out.
- Orbit (3D): radius 6, sweep 0 → 45° over 2000 ms, camera at (sin a × r, y, cos a × r), looking at the target.
- Dolly-zoom: distance 8 → 4 over about 2000 ms, ease-in-out, with fov = 2 × atan(tan(35°/2) × 8 ÷ distance) so the subject keeps its size and the background warps. Use it for unsettling beats.

For a perspective camera that expects vertical degrees, keep `distance × tan(fov/2)` constant for the focal plane. Ease the distance only, then compute the angle; interpolating both independently lets the subject breathe in size. Move along the view axis and update the projection matrix after changing `camera.fov`.

```js
function dollyFov(distance) {
  if (!Number.isFinite(distance) || distance <= 0) throw new RangeError('Stay in front of the plane');
  return 360 / Math.PI * Math.atan(8 * Math.tan(35 * Math.PI / 360) / distance);
}
```

**Parallax implementation:** for pointer input inside a rect, `u = 2 * (clientX - rect.left) / rect.width - 1` (same for `v` and height). Limit each to ±1. Set each plane's pixel translation to `[-30*u*depth, -30*v*depth]` from the *original* transform, not accumulated deltas. For scroll use normalized section progress instead of pointer input, e.g. `y = (progress - 0.5) * 200 * depth`. Overscan by at least the maximum shift on each exposed side. Reset on pointer leave, remove listeners on teardown, and keep the static framing for reduced motion. Test both extremes, not only the center.

### 6. Direct entries and exits

- Follow reading direction (left to right, top to bottom in LTR locales). Reversing it reads as tension or "back".
- New content enters from the right or below. Dismissing exits right or down, or reverses the entrance. Drilling deeper scales up or pushes in.
- Enter from the nearest edge with ease-out and the slight overshoot your motion language allows; exit with ease-in, accelerating away.
- No element crosses more than about a third of the frame in one unbroken move. Break longer travel with an intermediate keyframe, or pair it with a scale or opacity change.

### 7. Keep critical content in safe areas

Keep text, logos, faces and CTAs inside the title-safe margin so platform UI never covers them.

| Aspect | Top | Bottom | Sides | Notes |
|---|---|---|---|---|
| 16:9 (1920×1080) | 5% (54 px) | 5% (54 px) | 5% (96 px) | Broadcast title-safe is 10% |
| 9:16 (1080×1920) | 13% (250 px) | 19% (365 px) | 6% (65 px) | Top: status and caption. Bottom: CTA bar and nav |
| 1:1 (1080×1080) | 7% (76 px) | 7% (76 px) | 7% (76 px) | Symmetric feed crop |
| 4:5 (1080×1350) | 8% (108 px) | 8% (108 px) | 6% (65 px) | Taller feed crop |

- For 9:16, platforms vary: when unsure, keep critical content inside 12–14% top and 18–20% bottom. TikTok's right-rail icons take about the right 12%, mid to lower; captions take the bottom 15–20%.
- Centre the focal subject so it survives every crop. For 16:9 to 9:16, restack horizontal arrangements into a vertical stack, enlarge type 15–25%, and raise the focal point clear of the bottom 19%. Never only crop the sides.

**Check the whole swept box, not the CTA's anchor or landing.** Include the first visible entrance frame (even at partial opacity), overshoot, rebound, hold and exit. A button rising from below the safe area already fails before it settles. Use the painted bounds including text, shadow and focus ring after camera transforms. Intersect the safe areas with actual caption and control masks. Recheck the longest label in every crop.

For an axis-aligned CTA scaled about its center, supply all visible centers and the maximum scale. Include intermediate extrema, not just keyframes. Clamp a **single translation** of the path, not every frame independently; pinning individual frames to the edge creates an unintended hold.

```js
function fitCta(path, width, height, peakScale, [left,top,right,bottom]) {
  const hx = width*peakScale/2, hy = height*peakScale/2;
  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const [x,y] of path) {
    minX = Math.min(minX,x-hx); maxX = Math.max(maxX,x+hx);
    minY = Math.min(minY,y-hy); maxY = Math.max(maxY,y+hy);
  }
  function shift(lo,hi) {
    if (!Number.isFinite(lo) || !Number.isFinite(hi) || lo > hi)
      throw new RangeError('Shorten the move or reflow the CTA');
    return Math.max(lo, Math.min(0,hi));
  }
  const dx = shift(left-minX,right-maxX), dy = shift(top-minY,bottom-maxY);
  return path.map(([x,y]) => [x+dx,y+dy]);
}
```

Example: at 1080×1920 use a conservative `[65,250,950,1555]` rectangle with the right rail reserved. `fitCta([[540,1640],[540,1410],[540,1456]],360,96,1.125,[65,250,950,1555])` reserves 54 px below the center. The entry reaches y=1694, **139 px too low**, though the resting box fits. Shift all three centers to y=1501, 1271, 1317. If the final position is locked, shorten the entry or fade it in at a safe position instead. For rotations, off-center pivots or moving cameras, sweep the transformed corners and motion-blur extent at output times and between samples; a center-only clamp isn't sufficient.

### 8. Check a worked example

Brief: an app launch hero, Premium personality, for a web hero and a Reel. Grid 1920×1080, margin 100, gutter 24, 12 columns; the phone spans columns 7–11 and sits on the right third at (1280, 360), with the headline secondary in columns 1–5. Depth: background at 0.2× (Ambient), phone at 0.6× (Secondary), one blurred UI chip at 1.2× (Primary cue). Camera: one push-in, scale 1.0 → 1.10 over 1600 ms, ease-in-out, no pan. For 9:16, the headline moves above the phone, the phone rises clear of the bottom 19%, and type grows 20%.

The anti-pattern (centred everything, all layers at 1.0×, push-pan-rotate, a cropped 9:16) breaks every rule above.

### 9. Hand off the composition plan

Give the plan to whoever builds the animation. It must contain: the frame spec (aspects, resolution, fps, grid, baseline); the focal point in px or % on a power point, with the ranking of every element; the layer map with parallax speeds; per element, entry and exit edge, direction, easing family and how travel over a third is broken; the one camera move with from and to values, duration, easing and transform origin; safe areas per aspect with the restack plan; and the motion personality and pillars behind the timing.

Before you finish, confirm: one focal point on a power point; every element assigned a layer; one eased camera move, not linear; no unbroken travel over a third; and critical content inside margins for every aspect. Done when all five hold.
