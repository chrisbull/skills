<!-- Changed from iart-ai/web-animation-skills@4aeef54 (MIT) -->
<!-- Changed from iart-ai/freelance-motion-skills@fbee875 (MIT) -->

# Surfaces and brand motion

## Build glass surfaces that stay legible

Glass needs four ingredients together, or it reads as a flat translucent box:

1. Frost: `backdrop-filter: blur(16px) saturate(160%)`, with `-webkit-backdrop-filter` for Safari. For light chrome use a blur of 8 to 12 px and a fill alpha of 0.08 to 0.14. For a heavy modal use 24 to 40 px and an alpha of 0.10 to 0.18.
2. Translucency: a background with an alpha of about 0.08 to 0.18. Never fully opaque, never fully clear.
3. An edge: a 1 px border brighter than the fill, lit from the top left, for example `rgba(255,255,255,0.25)`.
4. Depth: layered `box-shadow`. Use an ambient drop shadow to float the panel, an inset top highlight, and an inset bottom shade.

`backdrop-filter` blurs only what sits behind the element. Over a flat colour it does nothing, so the glass must overlap a real, busy backdrop: a photo, a gradient or a video. Otherwise the demo lies.

To stop banding under heavy blur, add a faint `feTurbulence` noise overlay on `::after`, at an opacity of 0.06 or less.

Motion: animate the qualities of the glass, such as frost, highlight and lift, rather than its geometry. On hover, raise the panel by about 4 px and change its shadow and background. For an entrance, start from `@starting-style { backdrop-filter: blur(0); opacity: 0; }`. Animating the blur radius is the most expensive part. If hover janks, keep the blur change small or snap it, and animate `transform`, `box-shadow` and `background` instead.

Liquid glass (refraction): feed an `feTurbulence` into an `feDisplacementMap`, and apply the filter to the element. Use a base frequency of about 0.008 to 0.012, animated over 12 to 20 seconds. Set the displacement scale to 8 to 14 for subtle, 20 to 30 for pronounced, and above 40 for molten. Use it on one hero element only.

Performance:
- Limit the number of glass elements on screen. A dozen will tank scroll frame rate.
- Never stack `backdrop-filter` elements. Nested blur re-blurs the blur, at quadratic cost.
- Cap the radius and the panel size, especially above 40 px over a large area.
- Promote the element with `will-change` only while it animates, then remove it.

Accessibility (required):
- `prefers-reduced-transparency: reduce`: use a solid opaque background, such as `#1a1a2e`, set `backdrop-filter: none`, and hide the grain.
- `prefers-reduced-motion: reduce`: set `transition: none`, and stop the refraction with `filter: none`.
- `@supports not (backdrop-filter: blur(1px))`: use an opaque-enough background, such as `rgba(30,30,50,.85)`.
- Contrast: over photos, put a scrim under the text. Body text must reach 4.5 to 1 and large text 3 to 1 against the brightest part of the backdrop. A text shadow can help.

Check: screenshot the rest and hover states. The blur and edge highlight must be visible, the grain must stop banding, and the contrast must hold. Load the reduced-transparency path and confirm the panel is solid and readable.

Done when the panel reads as glass in its default state, and the solid fallback is legible.

## Write the brand motion system

The output is a fill-in motion guidelines document, not code. Scope it first:
- One site or campaign: a light version, with principles, tokens and a short library.
- A product (app or web): the full seven-part document, with tokens mandatory.
- A brand across product, marketing and broadcast: the full document, plus one named motion personality preset that every medium follows. Snappier presets give shorter durations; premium presets give longer, smoother ones.

Write the seven parts in this order:
1. Principles: three to five named beliefs, each with a one-line numeric rule. Do not write adjectives.
2. Timing and easing tokens, named by purpose (for example `duration-base`), not by value (`duration-250`).
3. Motion library: entrance, exit and transition patterns, each naming the tokens it uses.
4. Logo rules, with an allowed list and a never list. Allowed: one signature reveal at `duration-slow` to `duration-slower` with `ease-emphasized`. Never: stretching, free rotation, a colour off the palette, animating on every appearance, or exceeding the maximum duration.
5. Feedback and state: loading uses a skeleton for layout, a spinner only for short waits, and progress for waits over about one second. Success and error pair motion with a label or icon. Hover and focus use `duration-fast` with `ease-standard`.
6. Accessibility: reduced motion swaps movement for fades or instant changes. Flashing stays at three or fewer per second, with no full-screen strobing. No meaning is carried by motion or colour alone. Focus indicators never animate out of view.
7. Do and don't pairs, each with a millisecond value.

Tokens:
- Durations: `instant` 100 ms (taps and toggles); `fast` 150 ms (hover, small state change); `base` 250 ms (the default); `slow` 400 ms (modals, sections); `slower` 600 ms (hero or full-screen moments).
- Easing: `standard` cubic-bezier(0.4, 0, 0.2, 1) for moves within view; `decelerate` (0, 0, 0.2, 1) for entrances; `accelerate` (0.4, 0, 1, 1) for exits; `emphasized` (0.2, 0, 0, 1) for brand moments; `spring` only for playful accents; `linear` only for continuous loops such as spinners and progress.

Rules that decide the token:
- A larger element or a longer travel takes a longer duration.
- Entrances decelerate. Exits accelerate, and are shorter than the entrance.
- Stagger items by 30 to 50 ms, so the group feels alive without dragging.
- If a motion cannot name its token, it is a one-off, and one-offs make a system feel inconsistent.

Examples: a fade-in is `base` with `decelerate`. A modal opens with `slow` and `emphasized`, scaling from 0.96 to 1 while the backdrop fades in, and closes with `base` and `accelerate`.

Anti-pattern: "Animations should feel smooth, modern and delightful, with nice easing." It names no token and no value, so no engineer can build from it, and every reader will interpret it differently.

Check the document: three to five principles, each with a rule. Every duration and easing has a value. Every library pattern names its tokens. The logo section has both allowed and never lists. An accessibility section is present. Every do and don't pair has values. No token is named by its literal value.

Done when an engineer can implement any pattern in the library from the document alone. If the team uses an upstream principles framework, cite it rather than copying its tables.
