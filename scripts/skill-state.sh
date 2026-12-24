#!/usr/bin/env bash
# Turn a skill in this repo off or on without deleting it.
#
# Usage: skill-state.sh disable <name>   add it to .skillignore, drop it from its plugin.json
#        skill-state.sh enable <name>    the reverse
#        skill-state.sh list             every skill with its state
#
# A disabled skill stays in its bucket and in the READMEs (under "Disabled").
# skillshare reads .skillignore, so `skillshare sync` unlinks it from every
# target, and `skillshare list` still shows it, marked disabled.
#
# The manifest is the one that ships the skill: the repo's own plugin.json, or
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
  hit="$(find ./skills ./plugins -name SKILL.md -path "*/$name/SKILL.md" 2>/dev/null | head -1)"
  [ -n "$hit" ] && dirname "$hit"
}

shipped() { case "$1" in ./skills/engineering/*|./skills/productivity/*|./skills/routers/*) return 0 ;; esac; return 1; }

# The plugin folder that ships a skill folder ("." for the repo's own plugin), or nothing.
owner() {
  case "$1" in
    ./plugins/*) local p="${1#./plugins/}"; echo "./plugins/${p%%/*}" ;;
    *) if shipped "$1"; then echo .; fi ;;
  esac
}

# Add or remove a skill folder in its plugin's manifest, and say so if that changed anything.
manifest_edit() { # add|remove <skill folder>
  local plugin
  plugin="$(owner "$2")"
  [ -n "$plugin" ] || return 0
  node -e '
    const fs = require("fs");
    const [op, plugin, dir] = process.argv.slice(1);
    const f = plugin.replace(/^\.\//, "").replace(/^\.$/, "").replace(/(.)$/, "$1/") + ".claude-plugin/plugin.json";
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
    find ./skills ./plugins -name SKILL.md | sort | while read -r f; do
      d="$(dirname "$f")"; n="$(basename "$d")"
      if grep -qx "$n" <<< "$off"; then s=disabled; else s=enabled; fi
      printf '%-9s %s\n' "$s" "${d#./}"
    done
    exit 0 ;;
  disable|enable) [ -n "$name" ] || usage ;;
  *) usage ;;
esac

case "$name" in */*) echo "skill-state: give the folder name, not a path" >&2; exit 2 ;; esac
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

case "$dir" in
  ./skills/*) readmes="$(dirname "$dir")/README.md"; shipped "$dir" && readmes="$readmes and README.md" ;;
  *) p="${dir#./plugins/}"; readmes="plugins/${p%%/*}/README.md" ;;
esac

cat <<EOF

Next:
  1. Move its README lines $where:
     $readmes
  2. scripts/check.sh
  3. skillshare sync
EOF
