#!/bin/sh
# List the tools Mega Pack uses, each with its version or "missing".
# Exits 1 if a required tool is missing. Uses no network.
# What each tool is for and how to install it: plugins/mega-pack/docs/tools.md
missing=0

# row <required|optional> <name> <version, or empty if missing>
row() {
  printf '%-9s %-13s %s\n' "$1" "$2" "${3:-missing}"
  if [ -z "$3" ] && [ "$1" = required ]; then missing=1; fi
}

# tool <required|optional> <command> [version argument]
tool() {
  version=
  if command -v "$2" >/dev/null 2>&1; then
    version=$("$2" "${3:---version}" 2>&1 </dev/null | grep -m 1 '[0-9]\.[0-9]')
    # A tool that is there but won't start counts as missing.
  fi
  row "$1" "$2" "$version"
}

# Playwright on the PATH, or else the newest copy npx has kept.
playwright_version() {
  if command -v playwright >/dev/null 2>&1; then playwright --version; return; fi
  sed -n 's/^  "version": "\(.*\)",*$/\1 (npx cache)/p' \
    "${npm_config_cache:-$HOME/.npm}"/_npx/*/node_modules/playwright/package.json 2>/dev/null |
    sort -t. -k1,1n -k2,2n -k3,3n | tail -n 1
}

# Newest Chromium build Playwright finished downloading.
chromium_build() {
  for done_file in "${PLAYWRIGHT_BROWSERS_PATH:-$HOME/Library/Caches/ms-playwright}"/chromium*/INSTALLATION_COMPLETE; do
    [ -f "$done_file" ] && basename "$(dirname "$done_file")"
  done | sed 's/.*-/build /' | sort -k2n | tail -n 1
}

tool required git
tool required node
tool required python3
tool required dot -V
tool required bun
row required playwright "$(playwright_version)"
row required chromium "$(chromium_build)"
tool required tmux -V

tool optional gh
tool optional codex
tool optional agy
tool optional cursor-agent
tool optional vercel
tool optional flyctl version
tool optional docker
tool optional colima
tool optional ffmpeg -version
tool optional manim
tool optional pdftotext -v
tool optional shellcheck
tool optional vulture
tool optional jq
tool optional rg
tool optional uv

exit "$missing"
