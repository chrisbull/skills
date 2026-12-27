"""Local run decisions only. No execution, permission checks or live host discovery."""
import fcntl
from datetime import datetime
import json
import os
import re
import stat
import sys
import tempfile
import time


FILE = '.megapack-100x-control.json'
LIMIT = 128 * 1024
STAGES = ('core', 'build', 'depth', 'polish', 'must-not-break', 'review', 'ship')
MAX_BOUNDARIES = 1024
DEFAULTS = {'review.enabled': True, 'review.rounds': 2, 'review.timeoutMinutes': 20,
            'review.target': None, 'overnight.target': None, 'subagents.atOnce': 1,
            'context.handoffAt': None, 'context.handoffAfter': None}
MAXIMUM = {'review.rounds': 32, 'review.timeoutMinutes': 1440, 'subagents.atOnce': 32,
           'context.handoffAt': 10**9, 'context.handoffAfter': MAX_BOUNDARIES}
USAGE = '''control.py config print | validate | get KEY | unset KEY | set KEY VALUE
           config set review.target|overnight.target PROVIDER MODEL EFFORT CONTEXT
           helpers HOST_CEILING
           clock [set normal|fill ISO_DEADLINE]
           review [--working] [clean|findings ...]
           handoff status | request | clear | check COMMIT STAGE ROWS [USED] | resume ID CURRENT_COMMIT
See CONTROL.md for limits. Results are advisory, never permission to start work.'''


class Invalid(Exception):
    pass


def require(condition, message='invalid local state'):
    if not condition:
        raise Invalid(message)


def number(value, low=0, high=10**9):
    require(isinstance(value, str) and re.fullmatch(r'0|[1-9][0-9]{0,9}', value)
            and low <= int(value) <= high, f'expected a whole number in {low}..{high}')
    return int(value)


def setting(key, values):
    require(key in DEFAULTS and isinstance(values, list), 'unknown or invalid local setting')
    if key.endswith('.target'):
        require(len(values) == 4, 'expected provider, model, effort and context')
        provider, model, effort, context = values
        for name in (provider, model):
            require(re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:/@+-]{0,127}', name)
                    and '..' not in name and '//' not in name, 'invalid target ID')
        if effort not in ('minimal', 'low', 'medium', 'high', 'xhigh', 'max'):
            effort = number(effort, 1, 10)
        context = number(context, 1, 999999)
        require(provider.lower() != 'cursor' or context == 300000, 'Cursor requires 300000 context')
        return dict(provider=provider, model=model, effort=effort, context=context)
    require(len(values) == 1, 'expected one value')
    if key == 'review.enabled':
        require(values[0] in ('true', 'false'), 'expected true or false')
        return values[0] == 'true'
    return number(values[0], 1, MAXIMUM[key])


def deadline(clock):
    require(isinstance(clock, list) and len(clock) == 3)
    start, mode, until = clock
    require(type(start) is int and start >= 0 and mode in ('normal', 'fill'), 'invalid clock')
    require(re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}(?::[0-9]{2})?'
                         r'(?:Z|[+-](?:[01][0-9]|2[0-3]):[0-5][0-9])', until)
            and not until.endswith('-00:00'), 'expected ISO deadline with explicit UTC offset')
    end = int(datetime.fromisoformat(until.replace('Z', '+00:00')).timestamp())
    require(end > start, 'deadline must follow start')
    return end


def clock_status(clock):
    if clock is None:
        return dict(mode=None, remaining_seconds=None, review_seconds=None)
    start, mode, until = clock
    end, now = deadline(clock), time.time()
    require(now >= start, 'system time precedes clock start')
    remaining = max(0, int(end - now))
    fifth = (end - start + 4) // 5
    reserve = fifth if mode == 'normal' else 300
    return dict(mode=mode, deadline=until, expired=now >= end, final_fifth=now >= end - fifth,
                remaining_seconds=remaining, reserve_seconds=reserve,
                until_final_fifth_seconds=max(0, remaining - fifth),
                review_seconds=max(0, remaining - reserve))


def review(config, clock, history, pending):
    working = history[:1] == ['--working']
    rounds = config['review.rounds']
    # Split all but the final ship test between code (odd slot first) and UI.
    slots = ['ship'] * rounds if rounds <= 2 else (
        ['code'] * (rounds // 2) + ['ui'] * ((rounds - 1) // 2) + ['ship'])
    for outcome in history[int(working):]:
        require(slots and outcome in ('clean', 'findings'), 'invalid or excess review history')
        lens = slots.pop(0)
        if outcome == 'clean':
            slots = [slot for slot in slots if slot != lens]
    if pending:
        return dict(decision='pending')
    if not config['review.enabled']:
        return dict(decision='disabled')
    if not slots:
        return dict(decision='complete')  # Budget closed, not a readiness verdict.
    seconds = config['review.timeoutMinutes'] * 60
    if clock['mode']:
        if clock['expired']:
            return dict(decision='expired', lens=slots[0], seconds=0)
        if clock['mode'] == 'normal' or not working:
            if clock['final_fifth']:
                return dict(decision='wrap-up', lens=slots[0], seconds=0)
            seconds = min(seconds, clock['until_final_fifth_seconds'])
        seconds = min(seconds, clock['review_seconds'])
    return dict(decision='budget' if seconds >= 900 else 'insufficient-time', lens=slots[0], seconds=seconds)


def commit(value):
    require(re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', value) and value.strip('0'),
            'expected a full lowercase commit ID')


def boundary(row):
    require(isinstance(row, list) and len(row) == 3 and row[1] in STAGES, 'invalid stage boundary')
    commit(row[0])
    number(row[2], 1)
    return tuple(row)


def handoff(state, config, args):
    seen = state['seen']
    count = len(seen) - state['consumed']
    pending = state['pending']
    extra = {}
    match args:
        case ['status']:
            pass
        case ['request'] | ['clear']:
            require(not pending, 'already pending; resume in a fresh session')
            state['requested'] = args[0] == 'request'
        case ['check', revision, stage, rows, *tokens] if len(tokens) <= 1:
            row = [revision, stage, rows]
            boundary(row)
            used = number(tokens[0]) if tokens else None
            if not pending:
                if row not in seen:
                    require(not seen or int(rows) >= int(seen[-1][2]), 'decision row count moved backwards')
                    require(len(seen) < MAX_BOUNDARIES, 'boundary ledger full')
                    seen.append(row)
                    count += 1
                # A repeated current check may supply a newly observed token count.
                # Never re-trigger a consumed boundary or replay an older check.
                if count and row == seen[-1]:
                    if state['requested']:
                        state['pending'], state['requested'] = 'request', False
                    elif used is not None and config['context.handoffAt'] and used >= config['context.handoffAt']:
                        state['pending'] = 'tokens'
                    elif config['context.handoffAfter'] and count >= config['context.handoffAfter']:
                        state['pending'] = 'boundaries'
        case ['resume', identifier, current]:
            commit(current)
            number(identifier, 1, MAX_BOUNDARIES)
            extra['resumed'] = None
            if pending:
                require(int(identifier) == len(seen), 'wrong pending handoff ID')
                extra.update(resumed=len(seen), stale=current != seen[-1][0])
                state['consumed'], state['pending'], count = len(seen), None, 0
        case _:
            raise Invalid(USAGE)
    note = None
    if state['pending']:
        note = dict(id=len(seen), reason=state['pending'], commit=seen[-1][0], stage=seen[-1][1], rows=int(seen[-1][2]))
    return dict(count=count, requested=state['requested'], pending=note, **extra)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'duplicate state key')
    return dict(pairs)


def load():
    empty = dict(version=1, settings={}, clock=None, seen=[], consumed=0, requested=False, pending=None)
    try:
        fd = os.open(FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        return empty
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
                and not info.st_mode & 0o077, 'expected a private, owned regular state file without links')
        raw = stream.read(LIMIT + 1)
    require(len(raw) <= LIMIT, 'state too large')
    state = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    require(isinstance(state, dict) and state.keys() == empty.keys() and type(state['version']) is int
            and state['version'] == 1 and isinstance(state['settings'], dict))
    if state['clock'] is not None:
        deadline(state['clock'])
    seen, consumed = state['seen'], state['consumed']
    require(isinstance(seen, list) and len(seen) <= MAX_BOUNDARIES and len(set(map(boundary, seen))) == len(seen))
    require(all(int(a[2]) <= int(b[2]) for a, b in zip(seen, seen[1:])))
    require(type(consumed) is int and 0 <= consumed <= len(seen) and type(state['requested']) is bool)
    require(state['pending'] is None or (state['pending'] in ('request', 'tokens', 'boundaries')
            and not state['requested'] and consumed < len(seen)))
    return state


def dispatch(state, args):
    settings = state['settings']
    config = DEFAULTS | {key: setting(key, values) for key, values in settings.items()}
    match args:
        case ['config', 'print']:
            return config
        case ['config', 'validate']:
            return dict(valid=True)
        case ['config', 'get', key] | ['config', 'unset', key]:
            require(key in DEFAULTS, 'unknown local setting')
            if args[1] == 'unset':
                settings.pop(key, None)
                return DEFAULTS[key]
            return config[key]
        case ['config', 'set', key, *values]:
            value = setting(key, values)
            settings[key] = values
            return value
        case ['helpers', ceiling]:
            return dict(child_limit=min(config['subagents.atOnce'], number(ceiling)))
        case ['clock']:
            return clock_status(state['clock'])
        case ['clock', 'set', mode, until]:
            require(state['clock'] is None, 'clock already set')
            clock = [int(time.time()), mode, until]
            status = clock_status(clock)
            require(not status['expired'], 'deadline expired during setup')
            state['clock'] = clock
            return status
        case ['review', *history]:
            return review(config, clock_status(state['clock']), history, state['pending'])
        case ['handoff', *action]:
            return handoff(state, config, action)
        case _:
            raise Invalid(USAGE)


def main(args):
    if not args or args in (['-h'], ['--help']):
        print(USAGE)
        return
    # Lock a stable inode across atomic replacements, without creating a lock file.
    folder = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = load()
        before = json.dumps(state)
        result = dispatch(state, args)
        data = json.dumps(state)
        if data != before:
            require(len(data) <= LIMIT, 'state full')
            temp = tempfile.NamedTemporaryFile(dir='.', delete=False)
            try:
                with temp:
                    temp.write(data.encode('ascii'))
                    temp.flush()
                    os.fsync(temp.fileno())
                if args[:2] == ['clock', 'set']:
                    require(deadline(state['clock']) > time.time(), 'deadline expired during setup')
                os.replace(temp.name, FILE)
            except BaseException:
                os.unlink(temp.name)
                raise
            os.fsync(folder)
        print(json.dumps(result))
    finally:
        os.close(folder)


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except Invalid as error:
        print(f'control: {error}', file=sys.stderr)
        sys.exit(2)
    except (ValueError, TypeError, OSError, OverflowError, RecursionError):
        print('control: invalid input or inaccessible state; inspect before retrying', file=sys.stderr)
        sys.exit(2)
