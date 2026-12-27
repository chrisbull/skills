<!-- Changed from iart-ai/ad-video-skills@b4375b4 (MIT) -->
<!-- Changed from iart-ai/ecommerce-video-skills@18bdc66 (MIT) -->
<!-- Changed from iart-ai/explainer-video-skills@9daaea4 (MIT) -->
# Product, launch and sale video

## Cut a launch film from a product drop

**Use a benefit ledger for the montage.** For each feature shot write “visible proof → one benefit”. A close-up of tread biting into gravel can say “Grip on loose ground”; it cannot prove a medical claim. Cut repeated benefits. Put exhortations, the date, URL and CTA on the end card only. Recheck product claims against the brief before export.

Use this for a 15–60 second launch film for a product drop, feature announcement, trailer or landing-page hero. Do not use it for a single-offer sale (use the sale spot section), a narrated explainer (use the explainer section) or a film made from a software repository (use the repository section).

**Reframe proof.** Design the hero product, logo and CTA inside the 1:1 centre square. Render the 16:9 master first (1920×1080, centre 90% safe), then reframe the same project for 9:16 (1080×1920) and 1:1 (1080×1080); never letterbox. Keep the beat times identical so you can compare crops before encoding.

**Sound leads picture.** Lock the track, mark the beats and the drop, then cut to those marks; never score a finished cut. Quality over quantity: a few flawless shots beat many mediocre ones, so cut any shot that is not premium.

**Build the arc.** Scale this 30 s plan proportionally for a 15 s or 60 s cut, preserving a 2 s end hold. Put extra time into the montage, never the hook.

| Beat | Job | Timing |
|---|---|---|
| Hook | A striking frame or motion that stops the scroll | 0–3 s |
| Tease | Hint at the product, building tension on the beat | 3–9 s |
| Reveal | The logo or product lands on the drop | 9–13 s |
| Feature montage | One benefit per shot, 0.6–1.0 s each, hard cuts on the beat, one motion language | 13–25 s |
| End card | Only logo, tagline and CTA, held still at least 2 s. No separate product name or features. | 25–30 s |

**Land the reveal on the drop frame.** Find the drop's exact timecode in the audio and bake it into the props. Snap the brand mark to full opacity on that frame, with a scale from about 1.18 down to 1.0 over 0.18 s and a white flash fading over about 0.25 s. Build the tease up to the drop on an ease-in. Put the hardest cuts on kick and snare hits; ramp speed into the drop and hard-cut out of it.

**Time the shots.** Store measured beat times in a seconds array. Pair each 0.6–1.0 s montage shot with a mark: hard-cut to one bold benefit keyword and a single visual that proves it. Reuse the same entrance and exit. On the strongest remaining beat, settle the logo, tagline and one clear CTA for at least 2 s.

For an interactive preview, build the tease and reveal on `const tl = gsap.timeline({paused:true})`. Place the logo and flash at the measured drop, then schedule cuts with `beats.forEach((t,i) => tl.set(shots[i], {autoAlpha:1}, t))`, hiding the previous shot at the same mark. Start with `audio.addEventListener('play', () => tl.play(audio.currentTime))`; pause and seek the timeline with the audio. Do not use this clock for offline rendering.

**Direct it as one stage, not slides.**

- Keep one continuous stage. Elements persist and change between beats; use shared-element moves, not cuts to a new centred title.
- Show the thing doing its job: type code with a caret, stream output line by line, highlight the token under discussion, draw an arrow from a call to its result. Each feature is a small action.
- Use about six words on screen per beat, set large, apart from code and output. Never open a beat with a centred heading over empty ground.
- Fill the frame with the action. A code or terminal frame takes about 80% of the width, and type is sized by arithmetic: monospace characters are about 0.6 em wide, so `fontSize = 0.8 × frameWidth ÷ (0.6 × longestLineChars)`, capped near 72 px at 1080p. A 40-character line at 1920 px gives 64 px; a 70-character line gives 36 px, so split the line or drop a trailing option the beat is not about. Recompute per beat.
- When one block replaces another, morph it or let the old one finish leaving first. Never draw two blocks on top of each other.
- Give the hook line at least 1.2 s to read. Outside the hook and end card, keep still frames under about 0.6 s.
- Take colours and type from the project's logo, docs or README badges if it has them. Otherwise choose a light or dark ground (light often suits code), one accent, one sans-serif and one monospace, and avoid the default dark navy with a neon glow.
- No chrome: no step numbers, tick marks, corner logos or progress bars.

**Check the whole subject in portrait.** All key content, including the entire hero product, logo, title, benefit, price if shown, tagline and CTA, must fit inside the centre 80% of the height (10%–90%) while leaving the top 12% and bottom 18% clear for platform controls. The intersection is y=12%–82% from the top. At 1920 px high, round the edges inward: `231 ≤ y < 1574`. Check the full bounds through motion, not just text or anchor points. Keep the centre-square constraint too, and the entire CTA above the bottom third (`y < 1280`).

**Build and verify before encoding.** Keep the existing engine or register `Launch` as a Remotion `<Composition>` with Zod `schema`, `defaultProps` and 30 fps by default. Bake the beat array and drop into props. Derive all animation from `useCurrentFrame()` and `round(seconds × fps)` marks, not GSAP, audio callbacks, timers, `Date.now()` or `Math.random()`.

1. Merge `aspect` into the shipped props for each layout (`--props-merge` only if supported, otherwise write `props/16x9.json`, `props/9x16.json` and `props/1x1.json`). Set the composition dimensions from that value. Never judge defaults alone.
2. Before encoding, render a still inside every beat in every crop, starting with the master: `./node_modules/.bin/remotion still Launch out/hook-16x9.png --frame=24 --props=props/16x9.json`. Use the same source frame across each row. Include every montage shot, the exact drop, the frame after the flash clears and the final hold. Name stills `<beat>-<aspect>.png`.
   Make **one tiled contact sheet**: rows are beats in time order; columns are the master and both crops (16:9, 9:16, 1:1). Scale preview copies proportionally to equal height (e.g. 512×288, 162×288, 288×288). In a fresh preview folder, assemble each row with `"$media/scripts/contact-sheet.sh" row-hook.png hook-16x9.png hook-9x16.png hook-1x1.png`, then stack all row strips vertically into a single `launch-sheet.png`. Check each row against the original full-size stills and retest corrected rows.
3. Check the first two seconds name the product, the correct logo snaps on the drop and the tagline, CTA and brand colours match exactly. Reject stuck flashes, missing fonts, overflow, off-canvas elements or a portrait CTA in the bottom third. Redesign slides and check legibility at half size. Recheck all reframes after fixes.
4. Once clean, run `for ar in 16x9 9x16 1x1; do ./node_modules/.bin/remotion render Launch "out/launch-$ar.mp4" --props="props/$ar.json" || exit 1; done`. Play every MP4 and assert each size and fps with the bundled `"$media/scripts/probe-mp4.sh" out/launch-16x9.mp4 1920x1080 30` (adjust per export) or `ffprobe`.
5. Deliver all three MP4s and the project. Optional README preview: `./node_modules/.bin/remotion render Launch out/launch.gif --codec=gif --props=props/16x9.json`; aim for 960 px wide, 12–15 fps and under 5 MB.

## Cut a launch film from a repository

Use this for a 15–30 second launch, demo or release film made from a software repository: a library, CLI, API, developer tool or new version. Do not use it for a product drop (use the product drop section) or a narrated explainer.

**Get the facts first.** Read the README (tagline, first code example, feature list, install line), the manifest (exact name, install command, binary name), the changelog or release notes if the film is about a release, and any examples or assets. Write `video/facts.md` with every string that may appear on screen and the file and line it came from. Nothing goes on screen unless it is in that file.

- Never invent numbers. Stars, downloads, speed-ups and percentages appear only if the repo states them, quoted as written, or the user gave them, recorded as `source: user`.
- Copy code; do not write it. On-screen code is the README's own example, trimmed but not reworded, and API names, flags and output match the repo exactly.
- Run the tool only if it is cheap and safe, such as `--help` or a quickstart needing no keys or network. Label any mock as a mock in `facts.md`.

**Pick the spine.** Write one sentence a viewer could repeat, usually the tagline. The first two seconds must say the name and what it does. Then choose one structure: before and after (the painful version collapses into the project's version), watch it work (type the command, show real output), or what's new (version, then two to four changes shown working). Use three features at most; a fourth is a list, and lists read as slides.

**Direct it as one stage.**

- One continuous stage: elements persist and change between beats, and a code block becomes the "after" code. Use shared-element moves, not cuts to a new centred title.
- Show the thing doing its job: type code with a caret, stream output, highlight the token under discussion, draw an arrow from a call to its result. Each feature is a small action.
- About six words on screen per beat, set large, apart from code and output. Never open a beat with a centred heading over empty ground.
- Code or terminal text fills about 80% of the width: `fontSize = 0.8 × frameWidth ÷ (0.6 × longestLineChars)`, capped near 72 px at 1080p. Split a long line or drop a trailing option. Recompute per beat.
- When one block replaces another, morph it or let the old one finish leaving first. Never draw two blocks on top of each other.
- Only the hook line (at least 1.2 s) and the end card (at least 1.5 s) may hold; no other still should hold longer than about 0.6 s.
- Take colours and type from the project's logo, docs or README badges. Otherwise choose a light or dark ground, one accent, one sans-serif and one monospace; avoid the default dark navy with a neon glow.
- No chrome: no step numbers, tick marks, corner logos or progress bars.
- The end card shows only the name, the install command exactly as the manifest gives it, and the repo URL.

Timing for a 20 s film at 30 fps: hook 0–2.5 s; before-and-after or first run 2.5–8 s; features 8–16 s (about 2.5 s each); end card 16–20 s.

**Export and build.** Design the hero, logo, install line and CTA inside the 1:1 centre square. Render the 16:9 master, then reframe, not letterbox, to 9:16 and 1:1. Keep key content in the centre 90% of 16:9, the centre 80% of the height for 9:16 (clear of the top 12% and bottom 18%), and inside the 1:1 square. Use the motion engine already set up, or Remotion at 1920×1080 and 30 fps with all motion from the frame number. Deliver `out/launch.mp4`, `out/launch.gif` for the README with `ffmpeg -i out/launch.mp4 -vf "fps=12,scale=960:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors=128[p];[b][p]paletteuse" out/launch.gif` (install ffmpeg with `brew install ffmpeg` if missing), `video/facts.md`, and the source project, so a line can be changed and re-rendered.

**Verify**
1. Render a still inside every beat and tile them into one contact sheet. Look at the sheet as a whole.
2. Fact pass: every on-screen string is in `facts.md` with a source. Remove anything that is not.
3. Slide pass: redesign any beat that is a centred heading over empty ground, a bullet list, or a small code box with most of the frame empty. If most stills show code typed into the same box, make two features different actions, such as a request failing and retrying, or output arriving.
4. Readability pass: code and the install command are legible at half size, and nothing is clipped at the frame edge.
5. Check the 16:9 master and the 9:16 and 1:1 reframes as stills before encoding; a reframe bug repeats in every aspect.
6. Encode each aspect, probe the MP4 for resolution and frame rate, and make the GIF. Report the file paths, the duration, and any fact left out because the repo did not state it.

**Done means** the first two seconds name the project and what it does; every on-screen string traces to `facts.md`; each beat is an action on one stage, not a slide; the end card carries only the name, install command and URL; each aspect is checked before encoding; and the MP4 and any GIF are delivered.

## Build a sale spot from one offer

Use this for a 6–15 second sale spot that announces one offer and makes the viewer act now: a percentage-off reveal, a was-to-now price drop, a promo-code reveal with a deadline, or a seasonal sale such as a flash sale or clearance. Do not use it for a feature ad (use the launch section) or a customer quote (use the ads and testimonials section). Stay on the offer.

**Two rules**

1. The number is the message, so keep it exact. Never type a price or percentage twice. Derive the new price and the percentage off from the old price and the discount, so they cannot disagree. A sale video that shows the wrong price is worse than no video. Round currency to cents, format it with `Intl.NumberFormat`, and use tabular figures (`font-variant-numeric: tabular-nums`) so digits do not jitter as they count.
2. One offer and one focus per frame: one discount, one code, one CTA. Two deals mean two videos.

**Build the arc** (a 10 s spot; scale it for 6 s by cutting the product beat, or 15 s by letting each beat breathe):

| Beat | Job | Timing |
|---|---|---|
| Hook | Brand and occasion ("BLACK FRIDAY") snap in | 0–1.5 s |
| Discount reveal | The big number lands ("40% OFF") | 1.5–4 s |
| Was to now | The old price strikes through; the new price counts down | 4–7 s |
| Product | One hero shot of the thing on offer | under the price, 4–8 s |
| Code and urgency | Promo code and deadline, held still | 7–9 s |
| CTA | "SHOP NOW" and the URL, on a clean hold | 9–10 s |

Never lengthen the hook. Use one enter curve and one savings accent colour across every beat, so the discount always reads the same.

**Compute the numbers**

- Percentage off: `Math.round((1 - now / was) * 100)`. For example, 79 to 47.4 gives 40.
- Flat amount: `was - now`.
- Choose the framing by price. Use a percentage for higher-priced items ("40% OFF" beats "$32 off"). Use a flat amount for low-priced items ("$5 off" beats "8% off").

**Animate the was-to-now drop in order**, all driven by `useCurrentFrame()`:

1. Draw the strike-through across the old price first (about 12 frames, left to right).
2. Then count the new price from the old value down to the final value, with an ease.
3. Finish with a small scale pop on the landing (about 1.12 settling to 1.0).

Striking through and counting at the same instant reads as a glitch. Use no CSS transitions, timers, `Date.now()` or `Math.random()`.

**Show the code as a chip.** Set the promo code in a monospaced font inside a dashed-border chip, and hold it still. A moving code cannot be read or screenshotted. Codes that carry urgency convert better (for example `FLASH40`, `TODAY20`, `LASTCHANCE`).

**Make the urgency honest.** Show a real deadline ("Ends Sun 11:59pm") or a countdown derived from the deadline prop, computed per frame. Never show a fake timer. Give the deadline at least 2 s on screen, and keep the countdown on its own line near the code, not competing with the price.

**Build it as a Remotion composition.** Register it with a zod `schema` and `defaultProps`, so the offer is the output contract. Load the product image with `staticFile()`, gated by `delayRender`/`continueRender`, so the hero shot and font are present before any frame renders. Build the badge, code reveal, countdown and CTA from the validated offer. Compute each from the current frame, not wall time. Test missing optional code, an expired end date and the longest valid price before batching.

**Batch offers safely.** Make the offer an input prop and hardcode nothing. Keep colours, fonts and the CTA in one theme object. Validate each row before rendering: `now` must be less than `was`, the code must be present and the product image must exist. A bad row must fail loudly rather than ship a wrong price. Render one template across every row with a shell loop:

```bash
for row in offers/*.json; do
  name=$(basename "$row" .json)
  ./node_modules/.bin/remotion render PromoSpot "out/${name}.mp4" --props="$row"
done
```

**Verify**

1. Render stills with the shipped offer props, not the defaults: the discount (about frame 60, the "40% OFF" lands), the price (about frame 120, the old price struck and the new price settled) and the CTA end card (about frame 270, the code, deadline and CTA). Read the frame count with `./node_modules/.bin/remotion compositions`.
2. Check fidelity: `was`, `now` and the percentage are exact; the strike sits over the old price; the code is spelled right; the product image is the right one.
3. Check artifacts: a blank or unloaded image, digits jittering or wrong, price overflow, a strike on the wrong line, the code or CTA outside the title-safe area, or a letterboxed aspect.
4. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Then render the MP4, and a GIF with `--codec=gif` for the README, and check that the MP4 plays.
5. For a batch, verify one representative offer through stills before rendering the whole catalogue.

**Done means** the percentage and new price are computed, rounded and formatted; the strike draws before the new price drops; one offer, one code and one CTA are on screen; the deadline is real and held for at least 2 s; every row passed validation; and the shipped offer's props render correctly.

## Demo a product from screenshots

**Prove the crop before the final encode.** Keep one shot manifest (`demo.json`) with the shipped 2× screenshot paths, the source pixel rectangle, the focus point, the benefit caption and the actual settle, click and zoom frame numbers. For a crop `(left, top, width, height)` placed at `(x, y)` with scale `s`, a source point `(u, v)` lands at `(x + (u−left)·s, y + (v−top)·s)`. Apply the same transform to the cursor, cutout and spotlight. Render those three stills with that manifest, never the sample props. Inspect individually: full context before motion, cursor/ripple at the target on the changed frame, chart labels and safe caption at the held zoom. No interaction in the brief? Mark the click check inapplicable and inspect the focus onset instead of inventing a click. Use the same manifest for the approved export.

**Shot record.** Give each shot its source crop, focal point, caption interval and three exact inspection frames: interaction or focus onset, peak zoom, settled hold. At 30 fps, 15 seconds is frames 0–449. One passive example: establish 0–59, ease in 60–104, hold on evidence 105–329, ease out 330–374, close 375–449. Check the full phone crop at 60, 104 and 105 plus the last frame. For a genuine click demonstration replace onset with the recorded click frame and compare the UI immediately before and after it. Never invent a press to justify the camera move.

Use this for an app or SaaS demo, a feature announcement, an onboarding walkthrough (15–90 s), a click path through a UI you have only as screenshots or designs, or a zoom into one focal region of a dense dashboard. Work from static screenshots, not screen recordings: the cursor path and zoom are code, so every frame is deterministic and re-renders when a screenshot changes.

**Why screenshots beat recordings.** A recorded cursor drifts, overshoots and jitters; a code cursor follows an eased path to an exact pixel. Re-recording a take fixes one step only by redoing the whole take, while a screenshot swap re-renders the same code. Capture every screen at twice the display size (device scale factor 2), so a 2× zoom stays sharp:

```js
import { chromium } from "playwright";

const browser = await chromium.launch();
const page = await browser.newPage({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: 2 });
await page.goto("http://localhost:3000/dashboard");
await page.screenshot({ path: "public/dashboard.png" });
await browser.close();
```

**Run the demo loop for each feature**

| Beat | Budget | Job |
|---|---|---|
| Settle | 0.5–1 s | The viewer orients before anything moves |
| Cursor travel | 0.4–0.8 s | An eased move to the target, not a linear one |
| Click | 0.2–0.3 s | The ripple fires and the screen reacts on the same frame |
| Zoom | 1–2 s in, hold 2–4 s | Focus on the detail, then ease back out |
| Caption | held with the zoom | One benefit phrase, such as "One-click export" |

Move the camera or the cursor, rarely both at once, because two simultaneous motions split attention.

**Frame every screen.** Wrap each screenshot in a browser or device frame on a branded background. Show a real URL in the address bar, add a soft shadow and keep one frame style in a theme object, so every screen matches. Use a phone frame for mobile screens.

**Animate the cursor.** Drive the cursor from the frame number over a smoothstep curve, so it accelerates out of rest and slows into the target. Fire the click ripple and the screen's state change on the same click frame, so cause and effect line up. The ripple is a spring-expanded ring that fades as it grows:

```tsx
import { useCurrentFrame, interpolate, spring, useVideoConfig } from "remotion";

// Eased travel from `from` to `to` between startFrame and startFrame + dur
const useCursor = (from, to, startFrame, dur) => {
  const frame = useCurrentFrame();
  const t = interpolate(frame, [startFrame, startFrame + dur], [0, 1],
    { extrapolateLeft: "clamp", extrapolateRight: "clamp", easing: (x) => x * x * (3 - 2 * x) }); // smoothstep
  return { x: from.x + (to.x - from.x) * t, y: from.y + (to.y - from.y) * t };
};

// Ripple expands once, at the click frame
const { fps } = useVideoConfig();
const since = useCurrentFrame() - clickAt;
const r = spring({ frame: since, fps, config: { damping: 18 }, durationInFrames: 18 });
// ring: width/height = 12 + r * 60, opacity = 1 - r, shown while since is 0 to 17
```

**Zoom to a focal element.** Scale the screen from its focal element's centre, using `transform-origin` at that point, so the zoom converges on the detail. Ease it out with a cubic curve (`1 - (1 - x)³`), cap the zoom near 2×, since beyond about 3× the viewer loses context, and hold it 2–4 s before easing back. Pair the zoom with a callout, never with raw motion.

**Check the interaction.** With the actual delivery screenshot paths, inspect three stills: settled UI, click/target acquisition and peak zoom. If this is a passive spotlight, inspect the focus-onset frame in the click slot and identify it as such. Never invent an interaction.

**Highlight and caption.** Spotlight the focal element with a box-shadow of `0 0 0 9999px rgba(0,0,0,.55)` on a box the size of the target, or a soft ring. Caption one benefit per beat as a short noun phrase ("Real-time analytics"), entering on the zoom and leaving before the next step. Keep captions in the lower third and inside the title-safe area, so they survive a crop to 9:16.

**Build it as a Remotion composition.** Register it with `<Composition>`, a zod `schema` and `defaultProps`, and load every screenshot with `staticFile()`. Gate each load so no frame renders blank:

```tsx
const [handle] = useState(() => delayRender("Loading screenshot"));
<Img src={staticFile(src)} onLoad={() => continueRender(handle)} onError={() => continueRender(handle)} />
```

**Transition consistently.** Choose one screen-to-screen transition and keep it: push for linear walkthroughs, cross-zoom for jumping into a detail view, crossfade for switching context, or a match-cut when one element persists across screens. Hold the outgoing screen until its click has resolved, and never cut mid-motion.

**Multi-aspect.** Design once inside the centre safe zone. For 9:16, keep the zoom focus in the centre 80% of the width and captions above the bottom 18%.

**Verify**

1. Render stills with the shipped props (real screenshot paths), not the defaults: the settle (about frame 15, the screen framed before it moves), the click (about frame 90, the cursor on the target with the ripple) and the zoom (about frame 150, zoomed on the focal region with its caption). Read the end frame with `./node_modules/.bin/remotion compositions`.

```bash
./node_modules/.bin/remotion still ProductDemo out/f-settle.png --frame=15 --props=demo.json
./node_modules/.bin/remotion still ProductDemo out/f-click.png --frame=90 --props=demo.json
./node_modules/.bin/remotion still ProductDemo out/f-zoom.png --frame=150 --props=demo.json
```

2. Check fidelity: the correct screenshot is loaded; the cursor is on the exact pixel; the ripple and state change share a frame; the caption text is right.
3. Check artifacts: a blank or unloaded image, an off-canvas screen, a pixelated or overshooting zoom, a caption outside the title-safe lower third, or a letterboxed aspect.
4. Render the MP4 only after the stills are clean: `./node_modules/.bin/remotion render ProductDemo out/demo.mp4 --props=demo.json`. For the README first screen, add `--codec=gif`. The bundled `"$media/scripts/contact-sheet.sh"` and `"$media/scripts/probe-mp4.sh"` tile and check the frames. For a batch of products, verify one product through stills before rendering the catalogue.

**Done means** the screenshots are captured at 2× and loaded, not blank; the cursor lands on the exact target with the ripple and state change on one frame; the zoom stays at or under about 2× and is held 2–4 s; each caption is one benefit in the title-safe lower third; every transition uses the same language; and motion comes only from the frame number.