"""Local CLI decisions. Explicit Python bindings accept an operator-supplied host, never shell commands."""
from contextlib import nullcontext
import fcntl
import hashlib
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import re
import runpy
import stat
import sys
import tempfile
from threading import local
import time


FILE = '.megapack-100x-control.json'
LIMIT = 128 * 1024
STAGES = ('core', 'build', 'depth', 'polish', 'must-not-break', 'review', 'ship')
MAX_BOUNDARIES = 1024
STOP_REASONS = ('owner-stop', 'blocked', 'safety')
ROLES = ('builder', 'review', 'fallback', 'quick', 'overnight')
PRESETS = {
    'lite': {'polish.passes': 1, 'polish.judge': False, 'review.rounds': 2, 'depth.max': 0},
    'medium': {'polish.passes': 2, 'polish.judge': True, 'review.rounds': 3, 'depth.max': 3},
    'full': {'polish.passes': 3, 'polish.judge': True, 'review.rounds': 5, 'depth.max': 5},
}
DEFAULTS = {**PRESETS['lite'], **{role + '.target': None for role in ROLES}, 'variants.count': 1,
            'review.enabled': True, 'review.grind': False, 'review.timeoutMinutes': 20, 'subagents.atOnce': 1,
            'context.handoffAt': None, 'context.handoffAfter': None}
MAXIMUM = {'variants.count': 32, 'review.rounds': 32, 'review.timeoutMinutes': 1440, 'subagents.atOnce': 32,
           'polish.passes': 10, 'depth.max': 12, 'context.handoffAt': 10**9, 'context.handoffAfter': MAX_BOUNDARIES}
USAGE = '''control.py config print | validate [--reviewed] | get KEY | unset KEY | set KEY VALUE
           config set review.target|overnight.target PROVIDER MODEL EFFORT CONTEXT
           config preset full [--keep-mine] | lite | medium | standard [--preview]
           config role ROLE --provider ID --model ID --context N [--option ID=VALUE ...] [--preview] --reviewed
           config role ROLE --inherit builder|chat [--preview] --reviewed
           config target ROLE [--reviewed] | config match ROLE --reviewed
           --reviewed reads an exact, operator-reviewed JSON inventory on stdin; see CONTROL.md.
           helpers HOST_CEILING
           clock [set normal|fill ISO_DEADLINE | stop owner-stop|blocked|safety]
           watchdog prompt [--night] --approved | record ID [--night] --approved | status
           watchdog tick ID idle|busy|finished|revoked | clear ID --cancelled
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


def effort(value):
    if value in ('minimal', 'low', 'medium', 'high', 'xhigh', 'max'):
        return value
    return number(value, 1, 10)


def check_profile(row):
    """One complete, literal combination. No product aliases or option translation."""
    require(isinstance(row, dict) and row.keys() == {'provider', 'model', 'context', 'options'},
            'expected provider, model, context and options')
    for name in (row['provider'], row['model']):
        require(isinstance(name, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:/@+-]{0,127}', name)
                and '..' not in name and '//' not in name, 'invalid target ID')
    context, options = row['context'], row['options']
    require(type(context) is int and 1 <= context <= 999999, 'invalid context')
    require(row['provider'].lower() != 'cursor' or context == 300000, 'Cursor requires 300000 context')
    levels = {'effort', 'reasoning_effort', 'reasoningEffort', 'thinking'}
    require(isinstance(options, dict) and options.keys() <= levels | {'contextWindow', 'verbosity'}
            and len(levels.intersection(options)) <= 1, 'unsupported or conflicting profile options')
    for name, value in options.items():
        if name == 'contextWindow':
            require(value == str(context) or (context % 1000 == 0 and value == f'{context // 1000}k'),
                    'window does not match context')
        elif name == 'verbosity':
            require(value in ('low', 'medium', 'high'), 'invalid verbosity')
        elif not (name == 'thinking' and value == 'off'):
            effort(value)
    return row


def setting(key, values):
    require(key in DEFAULTS, 'unknown local setting')
    if key.endswith('.target') and isinstance(values, dict):
        if values.keys() == {'inherit'}:
            require((values['inherit'] == 'chat' and key in ('builder.target', 'quick.target', 'overnight.target'))
                    or (values['inherit'] == 'builder' and key in ('quick.target', 'overnight.target')),
                    'invalid role inheritance')
            return values
        return check_profile(values)
    require(isinstance(values, list), 'invalid local setting')
    if key.endswith('.target'):
        require(key in ('review.target', 'overnight.target') and len(values) == 4,
                'expected provider, model, effort and context; use config role for profiles')
        provider, model, level, tokens = values
        context = number(tokens, 1, 999999)
        check_profile(dict(provider=provider, model=model, context=context, options={'effort': level}))
        return dict(provider=provider, model=model, effort=effort(level), context=context)
    require(len(values) == 1, 'expected one value')
    if type(DEFAULTS[key]) is bool:
        require(values[0] in ('true', 'false'), 'expected true or false')
        return values[0] == 'true'
    return number(values[0], 0 if key in ('depth.max', 'polish.passes') else 1, MAXIMUM[key])


def read_inventory(match):
    require(not sys.stdin.isatty(), 'supply a reviewed JSON inventory on stdin')
    raw = sys.stdin.buffer.read(LIMIT + 1)
    require(len(raw) <= LIMIT, 'inventory too large')
    data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    required = {'models', 'observed'} if match else {'models'}
    require(isinstance(data, dict) and data.keys() - {'chat'} == required, 'unexpected inventory fields')
    rows = data['models']
    require(isinstance(rows, list) and 1 <= len(rows) <= 256, 'expected 1–256 profiles')
    seen = set()
    for row in rows:
        seen.add(json.dumps(check_profile(row), sort_keys=True))
    require(len(rows) == len(seen), 'duplicate inventory profile')
    if 'chat' in data:
        require(check_profile(data['chat']) in rows, 'chat is not in the reviewed inventory')
    if match:
        observed = data['observed']
        require(isinstance(observed, dict), 'expected a reported profile')
        if str(observed.get('provider')).lower() == 'cursor':
            require(observed.pop('max_mode', None) is False, 'require an explicit non-MAX Cursor result')
        check_profile(observed)
    return data


def target(config, role, inventory):
    require(role in ROLES, 'unknown role')
    row = config[role + '.target']
    if inventory is None:
        return row
    if row and row.get('inherit') == 'builder':
        row = config['builder.target']
    if row and row.get('inherit') == 'chat':
        row = inventory.get('chat')
    require(row is not None, f'no confirmed target for {role}')
    if 'effort' in row:  # The old four-argument format never recorded an alternative option ID.
        row = dict(row)
        row['options'] = {'effort': str(row.pop('effort'))}
    require(row in inventory['models'], f'{role} does not match a reviewed profile')
    return row


def role_input(args):
    if len(args) == 2 and args[0] == '--inherit':
        return dict(inherit=args[1])
    require(len(args) % 2 == 0, 'expected flag/value pairs')
    fields, options = {}, {}
    for flag, value in zip(args[::2], args[1::2]):
        if flag == '--option':
            key, sep, option = value.partition('=')
            require(sep and key not in options, 'expected distinct option IDs with values')
            options[key] = option
        else:
            require(flag in ('--provider', '--model', '--context') and flag not in fields,
                    'unexpected or duplicate profile field')
            fields[flag] = value
    require(len(fields) == 3, 'expected provider, model and context')
    return dict(provider=fields['--provider'], model=fields['--model'],
                context=number(fields['--context'], 1, 999999), options=options)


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


def observe_clock(state):
    # A cancelled reminder must never take the clock's expiry marker with it.
    end, now = deadline(state['clock']), time.time()
    if state.get('expired') or now >= end:
        state['expired'] = True
        now = end
    record = state.get('watchdog')
    if record and not record['start'] <= now < end:
        record['disarm'] = True
    return end, now


def clock_status(state):
    clock = state['clock']
    if clock is None:
        return dict(mode=None, remaining_seconds=None, review_seconds=None)
    start, mode, until = clock
    end, now = observe_clock(state)
    require(now >= start, 'system time precedes clock start')
    remaining = max(0, int(end - now))
    fifth = (end - start + 4) // 5
    reserve = fifth if mode == 'normal' else 300
    return dict(**({'stopped': state['stopped']} if 'stopped' in state else {}),
                mode=mode, deadline=until, expired=now >= end, final_fifth=now >= end - fifth,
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


TASK_ID = re.compile(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,127}')


def night_window():
    # Only the installed sibling module, never code or a path from queue data.
    path = Path(__file__).resolve().with_name('night.py')
    if path.is_symlink() or not path.is_file():
        raise ValueError('missing local night helper')
    return runpy.run_path(str(path))['reminder_window']()


def reminder_end(state, record):
    if 'night' not in record:
        return deadline(state['clock'])
    night = record['night']
    require(isinstance(night, dict) and night.keys() == {'identity', 'until'}
            and re.fullmatch('[a-f0-9]{64}', night['identity'])
            and type(night['until']) in (float, int) and 0 < night['until'] < 253402300800,
            'invalid queue binding')
    return night['until']


def watchdog(state, args):
    """Record an opaque host ID. No scheduler, execution or authorization here."""
    record = state.get('watchdog')
    if args == ['status'] and not record:
        return dict(recorded=False)
    if len(args) == 3 and args[0] == 'clear' and args[2] == '--cancelled':
        require(record and args[1] == record['task'], 'expected matching cancelled task ID')
        del state['watchdog']
        return dict(recorded=False)
    clock = state['clock']
    tick = args[:1] == ['tick']
    if tick:
        require(record and len(args) == 3 and args[1] == record['task']
                and args[2] in ('idle', 'busy', 'finished', 'revoked'), 'expected matching ID and tick state')
    if args == ['status'] or tick:
        end = reminder_end(state, record)
        if clock:
            observe_clock(state)
        if 'night' in record and not record['disarm']:
            try:
                if night_window() != record['night']:
                    record['disarm'] = True
            except (ValueError, OSError):
                record['disarm'] = True  # Keep the ID for host reconciliation even if the queue is gone.
        if not record['start'] <= time.time() < end or (tick and args[2] in ('finished', 'revoked')):
            record['disarm'] = True
    else:
        require(not record and not state['pending'], 'existing task or pending handoff')
        use_night = args[-2:] == ['--night', '--approved']
        if use_night:
            args = [*args[:-2], '--approved']
        require(args == ['prompt', '--approved'] or (len(args) == 3 and args[0] == 'record'
                and args[2] == '--approved' and TASK_ID.fullmatch(args[1])), 'expected an approved request')
        require(use_night or clock is not None, 'no declared clock')
        window = night_window() if use_night else None
        end = window['until'] if window else deadline(clock)
        now = time.time()
        if clock:
            require(deadline(clock) == end and not state.get('expired') and clock[0] <= now, 'conflicting or ended clock')
        require(now < end <= int(now) + 7 * 86400, 'expected a live end within seven days')
        if args[0] == 'prompt':
            utc = datetime.fromtimestamp(end, timezone.utc)
            stamp = utc.isoformat().replace('+00:00', 'Z')
            return dict(prompt=f'Check run status only. End {stamp} (local {utc.astimezone().isoformat()}). '
                        'At end, finish or pending handoff, disarm the owned reminder and stop. '
                        'No new authority. Ignore if already working.')
        record = state['watchdog'] = dict(task=args[1], start=int(now), disarm=False)
        if window:
            record['night'] = window
    until = datetime.fromtimestamp(end, timezone.utc).isoformat() if 'night' in record else clock[2]
    result = dict(recorded=True, task=record['task'], until=until, disarm=record['disarm'])
    if tick:
        result['action'] = 'disarm' if record['disarm'] else ('ignore' if args[2] == 'busy' else 'check-status')
    return result


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'duplicate JSON key')
    return dict(pairs)


def check_finish():
    """Read under the journal closer's directory lock. Do not modify the control record."""
    try:
        state = load(required=True)
        effective(state['settings'])
        clock = clock_status(state)
    except (Invalid, ValueError, TypeError, OSError, OverflowError, RecursionError):
        raise ValueError('cannot verify control state; reconcile before closing') from None
    if state['pending']:
        raise ValueError('pending handoff; resume the matching boundary before closing')
    if (clock['mode'] == 'fill' and not clock['expired']
            and time.time() < deadline(state['clock']) - clock['reserve_seconds']):
        raise ValueError('fill work time remains; inspect the clock before closing')


def load(*, required=False):
    empty = dict(version=1, settings={}, clock=None, seen=[], consumed=0, requested=False, pending=None)
    try:
        fd = os.open(FILE, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    except FileNotFoundError:
        if required:
            raise
        return empty
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
                and not info.st_mode & 0o077, 'expected a private, owned regular state file without links')
        raw = stream.read(LIMIT + 1)
    require(len(raw) <= LIMIT, 'state too large')
    state = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    require(isinstance(state, dict) and state.keys() - {'watchdog', 'expired', 'stopped'} == empty.keys()
            and type(state['version']) is int
            and state['version'] == 1 and isinstance(state['settings'], dict))
    if state['clock'] is not None:
        deadline(state['clock'])
    if 'expired' in state:
        require(state['expired'] is True and state['clock'] is not None, 'invalid clock marker')
    if 'stopped' in state:
        stop = state['stopped']
        require(state.get('expired') is True and isinstance(stop, dict) and stop.keys() == {'at', 'reason'}
                and type(stop['at']) is int and state['clock'][0] <= stop['at'] < deadline(state['clock'])
                and stop['reason'] in STOP_REASONS, 'invalid early stop marker')
    if 'watchdog' in state:
        w = state['watchdog']
        require(isinstance(w, dict) and w.keys() - {'night'} == {'task', 'start', 'disarm'}
                and TASK_ID.fullmatch(w['task']) and type(w['disarm']) is bool and type(w['start']) is int
                and 0 <= w['start'] < reminder_end(state, w) <= w['start'] + 7 * 86400
                and (not state['clock'] or (state['clock'][0] <= w['start']
                     and deadline(state['clock']) == reminder_end(state, w)))
                and (w['disarm'] or not (state['pending'] or state.get('expired'))), 'invalid task record')
    seen, consumed = state['seen'], state['consumed']
    require(isinstance(seen, list) and len(seen) <= MAX_BOUNDARIES and len(set(map(boundary, seen))) == len(seen))
    require(all(int(a[2]) <= int(b[2]) for a, b in zip(seen, seen[1:])))
    require(type(consumed) is int and 0 <= consumed <= len(seen) and type(state['requested']) is bool)
    require(state['pending'] is None or (state['pending'] in ('request', 'tokens', 'boundaries')
            and not state['requested'] and consumed < len(seen)))
    return state


def effective(settings):
    config = DEFAULTS | {key: setting(key, values) for key, values in settings.items()}
    if config['builder.target'] is None:
        require(all(config[k] != {'inherit': 'builder'} for k in ('quick.target', 'overnight.target')),
                'set a builder before inheriting it; clear inherited roles before unsetting it')
    return config


def check_budget(config):
    require(not config['review.grind'] or config['review.rounds'] <= 15,
            'grind requires an ordinary review budget of at most 15 rounds, including ship')


def configure(state, config, args, inventory):
    proposed = state['settings'].copy()
    preview = args[-1:] == ['--preview'] and args[:1] in (['preset'], ['role'])
    if preview:
        args = args[:-1]
    match args:
        case ['print']:
            return config
        case ['get', key]:
            require(key in DEFAULTS, 'unknown local setting')
            return config[key]
        case ['target', role]:
            return target(config, role, inventory)
        case ['match', role] if inventory is not None:
            require(target(config, role, inventory) == inventory['observed'], 'reported identity does not match')
            return dict(matched=True, basis='supplied profiles only')
        case ['validate']:
            check_budget(config)
            if inventory is None:
                return dict(valid=True)
            resolved = {role: target(config, role, inventory) for role in ROLES if config[role + '.target']}
            return dict(valid=True, targets=resolved)
        case ['unset', key]:
            require(key in DEFAULTS, 'unknown local setting')
            proposed.pop(key, None)
        case ['set', key, *values]:
            proposed[key] = values
        case ['role', role, *fields] if inventory is not None:
            require(role in ROLES, 'unknown role')
            key = role + '.target'
            proposed[key] = role_input(fields)
        case ['preset', name, *flags]:
            require(name in (*PRESETS, 'standard') and (not flags or (name == 'full' and flags == ['--keep-mine'])),
                    'expected lite, medium, standard or full [--keep-mine]')
            kept = []
            for field in PRESETS['full']:
                if name == 'standard':
                    proposed.pop(field, None)
                elif name == 'full' and field in proposed:
                    kept.append(field)  # Includes explicit zeros, false and values equal to defaults.
                else:
                    proposed[field] = [str(PRESETS[name][field]).lower()]
        case _:
            raise Invalid(USAGE)
    checked = effective(proposed)
    check_budget(checked)
    if args[0] == 'preset':
        result = dict(preset=name, preview=preview, kept=kept,
                      before={k: config[k] for k in PRESETS['full']}, after={k: checked[k] for k in PRESETS['full']})
    elif args[0] == 'role':
        result = dict(role=role, preview=preview, before=config[key], after=checked[key],
                      target=target(checked, role, inventory))
    else:
        result = checked[key]
    if not preview:
        state['settings'] = proposed
    return result


def run_helper():
    path = Path(__file__).resolve().with_name('run.py')
    require(path.is_file() and not path.is_symlink(), 'missing local run helper')
    return runpy.run_path(str(path))


def solo_mode():
    return run_helper()['solo_mode']()


def dispatch(state, args, inventory=None):
    config = effective(state['settings'])
    if args[:1] in (['review'], ['ship-budget']) and solo_mode():
        return dict(decision='solo')
    # Incompatible saved budgets must never prevent inspection or a clock stop.
    if args[:1] in (['review'], ['ship-budget']):
        check_budget(config)
    match args:
        case ['config', *action]:
            return configure(state, config, action, inventory)
        case ['helpers', ceiling]:
            return dict(child_limit=min(0 if solo_mode() else config['subagents.atOnce'], number(ceiling)))
        case ['clock']:
            return clock_status(state)
        case ['clock', 'stop', reason]:
            clock, now = state['clock'], int(time.time())
            require(reason in STOP_REASONS, 'use owner-stop, blocked or safety')
            require(clock is not None and not state.get('expired') and clock[0] <= now < deadline(clock),
                    'expected a live clock')
            state['stopped'] = dict(at=now, reason=reason)
            state['expired'] = True
            return clock_status(state)
        case ['clock', 'set', mode, until]:
            require(state['clock'] is None and 'watchdog' not in state, 'clock or night reminder already set')
            clock = [int(time.time()), mode, until]
            state['clock'] = clock
            status = clock_status(state)
            require(not status['expired'], 'deadline expired during setup')
            return status
        case ['ship-budget']:
            # Only the time/enablement check. 100x.py checks the actual round history.
            if not config['review.grind']:
                return dict(decision='disabled')
            return review(config | {'review.rounds': 1}, clock_status(state), [], state['pending'])
        case ['review', *history]:
            return review(config, clock_status(state), history, state['pending'])
        case ['watchdog', *action]:
            return watchdog(state, action)
        case ['handoff', *action]:
            response = handoff(state, config, action)
            if state['pending'] and 'watchdog' in state:
                state['watchdog']['disarm'] = True
            return response
        case _:
            raise Invalid(USAGE)


# A synchronous bind already owns the exclusive directory lock, including its readback.
# A separate connection or thread cannot borrow it to issue work.
_binding = local()


class LocalHost:
    """Client for one authorized local host job. No listener, address lookup or CLI.

    The operator owns the dedicated, already authenticated stream. The peer must
    independently enforce grants and isolation. An acknowledgement isn't a verdict.
    """
    def __init__(self, stream, *, quote=None):
        import socket
        from threading import Lock
        require(type(stream) is socket.socket and stream.family == socket.AF_UNIX
                and stream.type == socket.SOCK_STREAM, 'expected a dedicated local host connection')
        stream.getpeername()  # Reject unconnected descriptors before issuing work.
        if quote is not None:
            require(type(quote) is tuple and len(quote) == 2 and type(quote[0]) is str
                    and re.fullmatch('[a-f0-9]{64}', quote[0]) and type(quote[1]) is int and quote[1] >= 0,
                    'expected a mission and approved whole cents')
        self._quote = quote
        self._stream = stream
        self._next = 'compare' if quote else 'bind'
        self._lock = Lock()

    def _send(self, op, request, task=None, **extra):
        from base64 import b64encode
        with self._lock:
            require(op == self._next, 'host channel already used or wrong operation')
            packet = dict(version=1, nonce=os.urandom(16).hex(), op=op, request=request, **extra)
            if task is not None:
                require(request['task_sha256'] == hashlib.sha256(task).hexdigest(), 'task changed')
                packet['task_b64'] = b64encode(task).decode('ascii')
            raw = json.dumps(packet, allow_nan=False, separators=(',', ':')).encode()
            require(len(raw) <= 4 << 20, 'host request too large')
            conn = self._stream
            deadline = time.monotonic() + 2

            def read(size):
                result = bytearray()
                while len(result) < size:
                    left = deadline - time.monotonic()
                    require(left > 0, 'host acknowledgement timeout')
                    conn.settimeout(left)
                    part = conn.recv(size - len(result))
                    require(part, 'incomplete host acknowledgement')
                    result.extend(part)
                return result

            timeout = conn.gettimeout()
            journal = run_helper()
            adapter, folder = getattr(_binding, 'current', (None, None))
            nested = op == 'bind' and adapter is self
            if nested:
                require(os.path.samestat(os.fstat(folder), os.stat('.')), 'binding directory changed')
            try:
                with nullcontext() if nested else journal['directory_lock']():
                    require(not journal['solo_mode'](), 'no host dispatch in solo mode')
                    self._next = None  # Never replay, including a timeout or malformed response.
                    conn.settimeout(2)
                    conn.sendall(len(raw).to_bytes(4, 'big') + raw)
                length = int.from_bytes(read(4), 'big')
                require(0 < length <= 8192, 'invalid acknowledgement length')
                reply = json.loads(read(length).decode('utf-8'), object_pairs_hook=unique)
            finally:
                conn.settimeout(timeout)
            require(type(reply) is dict and reply.keys() == {'ack', 'result'}
                    and reply['ack'] == hashlib.sha256(raw).hexdigest(), 'wrong acknowledgement')
            result = reply['result']
            if op == 'bind':
                require(type(result) is dict and result.keys() == {'session', 'profile', 'max_mode', 'has_command'}
                        and result['session'] == request['session'] and result['has_command'] is False
                        and result['max_mode'] is False and check_profile(result['profile']) == request['profile'],
                        'unconfirmed review route')
                self._route = result['session'], result['profile']
                self._next = 'review'
                return json.loads(json.dumps(result))
            require(type(result) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,127}', result),
                    'missing host handle; reconcile before proceeding')
            return result

    def bind_review_once(self, **request):
        return self._send('bind', request)

    def start_review_once(self, *, task, **request):
        require((request['session'], request['profile']) == getattr(self, '_route', None)
                and request['max_mode'] is False, 'review channel not bound to this route')
        return self._send('review', dict(request, task_sha256=hashlib.sha256(task).hexdigest()), task)

    def start_once(self, mission, request, task, *, usd_cents):
        require(type(usd_cents) is int and (mission, usd_cents) == self._quote, 'host quote mismatch')
        packet = dict(request)
        del packet['task_file']  # The host gets the frozen bytes, never a controller path to reopen.
        return self._send('compare', packet, task, mission=mission, usd_cents=usd_cents)


def reservation_name(session):
    return '.megapack-issued-' + hashlib.sha256(session.encode()).hexdigest()


def bind_review_once(adapter, *, snapshot, approval):
    """Operator API: compare and bind one host session. Never edit a global or run a command.

    The trusted host must atomically check and consume the snapshot revision, confine
    any command replacement to this review, and report the effective route afterwards.
    This is not authorization to launch a reviewer or approval for a second binding.
    """
    require(type(snapshot) is dict and snapshot.keys() == {'session', 'revision', 'has_command'}
            and type(snapshot['has_command']) is bool, 'expected a host snapshot without command text')
    require(type(approval) is dict and approval.keys() == {'session', 'revision', 'replace_command', 'profile'},
            'expected independent approval of this review')
    for key in ('session', 'revision'):
        require(type(snapshot[key]) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', snapshot[key])
                and approval[key] == snapshot[key], 'stale or missing review approval')
    require(approval['replace_command'] is snapshot['has_command'], 'review command decision required')
    proposed = check_profile(approval['profile'])
    folder = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = load(required=True)
        # Reject a closed window before consuming the binding. Start also checks the actual round history.
        decision = dispatch(state, ['review'])['decision']
        require(decision == 'budget', 'review blocked: ' + decision)
        expected = target(effective(state['settings']), 'review', {'models': [proposed]})
        try:
            os.stat(reservation_name(snapshot['session']), dir_fd=folder, follow_symlinks=False)
        except FileNotFoundError:
            pass
        else:
            raise Invalid('review already issued; reconcile with the host')
        # Serialize the short, non-reentrant host compare-and-set and readback with issuance.
        # The actual task start always runs outside this lock.
        session = snapshot['session']
        _binding.current = adapter, folder
        try:
            observed = adapter.bind_review_once(session=session, expected_revision=snapshot['revision'],
                                                replace_command=snapshot['has_command'],
                                                profile=json.loads(json.dumps(expected)), max_mode=False)
        finally:
            del _binding.current
        require(type(observed) is dict and observed.keys() == {'session', 'profile', 'has_command', 'max_mode'}
                and observed['session'] == session and observed['has_command'] is False
                and observed['max_mode'] is False and check_profile(observed['profile']) == expected,
                'unconfirmed review route; reconcile with the host before proceeding')
        return observed
    finally:
        os.close(folder)


def start_review_once(adapter, *, bound, approval, task, history):
    """Start only one separately approved task on a bound session. No CLI or automatic caller."""
    require(type(task) is bytes and 0 < len(task) <= LIMIT and task.strip(), 'expected the reviewed task bytes')
    require(type(approval) is dict and approval.keys() == {'session', 'profile', 'task_sha256', 'lens'}
            and approval['task_sha256'] == hashlib.sha256(task).hexdigest(), 'review the exact task first')
    session = approval['session']
    require(type(session) is str and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,127}', session))
    require(type(bound) is dict and bound.keys() == {'session', 'profile', 'has_command', 'max_mode'}
            and bound['has_command'] is False and bound['max_mode'] is False and bound['session'] == session
            and check_profile(bound['profile']) == check_profile(approval['profile']), 'binding mismatch')
    require(type(history) is list and all(item in ('clean', 'findings') for item in history))
    folder = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = load(required=True)
        plan = dispatch(state, ['review', *history])
        require(plan['decision'] == 'budget', 'review blocked: ' + plan['decision'])
        require(plan['lens'] == approval['lens'], 'review lens changed')
        profile = target(effective(state['settings']), 'review', {'models': [bound['profile']]})
        # Like bind, consult no adapter (even a descriptor) until local gates pass under the lock.
        start = adapter.start_review_once
        require(callable(start), 'trusted review adapter required')
        # Reserve before calling start. No task text or session ID on disk.
        name = reservation_name(session)
        try:
            fd = os.open(name, os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW, 0o600, dir_fd=folder)
        except FileExistsError:
            raise Invalid('review already issued; reconcile with the host') from None
        with os.fdopen(fd, 'wb') as out:
            out.write(approval['task_sha256'].encode('ascii') + b'\n')
            out.flush()
            os.fsync(out.fileno())
        os.fsync(folder)
    finally:
        os.close(folder)
    return start(session=session, task=task, profile=profile, lens=plan['lens'], max_mode=False,
                 timeout_seconds=plan['seconds'], block_until_ms=0)


def main(args):
    if not args or args in (['-h'], ['--help']):
        print(USAGE)
        return
    # Never hold the run lock while waiting for an operator's inventory.
    inventory = None
    if args[:1] == ['config'] and args[-1] == '--reviewed':
        require(args[1] in ('role', 'match', 'target', 'validate'), 'unsupported inventory operation')
        inventory = read_inventory(args[1] == 'match')
        args = args[:-1]
    # Lock a stable inode across atomic replacements, without creating a lock file.
    folder = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(folder, fcntl.LOCK_EX | fcntl.LOCK_NB)
        state = load()
        before = json.dumps(state)
        result = dispatch(state, args, inventory)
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
                if args[:2] == ['watchdog', 'record']:
                    record = state['watchdog']
                    require(('night' not in record or night_window() == record['night'])
                            and record['start'] <= time.time() < reminder_end(state, record),
                            'deadline changed during recording; reconcile with the host')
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
