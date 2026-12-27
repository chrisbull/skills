"""Validate local JSON evidence on stdin; never import or evaluate the submitted model."""
import argparse
import json
import math
import re
import sys
from collections import deque
from datetime import datetime, timezone


def require(ok, message):
    if not ok:
        raise ValueError(message)


def fresh(data, args):
    require(math.isfinite(args.max_age_hours) and args.max_age_hours > 0, 'expected positive hour limit')
    rows = data.get(args.array) if args.array else [data]
    require(isinstance(rows, list) and rows, 'empty or missing records')
    now = datetime.now(timezone.utc)
    for n, row in enumerate(rows, 1):
        field = f'row {n}: {args.field}'
        value = row.get(args.field) if isinstance(row, dict) else None
        require(isinstance(value, str), f'{field} must be an ISO timestamp')
        try:
            timestamp = datetime.fromisoformat(value.removesuffix('Z') + ('+00:00' if value.endswith('Z') else ''))
        except ValueError:
            raise ValueError(f'{field}: invalid timestamp') from None
        require(timestamp.tzinfo is not None, f'{field}: missing timezone')
        hours = (now - timestamp).total_seconds() / 3600
        require(0 <= hours <= args.max_age_hours, f'{field} age {hours:.3f} hours outside 0–{args.max_age_hours}')
    print(f'pass: {len(rows)} timestamps')


def model(data):
    states, start = data.get('states'), data.get('start')
    require(isinstance(states, dict) and 1 <= len(states) <= 2000, 'expected 1–2000 states')
    require(isinstance(start, str) and start in states, 'missing start state')
    for key, state in states.items():
        require(re.fullmatch('[a-zA-Z0-9_.-]{1,64}', key) and isinstance(state, dict) and
                set(state) <= {'next', 'terminal', 'failure'}, 'invalid state')
        edges = state.get('next')
        require(isinstance(edges, list) and all(isinstance(e, str) and e in states for e in edges),
                f'{key}: expected a list of known successors')
        require(isinstance(state.get('terminal', False), bool) and not (edges and state.get('terminal')),
                f'{key}: invalid terminal')
        if 'failure' in state:
            reason = state['failure']
            require(isinstance(reason, str) and reason.strip() and reason.isprintable(), 'invalid failure reason')
    queue = deque([start])
    parent = {start: None}
    while queue:
        key = queue.popleft()
        state = states[key]
        if state.get('failure') or not (state['next'] or state.get('terminal')):
            path = [key]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            raise ValueError(' -> '.join(reversed(path)) + ': ' + state.get('failure', 'deadlock'))
        for dest in state['next']:
            if dest not in parent:
                parent[dest] = key
                queue.append(dest)
    require(len(parent) == len(states), f'{len(states)-len(parent)} unreachable states')
    print(f'pass: {len(parent)} reachable states, no marked failures or deadlocks')


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate key in evidence')
        obj[key] = value
    return obj


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest='command', required=True)
    age = commands.add_parser('fresh')
    age.add_argument('--array')
    age.add_argument('--field', default='updated_at')
    age.add_argument('--max-age-hours', type=float, default=24)
    commands.add_parser('model')
    args = cli.parse_args()
    raw = sys.stdin.buffer.read(1024 ** 2 + 1)
    require(len(raw) <= 1024 ** 2, 'input exceeds 1 MiB')
    data = json.loads(raw, object_pairs_hook=unique_keys)
    require(isinstance(data, dict), 'expected a JSON object')
    if args.command == 'fresh':
        fresh(data, args)
    else:
        model(data)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OverflowError, RecursionError) as error:
        sys.exit(f'FAIL: {error}')
