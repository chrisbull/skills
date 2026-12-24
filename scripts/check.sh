#!/usr/bin/env bash
# Check that the plugin manifests, marketplace, READMEs and skill folders agree.
set -euo pipefail

REPO="$(cd "$(dirname "$0")/.." && pwd)"
cd "$REPO"
fail=0
err() { echo "error: $*" >&2; fail=1; }

manifest="$(node -e 'console.log(require("./.claude-plugin/plugin.json").skills.join("\n"))')"

# Every manifest entry exists and sits in a shipped bucket.
while IFS= read -r path; do
  [ -f "$path/SKILL.md" ] || err "plugin.json lists $path but $path/SKILL.md is missing"
  case "$path" in
    ./skills/engineering/*|./skills/productivity/*|./skills/routers/*) ;;
    *) err "plugin.json lists $path, which is not in a shipped bucket" ;;
  esac
done <<< "$manifest"

# Disabled skills: bare folder names in .skillignore, one per line.
disabled="$( [ -f .skillignore ] && sed -e 's/#.*//' -e 's/[[:space:]]*$//' -e '/^$/d' .skillignore || true)"
is_disabled() { grep -qx "$1" <<< "$disabled"; }

# Lines of a README's Disabled section ("## Disabled" or "**Disabled**"), up to the next heading or bold label.
disabled_section() {
  awk '/^(#+ Disabled|\*\*Disabled\*\*)/ { on=1; next } on && /^(#|\*\*[A-Z])/ { on=0 } on' "$1" 2>/dev/null
}

while IFS= read -r n; do
  [ -n "$n" ] || continue
  case "$n" in */*|*'*'*) err ".skillignore: '$n' must be a bare skill folder name"; continue ;; esac
  count="$(find ./skills ./plugins -name SKILL.md -path "*/$n/SKILL.md" | wc -l | tr -d ' ')"
  [ "$count" = 1 ] || err ".skillignore: '$n' matches $count skill folders (want 1)"
done <<< "$disabled"

fm_name() { sed -n 's/^name: *"\{0,1\}\([^"]*\)"\{0,1\} *$/\1/p' "$1" | head -1; }

# Frontmatter name, description, openai.yaml and invocation settings agree.
check_skill_files() {
  local dir="$1" skill_md="$1/SKILL.md" name yaml user_fm=0 user_yaml=0
  name="$(basename "$dir")"
  [ "$(fm_name "$skill_md")" = "$name" ] || err "$skill_md: frontmatter name '$(fm_name "$skill_md")' does not match folder '$name'"
  grep -q '^description:' "$skill_md" || err "$skill_md: missing description"

  yaml="$dir/agents/openai.yaml"
  if [ ! -f "$yaml" ]; then
    err "$dir: missing agents/openai.yaml"
    return
  fi
  grep -q '^disable-model-invocation: *true' "$skill_md" && user_fm=1
  grep -q 'allow_implicit_invocation: *false' "$yaml" && user_yaml=1
  [ "$user_fm" = "$user_yaml" ] || err "$name: disable-model-invocation and allow_implicit_invocation disagree"
}

while IFS= read -r skill_md; do
  dir="$(dirname "$skill_md")"
  name="$(basename "$dir")"
  bucket="$(basename "$(dirname "$dir")")"

  check_skill_files "$dir"

  grep -q "($name/SKILL.md)\|(./$name/SKILL.md)" "skills/$bucket/README.md" 2>/dev/null \
    || err "$name: not listed in skills/$bucket/README.md"

  in_disabled_bucket=0; in_disabled_top=0
  disabled_section "skills/$bucket/README.md" | grep -q "(\./$name/SKILL.md)\|($name/SKILL.md)" && in_disabled_bucket=1
  disabled_section README.md | grep -q "($dir/SKILL.md)" && in_disabled_top=1

  case "$bucket" in
    engineering|productivity|routers)
      grep -q "($dir/SKILL.md)" README.md || err "$name: not listed in README.md"
      if is_disabled "$name"; then
        grep -qx "$dir" <<< "$manifest" && err "$name: disabled in .skillignore but still in plugin.json skills"
        [ "$in_disabled_bucket" = 1 ] || err "$name: disabled, so list it under Disabled in skills/$bucket/README.md"
        [ "$in_disabled_top" = 1 ] || err "$name: disabled, so list it under **Disabled** in README.md"
      else
        grep -qx "$dir" <<< "$manifest" || err "$name: missing from plugin.json skills"
        [ "$in_disabled_bucket$in_disabled_top" = 00 ] || err "$name: listed under Disabled but not in .skillignore"
      fi
      ;;
    *)
      grep -qx "$dir" <<< "$manifest" && err "$name: in $bucket/ but listed in plugin.json"
      grep -q "($dir/SKILL.md)" README.md && err "$name: in $bucket/ but listed in README.md"
      ;;
  esac
done < <(find ./skills -name SKILL.md | sort)

# Standalone plugins under plugins/<name>/: manifest, files on disk, marketplace and README agree.
# Local marketplace entries as "source<tab>name", sources with no trailing slash ("." for this repo's own plugin).
marketplace="$(node -e '
  const { plugins } = require("./.claude-plugin/marketplace.json");
  const local = plugins.filter(p => typeof p.source === "string");
  console.log(local.map(p => `${p.source.replace(/\/+$/, "") || "."}\t${p.name}`).join("\n"));
')"
manifest_name() { node -e 'console.log(require(require("path").resolve(process.argv[1])).name)' "$1"; }

while IFS=$'\t' read -r source name; do
  [ -n "$source" ] || continue
  if [ ! -d "$source" ]; then
    err "marketplace.json: $name: source $source does not exist"
  elif [ ! -f "$source/.claude-plugin/plugin.json" ]; then
    err "marketplace.json: $name: $source has no .claude-plugin/plugin.json"
  else
    actual="$(manifest_name "$source/.claude-plugin/plugin.json")"
    [ "$actual" = "$name" ] || err "marketplace.json: $name: the plugin in $source is named '$actual'"
  fi
done <<< "$marketplace"

for pdir in ./plugins/*/; do
  [ -d "$pdir" ] || continue
  pdir="${pdir%/}"
  pname="$(basename "$pdir")"
  manifest_file="$pdir/.claude-plugin/plugin.json"
  [ -f "$manifest_file" ] || { err "$pname: missing .claude-plugin/plugin.json"; continue; }

  [ "$(manifest_name "$manifest_file")" = "$pname" ] \
    || err "$manifest_file: name does not match folder '$pname'"
  cut -f1 <<< "$marketplace" | grep -qxF "$pdir" || err "$pname: missing from marketplace.json"
  grep -q "($pdir/README.md)\|($pdir)" README.md || err "$pname: not listed in README.md"
  [ -f "$pdir/README.md" ] || err "$pname: missing README.md"

  # Skill paths normalised to "." (plugin root) or "./sub/dir", no trailing slash.
  listed_skills="$(node -e '
    const s = require(process.argv[1]).skills || [];
    console.log(s.map(p => p.replace(/\/+$/, "") || ".").join("\n"));
  ' "$manifest_file")"
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    sdir="$pdir/${rel#./}"; [ "$rel" = "." ] && sdir="$pdir"
    [ -f "$sdir/SKILL.md" ] || { err "$pname lists $rel but $rel/SKILL.md is missing"; continue; }
    check_skill_files "$sdir"
    # Mega Pack's README is the index of its guides and skills.
    if [ "$pname" = mega-pack ]; then
      grep -q "(${rel#./}/SKILL.md)" "$pdir/README.md" || err "$rel: not listed in $pdir/README.md"
    fi
  done <<< "$listed_skills"
  while IFS= read -r skill_md; do
    rel="$(dirname "$skill_md")"
    name="$(basename "$rel")"
    if [ "$rel" = "$pdir" ]; then rel="."; else rel="./${rel#"$pdir"/}"; fi
    if is_disabled "$name"; then
      # A plugin's skills/ folder loads whatever the manifest says.
      case "$rel" in ./skills/*) err "$pname: $name can't be disabled in .skillignore, because the plugin loads its whole skills/ folder" ;; esac
      grep -qxF "$rel" <<< "$listed_skills" && err "$pname: $name is disabled in .skillignore but still in its plugin.json skills"
    else
      grep -qxF "$rel" <<< "$listed_skills" || err "$pname: $rel is not in its plugin.json skills"
    fi
  done < <(find "$pdir" -name SKILL.md | sort)

  listed_agents="$(node -e 'console.log((require(process.argv[1]).agents || []).join("\n"))' "$manifest_file")"
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    agent="$pdir/${rel#./}"
    [ -f "$agent" ] || { err "$pname lists $rel but it is missing"; continue; }
    [ "$(fm_name "$agent")" = "$(basename "$agent" .md)" ] || err "$agent: frontmatter name does not match file name"
    grep -q '^description:' "$agent" || err "$agent: missing description"
    grep -q '^model:' "$agent" || err "$agent: missing model"
  done <<< "$listed_agents"
  for agent in "$pdir"/agents/*.md; do
    [ -f "$agent" ] || continue
    grep -qx "./agents/$(basename "$agent")" <<< "$listed_agents" || err "$pname: $agent is not in its plugin.json agents"
  done

  listed_commands="$(node -e 'console.log((require(process.argv[1]).commands || []).join("\n"))' "$manifest_file")"
  while IFS= read -r rel; do
    [ -n "$rel" ] || continue
    [ -f "$pdir/${rel#./}" ] || err "$pname lists $rel but it is missing"
  done <<< "$listed_commands"
  for command_md in "$pdir"/commands/*.md; do
    [ -f "$command_md" ] || continue
    grep -q '^description:' "$command_md" || err "$command_md: missing description"
    grep -qx "./commands/$(basename "$command_md")" <<< "$listed_commands" || err "$pname: $command_md is not in its plugin.json commands"
  done

  if command -v claude >/dev/null; then
    claude plugin validate "$pdir" || fail=1
  fi
done

if command -v claude >/dev/null; then
  claude plugin validate . || fail=1
fi

[ "$fail" = 0 ] && echo "ok"
exit "$fail"
