<!-- Changed from iart-ai/kinetic-typography-skills@d87bc83 (MIT) -->
# Kinetic typography

## Animate a text reveal that keeps the words intact

**Remotion word hits.** For a lyric, split into whole words, not letters. Use a spring rather than the CSS easing below. For five words at 60 fps, start at frames 0, 3, 6, 9, 12 (50 ms apart). Allow 36 frames per spring so the last settles by frame 48. Shorten the gap for longer lines, then regroup if necessary. Inside the word map, with `frame` from `useCurrentFrame()` and `fps` from `useVideoConfig()`:

```js
const local = frame - i * Math.round(0.05 * fps);
const progress = local <= 0 ? 0 : local >= Math.round(0.6 * fps) ? 1 : spring({
  frame: local, fps, durationInFrames: Math.round(0.6 * fps),
  config: {damping: 200, stiffness: 200, mass: 0.5}
});
const transform = `translateY(${interpolate(progress, [0, 1], [110, 0])}%)`;
```

Give each word a clipped wrapper and an inline-block child with that transform. Put the complete line in the parent’s `aria-label`, mark the fragments `aria-hidden`, preserve spaces and wait for the actual font before measuring.

For a travelling line animate the `textPath` startOffset from 0% through 100%. Extend the guide path or repeat the line to avoid losing the last glyphs. Inspect the beginning, middle and end for wrong line breaks as well as clipping and changed letter spacing.

Use this when a headline, tagline, lyric, caption or title card must enter, stagger, wipe, blur, change weight or run along a path. Produce runnable code: CSS, GSAP, Framer Motion, or Remotion for video. Motion cannot rescue weak type, so start with the static type.

### Set the type and the split first

1. Lock the static type: line-height 1.1–1.2 for display headlines, 1.4–1.6 for body text; tighten display tracking by 1–3% (for example `letter-spacing: -0.02em`); fix alignment and weight.
2. Choose the split by what the words need:
   - **Line:** calmest and most premium; multi-line paragraphs and elegant headlines.
   - **Word:** energetic; taglines and lyric hits.
   - **Character:** most playful and most busy; short strings only.
   Tools: SplitType or GSAP SplitText on the web; `.split('')` or `.split(' ')` with `interpolate` in Remotion; staggered children in Framer Motion.
3. For every per-fragment split, put the full string in `aria-label` on the container and `aria-hidden="true"` on the fragments. Spans otherwise break screen readers and copy-paste.

### Pick the reveal and its timing

The four workhorse reveals:

- **Mask (most robust).** Wrap each line in `overflow: hidden`; move the child from `translateY(110%)` to `0`. No blur artifacts, and cheap on the GPU.
- **Blur-in.** `filter: blur(12px)` to `blur(0)` with opacity 0 to 1. A soft focus pull. It costs more to render: keep the blur modest and the duration short.
- **Clip-path wipe.** `clip-path: inset(0 100% 0 0)` to `inset(0 0 0 0)`. A directional reveal that does not move the glyphs.
- **Character stagger.** Split to characters; fade and rise each with a 20–40 ms offset.

Timing rules:

- Enter with ease-out `cubic-bezier(0.16, 1, 0.3, 1)` (easeOutExpo).
- Give each fragment 400–600 ms.
- Stagger lines 60–100 ms, words 40–70 ms, characters 20–40 ms.
- Keep the whole reveal near 800 ms. For a long string, shrink the per-character offset or switch to words or lines.
- Animate `font-variation-settings` (for example `"wght" 200` to `"wght" 800`), not `font-weight`, to reach non-standard values. First confirm the font is truly variable and check its axis range (such as wght 100–900); an out-of-range value clamps silently.

### Build the recipes

- **Line mask, CSS only.** Wrap each line in `<span class="line"><span aria-hidden="true">…</span></span>` inside an `aria-label` heading. Set `.line { display: block; overflow: hidden }`, and the inner span to `inline-block`, `translateY(110%)`, with a 0.6 s `rise` animation to `translateY(0)`. Delay line 2 by 0.08 s and line 3 by 0.16 s.
- **Character split, vanilla JS.** Set `aria-label` to the text, empty the element, then append one `aria-hidden` inline-block span per character (a space stays a space) with `animationDelay = i × 0.03 s`. Each character goes from opacity 0 and `translateY(0.4em)` to rest over 0.5 s with the same easing.
- **GSAP SplitText** (GSAP 3.13 or later; SplitText is free now). Split with `type: "lines,words,chars"`, or `mask: "lines"` for a line mask. Animate `chars` with `yPercent: 110`, `opacity: 0`, 0.6 s, `expo.out`, stagger 0.03. Eases: `expo.out`, `power4.out`, `back.out(1.7)` for overshoot, `elastic.out(1, 0.3)` for bounce. Call `split.revert()` when done.
- **Framer Motion.** A container with `staggerChildren: 0.04` and `delayChildren: 0.1`. Each word wrapper has `overflow: hidden`; each child goes from `y: 110%` to `0%` over 0.6 s with ease `[0.16, 1, 0.3, 1]`. Put `aria-label` on the `h1` and `aria-hidden` on the spans.
- **Remotion per character.** Give each character its own `spring` (`damping: 200, stiffness: 200, mass: 0.5`), starting 2 frames after the previous one (about 33 ms at 60 fps). Interpolate `translateY` from 110 to 0 and opacity from the spring progress. Set `whiteSpace: "pre"` so spaces survive.
- **Variable weight and width.** Keyframes from `"wght" 200, "wdth" 75` to `"wght" 800, "wdth" 125`, on a variable font such as Roboto Flex. For a per-character weight wave, set `fontVariationSettings` per character from a sine of time. Do not start the scroll listener or playback until the exact loaded face has passed both gates: inspect its actual variable axes and min/max values from its font metadata, then measure the path with the loaded face at both extremes. `document.fonts.ready` alone does not prove axis support. If no verified range exists, show static type instead.
- **Stroke draw-on.** Convert the text to outlines first. Set `stroke-dasharray` and `stroke-dashoffset` to 1000 and animate the offset to 0 over 2 s.
- **Text on a path.** An SVG `<textPath href="#curve">`. Animate its `startOffset` from `0%` to `100%` to scroll along the curve, or animate the path `d` for a morphing curve.
- **After Effects.** For character stagger, use the Range Selector with an offset animator. Use an expression only for data-driven or non-linear order: a delay slider, then `ease(time, start, start + 0.4, 0, 100)` on opacity, with `start = inPoint + textIndex × delay`.

### Build one file and verify it

1. Deliver one `.html` file that opens in a browser with no build step. Use one animation driver: CSS keyframes, or one GSAP timeline, not both. Load GSAP from a CDN only if you use it.
2. Put the markup, the `aria-label` and the reveal inline. Split after `document.fonts.ready` so the line breaks are right in the frozen frame.
3. Add a freeze harness. Read `?t=` from the URL. For CSS, set each animated element's `animationDelay` to `-t` seconds and `animationPlayState` to `paused`. For GSAP, call `tl.pause(); tl.seek(t)`. Set `window.__ready = true`.
4. Screenshot the frozen frame at `?t=0`, `?t=<duration/2>` and `?t=<duration>`:

```bash
./node_modules/.bin/playwright screenshot --wait-for-timeout=500 "file://$PWD/type.html?t=0.4" frame-mid.png
```

5. Check each frame for fidelity to the brief and for artifacts: clipped glyphs or descenders; masks that do not fully hide the baseline; a flash of unstyled text or wrong line breaks before fonts load; blur fringing.

Before you finish, confirm all five:

- It opens standalone, with no console errors and no missing CDN or font.
- There is one reveal driver, and `?t=N` freezes the exact frame.
- The start, middle and end frames show no clipped glyphs, no flash of unstyled text, and correct line breaks.
- `prefers-reduced-motion` is honoured: the final state shows with no motion.
- The container has `aria-label` and the fragments are `aria-hidden`, so copy and screen-reader text stay intact.
