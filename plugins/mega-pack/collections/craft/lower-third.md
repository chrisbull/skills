<!-- Changed from iart-ai/lower-thirds-skills@58d3623 (MIT) -->
# Lower thirds and broadcast overlays

## Build a lower third that survives the edit

A lower third identifies a speaker over footage. For an editor or stream, deliver a transparent overlay: whatever you do not draw stays see-through. For a roster baked into vertical clips, use the Remotion path below instead; H.264 MP4 is not an alpha asset. Make it in one pass. Do not ask questions the brief answers or a sensible default covers; list the defaults you chose when you deliver.

### Read the brief

1. Take the words exactly as they should read: names, roles, show name, handle, scripture reference, song title. Keep the user's spelling and punctuation. Never invent a title or a surname. Omit the second line if none is supplied.
2. Make one entry in `CARDS` per person or item. Each renders to its own file with the same design. Add fields only when a card needs more than `title` and `sub`.
3. Choose the output by destination:
   - OBS or a stream: WebM only.
   - A web page: WebM plus the Safari HEVC copy.
   - Premiere Pro, DaVinci Resolve or Final Cut Pro: ProRes 4444 `.mov`.
   - An editor without alpha: MP4 on a green ground, for chroma key.
   - Both a web page and an editor are named: deliver both. Nothing said: WebM and `.mov`.
4. Take the look from the show, its brand colours and its mood (news, podcast, gaming, documentary, church, corporate), not from the template.
5. Overlay defaults: 1920×1080 at 30 fps; about 8 seconds (build-in under a second, still hold 5–6 seconds, build-out half a second); lower left; silent.

### Design it for this show

For overlays, use the bundled `runtime/media/lower-thirds` kit. Copy `templates/lower-third.html` into the working folder as `page.html`. Rewrite `drawGraphic` for the brief, then check and render from that folder. Read `runtime/media.md`, substitute the kit’s `scripts/render.mjs` path for `render.mjs` below and, after inspecting the page, prefix each browser command with `MEGAPACK_TRUST_PAGE=1`. Without it, apply the same design and checks in a transparent canvas renderer.

- **Legible over any footage.** Put text on its own backing: a panel, a bar, a band or a heavy shadow. Thin light text vanishes on a bright shot.
- **Inside title-safe.** Keep every pixel at least 5% from each edge (`SAFE` in the template is 6%). Put straps in the lower band (16:9 baseline 80–85% down) and bugs in a corner. Keep the middle clear for the speaker.
- **Small.** A name strap covers a few percent of the frame. At 1080p the name is about 50–80 px tall, the role about half that.
- **Still while read.** Put the motion into the build-in and build-out. The hold does not move, or moves so little it does not pull the eye.
- **Start and end empty.** The first and last frames hold nothing. Keep `LEAD` and `TAIL`.
- **Never cut the words.** Use `fit()` so a long name shrinks to its box. Size every wipe to the widest thing it reveals. Check the longest entry in `CARDS`.
- **Fonts.** Use local `@font-face` rules for the weights and italics you use. For an authorised online version use one Google Fonts `<link>` per family; keep offline renders local. List every face in `FONTS` (`'700 Inter'`) so nothing falls back.
- **Digits.** Old-style serifs (Cormorant, EB Garamond, Playfair Display) drop their numerals below the line, and canvas cannot switch them. For a card with digits ("Episode 12"), choose a lining-numeral face (Lora is one) and check the stills.

If several graphics share the screen, use one page with its own timings, or one page per graphic when the editor places them separately. Say which you chose.

### Bake a roster into social clips instead

<!-- Changed from iart-ai/tiktok-video-skills@51e1a78 (MIT) -->

Register `LowerThird` as a Remotion `<Composition>` with a Zod `schema` and `defaultProps`, normally 1080×1920 (9:16) at 30 fps. Pass `name`, `role` and `theme` as props. Lock the font, one accent colour, bar treatment and corner radius in that shared theme. For a sequence, map roster rows to `<Sequence>` instances, starting each after the preceding clip's full duration. For separate files, export one row at a time.

- Keep two lines at most. Set the bold name at least 1.6× the size of the lighter, accent-coloured role. Use a backing bar, scrim or shadow. Pin both lines to the same safe left edge and grow rightward; never recenter for longer names. In portrait lift the band above the bottom 18% (allow 20–35% for heavier UI), avoiding the top 12% and right action rail throughout.
- Choose one reveal across the series: slide 24–40 px while fading, sweep a bar over the text, or mask the letters. For a plugin-free CSS mask, interpolate `clip-path` from `inset(0 100% 0 0)` to `inset(0 0% 0 0)` and reverse on exit. Compute each value from `useCurrentFrame()` only, never timers, `Date.now()` or `Math.random()`.
- At 30 fps ease out over 12–18 frames on entry. Start the bar first, the name 3–6 frames later, then the role another 3–6 frames later. Hold completely still for 90–150 frames (3–5 s), long enough to read the actual lines twice. Ease in on exit over 8–12 frames, about two-thirds of entry. Never hard-cut either end.
- Before batching, use one real roster row, preferably the longest. Read fps and `durationInFrames` with `./node_modules/.bin/remotion compositions --props=row.json`. Run `./node_modules/.bin/remotion still LowerThird out/enter.png --frame=8 --props=row.json` and repeat for mid-hold and mid-exit with separate filenames. At 15 + 120 + 10 frames, try 8, 75 and 140. Tile with the bundled `"$media/scripts/contact-sheet.sh" sheet.png out/enter.png out/hold.png out/exit.png`. Verify partial entry and exit, complete reveal through the hold, type hierarchy, brand consistency, legibility and safe margins. Fix and recheck before encoding.
- Composite over the intended footage or ground. For each validated row run `./node_modules/.bin/remotion render LowerThird out/person.mp4 --props=row.json` with a distinct ID and props file. Play and check size and fps with `"$media/scripts/probe-mp4.sh" out/person.mp4 1080x1920 30` if available, otherwise `ffprobe`. Deliver the branded clips and project. Optional preview: `./node_modules/.bin/remotion render LowerThird out/demo.gif --codec=gif --props=row.json`.

### Check transparent overlays

Confirm Node 18+, `playwright-core`, ffmpeg and Chrome are present; if one is missing, say which. Run these from the working folder, in order:

```bash
node render.mjs page.html --check                       # fonts, transparency, empty first/last frame, title-safe, timing
node render.mjs page.html shot --stills 3s              # the hold, over a checkerboard, dark and light footage
node render.mjs page.html in.jpg --sheet 0.1 --in       # build-in, frame by frame, cropped to the graphic
node render.mjs page.html out.jpg --sheet 0.1 --out     # build-out
```

`--check` must pass, but it cannot see text cut by a wipe or hard to read. Your eyes must confirm:

- **Stills:** every word reads over both the dark and the light ground, and the spacing is even.
- **Sheets:** nothing jumps; no text shows before or outside its revealed panel; no text is cut mid-hold; the build-out is as clean as the build-in.
- **Every card.** `--card N` counts from 0, so `--card 1` is the second.

Fix and look again until all of it holds. Done means `--check` passes and every still and sheet passes for every card.

### Render and deliver

```bash
node render.mjs page.html maya-chen.webm                 # VP9 with alpha
node render.mjs page.html maya-chen.mov                  # ProRes 4444 with alpha (large)
node render.mjs page.html daniel-ortiz.webm --card 1     # the next card
node render.mjs page.html maya-chen-4k.webm --scale 2    # 3840x2160
node render.mjs page.html maya-chen-green.mp4 --ground '#00ff00'
```

The script refuses an MP4 without `--ground`, because H.264 has no alpha. It also decodes a frame from the hold to confirm WebM and `.mov` carry alpha. If either check fails, fix it before you deliver.

Hand over the files; the page, so the user can change a name and re-render; two or three lines on using the files in their tool (use the delivery table and verify alpha over light and dark footage); and the defaults you chose.

| Tool | File | Notes |
|---|---|---|
| OBS Studio | `.webm` | Media Source |
| OBS Studio, live text | the page | Browser Source with `?obs` |
| Premiere Pro | `.mov` (ProRes 4444) | Premiere ignores WebM alpha; see-through areas come in black |
| DaVinci Resolve | `.mov` | If edges look dark or haloed, set Clip Attributes → Alpha Mode to Straight |
| Final Cut Pro | `.mov` | Drop it on a connected clip above the footage |
| Web page | `.webm` plus HEVC `.mov` for Safari | See below |
| Editor without alpha | `.mp4 --ground '#00ff00'` | Key out the green; thin text may fringe |

**OBS Media Source.** 1) Add **Media Source** and pick the `.webm`. 2) Untick **Loop**; tick **Restart playback when source becomes active**. 3) Place it above the camera, unscaled at 0,0. 4) For a cue, give it a **Show/Hide** hotkey; showing it plays it once. One source per card.

**OBS Browser Source.** Changes names without re-rendering. 1) Add **Browser Source**, untick **Local file**, and set the URL to `file:///full/path/to/page.html?obs&card=0`. 2) Width 1920, height 1080. 3) Tick **Refresh browser when scene becomes active**. Add `&loop` to repeat. Edit `CARDS` and refresh to change a name.

**Web page.** Chrome and Edge play WebM with alpha. Safari plays HEVC with alpha. Make the Safari file (`hevc_videotoolbox` encodes only on macOS):

```bash
ffmpeg -c:v libvpx-vp9 -i lower-third.webm -c:v hevc_videotoolbox -alpha_quality 0.75 -tag:v hvc1 -b:v 2M lower-third-safari.mov
```

Put the HEVC source first in the video element, with the WebM second as fallback.

**From a WebM you already have.** `render.mjs` writes ProRes 4444 directly, which is better. To convert, decode with libvpx so alpha survives: `ffmpeg -c:v libvpx-vp9 -i lower-third.webm -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le lower-third.mov`.
