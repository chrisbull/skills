#!/usr/bin/env bash
# Turn a skill in this repo off or on without deleting it.
#
# Usage: skill-state.sh disable <name>   add it to .skillignore, drop it from its plugin.json
#        skill-state.sh enable <name>    the reverse
#        skill-state.sh list             every skill with its state
#
# A disabled skill stays in its plugin folder and README (under "Disabled").
# scripts/check.sh compares .skillignore with the plugin manifests. This script
# changes the checkout, not installed copies. Update the plugin after release.
#
# The manifest is the one that ships the skill,
# plugins/<name>/.claude-plugin/plugin.json. Claude Code loads everything in a
# plugin's skills/ folder whatever its manifest says, so those are refused.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
IGNORE=.skillignore

usage() { sed -n '4,6p' "$0" | sed 's/^# \{0,1\}//' >&2; exit 2; }

disabled_names() { [ -f "$IGNORE" ] && sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e '/^$/d' "$IGNORE" || true; }

# Path of the skill folder for a name, or nothing.
find_skill() {
  local name="$1" hit
  hit="$(find ./plugins -name SKILL.md -path "*/$name/SKILL.md" 2>/dev/null | head -1)"
  [ -n "$hit" ] && dirname "$hit"
}

# The plugin folder that ships a skill folder.
owner() { local p="${1#./plugins/}"; echo "./plugins/${p%%/*}"; }

# Add or remove a skill folder in its plugin's manifest, and say so if that changed anything.
manifest_edit() { # add|remove <skill folder>
  local plugin
  plugin="$(owner "$2")"
  node -e '
    const fs = require("fs");
    const [op, plugin, dir] = process.argv.slice(1);
    const f = plugin.replace(/^\.\//, "") + "/.claude-plugin/plugin.json";
    const m = JSON.parse(fs.readFileSync(f, "utf8"));
    const skills = m.skills || [];
    const same = p => (p.replace(/\/+$/, "") || ".");
    const rel = dir === plugin ? "./" : "./" + dir.slice(plugin.length + 1);
    const listed = skills.some(p => same(p) === same(rel));
    if (listed === (op === "add")) process.exit(0);
    m.skills = op === "add" ? [...skills, rel].sort() : skills.filter(p => same(p) !== same(rel));
    fs.writeFileSync(f, JSON.stringify(m, null, 2) + "\n");
    console.log(`${op === "add" ? "added" : "removed"} ${rel} ${op === "add" ? "to" : "from"} ${f}`);
  ' "$1" "$plugin" "$2"
}

cmd="${1:-}"; name="${2:-}"
case "$cmd" in
  list)
    off="$(disabled_names)"
    find ./plugins -name SKILL.md | sort | while read -r f; do
      d="$(dirname "$f")"; n="$(basename "$d")"
      if grep -qx "$n" <<< "$off"; then s=disabled; else s=enabled; fi
      printf '%-9s %s\n' "$s" "${d#./}"
    done
    exit 0 ;;
  disable|enable) [ -n "$name" ] || usage ;;
  *) usage ;;
esac

case "$name" in */*) echo "skill-state: give the folder name, not a path" >&2; exit 2 ;; esac
# The CLI accepts a flat guide's public name. Disk, ignore and manifest keys stay paths.
guide="${name#megapack:}"
if [[ "$guide" =~ ^[a-z][a-z0-9-]*$ && -f "./plugins/megapack/megapack-$guide/SKILL.md" ]]; then
  name="megapack-$guide"
fi
dir="$(find_skill "$name")"
[ -n "$dir" ] || { echo "skill-state: no skill folder named '$name'" >&2; exit 1; }

if [ "$cmd" = disable ]; then
  case "$dir" in
    ./plugins/*/skills/*)
      echo "skill-state: can't disable $name: Claude Code loads every skill in its skills/ folder, whatever the manifest says." >&2
      echo "Move $dir out of skills/ and list it in the manifest, or turn off the whole plugin." >&2
      exit 1 ;;
  esac
  if disabled_names | grep -qx "$name"; then
    echo "$name is already disabled"
  else
    printf '%s\n' "$name" >> "$IGNORE"
    echo "disabled $name (.skillignore)"
  fi
  manifest_edit remove "$dir"
  where="under a Disabled heading"
else
  if disabled_names | grep -qx "$name"; then
    tmp="$(mktemp)"
    awk -v n="$name" '{ l=$0; sub(/#.*/, "", l); gsub(/[[:space:]]+$/, "", l); if (l != n) print }' "$IGNORE" > "$tmp"
    mv "$tmp" "$IGNORE"
    echo "enabled $name (.skillignore)"
  else
    echo "$name is already enabled"
  fi
  manifest_edit add "$dir"
  where="out of the Disabled heading, under User-invoked or Model-invoked"
fi

readme="$(owner "$dir")/README.md"

cat <<EOF

Next:
  1. Move its README lines $where:
     ${readme#./}
  2. scripts/check.sh
  3. After publishing, update the Claude Code plugin and restart Claude Code.
EOF
