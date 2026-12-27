---
name: minimalist-skill
description: Design or simplify a product screen using a quiet editorial layout, warm neutrals and a flat grid.
disable-model-invocation: true
---

# Minimalist product interface

Use this direction only when requested. Stay within the product's existing framework, component library and accessibility requirements. If the request is a critique, return annotated recommendations rather than changing files.

## Sketch the reading order

Name the first question the screen must answer, the next action, and what the reader can safely ignore. Make one element carry the answer. For a billing overview this might be an amount, its due date and a payment action, not four identical summary cards. Keep labels and explanations that prevent a costly mistake.

Start with actual content and states. Lay out a heading, an action and a main region. Introduce a supporting column only when a comparison or related decision benefits from it. Sketch the narrow order first, then let the primary region span more columns on larger screens. Preserve that reading order for the keyboard and screen readers.

## Build the visual system

- Start from the product tokens. Where none exist, try warm paper `#faf9f6`, ink `#24231f`, secondary text `#615e55` and a soft divider `#dedbd2`. Reserve a dark fill for the main action. Use more than color to show status. Verify contrast against the actual surface in each theme.
- Use a characterful text face for one editorial moment or a strong typographic change within the existing family. Set body copy in a comfortable sans serif. Keep paragraphs near 60 characters wide. Align comparable values and use tabular numerals. Long amounts must wrap or reflow, never truncate silently.
- Choose a small spacing scale such as 4, 8, 16, 24 and 40 px. Put more space between unrelated groups than between a label and its value. A flat bento layout uses aligned edges, unequal spans and shared gutters. Use a rule or a surface change, not several nested outlines and shadows. Keep tables and lists dense when scanning is the task.
- Use a real photograph, diagram or illustration only if it conveys information. Crop it intentionally, preserve its aspect ratio and supply meaningful alt text. Drop ornamental badges, repeated headings and filler copy before reducing font size.
- Keep controls unmistakable. Include keyboard focus, hover, pressed, disabled, loading, empty, error and success states. Avoid hover-only disclosure. Motion should explain a state change and honor reduced motion.

## Check the result

Run the project checks and inspect the rendered screen at narrow and wide widths with realistic, long and empty data. Test keyboard traversal, 200% zoom, a failed action and recovery. Aim for 4.5:1 body contrast, 3:1 essential control contrast and comfortable touch targets. If a theme or state cannot be verified, say so. Return the changed files, one concrete improvement to the task, and any remaining usability tradeoff.
