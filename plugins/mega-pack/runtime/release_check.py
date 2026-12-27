"""Check local Git ancestry, supplied CI evidence, stage receipts or simulator inventory. Never publish."""
import argparse
import json
import os
import re
import subprocess
import sys


class Blocked(Exception):
    pass


def require(condition):
    if not condition:
        raise ValueError


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs))
    return obj


def read_input():
    data = sys.stdin.buffer.read(4194305)
    require(len(data) <= 4194304)
    return data.decode('utf-8')


def revision(value):
    require(re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', value) and value.strip('0'))
    return value


def local_range(base, head):
    revision(base)
    revision(head)
    require(len(base) == len(head))
    env = {k: v for k, v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_OPTIONAL_LOCKS='0', GIT_NO_LAZY_FETCH='1', GIT_NO_REPLACE_OBJECTS='1')

    def git(*args):
        return subprocess.run(['git', '-c', 'core.fsmonitor=false', *args], stdin=subprocess.DEVNULL,
                              stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, check=True, timeout=30, env=env).stdout

    if base == head or git('rev-parse', '--verify', 'HEAD').strip() != head.encode():
        raise Blocked
    if git('cat-file', '-t', base).strip() != b'commit':
        raise Blocked
    git('merge-base', '--is-ancestor', base, head)
    # Only ordinary tracked entries; reject sparse and assume-unchanged flags.
    entries = git('ls-files', '-v', '-z', '--', ':/').split(b'\0')
    if any(row and not row.startswith(b'H ') for row in entries):
        raise Blocked
    if git('status', '--porcelain=v1', '--untracked-files=normal', '--ignore-submodules=none'):
        raise Blocked
    if git('rev-parse', '--verify', 'HEAD').strip() != head.encode():
        raise Blocked
    return {'base': base, 'head': head, 'clean': True}


def ci(head, required):
    revision(head)
    report = json.loads(read_input(), object_pairs_hook=unique)
    jobs = report['check_runs']
    require(isinstance(jobs, list) and type(report['total_count']) is int and report['total_count'] == len(jobs))
    wanted = set(required)
    require(len(wanted) == len(required) and all(re.fullmatch(r'[a-z0-9-]+:[^\x00-\x1f]{1,256}', k) for k in wanted))
    seen = set()
    for job in jobs:
        require(isinstance(job['name'], str) and isinstance(job['app']['slug'], str))
        if job['head_sha'] != head:
            raise Blocked
        key = job['app']['slug'] + ':' + job['name']
        if key in wanted:
            if key in seen or job['status'] != 'completed' or job['conclusion'] != 'success':
                raise Blocked
            seen.add(key)
    if seen != wanted:
        raise Blocked
    return {'head': head, 'required_passes': len(seen)}


def resume(head, target, stages):
    revision(head)
    require(all(re.fullmatch(r'[\w.-]{1,80}', k) for k in [target, *stages]) and len(set(stages)) == len(stages))
    data = read_input()
    rows = data.removesuffix('\n').split('\n') if data else []
    if len(rows) > len(stages):
        raise Blocked
    for stage, line in zip(stages, rows):
        item = json.loads(line, object_pairs_hook=unique)
        require(isinstance(item['receipt'], str) and item['receipt'].strip())
        if (item['head'], item['target'], item['stage'], item['outcome']) != (head, target, stage, 'pass'):
            raise Blocked
    return {'head': head, 'target': target, 'recorded': len(rows),
            'next': stages[len(rows)] if len(rows) < len(stages) else None}


def simulator(runtime, udid):
    require(re.fullmatch(r'com\.apple\.CoreSimulator\.SimRuntime\.iOS-\d+(?:-\d+)+', runtime))
    require(re.fullmatch(r'[a-fA-F0-9]{8}(?:-[a-fA-F0-9]{4}){3}-[a-fA-F0-9]{12}', udid))
    devices = json.loads(read_input(), object_pairs_hook=unique)['devices']
    require(isinstance(devices, dict))
    matches = [d for d in devices.get(runtime, []) if d['udid'] == udid]
    if len(matches) != 1 or matches[0]['isAvailable'] is not True or matches[0]['state'] != 'Booted':
        raise Blocked
    return {'runtime': runtime, 'udid': udid, 'booted': True}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    for name, fn, fields in [('range', local_range, ['base', 'head']), ('ci', ci, ['head', 'required']),
                             ('resume', resume, ['head', 'target', 'stages']), ('simulator', simulator, ['runtime', 'udid'])]:
        cmd = commands.add_parser(name)
        cmd.set_defaults(handler=fn)
        for field in fields:
            cmd.add_argument(field, nargs='+' if field in ('stages', 'required') else None)
    args = vars(parser.parse_args())
    try:
        print(json.dumps(args.pop('handler')(**args)))
    except (Blocked, subprocess.CalledProcessError):
        sys.exit('Blocked: missing, ambiguous or mismatched evidence. Recheck the original source.')
    except (ValueError, KeyError, TypeError, RecursionError, OSError, subprocess.TimeoutExpired):
        print('Invalid input or unavailable tool. No result.', file=sys.stderr)
        sys.exit(2)


if __name__ == '__main__':
    main()
