"""Local, stateless SessionStart and Stop hints. Never evaluate project text."""
import json
import os
import signal
import stat
import sys

LOCKS = {
    'npm': ('package-lock.json', 'npm-shrinkwrap.json'),
    'pnpm': ('pnpm-lock.yaml',), 'yarn': ('yarn.lock',),
    'bun': ('bun.lock', 'bun.lockb'),
}
OPERATIONS = {
    'rebase-merge': ('rebase', stat.S_ISDIR),
    'rebase-apply': ('rebase or am', stat.S_ISDIR),
    'MERGE_HEAD': ('merge', stat.S_ISREG),
    'CHERRY_PICK_HEAD': ('cherry-pick', stat.S_ISREG),
    'REVERT_HEAD': ('revert', stat.S_ISREG),
}


def marker(name, kind=stat.S_ISREG, parent=None):
    try:
        return kind(os.stat(name, dir_fd=parent, follow_symlinks=False).st_mode)
    except (FileNotFoundError, PermissionError):
        return False


def session_start(source):
    if source not in ('startup', 'resume', 'clear', 'compact'):
        return
    text = 'Mega Pack: if installed, megapack-router selects skills; megapack-doctor checks setup.'
    if source in ('compact', 'resume'):
        text += ' After resume or compaction, recheck unfinished work and prior test results.'
    managers = [name for name, files in LOCKS.items() if any(map(marker, files))]
    if managers:
        text += ' Local lockfile hints: ' + ', '.join(managers) + '.'
        if len(managers) > 1:
            text += ' Found multiple managers; confirm the intended one before installing.'
    return {'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': text}}


def stop():
    # No Git subprocess, config or gitdir pointer. Pin the directory across lookups.
    fd = os.open('.git', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name, (operation, kind) in OPERATIONS.items():
            if marker(name, kind, fd):
                return {'systemMessage': f'Mega Pack: possible unfinished Git {operation}. '
                                         'Check git status before handing off.'}
    finally:
        os.close(fd)


def handle(event):
    mode = os.environ.get('MEGAPACK_HOOKS')
    if mode != 'all' and (event, mode) not in (('SessionStart', 'start'), ('Stop', 'stop')):
        return
    raw = sys.stdin.buffer.read(65537)
    if len(raw) > 65536:
        return
    data = json.loads(raw.decode('utf-8'))
    if not isinstance(data, dict) or data.get('hook_event_name') != event:
        return
    if event == 'SessionStart':
        return session_start(data.get('source'))
    if event == 'Stop' and data.get('stop_hook_active') is False:
        return stop()


def bundled(path):
    # Diagnostics read only small, fixed files in this installation, never host settings.
    root = os.path.dirname(os.path.dirname(os.path.realpath(__file__)))
    folder, name = path.split('/')
    parent = os.open(os.path.join(root, folder), os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK, dir_fd=parent)
        with os.fdopen(fd, 'rb') as stream:
            if not stat.S_ISREG(os.fstat(fd).st_mode):
                raise ValueError
            raw = stream.read(8193)
    finally:
        os.close(parent)
    if len(raw) > 8192:
        raise ValueError
    return json.loads(raw.decode('utf-8'))


def check(host):
    adapters = {'claude': ('hooks/hooks.json', 'CLAUDE_PLUGIN_ROOT'),
                'codex': ('hooks/codex-hooks.json', 'PLUGIN_ROOT')}
    path, variable = adapters[host]
    manifest = bundled(f'.{host}-plugin/plugin.json')
    if manifest['name'] != 'megapack-hooks' or (host == 'codex' and manifest['hooks'] != './' + path):
        raise ValueError
    expected = {}
    for event, mode in [('SessionStart', 'start'), ('Stop', 'stop')]:
        cmd = (f'case "${variable}" in /*) ;; *) exit 0 ;; esac; case "$MEGAPACK_HOOKS" in all|{mode}) '
               f'/usr/bin/python3 -ISB "${variable}/hooks/session.py" {event} 2>/dev/null || : ;; esac')
        expected[event] = [{'hooks': [{'type': 'command', 'command': cmd, 'timeout': 2}]}]
    if bundled(path) != {'hooks': expected}:
        raise ValueError
    if sys.platform not in ('darwin', 'linux') or sys.version_info < (3, 9) or not os.access('/usr/bin/python3', os.X_OK):
        raise OSError
    return {'platform': host, 'runtime': 'ok', 'adapter': 'ok',
            'enabled_in_shell': os.environ.get('MEGAPACK_HOOKS') in ('all', 'start', 'stop')}


def timeout(*_):
    raise TimeoutError


if __name__ == '__main__':
    diagnostic = sys.argv[1:2] == ['--check']
    try:
        signal.signal(signal.SIGALRM, timeout)
        signal.setitimer(signal.ITIMER_REAL, 0.5)
        if diagnostic:
            result = check(sys.argv[2])
        elif sys.argv[1:] in (['SessionStart'], ['Stop']):
            result = handle(sys.argv[1])
        else:
            result = None
        if result:
            print(json.dumps(result))
    except (AttributeError, IndexError, KeyError, OSError, RecursionError, TypeError, ValueError):
        if diagnostic:
            print('Check host (claude/codex), /usr/bin/python3 3.9+ and bundled adapter files.', file=sys.stderr)
            sys.exit(1)
