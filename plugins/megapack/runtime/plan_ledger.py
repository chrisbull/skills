"""Prepare a task receipt or assemble reviewed ranges from JSON lines on stdin."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import runpy
import sys


select = runpy.run_path(str(Path(__file__).with_name('task_brief.py')))['select']


def require(value):
    if not value:
        raise ValueError


def receipt(raw):
    def unique(fields):
        entry = dict(fields)
        require(len(entry) == len(fields))
        return entry
    return json.loads(raw, object_pairs_hook=unique)


def check_receipt(entry, finished):
    fields = {'task', 'base', 'card_sha256'}
    if finished:
        fields.update(('head', 'check', 'tests', 'exit'))
    require(isinstance(entry, dict) and set(entry) == fields)
    require(re.fullmatch(r'[a-zA-Z0-9]+(?:\.[a-zA-Z0-9]+)*', entry['task']) and re.search('[0-9]', entry['task']))
    require(re.fullmatch('[a-f0-9]{64}', entry['card_sha256']))
    require(re.fullmatch('[a-f0-9]{40}(?:[a-f0-9]{24})?', entry['base']))
    if finished:
        require(re.fullmatch('[a-f0-9]+', entry['head']) and len(entry['base']) == len(entry['head']))
        require(entry['head'] != entry['base'] and re.fullmatch(r'[\w.-]{1,80}', entry['check']))
        require(type(entry['tests']) is int and entry['tests'] > 0)
        require(type(entry['exit']) is int and entry['exit'] == 0)


def review(data):
    seen = set()
    ranges = []
    for line in data.splitlines():
        entry = receipt(line)
        check_receipt(entry, True)
        require(entry['task'] not in seen)
        seen.add(entry['task'])
        ranges.append(dict(task=entry['task'], revisions=entry['base'] + '..' + entry['head'],
                           check=entry['check'], tests=entry['tests'], card_sha256=entry['card_sha256']))
    require(ranges)
    return dict(ranges=ranges, revisions_verified=False, results_verified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest='op', required=True)
    start = sub.add_parser('start', help='plan on stdin; emits one start receipt')
    start.add_argument('task')
    start.add_argument('base')
    finish = sub.add_parser('finish', help='start receipt on stdin; emits one successful result')
    finish.add_argument('head')
    finish.add_argument('check', help='short check label, not a command')
    finish.add_argument('status', type=int)
    finish.add_argument('tests', type=int)
    sub.add_parser('review', help='completed JSON lines on stdin; emits reviewer handoff data')
    args = parser.parse_args()
    try:
        raw = sys.stdin.buffer.read(2097153)
        require(len(raw) <= 2097152)
        data = raw.decode('utf-8-sig')
        if args.op == 'start':
            card = select(data, args.task)
            result = dict(task=args.task, base=args.base, card_sha256=hashlib.sha256(card.encode()).hexdigest())
            check_receipt(result, False)
        elif args.op == 'finish':
            result = receipt(data)
            check_receipt(result, False)
            result.update(head=args.head, check=args.check, tests=args.tests, exit=args.status)
            check_receipt(result, True)
        else:
            result = review(data)
    except (KeyError, TypeError, ValueError, RecursionError, OSError):
        parser.error('check the plan, unique tasks, full revisions and successful nonempty test result')
    print(json.dumps(result))


if __name__ == '__main__':
    main()
