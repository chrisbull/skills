#!/usr/bin/env bash
# Changed from affaan-m/ECC@c05b2d6 (MIT): scoped, link-safe MegaPack inventory.
# Usage: scan-skills.sh [--include-pack|--no-pack] [--allow-linked-skill DIR]... [CWD_SKILLS_DIR]
# Keep the standalone global/project overrides for fixtures. No cache discovery.
set -euo pipefail

# Isolated stdlib: preserve arbitrary filenames and open each path component without following links.
exec python3 -ISB - "${BASH_SOURCE[0]}" "$@" <<'PY'
import argparse
import datetime
import errno
import json
import os
import re
import stat
import sys
from contextlib import ExitStack, contextmanager
from pathlib import Path

host_root = os.environ.get('CLAUDE_PLUGIN_ROOT')
parser = argparse.ArgumentParser(prog='scan-skills.sh', allow_abbrev=False)
mode = parser.add_mutually_exclusive_group()
mode.add_argument('--include-pack', dest='pack', action='store_true')
mode.add_argument('--no-pack', dest='pack', action='store_false')
parser.set_defaults(pack=bool(host_root))
parser.add_argument('--allow-linked-skill', action='append', type=Path, default=[])
parser.add_argument('project', nargs='?')
args = parser.parse_args(sys.argv[2:])
for target in args.allow_linked_skill:
    if not target.is_absolute() or '..' in target.parts or target == Path('/'):
        parser.error('--allow-linked-skill needs an absolute physical skill directory')

home = Path(os.environ['HOME']).resolve()
global_dir = os.environ.get('RULES_DISTILL_GLOBAL_DIR') or home / '.claude/skills'
project_dir = os.environ.get('RULES_DISTILL_PROJECT_DIR') or args.project or Path.cwd() / '.claude/skills'
summary, skills, seen = {}, [], set()


@contextmanager
def directory(path):
    with ExitStack() as stack:
        fd = None
        for part in path.parts:
            fd = os.open(part, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW, dir_fd=fd)
            stack.callback(os.close, fd)
        yield fd


def read_regular(fd, name, limit):
    try:
        info = os.stat(name, dir_fd=fd, follow_symlinks=False)
    except FileNotFoundError:
        return None, None
    if not stat.S_ISREG(info.st_mode) or info.st_nlink != 1:
        return None, None
    handle = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=fd)
    with os.fdopen(handle, 'rb') as source:
        if not os.path.samestat(info, os.fstat(handle)):
            return None, None
        return info, source.read(limit)


def pack_entries():
    script = Path(sys.argv[1]).resolve(strict=True)
    root = script.parents[3]
    if (script != root / 'skills/rules-distill/scripts/scan-skills.sh'
            or (host_root and Path(host_root) != root)):
        parser.error('plugin root does not match the physical MegaPack helper')
    try:
        with directory(root / '.claude-plugin') as fd:
            _, data = read_regular(fd, 'plugin.json', 1024 * 1024)
        manifest = json.loads(data or b'{}')
    except (OSError, ValueError, RecursionError):
        parser.error('cannot read the MegaPack manifest')
    if (not isinstance(manifest, dict) or manifest.get('name') != 'mega-pack'
            or not isinstance(manifest.get('skills'), list) or './skills/rules-distill' not in manifest['skills']):
        parser.error('not a MegaPack manifest listing rules-distill')
    # A manifest selects direct folders only. It cannot add a root, traversal or nested example.
    return [root / entry for entry in manifest['skills'] if isinstance(entry, str)
            and re.fullmatch(r'\./(?:megapack-|skills/)[a-z0-9][a-z0-9-]*', entry)]


def frontmatter(data):
    # Only two top-level text fields in a closed leading header. Never interpret YAML tags.
    fields = {'name': '', 'description': ''}
    header = re.match(rb'---\r?\n(.*?)^---(?:\r?\n|\Z)', data, re.M | re.S)
    if not header:
        return fields
    lines = header[1].decode('utf-8', 'replace').splitlines()
    for i, line in enumerate(lines):
        key, sep, value = line.partition(': ')
        if not sep or key not in fields or fields[key]:
            continue
        value = value.strip()
        if key == 'description' and value in ('>', '>-', '>+', '|', '|-', '|+'):
            block = []
            for part in lines[i + 1:]:
                if part and not part.startswith(' '):
                    break
                block.append(part.strip())
            text = '\n'.join(block).strip()
            if value.startswith('>'):
                # Fold adjacent lines; blank lines separate paragraphs.
                text = re.sub(r'\n+', lambda m: m[0][1:] or ' ', text)
            fields[key] = text
        else:
            fields[key] = value.strip('"')
    return fields


def record(path, fd):
    info, data = read_regular(fd, 'SKILL.md', 65536)
    if not info or (info.st_dev, info.st_ino) in seen:
        return
    seen.add((info.st_dev, info.st_ino))
    # A truncated final line must not masquerade as a closing delimiter.
    fields = frontmatter(data if len(data) == info.st_size else data.rpartition(b'\n')[0])
    file = path / 'SKILL.md'
    display = '~/' + str(file.relative_to(home)) if home in file.parents else str(file)
    mtime = datetime.datetime.fromtimestamp(info.st_mtime, datetime.timezone.utc)
    skills.append(dict(path=display, **fields, mtime=mtime.strftime('%Y-%m-%dT%H:%M:%SZ')))


def scan(path, *, recursive=False, direct_links=False, final_link=False):
    if any(part.lower().startswith('.env') for part in path.parts):
        return False
    try:
        if final_link and args.allow_linked_skill:
            # Only inspect the last component, relative to a verified, link-free parent.
            with directory(path.parent) as parent:
                if stat.S_ISLNK(os.stat(path.name, dir_fd=parent, follow_symlinks=False).st_mode):
                    link = Path(os.readlink(path.name, dir_fd=parent))
                    for target in args.allow_linked_skill:
                        if link == target or link == Path(os.path.relpath(target, path.parent)):
                            return scan(target)  # no link chains or descendants
                    return False
        with directory(path) as fd:
            record(path, fd)
            if recursive:
                for entry in sorted(os.scandir(fd), key=lambda e: e.name):
                    if entry.name.lower().startswith('.env'):  # exclude aliases before inspecting targets
                        continue
                    if entry.is_dir(follow_symlinks=False):
                        scan(path / entry.name, recursive=True)
                    elif direct_links and args.allow_linked_skill and entry.is_symlink():
                        scan(path / entry.name, final_link=True)
        return True
    except OSError as exc:
        if exc.errno not in (errno.ENOENT, errno.ENOTDIR, errno.ELOOP):
            raise
        return False


entries = pack_entries() if args.pack else []
for scope, base in [('global', global_dir), ('project', project_dir)]:
    start = len(skills)
    path = Path(base).absolute()
    found = scan(path, recursive=True, direct_links=True)
    summary[scope] = dict(found=found, count=len(skills) - start)
    if scope == 'project':
        summary[scope]['path'] = str(base) if found else ''
        if found and path.parts[-2:] != ('.claude', 'skills'):
            print('Warning: CWD_SKILLS_DIR does not look like a .claude/skills path', file=sys.stderr)
if args.pack:
    start = len(skills)
    for entry in entries:
        scan(entry, final_link=True)
    summary['plugin'] = dict(found=True, count=len(skills) - start)
print(json.dumps(dict(scan_summary=summary, skills=skills)))
PY
