<!-- Changed from iart-ai/ad-video-skills@b4375b4 (MIT) -->
# Ads and testimonials

## Build one ad template and render every variant

**Delivery matrix, not a hook test.** Put each promised hook and its message-matched CTA in the same CSV row. For Reels and Meta Feed, unless the brief narrows delivery, export three files per row. Keep all key content inside the 1:1 centre square and check each placement’s overlays. Example for a fitness app, assuming the app actually offers each option:

| ID | Hook | Matched CTA | 9:16 | 4:5 | 1:1 |
|---|---|---|---|---|---|
| v1 | Only ten minutes? | Start a ten-minute workout | v1-9x16.mp4 | v1-4x5.mp4 | v1-1x1.mp4 |
| v2 | No equipment? | Try a bodyweight session | v2-9x16.mp4 | v2-4x5.mp4 | v2-1x1.mp4 |
| v3 | Training for a 5K? | See the 5K plan | v3-9x16.mp4 | v3-4x5.mp4 | v3-1x1.mp4 |
| v4 | Need a gentler pace? | Choose a low-impact class | v4-9x16.mp4 | v4-4x5.mp4 | v4-1x1.mp4 |
| v5 | Stiff after sitting? | Start a desk stretch | v5-9x16.mp4 | v5-4x5.mp4 | v5-1x1.mp4 |

Five matched pairs × three aspects = 15 files, not 25 pairings. Comparing those pairs cannot isolate the hook: the CTA changed too. Count any additional exports for controlled tests separately; reuse a delivered file only if it matches the test exactly.

**Controlled tests, in order**

1. **Test hooks first.** Within each promise group keep one truthful CTA fixed. Vary only the hook wording; hold the body, offer, audience, placement, layout, motion and timing constant. With one line per promise, ask for an alternative phrasing of each or draft one for approval. For example, compare “Only ten minutes?” with “Can you spare ten minutes?” using “Start a ten-minute workout” for both. Five distinct promises alone give no within-group comparison.
2. **Test CTAs second.** Keep each group’s winning hook fixed and change only the CTA wording, still delivering the same promise. Compare results within the same group and placement, not across crops.

Use this for performance video ads: 15–30 second spots that stop the scroll and are tested in batches. Do not use it for sale or discount countdowns (use the sale spot section) or for review-led ads (use the testimonial section). Your goal is one template that a performance marketer can re-render across dozens of variants without the brand drifting.

**Two rules make variants worth running**

1. Isolate one variable per controlled test. Hold layout, motion, colours and timing constant, and swap only the field under test: the hook, the offer or the CTA. If two things change, the winner cannot be explained.
2. Message-match the hook to the CTA. The promise made in the first three seconds must be the one the button pays off. A hook of "stop wasting 2 hours a day" ends on "Save 2 hours — try free", not "Shop now". Every row of your data table carries a matched hook and CTA pair.

**Ad anatomy (15–30 s)**

- Hook, 0–3 s: stop the scroll with the problem or a pattern interrupt.
- Context, 3–8 s: make the viewer feel the problem.
- Payoff, 8–18 s: show the product as the answer, with one clear benefit.
- Proof, 18–25 s: one concrete number, demo or result.
- CTA, final 3 s: one action, held for at least 2 s.

Judgment forms in about 1.7 seconds, so land the hook's emotional trigger before the 2-second mark. Test the hook first; it moves cost per acquisition more than any other element.

**Choose the hook type for the audience**

- Problem-first ("I didn't realise how much X was costing me…"): the pain is felt but unnamed.
- Pattern interrupt ("This is going to sound controversial, but…"): a crowded feed or a generic category.
- Curiosity gap ("Nobody talks about the one thing that…"): an educated, sceptical audience.
- Immediate benefit ("Cut your X in half in 7 days"): a clear, quantifiable outcome.
- Direct callout ("If you do X every morning, stop."): a sharp audience segment.

Keep a column of 5–10 hook strings. Record the promise group, matched CTA and test phase beside each one so delivery rows cannot be mistaken for controlled comparisons.

**Make every tested field a prop**

Register `AdTemplate` as a Remotion `<Composition>` with a Zod `schema` and valid `defaultProps`. Pass every testable field in one `variant` prop (product, hook, offer, benefit, proof, CTA, background, accent); hardcode none. Reuse one theme for the brand. A separate `aspect` prop selects the layout and pixel dimensions via `calculateMetadata`. Derive every motion value from `useCurrentFrame()`; never use CSS transitions, library timers, `Date.now()` or `Math.random()`.

Use or write a converter: `node csv-to-props.js variants.csv props`. Parse quoted CSV, reject unsafe or duplicate IDs and validate each row with the schema before exporting. Write one props file per row and aspect as `props/<id>-<aspect>.json` containing `{variant, aspect}`. Stop on invalid data and identify the row. For example, in one promise group, count creative rows before multiplying by the requested aspects:

- Hook test: 5 phrasings × 1 body × 1 fixed CTA = 5 ads.
- CTA test: the winning hook × 3 matched CTA phrasings = 3 ads.

**Export every aspect from one master**

Place the hook, product and CTA inside the 1:1 centre square so they survive every crop. Reframe to each aspect; do not letterbox.

| Aspect | Placements | Resolution | Keep clear |
|---|---|---|---|
| 9:16 | Reels, Stories, TikTok In-Feed | 1080×1920 | top ~14%, bottom ~20–35% (captions, CTA, username), sides ~6% |
| 4:5 | Meta Feed | 1080×1350 | centre 90%; CTA out of the bottom 10% |
| 1:1 | Feed, broad reach | 1080×1080 | the centre square survives every crop |
| 16:9 | YouTube, in-stream | 1920×1080 | centre 90% |

Use H.264 MP4. Aim for 6–15 s on Meta Feed, 8–15 s on Meta Reels/Stories and 15–30 s for TikTok In-Feed or YouTube in-stream. Compress the middle beats for short cuts. Keep all critical content above the bottom third in portrait; also reserve the rightmost 140 px on TikTok for controls. Check the current placement limits and overlay preview before delivery.

**Verify before you batch**

1. Use `./node_modules/.bin/remotion still AdTemplate out/hook.png --frame=12 --props=props/v1-9x16.json` with a real row. Repeat with distinct filenames at the benefit or proof and the CTA hold. Tile the three frames with `"$media/scripts/contact-sheet.sh" out/sheet.png out/hook.png out/mid.png out/cta.png`. Inspect each full-size still as well as the sheet.
2. Inspect each still for fidelity: hook, offer, proof and CTA text exact; background and accent colours right. Then inspect for artifacts: text overflow, off-canvas elements, CTA inside the 9:16 bottom third, a missing font, or a row bound to the wrong field.
3. Use this same stress-test row for all three still layouts (9:16, 4:5 and 1:1), plus any requested 16:9. Include 4:5 as a template check even when delivery is only tall and square; batch only the ordered outputs. Fix defects across all layouts before starting the batch.
4. Loop over this batch's props in a clean output directory: `for f in props/*.json; do ./node_modules/.bin/remotion render AdTemplate "out/$(basename "$f" .json).mp4" --props="$f" || exit 1; done`. Play each file and verify its dimensions and fps against the target, e.g. `"$media/scripts/probe-mp4.sh" out/v1-9x16.mp4 1080x1920 30` if available, or use `ffprobe`.

**Done means**

- Only one variable differs within a controlled comparison; layout, motion and timing are identical.
- The hook lands its trigger before 2 s, and hook and CTA are matched in every row.
- Every animated value is a function of the frame number. Nothing testable is hardcoded.
- One template renders the whole CSV, and the brand is locked by one theme object.
- Each variant exists as 9:16, 4:5 and 1:1 (and 16:9 if needed), with key content in the centre square.
- Hand over the MP4s, editable project (including the converter) and CSV. Optional README preview: `./node_modules/.bin/remotion render AdTemplate out/demo.gif --codec=gif --props=props/v1-9x16.json`.

## Animate a customer quote as social proof

Use this for a customer review turned into a 6–12 second vertical or feed clip, a pull-quote graphic with an author, an animated star rating, or a batch of reviews rendered one video each. Do not use it for sale promos or generic ad creative.

**Trust comes before motion.** Restraint reads as credibility; over-animation reads as an ad people skip.

1. Reveal in reading order. The eye must finish a line before the next one arrives. Stagger lines or clauses; never reorder them for visual flair.
2. Quote the words exactly. Do not paraphrase, trim mid-sentence or invent a rating. Any emphasised phrase must be the customer's own phrase.
3. The author is the proof. Name, role and company are required; add an avatar only if it is real.

**Build the card in this order**

| Element | Job | Timing |
|---|---|---|
| Quote-mark motif | Signals "this is a quote" before the words read | frame 0, first to animate |
| Quote body | The testimonial, revealed line by line | staggered about 6–10 frames apart |
| Emphasis span | The one phrase that sells | lands after its line has settled |
| Star rating | The score, filled to the real value | fills left to right after the quote |
| Author block | Name, role, company, avatar | signs off last, slides up and holds still |

The viewer reads the quote, believes it, sees the score, then learns who said it. Reveal in that same order.

**Set the typography.** Use curly (smart) quotes, and hang the opening quote mark outside the text column so the words align. Split the quote at clause boundaries, not mid-phrase. Avoid an orphan, a single word alone on the last line, by balancing the wrap (`text-wrap: balance`) or joining the last two words with a non-breaking space.

**Reveal lines consistently.** Split the quote into lines or clauses and give each the same easing and the same rise (about 14 px). Use a spring with no overshoot (high damping). Start the first line about 8 frames in and stagger by about 6 frames. Consistent speed reads as confidence; varied speed reads as effect.

**Emphasise at most one span.** Pick the single phrase that carries the testimonial ("saved us 10 hours a week"). Let it arrive after its line has settled, using a highlight sweep, a weight shift or a colour pop. Two highlights cancel out as no highlight.

**Show the real score.** Render the row of stars twice: a faint track, then a filled layer clipped to `rating ÷ max` of the width. This handles 4.5 as cleanly as 5.0 without a half-star sprite.

```css
.stars { position: relative; display: inline-block; white-space: nowrap; }
.stars .track { color: #d9d9d9; }
.stars .fill { position: absolute; inset: 0 auto 0 0; overflow: hidden; width: calc(var(--rating) / 5 * 100%); color: #f5b301; }
```

Fill left to right after the quote has been read. Never animate the stars before the words, because the score must feel earned. Give the row an accessible label carrying the real value, for example `role="img" aria-label="4.5 out of 5 stars"`.

**The author block signs off last.** Name is the loudest line; role and company are secondary. Use a real avatar or none at all: a generic placeholder face destroys trust. Once the block arrives, let it stop moving, because stillness is what makes attribution read as fact.

**Define the review as data.** Define a schema for one review (quote, emphasis phrase, rating from 0 to 5, name, role, company, avatar). Parse each CSV or JSON row into it, and reject any row that fails, so no card ships with a missing name or a score outside the range. Keep colours, fonts, the quote mark and layout in one theme object.

**Build it as a Remotion composition.** Register the card as a `<Composition>` with a zod `schema` and `defaultProps`, drive every reveal from `useCurrentFrame()`, and use no timers, `Date.now()` or `Math.random()`. For a 9:16 card, lay out the timing map with the quote in the centre band and the author block in the bottom third, above the platform UI. The dependency-free HTML/CSS variant uses the same reveal order with CSS animation delays.

**Batch the reviews.** Render one video per review from the folder, naming each file by its ID, so 50 testimonials stay brand-locked and only the words and score change. Then render one review as a still in 9:16, 1:1 and 16:9 before the batch, because an overflowing quote repeats across every review.

**Verify**

1. Read the frame count with `./node_modules/.bin/remotion compositions`. Render stills with a real review's props, not the defaults, across the reveal order: quote (about frame 30), stars (about frame 48, filled to the real score such as 4.5) and author (about frame 215, signed off and still).

```bash
./node_modules/.bin/remotion still Testimonial out/f-quote.png --frame=30 --props=review.json
./node_modules/.bin/remotion still Testimonial out/f-author.png --frame=215 --props=review.json
```

2. Check fidelity: the quote is verbatim with exactly one emphasised span; the star fill matches the rating; name, role and company are exact.
3. Check artifacts: text overflow, orphan words on the last line, off-canvas elements, the author block inside the 9:16 bottom third, a missing font, or a broken avatar.
4. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh"` and assert the encode with `"$media/scripts/probe-mp4.sh"`. Render each review with `./node_modules/.bin/remotion render Testimonial out/<id>.mp4 --props=<id>.json`. Check that the MP4s play, and that the `aria-label` carries the real rating. For a README demo, add `--codec=gif`.

**Done means** the reveal runs in reading order with one consistent motion; the quote is verbatim with one emphasis and no orphan; the stars fill to the real score after the quote; the author block signs off last and holds still; every animated value comes from the frame number; every review parses to the schema; and every field is a prop, so one template renders every review.