#!/usr/bin/env bash
# Hide most skills and commands of selected Claude Code plugins from the model's
# skill listing by adding `disable-model-invocation: true` to their frontmatter.
# The user can still type /<plugin>:<name>. Keep lists live in keep.json beside
# this script. Plugin updates replace the cache, so a SessionStart hook re-runs it.
#
# Usage: filter.sh [--dry-run] [--restore] [--quiet]
#   --dry-run  print what would change, write nothing
#   --restore  remove every line this script added, in all active installs
#   --quiet    print nothing (for the SessionStart hook); always exit 0
set -uo pipefail

SCRIPT_PATH="${BASH_SOURCE[0]}"
SCRIPT_DIR="$(cd "$(dirname "$SCRIPT_PATH")" && pwd -P)"
quiet=0
for a in "$@"; do [ "$a" = "--quiet" ] && quiet=1; done

command -v python3 >/dev/null 2>&1 || { [ "$quiet" = 1 ] && exit 0; echo "plugin-skill-filter: python3 not found" >&2; exit 1; }

PSF_KEEP="$SCRIPT_DIR/keep.json" PSF_SELF="$SCRIPT_DIR/$(basename "$SCRIPT_PATH")" \
  python3 -I - "$@" <<'PY'
import glob, hashlib, json, os, re, sys

KEY = "disable-model-invocation: true"
MARKER = "# hidden-by: plugin-skill-filter"
STAMP = ".plugin-skill-filter.stamp"
KEY_RE = re.compile(r"^disable-model-invocation\s*:")

args = sys.argv[1:]
dry = "--dry-run" in args
restore = "--restore" in args
quiet = "--quiet" in args
unknown = [a for a in args if a not in ("--dry-run", "--restore", "--quiet")]
if unknown:
    print("plugin-skill-filter: unknown option(s): " + " ".join(unknown), file=sys.stderr)
    sys.exit(0 if quiet else 2)

def log(msg):
    if not quiet:
        print(msg)

keep_path = os.environ["PSF_KEEP"]
with open(keep_path, "rb") as f:
    keep_bytes = f.read()
with open(os.environ["PSF_SELF"], "rb") as f:
    self_bytes = f.read()
stamp_value = hashlib.sha256(keep_bytes + b"\0" + self_bytes).hexdigest() + "\n"
config = json.loads(keep_bytes)["plugins"]

def active_installs():
    """Map plugin name -> set of real installPaths, or None if unreadable."""
    try:
        with open(os.path.expanduser("~/.claude/plugins/installed_plugins.json")) as f:
            data = json.load(f)["plugins"]
        out = {}
        for key, entries in data.items():
            name = key.split("@", 1)[0]
            for e in entries:
                p = e.get("installPath")
                if p:
                    out.setdefault(name, set()).add(os.path.realpath(p))
        return out
    except Exception:
        return None

def split_lines(text):
    return text.splitlines(keepends=True)

def frontmatter_bounds(lines):
    """Return (start, end) indexes of the opening and closing '---', or None."""
    if not lines or lines[0].rstrip("\r\n") != "---":
        return None
    for i in range(1, len(lines)):
        if lines[i].rstrip("\r\n") == "---":
            return (0, i)
    return None

def has_marker(lines, bounds):
    return bounds is not None and any(
        l.rstrip("\r\n") == MARKER for l in lines[bounds[0] + 1:bounds[1]])

def hide(text):
    """Return (new_text, status) where status in changed/already/foreign."""
    lines = split_lines(text)
    nl = "\r\n" if lines and lines[0].endswith("\r\n") else "\n"
    b = frontmatter_bounds(lines)
    if b is None:
        return "---" + nl + KEY + nl + MARKER + nl + "---" + nl + text, "changed"
    if has_marker(lines, b):
        return text, "already"
    if any(KEY_RE.match(l) for l in lines[b[0] + 1:b[1]]):
        return text, "foreign"
    lines[1:1] = [KEY + nl, MARKER + nl]
    return "".join(lines), "changed"

def unhide(text):
    """Return (new_text, changed)."""
    lines = split_lines(text)
    b = frontmatter_bounds(lines)
    if not has_marker(lines, b):
        return text, False
    out, i = [], 0
    while i < len(lines):
        l = lines[i]
        inside = b[0] < i < b[1]
        if inside and l.rstrip("\r\n") == KEY and i + 1 < b[1] and lines[i + 1].rstrip("\r\n") == MARKER:
            i += 2
            continue
        if inside and l.rstrip("\r\n") == MARKER:
            i += 1
            continue
        out.append(l)
        i += 1
    # Frontmatter we created for a file that had none: drop the now-empty block.
    if len(out) >= 2 and out[0].rstrip("\r\n") == "---" and out[1].rstrip("\r\n") == "---":
        out = out[2:]
    return "".join(out), True

def write(path, text):
    with open(path, "w", encoding="utf-8", newline="") as f:
        f.write(text)

def process(name, install, spec, summary):
    stamp_path = os.path.join(install, STAMP)
    if not dry and not restore:
        try:
            with open(stamp_path) as f:
                if f.read() == stamp_value:
                    return False
        except OSError:
            pass
    keep_skills = set(spec.get("keep_skills", []))
    keep_cmds = set(spec.get("keep_commands", []))
    if spec.get("keep_commands_matching_skills"):
        keep_cmds |= keep_skills
    items = []
    for p in sorted(glob.glob(os.path.join(install, "skills", "*", "SKILL.md"))):
        items.append((p, os.path.basename(os.path.dirname(p)) in keep_skills))
    for p in sorted(glob.glob(os.path.join(install, "commands", "*.md"))):
        items.append((p, os.path.splitext(os.path.basename(p))[0] in keep_cmds))
    for path, kept in items:
        try:
            with open(path, encoding="utf-8", newline="") as f:
                text = f.read()
        except (OSError, UnicodeDecodeError) as e:
            log(f"  skip (unreadable): {path}: {e}")
            continue
        rel = os.path.relpath(path, install)
        if restore or kept:
            new, changed = unhide(text)
            if changed:
                summary["restored"] += 1
                if dry:
                    log(f"  would restore: {rel}")
                else:
                    write(path, new)
            continue
        new, status = hide(text)
        if status == "changed":
            summary["hidden"] += 1
            if dry:
                log(f"  would hide: {rel}")
            else:
                write(path, new)
        elif status == "foreign":
            summary["foreign"] += 1
            log(f"  {name}: left alone, has its own disable-model-invocation: {rel}")
    if not dry:
        if restore:
            try:
                os.remove(stamp_path)
            except OSError:
                pass
        else:
            with open(stamp_path, "w") as f:
                f.write(stamp_value)
    return True

active = active_installs()
parts = []
for name, spec in config.items():
    dirs = set()
    for g in spec.get("cache_globs", []):
        for d in glob.glob(os.path.expandvars(os.path.expanduser(g))):
            if os.path.isdir(d):
                dirs.add(os.path.realpath(d))
    if active is not None:
        dirs &= active.get(name, set())
    # Directory-source marketplaces (e.g. skillshare-managed ones) are read in
    # place by Claude Code, not from the cache, so they're always filtered.
    for g in spec.get("source_globs", []):
        for d in glob.glob(os.path.expandvars(os.path.expanduser(g))):
            if os.path.isdir(d):
                dirs.add(os.path.realpath(d))
    summary = {"hidden": 0, "restored": 0, "foreign": 0}
    ran = 0
    for d in sorted(dirs):
        if dry:
            log(f"{name}: {d}")
        if process(name, d, spec, summary):
            ran += 1
    if not dirs:
        parts.append(f"{name}: no active install")
    elif ran == 0:
        parts.append(f"{name}: nothing to do")
    else:
        h, r = ("would hide", "would restore") if dry else ("hidden", "restored")
        parts.append(f"{name}: {h} {summary['hidden']}, {r} {summary['restored']}"
                     f" (left alone: {summary['foreign']})")
log("plugin-skill-filter: " + "; ".join(parts))
PY
rc=$?
[ "$quiet" = 1 ] && exit 0
exit "$rc"
