<!-- Changed from iart-ai/tiktok-video-skills@51e1a78 (MIT) -->
<!-- Changed from iart-ai/text-message-video-skills@f19d6d8 (MIT) -->
<!-- Changed from iart-ai/youtube-video-skills@56115b5 (MIT) -->
# Captions, voiceover clips and channel bumpers

## Hand off speaker names and roles to the maintained lower thirds

Tell the requester where the work belongs: “Name lower thirds are not covered by this caption section. The deprecated duplicate was skipped. MegaPack’s maintained speaker overlay is `craft:lower-thirds` in the craft collection.” Speech captions cannot establish a speaker’s identity.

Prepare one handoff row per confirmed appearance, including returns: `speakerId,exactName,role,fps,firstFrame,lastFrameInclusive`. Use the delivery timeline and exact frame rate. At constant 30 fps a label visible from 2 s up to but not including 5 s occupies frames 60–149, not frame 150. For variable-rate footage map the source timestamps to the delivery timeline before numbering frames. Ask for missing names, roles or cues rather than guessing.

If tools are not permitted, return the handoff and mark the renderer **not checked**, not missing. Otherwise, from the trusted plugin root use `python3 -IB runtime/pack.py playbook --show -- 'craft:lower-thirds'`. If the result is disabled, excluded or unavailable, stop and report it. Never bypass policy with a direct path. On a permitted match, follow that guide. Check the longest name, entrances, holds, exits and caption clearance over the real background; stagger overlapping labels or position them separately.

## Caption or wave a voiceover clip for a muted feed

Use this for a captioned clip of a voiceover, podcast soundbite or quote for Reels, TikTok, Shorts or a feed. Choose word-by-word or karaoke captions on a 9:16 short, open captions burned onto audio from a transcript, or an audiogram: a moving waveform or equaliser with captions, cover art, a title and a progress bar. Most feed video plays muted, so the captions must carry the message.

Captions transcribe speech; they do not establish identity. For speaker names and roles, use the separate lower-thirds handoff only if permitted.

**Two rules for captions.** First, use word-level timing, never line-level. Transcribe to word timestamps, and transcribe again if only sentence cues exist, because an even split drifts at once. Second, readability beats style: bold sans, a heavy stroke or shadow, and high contrast first.

**Two rules for the wave.** First, drive every bar height from the frame number, never from a live audio analyser. A renderer paints frames out of order, so a live analyser desynchronises or freezes. Decode the clip to amplitude samples once, before rendering, and index them by frame. Second, keep the clip short: trim it to 90 seconds or less, or read a window around the current frame for a long file.

```tsx
import { useWindowedAudioData, visualizeAudio } from "@remotion/media-utils";
import { staticFile, useCurrentFrame, useVideoConfig } from "remotion";

export function useEpisodeBars() {
  const frame = useCurrentFrame();
  const { fps } = useVideoConfig();
  const { audioData, dataOffsetInSeconds } = useWindowedAudioData({
    src: staticFile("episode.mp3"), frame, fps, windowInSeconds: 10,
  });
  if (!audioData) return null; // still loading; no hooks below this line
  return visualizeAudio({ frame, fps, audioData, dataOffsetInSeconds, numberOfSamples: 32 });
}
```

**Pick the wave by content.** Equaliser bars (`visualizeAudio`, a frequency spectrum, values 0–1) suit music and energy. For a spoken audiogram, sample the decoded waveform (`visualizeAudioWaveform`, amplitude −1 to 1) at each frame. Divide the window into 64 bins and draw the peak absolute amplitude of each bin as a bar extending equally above and below the centre line. A continuous oscilloscope trace is an alternative only when requested. Use 16–32 samples (a power of two) for a chunky look, and 64 or more for detail. Mirror centred bars around the middle, so the bass sits in the centre.

**Long files: window, don't load.** Put an authorized local file in the project’s public assets. Call `useEpisodeBars()` unconditionally inside a component and draw the bars once it returns samples. The example assumes untrimmed playback starting at frame zero on that component’s clock. Pass the returned window offset to the visualizer exactly once; do not also subtract it from `frame`. For edited speech, first trim a local clip, rebase the word timestamps and start the clip and its bars together in the same sequence. If byte ranges are unavailable, `useAudioData(src)` can decode the whole short clip instead. Check a known transient on either side of a window boundary and after a backward seek.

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

**Lay out five fixed layers.** Use a background (brand colour, subtle gradient or blurred cover) that never fights the captions; cover art and title in the top zone; the wave in the centre band as the hero; captions as one short phrase at a time, switched on its start frame on the same audio clock as the wave; and a thin progress bar whose width is `frame / durationInFrames`. Keep each layer in its fixed zone, so one composition crops to every aspect.

**Frame for each aspect.** Design once in the centre safe zone, then reframe rather than letterbox. For 1:1 (1080×1080), put the cover and title at the top, the wave in the centre and captions in the lower third. For 16:9, keep the wave wide and low, with captions centred.

**Sync and ship both outputs.** Keep the timestamps in the composition's timebase, so captions and voice stay locked. Burn the animated captions into the MP4, because platforms often ignore sidecar files, and write a plain SRT or VTT from the same tokens. Include the real audio with `<Audio>`.

**Verify with stills before encoding**

1. Render the first frame, a sampled active-word frame and the last frame, with the real tokens and clip.
2. Check that the highlighted word's range contains that frame's time, that the wave matches the clip's amplitude there, and that the caption is the right phrase.
3. Check that the text is legible, sits inside the 9:16 safe band, and that the cover, title and progress bar render.
4. Encode the MP4 with the audio muxed in, and write the SRT or VTT, only after the stills pass.

**Output contract.** A Remotion project with the audiogram registered (`<Composition>` with a zod `schema` and `defaultProps`), frame-driven with no `Date.now()`, `Math.random()` or timers and no realtime analyser. Bake the amplitude samples offline, so no audio is analysed at render time. Deliver the `out/*.mp4` plus the project, so the audio and captions can be re-rendered.

- `./node_modules/.bin/remotion still Audiogram out/f-mid.png --frame=N --props=./props.json` renders a frame with the shipped props; use `./node_modules/.bin/remotion compositions` to read `durationInFrames` and `fps`, and pick the last frame as `durationInFrames - 1`.
- `./node_modules/.bin/remotion render Audiogram out/audiogram.mp4 --props=./props.json` encodes once the stills check out.
- For a README demo, `./node_modules/.bin/remotion render Audiogram out/demo.gif --codec=gif`.
- The bundled `"$media/scripts/contact-sheet.sh"` tiles the stills and `"$media/scripts/probe-mp4.sh"` asserts the encode's dimensions and fps.

**Before you finish**

- Wave heights and captions match the audio at each checked frame, and captions stay clear of the bottom 18% UI band.
- The MP4 plays with real audio, and the story reads with the sound off.

## Build a fake text-message story

Use this for a chat or text-story video for TikTok, Reels or Shorts: an iMessage, WhatsApp or SMS conversation animated from a script, a reply or reaction video where a thread reveals a punchline, or a batch of chat videos rendered from one template and a messages list or CSV.

**Two rules**

1. One message reveals at a time, on a rhythm. The retention comes from the drip: a beat of typing, a bubble that pops in, then a pause to read. Never dump the whole thread at frame 0. Show a typing indicator before each received reply, and a short read-gap after each bubble.
2. The chrome must read as the real app at once. Sent messages sit on the right and received on the left, with a tail on the last bubble of each same-sender run, rounded corners of about 18–22 px, and a correct status bar and header. Use one app's palette. If a viewer cannot tell which app it is within half a second, the illusion breaks.

**Author the script as data.** Each message has `from` (`me` for sent, `them` for received), `text`, an optional `typingMs` (received only), an optional `delayMs` (read-gap before it), an optional `status` (delivered or read, under the last sent bubble) and an optional `reaction`. Only `from` and `text` are required, so a CSV with the columns `from,text,typingMs,delayMs,status` maps straight into the `Message[]` array. Derive every frame time from this array.

**Turn the array into a timeline.** Walk the messages with a running cursor in milliseconds. For each message, add its read-gap; for received messages, add the typing window; the bubble pops when typing ends; then add about 250 ms to settle. Spring entrances, typing windows, sounds and scroll all read from this one timeline, and the cursor sets the duration. Add about one second of tail so the last bubble is readable. Compute the total duration in `calculateMetadata` from the cursor, not by hand. Snappy threads use `delayMs` of 300–500 and `typingMs` of 500–900. Suspenseful reveals stretch `typingMs` to 1500–2500 before the payoff line.

**Build the bubbles**

- A bubble is a max-width pill of at most 74% of the width, with padding of about 14 px by 18 px, font size about 34 px at 1080 px wide, and a line height of about 1.25. Sent bubbles align right and received bubbles align left.
- Each bubble springs up about 24 px and scales from about 85%, anchored to its own entrance frame.
- Received messages show a three-dot typing bubble, whose dots pulse on a sine wave of the frame number, before the real bubble replaces it. Sent messages just pop; nobody watches themselves type.
- Palettes: iMessage sent `#0A84FF` (light background `#1C1C1E`); dark-mode received grey `#3B3B3D`, or light-mode received `#E9E9EB` with black text. SMS sent green `#37C24A`. WhatsApp sent `#005C4B` and received `#202C33` on a `#0B141A` wallpaper, with grey ticks for sent and blue `#53BDEB` for read. Match one app fully; never mix iMessage chrome with WhatsApp ticks.
- Receipts ("Delivered" or "Read") fade in about 300 ms after the last sent bubble lands. Timestamps go in a centred grey divider above the first message of each new time block, not on every bubble. Tapbacks scale in over the corner of their target about 400 ms after it appears.

**Keep the newest bubble in view.** When the stack grows past the visible area, move the thread up with a spring each time a message lands, so it glides rather than jumps. Keep the newest bubble in the lower third of the conversation band, above the compose bar.

**Add one sound per message.** Use a short send pop and a softer receive tone, each placed at the message's entrance frame on the same timeline as the visuals. Keep cues under 300 ms.

**Render frame-driven.** Every bubble entrance, typing pulse, scroll offset and sound cue reads `useCurrentFrame()`. Use no `Date.now()`, `Math.random()`, CSS transitions or timers, so stills and renders are deterministic. Ship it as a Remotion `<Composition>` with a zod `schema` and `defaultProps`, whose props are the messages array. For a quick preview without a build, open the same timeline as a standalone HTML page and seek it with `?t=N`.

**Frame it for 9:16 (1080×1920)**

| Zone | Keep clear | Why |
|---|---|---|
| Status bar | Top 120 px | The fake status bar and notch |
| Header | About 150 px | The contact header sells the app; keep it pinned |
| Bottom | About 360 px | The fake compose bar and the platform's caption and audio UI |
| Sides | Centre about 88% of the width | Bubbles never touch the edge |

**Verify with stills**

1. Render with the shipped thread (not only the defaults) at a typing frame, a mid-thread pop and the last frame:

```bash
./node_modules/.bin/remotion still TextThread out/f-typing.png --frame=24 --props='{"threadSrc":"thread.json"}'
./node_modules/.bin/remotion still TextThread out/f-mid.png --frame=90 --props='{"threadSrc":"thread.json"}'
./node_modules/.bin/remotion still TextThread out/f-end.png --frame=N --props='{"threadSrc":"thread.json"}'   # N = durationInFrames - 1
```

2. At a typing frame, check that the indicator shows on the received side and the real bubble has not yet appeared.
3. Check that each bubble has the right side, colour and tail, and that receipts, timestamps and tapbacks sit where expected.
4. Check that the newest bubble is in the lower third and inside the safe band, and that the header is pinned under the status bar.
5. The bundled `"$media/scripts/contact-sheet.sh"` tiles the stills and `"$media/scripts/probe-mp4.sh"` asserts the encode. Then run `./node_modules/.bin/remotion render TextThread out/thread.mp4 --props='{"threadSrc":"thread.json"}'`, and for a README proof clip, `--codec=gif`.
6. For a batch, verify one representative thread before rendering all of them with `@remotion/renderer` from the same template.

**Done means** one array drives the whole film; timestamps are derived, not placed by hand; each message runs read-gap, then typing (received only), then pop; the chrome matches one app; the thread stays in the safe band with the newest bubble in view; each message has one sound on the timeline; the duration comes from the script; and nothing renders from timers or `Math.random()`.

## Frame a YouTube intro and outro

Use this to build the two pieces that bracket every video on a channel: a branded intro of 3–5 seconds, a logo sting that says "this is my channel", and an outro whose last 20 seconds hold quiet space for YouTube's end-screen elements. Build both as one reusable template, where only the brand changes. Both deliverables are MP4s, so verify the stills first.

**Two platform rules**

1. Build the intro at 3 to 5 seconds, with the logo readable by about 2 seconds. Anything longer costs viewers and hurts the video, so cut it to this length in the composition.
2. The outro must hold at least 20 seconds of quiet layout, and the whole video must be at least 25 seconds long. YouTube allows end-screen elements only in the last 5–20 seconds, so design the outro around where they land.

**Build the sting in beats.** Use one 3–5 second intro for every channel. Use three beats within about 3.5 seconds, aligned to the audio.

| Beat | Window | Job |
|---|---|---|
| Windup | 0–0.8 s | Whoosh or build; the logo is not yet readable |
| Impact | About 0.8 s | The logo snaps to full size on the audio hit, with a short white flash |
| Settle and hold | 0.8–3.5 s | The overshoot relaxes to rest, the tagline fades in, then the cut to content |

Set the impact frame as a constant, `Math.round(0.8 × fps)`, not something detected at run time. For each new sting, measure the loudest transient offline. Move the audio by `IMPACT / fps - transientSeconds`, padding or trimming the lead-in, not moving the logo cue. At 30 fps that is frame 24 for every channel. At 1920×1080 inset branding at least 192 px horizontally and 108 px vertically, avoiding the bottom player controls as well. The logo springs from 1.18 to 1, so the overshoot is the snap, and a white flash decays over about six frames:

```jsx
const IMPACT = Math.round(0.8 * fps);
const scale = spring({ frame: frame - IMPACT, fps, from: 1.18, to: 1, config: { damping: 9, mass: 0.5 } });
const flash = interpolate(frame - IMPACT, [0, 6], [0.9, 0], { extrapolateLeft: "clamp", extrapolateRight: "clamp" });
```

For a CSS or GSAP variant, keep the same beats: a keyframe or timeline that takes the logo from 1.18 to 1 with an overshoot ease starting at the impact time, and a white overlay that fades from 0.9 to 0 over about six frames.

**Lay out the outro for YouTube's elements.** Treat the frame as two thirds. YouTube's clickable elements sit on the right two thirds, so keep branding, channel name and any face camera in the left third, top-aligned. Stay away from the corners and the bottom, where the mobile progress bar overlaps. Plan at most four end-screen elements: one video and the subscribe circle is the highest-click-rate pair.

| Element | Native size | Where to leave room (1920×1080) |
|---|---|---|
| Subscribe circle | 294×294 | Right 250 px, bottom 150 px, clear of the edge |
| Next-video card | 615×345 | Right 90 px, top 110 px (upper right) |
| Playlist or link card | 294×294 | Beside the video card |
| Your branding | Free | Left third only, top-aligned |

Render dashed placeholder outlines where the live elements will sit, so you compose around them:

```jsx
const zone = { position: "absolute", border: "2px dashed rgba(255,255,255,.25)", borderRadius: 12 };

export const EndScreen = ({ brand }) => (
  <div style={{ flex: 1, background: brand.bg }}>
    {/* LEFT THIRD: your brand */}
    <div style={{ position: "absolute", left: 80, top: 90, width: 560 }}>
      <Img src={staticFile(brand.logo)} style={{ width: 220 }} />
      <div style={{ color: brand.fg, font: "700 56px Inter", marginTop: 24 }}>{brand.name}</div>
    </div>
    {/* RIGHT TWO-THIRDS: guides only; drop them in the final render */}
    <div style={{ ...zone, width: 615, height: 345, right: 90, top: 110 }} />
    <div style={{ ...zone, width: 294, height: 294, right: 250, bottom: 150, borderRadius: 999 }} />
  </div>
);
```

Show the guides only in a preview build. The final plate keeps the right side intentionally quiet, and the outro can loop a subtle motion for 20 seconds, but nothing may compete with the cards. On a 1080×1920 plate, keep the bottom 18% clear of any element. Add the real elements in YouTube Studio, snapping them to the placeholders.

**Use one brand template.** Both intro and outro read a single brand object (name, logo, sting audio, background, foreground and accent colours). Keep fonts, layout and timing fixed, so twenty channels stay structurally consistent. Render an intro and an outro for each brand file:

```bash
for f in brands/*.json; do
  name=$(basename "$f" .json)
  ./node_modules/.bin/remotion render Intro "out/${name}-intro.mp4" --props="$f"
  ./node_modules/.bin/remotion render Outro "out/${name}-outro.mp4" --props="$f"
done
```

**Keep the motion frame-driven.** Register both compositions with a zod `schema` and `defaultProps`. Use no `Date.now()`, `Math.random()` or timers, and mount the sting with `<Audio src={staticFile()}>`, so the export carries it.

**Verify with stills before encoding**

1. Render the intro at the windup, the impact frame and the settle, plus the outro's held plate, using the real brand file. Read the frame count with `./node_modules/.bin/remotion compositions`.

```bash
./node_modules/.bin/remotion still Intro out/i-impact.png --frame=24 --props=./brand.json   # round(0.8 × fps)
./node_modules/.bin/remotion still Outro out/o-end.png --frame=N --props=./brand.json       # N = durationInFrames - 1
```

2. On the impact frame, check that the logo is full size and legible and the flash fires. The sting must land on that frame, not near it.
3. In the outro, check that the branding sits in the left third only, the right two thirds are empty, and nothing sits in the bottom band or within about 10% of an edge.
4. Use the bundled helpers: tile the stills with `"$media/scripts/contact-sheet.sh" sheet.png f-hook.png f-mid.png f-end.png`, then assert the encode with `"$media/scripts/probe-mp4.sh" out.mp4 1920x1080 30`. Encode both plates with the sting muxed in, `./node_modules/.bin/remotion render Intro out/intro.mp4 --props=./brand.json`, and add `--codec=gif` for a README demo.

**Done means** the intro runs 3–5 seconds, with the logo hit on its impact frame; the outro holds at least 20 seconds, and the whole video runs at least 25 seconds; branding sits in the left third, the right two thirds stay quiet, and no more than four end-screen elements are planned; every text, colour, logo and sound comes from the brand object; and both MP4s play.