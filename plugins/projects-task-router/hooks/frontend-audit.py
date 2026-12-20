"""Nudge once per frontend edit batch. Only inspect hook input, never the checkout."""
import hashlib
import json
import os
from pathlib import Path
import re
import shlex
import sys
import time

SKILL = '_chrisbull__skills__engineering__pixel-audit'
NOTICE = ('Frontend edits need a rendered check. After this batch, before finishing, call '
          f'the Skill tool with {SKILL} (or the listed pixel-audit equivalent). '
          'Inspect affected pages and states; report evidence and gaps. If unavailable, '
          'check the render directly and report the limitation. Respect user restrictions.')
TTL = 2 * 60 * 60
IGNORE = {'.git', 'node_modules', 'vendor', '.next', '.nuxt', '.cache', '.output', '.turbo',
          'coverage', 'dist', 'build', 'out', 'generated', '__generated__', 'storybook-static'}
FRONT = {'web', 'frontend', 'front-end', 'client', 'app', 'pages', 'views', 'components',
         'hooks', 'layouts', 'screens', 'styles', 'ui', 'react', 'widgets'}
BACK = {'backend', 'api', 'server', 'db', 'database', 'migrations', 'prisma'}
REACT = re.compile(r'''['"]react(?:-dom)?(?:/[^'"]*)?['"]|\b(?:React\.|use[A-Z]\w*\s*\(|className\s*[:=])'''
                   r'|(?<![\w$])</?[A-Za-z][\w.:-]*(?:\s|/?>)')
PATCH_PATH = re.compile(r'^(?:\*\*\* (?:Add File|Update File|Delete File|Move to): |(?:---|\+\+\+) )([^\t\n]+)', re.M)
SCRIPT_WRITES = (
    re.compile(r'''\bwriteFile(?:Sync)?\(\s*['"]([^'"]+)['"]'''),
    re.compile(r'''\bopen\(\s*['"]([^'"]+)['"]\s*,\s*['"][wax]'''),
    re.compile(r'''\bPath\(\s*['"]([^'"]+)['"]\)\.write_(?:text|bytes)\('''),
)


def frontend(path, change=''):
    if not isinstance(path, str) or not path:
        return False
    parts = path.replace('\\', '/').split('/')
    dirs = {d.lower() for d in parts[:-1]}
    name = parts[-1].lower()
    if dirs & IGNORE or re.search(r'\.(min|generated|gen|bundle|d)\.', name):
        return False
    if name.endswith(('.html', '.htm', '.xhtml', '.css', '.scss', '.sass', '.less', '.pcss', '.styl', '.jsx', '.tsx')):
        return True
    if dirs & BACK or not name.endswith(('.js', '.ts', '.mjs', '.mts', '.cjs', '.cts')):
        return False
    return bool(dirs & FRONT or re.match(r'use[A-Z]', parts[-1]) or
                ('src' in dirs and re.match(r'[A-Z]\w*\.js$', parts[-1])) or
                re.search(r'(^|\.)(app|page|layout|client|styles?|react)\.', name) or REACT.search(change))


def patch(text):
    # Interleave filenames with their own hunks, so a React import in one diff
    # doesn't turn every other JS/TS file in the patch into frontend work.
    chunks = PATCH_PATH.split(text)
    return any(frontend(path.strip(), hunk) for path, hunk in zip(chunks[1::2], chunks[2::2]))


def shell(command):
    # Only literal targets of familiar commands. Never execute or expand user text.
    for line in command.splitlines():
        lexer = shlex.shlex(line, posix=True, punctuation_chars=';&|<>()')
        lexer.whitespace_split = True
        tokens = list(lexer)
        start = 0
        for i, token in enumerate(tokens + [';']):
            if token not in (';', '&&', '||', '|', '&', '(', ')'):
                continue
            words = tokens[start:i]
            start = i + 1
            if not words:
                continue
            cmd, args = os.path.basename(words[0]), words[1:]
            if any(t in ('>', '>>') and frontend(args[j+1]) for j, t in enumerate(args[:-1])):
                return True
            if cmd == 'apply_patch':
                return patch(command)
            if cmd in ('cp', 'install') and args and frontend(args[-1]):
                return True
            if cmd in ('sed', 'gsed', 'perl') and any(re.match(r'^-\w*i|^--in-place', a) for a in args):
                if args and frontend(args[-1]):
                    return True
            if cmd in ('tee', 'mv', 'rm', 'touch') and any(frontend(a) for a in args):
                return True
            if cmd in ('python', 'python3', 'node'):
                if any(frontend(path) for pattern in SCRIPT_WRITES for path in pattern.findall(command)):
                    return True
        # Don't interpret heredoc content as more shell commands.
        if '<<' in tokens:
            break
    return False


def edited(tool, data, result):
    tool = tool.split('__')[-1]
    if tool in ('ApplyPatch', 'apply_patch', 'applyPatch'):
        if isinstance(data, str):
            return patch(data)
        changes = data.get('changes', {})
        return (any(patch(data.get(k, '')) for k in ('input', 'patch', 'patchText', 'patch_text')) or
                (isinstance(changes, dict) and any(frontend(k, str(v)) for k, v in changes.items())))
    if tool == 'Bash':
        return shell(data.get('command', ''))
    if tool in ('Edit', 'Write', 'MultiEdit', 'write_file', 'edit_file'):
        path = data.get('file_path') or data.get('path')
        original = result.get('originalFile', '') if isinstance(result, dict) else ''
        change = [str(data.get(k, '')) for k in ('old_string', 'new_string', 'content', 'edits')]
        return frontend(path, '\n'.join([*change, str(original)]))
    return False


def handle(event):
    session = event.get('session_id')
    agent = event.get('agent_id') or ''
    kind = event.get('hook_event_name')
    if not session or (kind == 'SubagentStop' and not agent):
        return
    config = Path(os.environ.get('CLAUDE_CONFIG_DIR') or Path.home() / '.claude')
    installed = next((s for s in (SKILL, 'pixel-audit') if (config / 'skills' / s / 'SKILL.md').is_file()), None)
    dirty = False
    if kind == 'PostToolUse':
        if not installed:
            return
        tool, data, result = event['tool_name'], event['tool_input'], event.get('tool_response')
        if isinstance(result, dict) and (result.get('is_error') or result.get('isError') or
                                         result.get('error') or result.get('success') is False):
            return
        if tool == 'Skill':
            if data.get('skill') not in (SKILL, 'pixel-audit', 'chrisbull-skills:pixel-audit'):
                return
        elif edited(tool, data, result):
            dirty = True
        else:
            return
    elif kind not in ('Stop', 'SubagentStop'):
        return

    # Empty owner-only markers. Exclusive creation deduplicates concurrent edits;
    # unlink before blocking so even a client that omits stop_hook_active stops once.
    root = Path(os.environ.get('TMPDIR') or '/tmp') / f'frontend-audit-{os.getuid()}'
    if not root.is_absolute():
        return
    if dirty:
        root.mkdir(mode=0o700, exist_ok=True)
    info = root.lstat()
    if root.is_symlink() or info.st_uid != os.getuid() or info.st_mode & 0o077:
        return
    marker = root / hashlib.sha256(json.dumps([session, agent]).encode()).hexdigest()
    notice = NOTICE.replace(SKILL, installed or SKILL)
    if dirty:
        if marker.exists() and time.time() - marker.lstat().st_mtime >= TTL:
            marker.unlink()
        marker.touch(mode=0o600, exist_ok=False)
        return {'hookSpecificOutput': {'hookEventName': kind, 'additionalContext': notice}}
    age = time.time() - marker.lstat().st_mtime
    marker.unlink()
    if kind != 'PostToolUse' and installed and not event.get('stop_hook_active') and 0 <= age < TTL:
        return {'decision': 'block', 'reason': notice}


if __name__ == '__main__':
    try:
        output = handle(json.load(sys.stdin))
        if output:
            print(json.dumps(output))
    except (OSError, ValueError, KeyError, TypeError, AttributeError, RecursionError):
        # Missing/duplicate marker, malformed payload or unavailable state: fail open.
        pass
