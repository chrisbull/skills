<!-- Changed from iart-ai/tiktok-video-skills@51e1a78 (MIT) -->
<!-- Changed from iart-ai/text-message-video-skills@f19d6d8 (MIT) -->
<!-- Changed from iart-ai/youtube-video-skills@56115b5 (MIT) -->
# Captions, voiceover clips and channel bumpers

## Caption or wave a voiceover clip for a muted feed

Use this for a captioned clip of a voiceover, podcast soundbite or quote for Reels, TikTok, Shorts or a feed. Choose word-by-word or karaoke captions on a 9:16 short, open captions burned onto audio from a transcript, or an audiogram: a moving waveform or equaliser with captions, cover art, a title and a progress bar. Most feed video plays muted, so the captions must carry the message.

This section does not cover name lower thirds (the speaker name and role band). The deprecated lower-thirds copy was skipped; use MegaPack's maintained lower-thirds guidance in the craft collection for those.

**Two rules for captions.** First, use word-level timing, never line-level. Transcribe to word timestamps. Never split a line evenly over its duration, because drift shows at once. If only sentence cues exist, transcribe again. Second, readability beats style: bold sans, a heavy stroke or shadow, and high contrast first.

**Two rules for the wave.** First, drive every bar height from the frame number, never from a live audio analyser. A renderer paints frames out of order, so a live analyser desynchronises or freezes. Decode the clip to amplitude samples once, before rendering, and index them by frame. Second, keep the clip short: trim it to 90 seconds or less, or read a window around the current frame for a long file.

**Normalise and animate the words.** Turn every source into tokens of `{ text, startMs, endMs }`, parsing SRT timestamps into milliseconds where needed. Animate each word from a spring anchored to its own `startMs`, popping from about 60% to full size with a slight overshoot. Find the active word by testing the frame against each token's range, and mark it with one accent colour or a filled box. Never animate every word's colour at once.

**Show pages, not walls.** Group words into pages of one to four words, with a combine window of about 200–500 ms for true word-by-word, or 1000–1500 ms for short phrases. Pad text to at most two lines.

**Place the captions on 9:16 (1080×1920).**

| Property | Value | Why |
|---|---|---|
| Font | Bold or extra-bold sans | Reads on small, busy screens |
| Size | 56–80 px (about 8% of height), never below 45 px | Legible muted on a phone |
| Stroke and shadow | 2–6 px black outline plus a soft shadow | Survives any background |
| Vertical position | Centre band, about 62–70% down | Above the platform UI, below the action |
| Bottom | Keep the bottom 280 px (about 15%) clear | Username, audio and buttons |
| Sides | Keep within the centre 80% of the width | Right-hand action icons |

**Lay out the audiogram in five fixed layers.** Use a background (brand colour, subtle gradient or blurred cover) that never fights the captions; cover art and title in the top zone; the wave in the centre band as the hero; captions as one short phrase at a time, on the same audio clock as the wave; and a thin progress bar whose width is the frame number divided by the total frames.

**Choose the wave and its resolution.** Use equaliser bars (a frequency spectrum with values from 0 to 1) for music and energy, and a smooth oscilloscope wave (amplitude from −1 to 1) for voice. The sample count must be a power of two: 16 or 32 for a chunky look, 64 or more for detail. Mirror centred bars around the middle, so the bass sits in the centre.

**Frame for each aspect.** Design once in the centre safe zone, then reframe rather than letterbox. For 1:1 (1080×1080), put the cover and title at the top, the wave in the centre and captions in the lower third. For 9:16 (1080×1920), leave more vertical room, and keep captions clear of the bottom 18%. For 16:9, keep the wave wide and low, with captions centred.

**Sync and ship both outputs.** Lay the same audio under the composition and keep the timestamps in its timebase, so captions and voice stay locked. If the voiceover is re-recorded, transcribe again. Burn the animated captions into the MP4 for social, because platforms often ignore sidecar files, and write a plain SRT or VTT from the same tokens for accessibility and search. Include the real audio in the export, so anyone who taps hears it, and make sure the story reads with the sound off.

**Verify with stills before encoding**

1. Render at the first frame, a sampled active-word frame and the last frame, with the real tokens and clip.
2. Check that the highlighted word is the one whose range contains that frame's time. Check that the wave heights match the clip's amplitude at that time, and that the caption phrase on screen is the right one.
3. Check that the burned-in text is legible, the stroke and shadow hold, the caption sits inside the 9:16 safe band, and the cover, title and progress bar render. Look for missing art, captions under the bottom UI band, and bars overflowing the frame.
4. Encode the MP4 with the audio muxed in, and write the SRT or VTT, only after the stills pass.

**Done means** every word has a real timestamp, and the active word pops on its own start with one accent; each page holds one to four words; type is bold, 56–80 px, with a stroke and shadow, in the centre band clear of the bottom 280 px and the side rails; bar height is a pure function of the frame number, with a power-of-two sample count and mirrored centre bars; the clip is 90 seconds or less; the audio and timestamps share one timebase; and both the burned-in MP4 and the sidecar file are delivered.

## Build a fake text-message story

Use this for a chat or text-story video for TikTok, Reels or Shorts: an iMessage, WhatsApp or SMS conversation animated from a script, a reply or reaction video where a thread reveals a punchline, or a batch of chat videos rendered from one template and a messages list or CSV.

**Two rules**

1. One message reveals at a time, on a rhythm. The retention comes from the drip: a beat of typing, a bubble that pops in, then a pause to read. Never dump the whole thread at frame 0. Pace it like a real conversation: a typing indicator before each received reply, and a short read-gap after each bubble.
2. The chrome must read as the real app at once. Sent messages sit on the right and received on the left. Use one app's palette, with a tail on the last bubble of each run, rounded corners of about 18–22 px, and a correct status bar and header. If a viewer cannot tell which app it is within half a second, the illusion breaks.

**Author the script as data.** Each message has `from` (`me` for sent, `them` for received), `text`, an optional `typingMs` (received only), an optional `delayMs` (read-gap before it), an optional `status` (delivered or read, shown under the last sent bubble) and an optional `reaction`. Only `from` and `text` are required, so a CSV with those columns maps straight in. Derive every frame time from this array.

**Turn the array into a timeline.** Walk the messages with a running cursor in milliseconds. For each message, add its read-gap; for received messages, add the typing window; the bubble pops when typing ends; then add about 250 ms to settle. Spring entrances, typing windows, sounds and scroll all read from this one timeline. Add about one second of tail so the last bubble is readable. Compute the total duration from the cursor, not by hand. Snappy threads use `delayMs` of 300–500 and `typingMs` of 500–900. Suspenseful reveals stretch `typingMs` to 1500–2500 before the payoff line.

**Build the bubbles**

- A bubble is a pill of at most 74% of the width, with generous padding, font size about 34 px at 1080 px wide, and a line height of about 1.25. Sent bubbles align right and received bubbles align left.
- Each bubble springs up about 24 px and scales from about 85%, anchored to its own entrance frame.
- Received messages show a three-dot typing bubble, whose dots pulse on a sine wave of the frame number, before the real bubble replaces it. Sent messages just pop; nobody watches themselves type.
- Palettes: iMessage sent blue `#0A84FF`, with the dark-mode received grey `#3B3B3D`; SMS sent green `#37C24A`; WhatsApp sent `#005C4B` and received `#202C33` on a `#0B141A` wallpaper, with grey ticks for sent and blue `#53BDEB` for read. Match one app fully; never mix iMessage chrome with WhatsApp ticks.
- Receipts ("Delivered" or "Read") fade in about 300 ms after the last sent bubble lands. Timestamps go in a centred grey divider above the first message of each new time block, not on every bubble. Tapbacks scale in over the corner of their target about 400 ms after it appears.

**Keep the newest bubble in view.** When the stack grows past the visible area, move the thread up with a spring each time a message lands, so it glides rather than jumps. Keep the newest bubble in the lower third of the conversation band, above the compose bar.

**Add one sound per message.** Use a short send pop and a softer receive tone, each placed at the message's entrance frame on the same timeline as the visuals. Keep cues under 300 ms. Never trigger a sound from a timer, because it must survive a headless render.

**Frame it for 9:16 (1080×1920)**

| Zone | Keep clear | Why |
|---|---|---|
| Status bar | Top 120 px | The fake status bar and notch |
| Header | About 150 px | The contact header sells the app; keep it pinned |
| Bottom | About 360 px | The fake compose bar and the platform's caption and audio UI |
| Sides | Centre about 88% of the width | Bubbles never touch the edge |

**Verify with stills**

1. Render at a typing frame, a mid-thread pop and the last bubble.
2. At a typing frame, check that the indicator shows on the received side and the real bubble has not yet appeared.
3. Check that each bubble has the right side, colour and tail, and that receipts, timestamps and tapbacks sit where expected.
4. Check that the newest bubble is in the lower third and inside the safe band, and that the header is pinned under the status bar.
5. Encode only after the stills pass. Confirm the shipped script renders correctly, not just the defaults.

**Done means** one array drives the whole film; timestamps are derived, not placed by hand; each message runs read-gap, then typing (received only), then pop; the chrome matches one app; the thread stays in the safe band with the newest bubble in view; each message has one sound on the timeline; and the duration comes from the script.

## Frame a YouTube intro and outro

Use this to build the two pieces that bracket every video on a channel: a branded intro of 3–5 seconds, a logo sting that says "this is my channel", and an outro whose last 20 seconds hold quiet space for YouTube's end-screen elements. Build both as one reusable template, where only the brand changes.

**Two platform rules**

1. Keep the intro between 3 and 5 seconds, with the logo readable by about 2 seconds. Anything longer costs viewers and hurts the video.
2. The outro must hold at least 20 seconds of quiet layout, and the whole video must be at least 25 seconds long. YouTube allows end-screen elements only in the last 5–20 seconds, so design the outro around where they land.

**Build the sting in beats.** Use three beats within about 3.5 seconds, aligned to the audio.

| Beat | Window | Job |
|---|---|---|
| Windup | 0–0.8 s | Whoosh or build; the logo is not yet readable |
| Impact | About 0.8 s | The logo snaps to full size on the audio hit, with a short white flash |
| Settle | 0.8–1.2 s | The overshoot relaxes to rest; the tagline fades in |
| Hold | 1.2–3.5 s | The brand is legible, then the cut to content |

Set the impact frame as a constant (`round(0.8 × fps)`), not something detected at run time. Align the audio's loudest transient to that frame. The logo scales from about 118% down to 100% with a spring, which gives the snap, and a white flash decays over about six frames. Find the impact frame in any sting by locating its loudest transient.

**Lay out the outro for YouTube's elements.** Treat the frame as two thirds. YouTube's clickable elements sit on the right two thirds, so keep your branding, channel name and any face camera in the left third, top-aligned. Stay away from corners and the bottom, where the mobile progress bar overlaps.

| Element | Native size | Where to leave room (1920×1080) |
|---|---|---|
| Subscribe circle | 294×294 | Right side, vertically near the middle, clear of the edge |
| Next-video card | 615×345 | Upper right or centre right |
| Playlist or link card | 294×294 | Beside the video card |
| Your branding | Free | Left third only, top-aligned |

Render placeholder outlines where the live elements will sit, so you compose around them. Show those guides only in a preview build. The final plate keeps the right side intentionally quiet. The outro can hold a static brand or loop a subtle motion for 20 seconds, but nothing may compete with the cards. Add the real elements in YouTube Studio, snapping them to the placeholders.

**Use one brand template.** Both intro and outro read a single brand object (name, logo, sting audio, background, foreground and accent colours). Keep fonts, layout and timing fixed, so twenty channels stay structurally consistent and only the identity changes. Render an intro and an outro for each brand file.

**Verify with stills before encoding**

1. Render the intro at the windup, the impact frame and the settle, plus the outro's held plate, using the real brand file.
2. On the impact frame, check that the logo is full size and legible and the flash fires. The sting must land on that frame, not near it.
3. In the outro, check that the branding sits in the left third only, the right two thirds are empty, and nothing sits in the bottom band or within about 10% of an edge.
4. Encode both plates with the sting muxed in, only after the stills pass.

**Done means** the intro runs 3–5 seconds, with the logo hit on its impact frame; the outro holds at least 20 seconds, and the whole video runs at least 25 seconds; branding sits in the left third and the right two thirds stay quiet; every text, colour, logo and sound comes from the brand object; and both MP4s play.
