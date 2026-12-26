<!-- Changed from iart-ai/webgl-animation-skills@e4430a8 (MIT) -->

# WebGL motion

## Simulate particles

Each particle is advanced once per frame by simple rules. Use a 2D canvas for hundreds of particles and GPU points for thousands.

1. Per particle, each frame: sum the forces into an acceleration; update velocity, then position (semi-implicit Euler, which stays stable for springs and drag); apply drag; reduce life; respawn when life reaches zero.
2. Scale every step by `dt`, and clamp it (`Math.min(dt, 1/30)`) so a stalled tab does not blow the simulation up.
3. A force is a function that returns `[fx, fy]`. Gravity is constant. Drag is proportional to velocity. Attraction is `strength / (d² + 100)`; the +100 softens the singularity. Repulsion is attraction with negative strength. A spring to a home position gives a settle-back.
4. For organic flow, use a noise value as an angle, and add time to the noise input so the field evolves. For curl noise, which has no sources or sinks and so looks like fluid, take the gradient of the noise with finite differences (eps about 0.01) and return `(dN/dy, −dN/dx)`.
5. Burst emission (confetti, sparks): spawn all particles at once inside a cone, with an upward bias. Do not respawn them; remove each one when it dies. Continuous emission (snow, smoke): spawn at a steady rate and respawn at the source.
6. Randomise within ranges: `angle = base + (rand − 0.5) × spread`.
7. Make the effect read as its subject. Confetti reads as confetti through rotation, flat rectangles, gravity and air drag, not round dots. Snow reads as snow through slow fall, gentle sideways sine sway and size-varied depth.
8. For connected dots (a constellation), do not compare every pair: that is O(n²) and fails past about 300 particles. Bin the particles into a uniform grid whose cell size equals the link radius, and compare only the 3 by 3 neighbouring cells. Each pair is found twice, so check only forward neighbours if the work needs halving. Fade each line by `1 − d / radius`.
9. For thousands of particles, put positions in a `BufferGeometry`, move them in the vertex shader, and use `AdditiveBlending` with `depthWrite: false`. Size points with `gl_PointSize = size × (10 / −mv.z)`, and `discard` fragments outside the point radius for round points.
10. Seed the random number generator (for example, mulberry32) so bursts reproduce. For a given time N, step the simulation with a fixed timestep (1/60 s) up to N, then render one frame.

Reduced motion: use fewer particles, or a static field, where the motion is decorative.

Check: the canvas is not blank (a blank canvas means an init error, so read the console). No particle leaves the frame without a clamp or wrap. No NaN positions, because everything vanishes. Particles are not all bunched at the origin, which means the RNG is not wired. Screenshot the start, the middle and the settled state (for a burst, roughly 0, 0.5 and 1.5 seconds). When the effect leaves the page, stop the loop and dispose its GPU resources.

Done when the effect matches its brief at all three times and replays identically with the same seed.

## Write fragment shaders

A fragment shader computes one pixel's colour, and every pixel runs in parallel. Use it for generative backgrounds, transitions and post-processing.

1. Normalise the coordinates: `uv = gl_FragCoord.xy / u_resolution`, `p = uv * 2 − 1`, then correct the aspect with `p.x *= u_resolution.x / u_resolution.y`.
2. For an animated gradient, use an IQ cosine palette: `a + b * cos(2π * (c * t + d))`, with `a`, `b`, `c` and `d` as tunable vectors.
3. Use `smoothstep` and `mix` for the basic blocks. Antialias an SDF edge by one pixel: `px = fwidth(d)`, `mask = smoothstep(px, -px, d)`. An SDF is negative inside its shape and positive outside.
4. Build organic texture with hash-based value noise and fractal noise (fbm). Keep fbm to five or six octaves. Domain warping, which feeds noise into noise, gives marbled, fluid looks.
5. For an image transition, sample both textures and blend them by the `u_progress` uniform from 0 to 1:
   - Dissolve: threshold noise against the progress value, and use the result as the mask.
   - Displacement: offset each UV by a displacement map scaled by the progress.
   - Glitch: shift each row by a row-hash value, and offset the red and blue channels in opposite directions.
6. Wire it into Three.js with a `ShaderMaterial` that has `u_time`, `u_resolution` and `u_mouse` uniforms. Draw a full-screen `PlaneGeometry(2, 2)` whose vertex shader outputs `vec4(position, 1.0)`, with a plain `Camera`. Set `renderer.setPixelRatio(Math.min(devicePixelRatio, 2))`.

GLSL ES rules:
- Loop bounds must be constant.
- Use `mix`, `step` and `smoothstep` in hot paths rather than branches. Minimise texture reads.
- On mobile, use `mediump` where `highp` is not needed. Large coordinates and deep fbm need `highp`.
- For WebGL 2, declare `#version 300 es` and use `in`, `out` and `texelFetch`.
- Keep the shader a pure function of its uniforms. Drive everything from `u_time` (and `u_progress`). Derive randomness from `uv`, not from the wall clock.

Reduced motion: freeze `u_time`, or slow it, where the motion is decorative.

Check: render frozen frames at `u_time` of 0, the middle and the end, or at progress 0, 0.5 and 1 for a transition. A black canvas means a shader compile or parse error, so read the GLSL log in the console. Look for banding, for NaN blow-out (white or garbage pixels from `pow` or `log` of a negative number), and for missing textures (a 404 on an asset).

Done when the frozen frames match the brief, with no black canvas, banding or NaN.

## Run and dispose Three.js scenes

Use these rules for a scene that runs in a page.

1. Cap the pixel ratio: `setPixelRatio(Math.min(devicePixelRatio, 2))`. It is the biggest single saving on retina and mobile screens.
2. Use `renderer.setAnimationLoop()` rather than a raw `requestAnimationFrame`. Multiply every rate by `clock.getDelta()` so motion does not depend on the frame rate.
3. Damp the camera frame-rate-independently: `current.lerp(goal, 1 − Math.exp(−lambda × dt))`, with lambda between 3 and 8.
4. Link scroll to the camera by mapping `scrollY / (scrollHeight − innerHeight)` to a goal position. For a curved fly-through, use `CatmullRomCurve3.getPointAt(p)`.
5. For GLTF clips, create an `AnimationMixer` and update it with delta time every frame. Crossfade with `from.crossFadeTo(to, duration, false)`. For a one-shot clip, set `LoopOnce` and `clampWhenFinished = true`.
6. For many identical objects, use `InstancedMesh`: call `setMatrixAt()` for each instance and set `instanceMatrix.needsUpdate`. If you update every frame, call `setUsage(DynamicDrawUsage)`.
7. Prefer material motion, such as a pulsing emissive, to moving many geometries. Avoid many shadow-casting lights. Merge static geometry.
8. In React Three Fiber, drive motion with `useFrame((state, delta) => …)` and cap the pixel ratio with `dpr={[1, 2]}`. Resources declared in JSX are disposed automatically on unmount. Resources created imperatively with `new THREE.X()` are not: create them with `useMemo` and dispose them in a `useEffect` cleanup.

Disposal. The GPU keeps what JavaScript garbage collection cannot free.
- `scene.remove(mesh)` only detaches the object. Its geometry, material and textures stay in video memory until you dispose them.
- Dispose each geometry and each material. `material.dispose()` does not dispose its textures, so loop over the material's properties, and dispose every one that is a texture, including those in arrays.
- Dispose render targets. On final teardown, call `renderer.dispose()` and `forceContextLoss()`.
- Do not dispose meshes, groups, scenes, vectors, matrices, colours, lights or cameras. They are plain JavaScript. Shadow-map render targets are the exception.
- Teardown order: `setAnimationLoop(null)`, traverse and dispose, then `renderer.dispose()`.

Test for leaks: mount and unmount ten times, then compare `renderer.info.memory` (in R3F, `useThree().gl.info.memory`). Geometries and textures must return to their baseline.

Reduced motion: slow or halt rotation and autoplay where they are decorative.

Check: the canvas renders, because a black canvas is an init error. Screenshot at `?t=0`, the middle and the end, using `mixer.setTime(elapsed)` for a clip. Seed any randomness, such as instance placement, from a fixed seed so frames reproduce. Look for clipped geometry, NaN objects that vanish, and models that fail to load.

Done when the scene holds steady memory across remounts and renders the same frame for the same time.
