#!/usr/bin/env bash
# Changed from iart-ai/ad-video-skills@b4375b4 (MIT)
# contact-sheet.sh — tile frames side-by-side into one image for one-glance inspection.
#
# The verify loop wants start | mid | end seen together (does the hook read? does the loop seam
# match? any clipped text?). One image beats flipping between three.
#
# Usage:
#   scripts/contact-sheet.sh sheet.png frame-0.png frame-1.5.png frame-3.png
# All inputs must share the same height (frames from the same render do). Needs: ffmpeg.
set -euo pipefail
out="${1:?usage: contact-sheet.sh <out.png> <frame.png> [frame.png ...]}"; shift
[ "$#" -ge 1 ] || { echo "need at least one frame"; exit 1; }
[[ "$out" != -* && "$out" != *:* && ! -L "$out" && ! -e "$out" ]] || exit 1
inputs=()
for f in "$@"; do
  [[ -f "$f" && ! -L "$f" && "$f" != -* && "$f" != *:* && ! "$f" -ef "$out" ]] || exit 1
  inputs+=(-protocol_whitelist file -i "$f")
done
dir=$(mktemp -d "$(dirname "$out")/.sheet-XXXXXXXX")
trap 'rm -rf "$dir"' EXIT
sheet="$dir/$(basename "$out")"
if [ "$#" -eq 1 ]; then cp "$1" "$sheet"; else
  ffmpeg -nostdin -n -loglevel error "${inputs[@]}" -filter_complex "hstack=inputs=$#" -frames:v 1 "$sheet"
fi
[[ -s "$sheet" ]] || exit 1
ln "$sheet" "$out"
echo "  ✓ contact sheet ($# frame(s)) → $out"
