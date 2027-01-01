#!/usr/bin/env bash
# Changed from affaan-m/ECC@c05b2d6 (MIT): skip linked files and preserve literal paths.
# scan-rules.sh — enumerate rule files and extract H2 heading index
# Usage: scan-rules.sh [RULES_DIR]
# Output: JSON to stdout
#
# Environment:
#   RULES_DISTILL_DIR  Override ~/.claude/rules (for testing only)

set -euo pipefail

RULES_DIR="${RULES_DISTILL_DIR:-${1:-$HOME/.claude/rules}}"

[[ "$RULES_DIR" == /* ]] || RULES_DIR="$PWD/$RULES_DIR"
# find's prune cannot see excluded ancestors above its starting point.
case "$RULES_DIR/" in
  */_archived/*)
    jq -n '{"error":"rules path contains an archived directory"}' >&2
    exit 1 ;;
  */.[eE][nN][vV]*)
    jq -n '{"error":"rules path contains an environment directory"}' >&2
    exit 1 ;;
esac
parent="$RULES_DIR"
while [[ -n "$parent" && "$parent" != "$HOME" ]]; do
  if [[ -L "$parent" ]]; then
    jq -n --arg path "$RULES_DIR" '{"error":"linked rules directory","path":$path}' >&2
    exit 1
  fi
  parent="${parent%/*}"
done
if [[ ! -d "$RULES_DIR" ]]; then
  jq -n --arg path "$RULES_DIR" '{"error":"rules directory not found","path":$path}' >&2
  exit 1
fi

# Keep literal filenames intact; do not read linked, archived or environment files.
files=()
while IFS= read -r -d '' f; do
  files+=("$f")
done < <(find "$RULES_DIR" \( -name '_archived' -o -iname '.env*' \) -prune -o \
  -type f -links 1 -name '*.md' -print0)

tmpdir=$(mktemp -d)
_rules_cleanup() { rm -rf "$tmpdir"; }
trap _rules_cleanup EXIT

for i in "${!files[@]}"; do
  file="${files[$i]}"
  rel_path="$file"
  if [[ "$file" == "$HOME/"* ]]; then
    rel_path="~${file#"$HOME"}"
  fi

  # Extract H2 headings (## Title) into a JSON array via jq
  headings_json=$({ grep -E '^## ' "$file" 2>/dev/null || true; } | sed 's/^## //' | jq -R . | jq -s '.')

  # Get line count
  line_count=$(wc -l < "$file" | tr -d ' ')

  jq -n \
    --arg path "$rel_path" \
    --arg file "$(basename "$file")" \
    --argjson lines "$line_count" \
    --argjson headings "$headings_json" \
    '{path:$path,file:$file,lines:$lines,headings:$headings}' \
    > "$tmpdir/$i.json"
done

if [[ ${#files[@]} -eq 0 ]]; then
  jq -n --arg dir "$RULES_DIR" '{rules_dir:$dir,total:0,rules:[]}'
else
  jq -s --arg dir "$RULES_DIR" \
    '{rules_dir:$dir,total:length,rules:sort_by(.path)}' "$tmpdir"/*.json
fi
