<!-- Changed from iart-ai/lower-thirds-skills@58d3623 (MIT) -->
# Lower thirds and broadcast overlays

## Build a lower third that survives the edit

A lower third is the name-and-role graphic in the bottom part of the frame. It sits over footage you never see, so the deliverable is a file with an alpha channel: whatever you do not draw stays see-through. Make it in one pass. Do not ask questions the brief answers or a sensible default covers; list the defaults you chose when you deliver.

### Read the brief

1. Take the words exactly as they should read: names, roles, show name, handle, scripture reference, song title. Keep the user's spelling and punctuation. Never invent a title or a surname. If there is no second line, use the user's own words for one, or leave it out.
2. Make one entry in `CARDS` per person or item. Each renders to its own file with the same design. Add fields only when a card needs more than `title` and `sub`.
3. Choose the output by destination:
   - OBS or a stream: WebM only.
   - A web page: WebM plus the Safari HEVC copy.
   - Premiere Pro, DaVinci Resolve or Final Cut Pro: ProRes 4444 `.mov`.
   - An editor without alpha: MP4 on a green ground, for chroma key.
   - Both a web page and an editor are named: deliver both. Nothing said: WebM and `.mov`.
4. Take the look from the show, its brand colours and its mood (news, podcast, gaming, documentary, church, corporate), not from the template.
5. Defaults unless told otherwise: 1920×1080 at 30 fps; about 8 seconds (build-in under a second, still hold 5–6 seconds, build-out half a second); lower left; silent.

### Design it for this show

Rewrite the template's `drawGraphic` for the brief; the template shows structure, not the look. Apply these to every design:

- **Legible over any footage.** Put text on its own backing: a panel, a bar, a band or a heavy shadow. Thin light text vanishes on a bright shot.
- **Inside title-safe.** Keep every pixel at least 5% from each edge (`SAFE` in the template is 6%). The lower third lives in the bottom third; the middle stays empty for the speaker.
- **Small.** A name strap covers a few percent of the frame. At 1080p the name is about 50–80 px tall, the role about half that.
- **Still while read.** Put the motion into the build-in and build-out. The hold does not move, or moves so little it does not pull the eye.
- **Start and end empty.** The first and last frames hold nothing. Keep `LEAD` and `TAIL`.
- **Never cut the words.** Use `fit()` so a long name shrinks to its box. Size every wipe to the widest thing it reveals. Check the longest entry in `CARDS`.
- **Fonts.** One Google Fonts `<link>` per family, with the weights and italics you use. List every face in `FONTS` (`'700 Inter'`) so nothing falls back.
- **Digits.** Old-style serifs (Cormorant, EB Garamond, Playfair Display) drop their numerals below the line, and canvas cannot switch them. For a card with digits ("Episode 12"), choose a lining-numeral face (Lora is one) and check the stills.

If several graphics share the screen, use one page with its own timings, or one page per graphic when the editor places them separately. Say which you chose.

### Check it

Confirm Node 18+, ffmpeg and Chrome are present; if one is missing, say which. Run these from the working folder, in order:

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

Hand over the files; the page, so the user can change a name and re-render; two or three lines on using the files in their tool (table below); and the defaults you chose.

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
