<!-- Changed from iart-ai/manim-skills@94205f2 (MIT) -->
# Mathematical explainers with Manim

## Explain a formula or graph with Manim

Use Manim Community Edition for a math, physics or computer-science explainer rendered to MP4 or GIF from Python: an equation written on and transformed term by term, a function plotted with a dot tracing its curve, a geometric proof unfolding, vectors and number lines, 3D surfaces with a camera orbit, or any "show the maths moving" clip. Manim's strength is mathematical typesetting and intuition. Do not use it for UI motion, social or marketing video, or business charts from a CSV. Use the other sections for those.

**Set up and render**

- Install Manim with `pip install manim`. It needs Python 3.9 or later, ffmpeg, and a LaTeX distribution for `Tex` and `MathTex`. `Text` needs no LaTeX.
- Render one scene class with `manim -qh scene.py SceneName` for a shipped high-quality MP4. Use `-ql` while you build.
- Useful flags: `-p` plays the result; `-o name` sets the file name; `--format=gif` renders a GIF for a README demo; `-s` saves only the last frame as a PNG, with no video encode; `-n a,b` renders only the animations from index a to b, so you can stop at a moment you need to inspect.
- Output lands in `media/videos/<file>/<quality>/<Scene>.mp4`, and stills land under `media/images/`.

**Structure every clip the same way.** Each clip is one `Scene` subclass (or `ThreeDScene`), and all animation code lives in `construct()`. The scene orchestrates; mobjects are the vector objects; animations are timed changes to them. Build objects, then call `self.play(...)` with animations, and hold with `self.wait(...)` on key states. Use `self.add(m)` to show an object instantly, and `self.play(Create(m))` to animate it on.

**Build with mobjects and animations**

- Mobjects include `Circle`, `Square`, `Line`, `Dot`, `Polygon`, `Axes`, `Text` and the math types `MathTex` and `Tex`. Position them relative to each other with `next_to`, `align_to` and `arrange`, not hand-guessed coordinates. Use `shift` for relative moves and `move_to` for absolute ones.
- Style with `set_fill(colour, opacity)`, `set_stroke(colour, width)` and `set_color`.
- Use construction animations (`Create`, `Write` for text and maths, `FadeIn`, `FadeOut`, `GrowFromCenter`) and change animations (`Transform`, `ReplacementTransform`, `Rotate`, `Indicate`, `Circumscribe`, `Wiggle`).
- Animate any method call with the `.animate` syntax, for example `self.play(sq.animate.shift(UP).set_fill(RED))`. Chained calls apply together.
- Play several animations at once in one `self.play(...)`, with a shared `run_time` where they should run together.

**Time the motion deliberately**

- Set `run_time` for each animation (default 1 second). Set `rate_func` for the easing (`smooth` is ease-in-out and the default; `linear`, `rush_into`, `rush_from`, `there_and_back` and `ease_out_bounce` are others).
- Reserve `linear` for loops. The eye forgives a slow end less than a slow start.
- Stagger a group with `LaggedStart(*animations, lag_ratio=0.2)`, so groups reveal in sequence rather than all at once.
- Hold on key states with `self.wait(...)`, so the viewer can read them.

**Typeset maths correctly**

- Use `Text` or `MarkupText` for plain labels, and `Tex` or `MathTex` for typeset maths.
- Write every TeX string as a raw string, such as `r"e^{i\pi}+1=0"`.
- Animate equations with `Write`. Morph one equation into another with `TransformMatchingTex`, so matching terms move rather than fade. Colour a substring with `set_color_by_tex`, and isolate a part with the double-brace syntax or `substrings_to_isolate`.
- A missing-glyph box or a compile error means LaTeX is missing or a TeX string is malformed.

**Plot graphs and drive them with updaters**

- Create axes with `Axes`, plot a function with `ax.plot(lambda x: ...)`, and map maths coordinates to the screen with `ax.c2p(x, y)`. Use `p2c` to go back.
- Drive live values with a `ValueTracker`. Use `always_redraw` or `add_updater` so dependent objects recompute every frame, such as a dot riding a curve, a counter or a moving tangent.
- Remove an updater with `clear_updaters()` or `remove_updater()` when you are done. Otherwise later animations fight it.

**Use 3D and camera moves when the idea needs them.** Use `ThreeDScene` with `set_camera_orientation(phi=..., theta=...)`, `ThreeDAxes` and `Surface`, plus ambient camera rotation for an orbit. Use `MovingCameraScene` with `self.camera.frame.animate` for flat camera pushes and follows.

**Keep the construction deterministic.** `construct()` runs once to script the timeline. There is no real-time loop, so do not use wall-clock time or unseeded randomness.

**Verify with frames before the video**

1. Render the start, a middle range and the end as stills with `-sql` and `-n a,b`, with no encode needed.
2. Check the maths: every equation is correct and fully inside the 16:9 frame, with nothing clipped at the edges. Check that LaTeX compiled, with no missing-glyph boxes.
3. Check that no mobjects overlap at the frames you inspect.
4. Check the timing: `run_time` and `rate_func` are intentional, holds are long enough to read, and groups are staggered rather than simultaneous.
5. Only then encode the full MP4 at high quality, and check that it plays. Make a GIF if you need a README demo.

**Gotchas**

- `Transform(a, b)` changes `a` to look like `b`, and `b` is never added to the scene. `ReplacementTransform(a, b)` leaves `b` on screen. Choose by which object you will keep referring to.
- `.animate` interpolates start and end states, so a rotation or some transforms can take an odd path. Use a dedicated animation such as `Rotate` when the path matters.
- Compose layout with `next_to`, `arrange`, `VGroup(...).arrange(DOWN)` and `ax.c2p()`, so the layout survives edits.

**Done means** every scene is one `Scene` subclass with its motion in `construct()`; every TeX string is a raw string and LaTeX compiles; the equations are correct and inside the frame; no mobjects overlap at the inspected frames; the timing uses explicit `run_time`, `rate_func` and holds; the stills were checked before the full render; and the MP4 plays.
