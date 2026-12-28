#!/usr/bin/env python3
"""List every skill and command skill-suggest can point at, as JSON.

Run with `python3 -I inventory.py`. Stdlib only.

Each item: {id, name, source, visible, model_invocable, invoke_type, invoke, slash, file, source_hash}
  - model_invocable: explicit frontmatter check, absent in pre-policy catalogs
  - file: absolute path of the SKILL.md / command .md (what the catalog describes)
  - source_hash: sha1 of that file's bytes

Sources:
  skillshare  skills from `skillshare list --json`, minus the ones disabled by .skillignore
  omc         oh-my-claudecode skills and commands (active install)
  plugin:<n>  skills of every other enabled Claude Code plugin

Skipped: gstack and gsd-* (they have their own routers).
"""

from __future__ import annotations

import glob
import hashlib
import json
import os
import re
import subprocess
import sys

HOME = os.path.expanduser("~")
SKILLSHARE_SRC = os.path.join(HOME, ".config/skillshare/skills")
CLAUDE_SKILLS = os.path.join(HOME, ".claude/skills")
INSTALLED = os.path.join(HOME, ".claude/plugins/installed_plugins.json")
SETTINGS = os.path.join(HOME, ".claude/settings.json")


def sha1(path: str) -> str:
    with open(path, "rb") as fh:
        return hashlib.sha1(fh.read()).hexdigest()


def read_text(path: str) -> str:
    with open(path, encoding="utf-8", errors="replace") as fh:
        return fh.read()


def split_frontmatter(text: str) -> tuple[dict, str]:
    """Minimal YAML frontmatter reader: top-level `key: value` pairs, quoted
    strings and `>`/`|` block scalars. Enough for name/description/flags."""
    if not text.startswith("---"):
        return {}, text
    lines = text.splitlines()
    end = None
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            end = i
            break
    if end is None:
        return {}, text
    fm: dict = {}
    i = 1
    while i < end:
        line = lines[i]
        m = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not m:
            i += 1
            continue
        key, val = m.group(1), m.group(2).strip()
        if key in ("disable-model-invocation", "user-invocable"):
            # Strip trailing comments before unquoting boolean flags.
            val = re.sub(r"\s+#.*$", "", val)
        if val[:1] in (">", "|"):
            folded = val.startswith(">")
            block = []
            i += 1
            while i < end and (lines[i].startswith((" ", "\t")) or not lines[i].strip()):
                block.append(lines[i].strip())
                i += 1
            fm[key] = (" " if folded else "\n").join(b for b in block).strip()
            continue
        if val and val[0] in "\"'" and val[-1:] == val[0] and len(val) >= 2:
            q = val[0]
            val = val[1:-1]
            if q == '"':
                val = val.replace('\\"', '"').replace("\\\\", "\\")
            else:
                val = val.replace("''", "'")
        else:
            val = re.sub(r"\s+#.*$", "", val)
        # Plain multi-line scalars: continuation lines indented under the key.
        j = i + 1
        while j < end and lines[j].startswith((" ", "\t")) and not re.match(r"^\s*-\s", lines[j]) and val:
            val += " " + lines[j].strip()
            j += 1
        fm[key] = val
        i = j
    return fm, "\n".join(lines[end + 1:])


def is_hidden(fm: dict) -> bool:
    return str(fm.get("disable-model-invocation", "")).lower() == "true"


def invocation(fm: dict, target: str) -> dict | None:
    """A visible model skill or a user command. A file path is never a fallback."""
    hidden = is_hidden(fm)
    slash = f"/{target}" if str(fm.get("user-invocable", "true")).lower() == "true" else ""
    if hidden and not slash:
        return None
    return dict(visible=not hidden, model_invocable=not hidden, invoke_type="slash" if hidden else "skill",
                invoke=slash if hidden else target, slash=slash)


def item(path: str, source: str, key: str, target: str) -> dict | None:
    fm, _ = split_frontmatter(read_text(path))
    how = invocation(fm, target)
    if not how:
        return None
    return dict(id=key, name=fm.get("name") or key.split(":")[-1], source=source,
                file=path, source_hash=sha1(path), **how)


def skip_name(name: str) -> bool:
    n = name.lower()
    return n.startswith("_gstack") or n.startswith("gsd-") or "__gsd-" in n or n.startswith("gstack")


# --------------------------------------------------------------- skillshare
def skillshare_items() -> list[dict]:
    try:
        out = subprocess.run(["skillshare", "list", "--json"], capture_output=True,
                             text=True, check=True, timeout=60).stdout
    except (OSError, subprocess.SubprocessError) as exc:
        print(f"inventory: skillshare list failed: {exc}", file=sys.stderr)
        return []
    items = []
    for s in json.loads(out):
        if s.get("kind", "skill") != "skill" or s.get("disabled"):
            continue
        name, rel = s["name"], s["relPath"]
        if skip_name(name) or skip_name(rel.split("/")[0]):
            continue
        path = os.path.join(SKILLSHARE_SRC, rel, "SKILL.md")
        linked = os.path.join(CLAUDE_SKILLS, name, "SKILL.md")
        if not os.path.isfile(linked) or not os.path.isfile(path) or not os.path.samefile(path, linked):
            continue
        entry = item(path, "skillshare", name, name)
        if entry:
            items.append(entry)
    return items


# ------------------------------------------------- plugin skills + commands
def plugin_items(root, source: str, prefix: str, slash_ns: str, include_commands=True) -> list[dict]:
    """Reserve every name in the namespace before filtering by invocation policy."""
    roots = [(root, True)] if isinstance(root, (str, os.PathLike)) else root
    paths = {}
    for root_path, eligible in roots:
        folder = glob.escape(os.fspath(root_path))
        for path in sorted(glob.glob(os.path.join(folder, "skills/*/SKILL.md"))):
            name = os.path.basename(os.path.dirname(path))
            paths[name] = path if eligible and name not in paths else None
        for path in sorted(glob.glob(os.path.join(folder, "commands/*.md"))):
            name = os.path.basename(path)[:-3]
            # Even an unlisted command makes a same-name skill ambiguous.
            paths[name] = path if eligible and include_commands and name not in paths else None
    items = []
    for name, path in paths.items():
        if not path or (source != "omc" and (skip_name(name) or name.endswith("-router"))):
            continue
        entry = item(path, source, f"{prefix}:{name}", f"{slash_ns}:{name}")
        if entry:
            items.append(entry)
    return items


def load_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def install_paths() -> dict[str, list[str]]:
    data = load_json(INSTALLED)
    plugins = data.get("plugins", data)
    return {key: [e["installPath"] for e in entries if e.get("installPath")]
            for key, entries in plugins.items() if isinstance(entries, list)}


def enabled_roots() -> dict[str, list[tuple[str, bool]]]:
    enabled = load_json(SETTINGS).get("enabledPlugins", {}) or {}
    roots = {}
    for key, paths in sorted(install_paths().items()):
        if enabled.get(key) is not True:
            continue
        plugin = key.split("@", 1)[0]
        # Additional scopes and non-OMC marketplaces sharing OMC's namespace
        # reserve names for collision checks, not for new suggestions.
        recognized = plugin != "oh-my-claudecode" or key.startswith("oh-my-claudecode@omc")
        for i, path in enumerate([paths] if isinstance(paths, str) else paths):
            if os.path.isdir(path):
                roots.setdefault(plugin, []).append((path, recognized and i == 0))
    return roots


def omc_items() -> list[dict]:
    roots = enabled_roots().get("oh-my-claudecode", [])
    return plugin_items(roots, "omc", "omc", "oh-my-claudecode")


def other_plugin_items() -> list[dict]:
    items = []
    for plugin, roots in enabled_roots().items():
        if plugin != "oh-my-claudecode":
            items.extend(plugin_items(roots, f"plugin:{plugin}", plugin, plugin, include_commands=False))
    return items


def inventory() -> list[dict]:
    items = skillshare_items() + omc_items() + other_plugin_items()
    unique = {}
    for it in items:
        key = it["id"]
        if key in unique:
            # Two installs can share an invocation but disagree on its policy.
            print(f"inventory: ambiguous id {key} skipped", file=sys.stderr)
            unique[key] = None
        else:
            unique[key] = it
    return [it for it in unique.values() if it is not None]


if __name__ == "__main__":
    json.dump(inventory(), sys.stdout, indent=1)
    sys.stdout.write("\n")
