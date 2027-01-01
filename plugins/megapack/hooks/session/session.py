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
    text = ("MegaPack: Honor instructions and exclusions. Workers: don't reroute. "
            'Before asking, replying or acting, use Skill for relevant/requested listed skills, '
            'process first. Skip disabled/manual-only. Mixed/unclear: megapack:router; '
            'setup: megapack:doctor. Bundled methods: playbook lookup, not Skill.')
    if source in ('compact', 'resume'):
        text += ' Resume/compaction: recheck open work and test results.'
    managers = [name for name, files in LOCKS.items() if any(map(marker, files))]
    if managers:
        text += ' Lockfiles: ' + ', '.join(managers) + '.'
        if len(managers) > 1:
            text += ' If multiple, confirm before installing.'
    return {'hookSpecificOutput': {'hookEventName': 'SessionStart', 'additionalContext': text}}


def stop():
    # No Git subprocess, config or gitdir pointer. Pin the directory across lookups.
    fd = os.open('.git', os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
    try:
        for name, (operation, kind) in OPERATIONS.items():
            if marker(name, kind, fd):
                return {'systemMessage': f'MegaPack: possible unfinished Git {operation}. '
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


def timeout(*_):
    raise TimeoutError


if __name__ == '__main__':
    try:
        signal.signal(signal.SIGALRM, timeout)
        signal.setitimer(signal.ITIMER_REAL, 0.5)
        if sys.argv[1:] in (['SessionStart'], ['Stop']):
            result = handle(sys.argv[1])
            if result:
                print(json.dumps(result))
    except (AttributeError, IndexError, KeyError, OSError, RecursionError, TypeError, ValueError):
        pass
