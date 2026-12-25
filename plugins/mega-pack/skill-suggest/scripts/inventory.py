#!/usr/bin/env python3
"""List every skill and command skill-suggest can point at, as JSON.

Run with `python3 -I inventory.py`. Stdlib only.

Each item: {id, name, source, visible, invoke_type, invoke, slash, file, source_hash}
  - file: absolute path of the SKILL.md / command .md (what the catalog describes)
  - source_hash: sha1 of that file's bytes

Sources:
  skillshare  skills from `skillshare list --json`, minus the ones disabled by .skillignore
  ecc         ECC plugin skills and commands (the copy Claude Code loads)
  omc         oh-my-claudecode skills and commands (active install)
  plugin:<n>  skills of every other enabled Claude Code plugin

Skipped: gstack and gsd-* (they have their own routers) and the six
skills/routers/*-router skills.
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
ECC_MARKET = "skillshare-ecc-ebe0a6b7d9eb4c43"
ECC_GLOB = "~/.local/state/skillshare/plugins/*/" + ECC_MARKET + "/content"
OMC_GLOB = "~/.claude/plugins/cache/omc/oh-my-claudecode/*"
INSTALLED = os.path.join(HOME, ".claude/plugins/installed_plugins.json")
SETTINGS = os.path.join(HOME, ".claude/settings.json")

# Claude Code dynamic context injection: !`shell command` in a command file.
# Commands that use it only work when typed as a slash command (the shell runs
# with the user's $ARGUMENTS before the prompt is built). Commands without it
# are plain prompt templates, so Claude can Read the .md and follow it itself.
SHELL_INJECTION = re.compile(r"(?:^|\s)!`[^`\n]+`", re.M)


def tilde(path: str) -> str:
    return "~" + path[len(HOME):] if path.startswith(HOME + "/") else path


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


def item(**kw) -> dict:
    kw["source_hash"] = sha1(kw["file"])
    return kw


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
        if skip_name(name) or skip_name(rel.split("/")[0]) or "/routers/" in "/" + rel + "/":
            continue
        path = os.path.join(SKILLSHARE_SRC, rel, "SKILL.md")
        if not os.path.isfile(path):
            continue
        fm, _ = split_frontmatter(read_text(path))
        visible = os.path.lexists(os.path.join(CLAUDE_SKILLS, name))
        items.append(item(
            id=name,
            name=fm.get("name") or name,
            source="skillshare",
            visible=visible,
            invoke_type="skill" if visible else "read",
            invoke=(fm.get("name") or name) if visible else tilde(path),
            slash="",
            file=path,
        ))
    return items


# ------------------------------------------------- plugin skills + commands
def plugin_items(root: str, source: str, prefix: str, slash_ns: str, root_glob: str) -> list[dict]:
    """Skills and commands of a plugin with hidden/visible rules (ecc, omc).

    A command whose name equals a skill's is dropped: the skill entry carries
    the same id and slash command."""
    items: dict[str, dict] = {}
    for path in sorted(glob.glob(os.path.join(root, "skills/*/SKILL.md"))):
        x = os.path.basename(os.path.dirname(path))
        fm, _ = split_frontmatter(read_text(path))
        hidden = is_hidden(fm)
        items[x] = item(
            id=f"{prefix}:{x}",
            name=fm.get("name") or x,
            source=source,
            visible=not hidden,
            invoke_type="read" if hidden else "skill",
            invoke=f"{root_glob}/skills/{x}/SKILL.md" if hidden else f"{slash_ns}:{x}",
            slash=f"/{slash_ns}:{x}",
            file=path,
        )
    for path in sorted(glob.glob(os.path.join(root, "commands/*.md"))):
        x = os.path.basename(path)[:-3]
        if x in items:
            continue
        text = read_text(path)
        fm, _ = split_frontmatter(text)
        hidden = is_hidden(fm)
        if not hidden:
            invoke_type, invoke = "skill", f"{slash_ns}:{x}"
        else:
            # See SHELL_INJECTION above for the read-vs-slash rule.
            invoke_type = "slash" if SHELL_INJECTION.search(text) else "read"
            invoke = f"{root_glob}/commands/{x}.md"
        items[x] = item(
            id=f"{prefix}:{x}",
            name=fm.get("name") or x,
            source=source,
            visible=not hidden,
            invoke_type=invoke_type,
            invoke=invoke,
            slash=f"/{slash_ns}:{x}",
            file=path,
        )
    return list(items.values())


def load_json(path: str) -> dict:
    try:
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)
    except (OSError, ValueError):
        return {}


def install_paths() -> dict[str, str]:
    data = load_json(INSTALLED)
    plugins = data.get("plugins", data)
    out = {}
    for key, entries in plugins.items():
        if isinstance(entries, list) and entries and entries[0].get("installPath"):
            out[key] = entries[0]["installPath"]
    return out


def ecc_items() -> list[dict]:
    roots = sorted(glob.glob(os.path.expanduser(ECC_GLOB)))
    if not roots:
        return []
    return plugin_items(roots[-1], "ecc", "ecc", "ecc", ECC_GLOB)


def omc_items() -> list[dict]:
    root = next((p for k, p in install_paths().items() if k.startswith("oh-my-claudecode@omc")), None)
    if not root or not os.path.isdir(root):
        return []
    return plugin_items(root, "omc", "omc", "oh-my-claudecode", OMC_GLOB)


def other_plugin_items() -> list[dict]:
    enabled = load_json(SETTINGS).get("enabledPlugins", {}) or {}
    paths = install_paths()
    items = []
    for key, on in sorted(enabled.items()):
        if on is not True or key.startswith(("ecc@", "oh-my-claudecode@")):
            continue
        root = paths.get(key)
        if not root or not os.path.isdir(root):
            continue
        plugin = key.split("@", 1)[0]
        for path in sorted(glob.glob(os.path.join(root, "skills/*/SKILL.md"))):
            x = os.path.basename(os.path.dirname(path))
            if skip_name(x) or x.endswith("-router"):
                continue
            fm, _ = split_frontmatter(read_text(path))
            items.append(item(
                id=f"{plugin}:{x}",
                name=fm.get("name") or x,
                source=f"plugin:{plugin}",
                visible=True,
                invoke_type="skill",
                invoke=f"{plugin}:{x}",
                slash=f"/{plugin}:{x}",
                file=path,
            ))
    return items


def inventory() -> list[dict]:
    items = skillshare_items() + ecc_items() + omc_items() + other_plugin_items()
    seen, out = set(), []
    for it in items:
        if it["id"] in seen:
            print(f"inventory: duplicate id {it['id']} ({it['file']}) skipped", file=sys.stderr)
            continue
        seen.add(it["id"])
        out.append(it)
    return out


if __name__ == "__main__":
    json.dump(inventory(), sys.stdout, indent=1)
    sys.stdout.write("\n")
