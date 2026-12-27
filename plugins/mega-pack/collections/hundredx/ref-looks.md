<!-- Changed from DeadInternetStudios/100x-engineer-skill@37ee2d6 (MIT) -->
# Visual looks

## Named visual looks

**Differentiate variants on purpose.** Hold the user’s main action, accessibility and tone constant. For a second variant, pick a contrasting structure and palette rather than recolouring the first. Deliberately break one aesthetic rule of the chosen look to express something specific about this product. Name the rule and show which screen benefits. Never break an accessibility constraint or a user requirement. Compare both at the same state and size.

Check small accent text against its actual backdrop at 4.5:1 or better. On a pale background darken the accent and retest if it fails. Keep the look recognizable but deliberately break one nonessential style rule for a product-specific detail. Never break a readability rule.

Pick one of these thirteen looks before the first screen exists. A generic, vibe-coded prototype is the owner's most repeated correction.

### How to use a look

1. In the core stage, pick the look by what the product is and the feeling it should leave, not by taste in the moment. Write its name and tokens under Moment in `project.md`.
2. Variant 2 takes the look farthest in mood from variant 1, such as dark against light.
3. Derive tints and shades from the palette. A new hue is allowed only for status colors.
4. Use one accent color per screen, for the primary action and the signature moment.
5. Break one rule of the look on purpose, so it looks like this product, not the menu.
6. System font stacks need no network. For a bolder voice, bundle an open font from `@fontsource/<name>` and keep the system stack as fallback.

### Contrast limits

A test enforces these on every palette. Ink on background: at least 10 to 1. Mute text on background and panel: at least 4.5 to 1. Accent on both: at least 3 to 1. For small accent text, darken the accent until it reaches 4.5 to 1 on the background.

Each palette lists background, panel, ink, mute and accent in that order, then any extra colors by name.

### 1. Instrument panel

**Use for** dashboards, tools, idle games. **Avoid** neon glow, glassy cards.
**Core** precise, calm, a little dangerous. Uppercase tracked monospace display, 1px hairlines, 6px radius. Dials sweep in 250 ms; the main number winds up like a gauge on load.
**Palette** #0B1220, #142238, #E8EEF8, #8FA3BF, #D4A72C; signal #4ADE80.

### 2. Field notebook

**Use for** trackers, planners, writing and learning tools. **Avoid** fake paper textures that fight legibility.
**Core** personal, unhurried, handmade. Serif display, ruled lines, tilt at most 1.5 degrees. Checking an item strikes it through with a pen stroke.
**Palette** #F4EDE0, #FBF7EE, #1F2A44, #5F6370, #B3261E; mark #F2C94C.

### 3. Hardware synth

**Use for** music and audio tools, control surfaces, idle games with many dials. **Avoid** skeuomorphic gradients on every surface.
**Core** tactile, nerdy, satisfying to touch. Notched knobs, LEDs with soft bloom, 4px radius. Every control changes the main number live.
**Palette** #222428, #2E3137, #ECEAE4, #A0A2A9, #FF6A1A; led #B6F23A.

### 4. Newsprint

**Use for** content, news, dashboards with a story, landing pages. **Avoid** serif body text at small sizes.
**Core** confident, editorial, loud type. Column grids, thick and thin rules, zero radius. The headline slides in line by line in 200 ms, no bounce. The front-page hero reads like a headline about the user's own data.
**Palette** #F2EEE6, #FFFFFF, #141414, #5C5A55, #C81E17.

### 5. Greenhouse

**Use for** habits, wellness, gardening, sustainability, idle games. **Avoid** stock leaf icons and green gradients.
**Core** growing, warm, patient. Organic blobs. Things grow from 0.9 scale and settle in 400 ms. Progress is a plant that grows.
**Palette** #F3EFE3, #E4EAD5, #14301F, #4F6755, #B8481C; leaf #3E7B4F, sun #E8B23A.

### 6. Industrial terminal

**Use for** developer tools, data tools, hacker games. **Avoid** green on black, the cliché. Keep the one orange accent.
**Core** raw, fast, no ornament. Monospace everywhere, two sizes only. 1px borders, strict 8px grid, zero radius. Output prints as if the machine is thinking, at 12 ms per character.
**Palette** #0A0A0A, #141414, #EDEDED, #8A8A8A, #FF4D00; ok #39D98A.

### 7. Clay toy

**Use for** family and kids apps, casual games, onboarding-heavy apps. **Avoid** pastel on pastel with weak contrast.
**Core** friendly, squishy, safe. Rounded display, radii 20px to 28px, 56px buttons. The primary button squishes on a 180 ms spring and the whole screen answers.
**Palette** #FFF4EA, #FFFFFF, #3D2C4D, #6F5F7B, #D9482A; mint #8FD6B5, butter #FFD66B.

### 8. Travel poster

**Use for** landing pages, travel, weather, casual games with a world. **Avoid** gradients inside the shapes.
**Core** optimistic, graphic, retro modern. Heavy uppercase display. Flat color blocks, sun discs, layered hills with no outlines. The hero is a flat illustrated scene, not a photo.
**Palette** #F6E8CF, #FFF6E3, #14213D, #4D5A75, #C23B4E; teal #1B6F78, sun #F28F3B.

### 9. Blueprint

**Use for** builder, planner and calculator tools, engineering sims. **Avoid** a grid so loud it hurts reading.
**Core** engineered, exact, studious. 24px grid, 1px lines, dimension arrows, a footer title block. The main screen draws itself like a plotted drawing in 500 ms.
**Palette** #0E3A5E, #134A75, #EAF4FB, #A8CBE6, #FFD166; line #6FB1E0.

### 10. Deep sea

**Use for** ambient apps, exploration and discovery games, music visualizers. **Avoid** glow on everything. One glowing thing per screen.
**Core** quiet, vast, curious. Depth layers with blur and fog. Slow drift over 20 to 40 seconds. Touching anything sends a ripple through the whole scene. Nothing snaps.
**Palette** #04141C, #082630, #DDF4F0, #7FA9AB, #3DF5C8; glow #5B8DEF.

### 11. Sticker book

**Use for** consumer apps, social and party games, onboarding. **Avoid** outlines on text and on everything else.
**Core** playful, loud, personal. 3px ink outlines, hard offset shadows such as `4px 4px 0 ink`, stickers tilted up to 3 degrees. Rewards arrive as stickers the user can place.
**Palette** #FFF3D6, #FFFFFF, #1B1B2F, #5A5A72, #E8344A; teal #00A6A6, sun #FFC857.

### 12. Library and brass

**Use for** finance, accounting, legal, premium tools. **Avoid** gold gradients. Keep the brass flat.
**Core** serious, warm, trusted. Serif display, tabular monospace numbers, thin brass rules, 2px radius. Totals settle like a ledger being written.
**Palette** #1F1611, #2B1F17, #F0E4CF, #B7A78C, #C9A24D; oxblood #7A2E2E, forest #2F4A3A.

### 13. Swiss grid

**Use for** finance, promo pages, portfolios, anything with one big claim. **Avoid** centered layouts that break the grid.
**Core** calm authority, huge type. Strict 12-column grid, one accent, no shadows, zero radius. Elements slide along grid axes in 200 ms. One giant number or word owns the screen.
**Palette** #FAFAF7, #FFFFFF, #111111, #5B5B58, #E3000F.
