"""Guide one manual setup/reproduction pass. Do not collect free-form input."""
import argparse
import json
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('mode', choices=('setup', 'repro'))
    parser.add_argument('steps', nargs='+', help='one quoted, non-sensitive instruction per step')
    args = parser.parse_args()
    if any(not step.strip() or not step.isprintable() for step in args.steps):
        parser.error('use nonempty, printable steps')
    states = ('done', 'ready', 'blocked') if args.mode == 'setup' else ('pass', 'fail', 'blocked')
    outcomes = []
    for index, step in enumerate(args.steps, 1):
        print(f'[{index}/{len(args.steps)}] {step} ({"/".join(states)})', file=sys.stderr, flush=True)
        line = sys.stdin.readline(33)
        if len(line) > 32:
            parser.error('answer too long; use one listed answer per line')
        answer = line.strip().lower()
        if answer not in states:
            parser.error('expected one of the listed answers, not a value or explanation')
        outcomes.append(answer)
        if answer in ('fail', 'blocked'):
            break
    print(json.dumps(dict(mode=args.mode, outcomes=outcomes, planned=len(args.steps))))
    return int(outcomes[-1] in ('fail', 'blocked'))


if __name__ == '__main__':
    sys.exit(main())
