#!/usr/bin/env bash
# Changed from iart-ai/ad-video-skills@b4375b4 (MIT)
set -euo pipefail
html="${1:?usage: seek-shot.sh <file.html> [seconds ...]}"; shift
[[ -f "$html" ]] || { printf '%s\n' 'Expected a local HTML file' >&2; exit 1; }
if (( $# == 0 )); then set -- 0 1.5 3; fi
for t in "$@"; do
  [[ "$t" =~ ^[0-9]+([.][0-9]+)?$ ]] || { printf '%s\n' 'Expected nonnegative seconds' >&2; exit 1; }
done
exec node "$(dirname "$0")/../seek.mjs" "$html" "$@"
