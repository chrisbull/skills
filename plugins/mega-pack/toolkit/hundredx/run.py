"""Local build journal. Evidence is reported by the operator, not executed or certified here."""
import fcntl
import json
import os
import re
import stat
import sys


JOURNAL = '.megapack-100x.jsonl'
LIMIT = 1024 * 1024
STAGES = ('core', 'build', 'depth', 'polish', 'must-not-break', 'review', 'ship', 'finish')
USAGE = '''run.py init GOAL | status | report | log NOTE | handoff NEXT
       run.py rule ID KIND PROPERTY LEVEL CHECK PATH... | cover PATH | changed PATH
       run.py stage STAGE EVIDENCE | verify RULE fail|pass EVIDENCE | finish SUMMARY'''


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Run:
    def __init__(self):
        self.goal = self.handoff = ''
        self.index = 0
        self.checks = {}
        self.legacy = False
        self.rules = {}
        self.uncovered = set()

    @staticmethod
    def valid_path(path):
        require(path and path.isprintable() and not any(x in path for x in (':', '\\', '*', '?')) and
                all(part not in ('', '.', '..') for part in path.split('/')), 'expected an exact relative path')

    def cover(self, path, *, required=True):
        self.valid_path(path)
        keys = [name for name, rule in self.rules.items() if path in rule['paths']]
        require(keys or not required, 'NO RULE: define an observable property before editing this path')
        return keys

    def apply(self, row, *, replay=False):
        require(isinstance(row, list) and row and all(isinstance(x, str) and x.strip() and
                x.isprintable() and len(x) <= 2048 for x in row), 'invalid journal row or empty note')
        op = row[0]
        require(self.index < len(STAGES), 'run already finished')
        require(bool(self.goal) == (op != 'init'), 'expected a single initial goal')
        if op == 'init':
            require(len(row) == 2 or (len(row) == 3 and row[2] == 'v2'), USAGE)
            self.legacy = len(row) == 2
            self.goal = row[1]
        elif op in ('handoff', 'log') and len(row) == 2:
            if op == 'handoff':
                self.handoff = row[1]
        elif op == 'rule' and 7 <= len(row) <= 70:
            _, key, kind, prop, level, check, *paths = row
            # Rebind pre-0.20 check IDs without trusting their earlier evidence.
            if key in self.checks and key not in self.rules:
                self.index = min(self.index, STAGES.index('must-not-break'))
                self.handoff = ''
            require(self.index <= STAGES.index('must-not-break'), 'define properties before closing verification')
            require(re.fullmatch(r'[\w.-]{1,64}', key) and key not in self.rules, 'duplicate or invalid rule')
            require(len(set(paths)) == len(paths), 'duplicate covered path')
            for path in paths:
                self.valid_path(path)
            self.rules[key] = dict(kind=kind, property=prop, level=level, check=check, paths=paths)
            self.checks[key] = 'untested'
            self.uncovered.difference_update(paths)
        elif op == 'changed' and len(row) == 2:
            self.index = min(self.index, STAGES.index('must-not-break'))
            self.handoff = ''
            keys = self.cover(row[1], required=False)
            if not keys:
                self.uncovered.add(row[1])
            for key in keys:
                if self.checks[key] == 'pass':
                    self.checks[key] = 'stale'
        elif op == 'verify' and len(row) == 4:
            _, rule, result, note = row
            require(re.fullmatch(r'[\w.-]{1,64}', rule) and result in ('fail', 'pass'), USAGE)
            require(rule in self.rules or (replay and self.legacy and not self.rules),
                    f'{rule}: define a rule before verifying it')
            require(result == 'fail' or self.checks.get(rule) in ('fail', 'pass', 'stale'), f'{rule}: record a failing check before a pass')
            self.checks[rule] = result
        elif op == 'regression' and len(row) == 3:
            # Older journals stored a plain verify line; keep their finished runs readable.
            self.apply(['verify', row[1], 'fail', row[2]])
            self.index = min(self.index, STAGES.index('must-not-break'))
            self.handoff = ''
        elif (op == 'stage' and len(row) == 3) or (op == 'finish' and len(row) == 2):
            failed = [rule for rule, result in self.checks.items() if result != 'pass']
            if self.index >= STAGES.index('must-not-break'):
                if not (replay and self.legacy and not self.rules):
                    require(self.checks.keys() == self.rules.keys(), 'define a rule for each legacy check')
                require(not self.uncovered, 'uncovered paths: ' + ', '.join(sorted(self.uncovered)))
                require(self.checks, 'record red then green evidence before advancing')
                require(not failed, 'still failing: ' + ', '.join(failed))
            expected = STAGES[self.index]
            require((op == 'finish' and expected == 'finish') or
                    (op == 'stage' and row[1] == expected != 'finish'), f'expected {expected}')
            self.index += 1
            self.handoff = ''
        else:
            raise ValueError(USAGE)

    def status(self):
        next_stage = STAGES[self.index] if self.index < len(STAGES) else 'finished'
        return dict(goal=self.goal, next=next_stage, handoff=self.handoff, reported_checks=self.checks,
                    rules=self.rules, uncovered=sorted(self.uncovered),
                    unbound_checks=sorted(self.checks.keys() - self.rules.keys()))


def main(args):
    if not args or args[0] in ('--help', '-h'):
        print(USAGE)
        return
    run = Run()
    covering = len(args) == 2 and args[0] == 'cover'
    read_only = covering or args in (['status'], ['report'])
    flags = os.O_RDONLY if read_only else os.O_RDWR | os.O_APPEND
    if args[0] == 'init':
        require(len(args) == 2, USAGE)
        args = [*args, 'v2']
        Run().apply(args)  # Invalid input must not leave an empty journal.
        flags |= os.O_CREAT | os.O_EXCL
    fd = os.open(JOURNAL, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
    with os.fdopen(fd, 'rb' if read_only else 'r+b', buffering=0) as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid(),
                'journal must be an owned, unlinked regular file')
        fcntl.flock(fd, (fcntl.LOCK_SH if read_only else fcntl.LOCK_EX) | fcntl.LOCK_NB)
        data = stream.read(LIMIT + 1)
        require(len(data) <= LIMIT and (not data or data.endswith(b'\n')), 'large or incomplete journal')
        rows = []
        for line in data.splitlines():
            row = json.loads(line)
            run.apply(row, replay=True)
            rows.append(row)
        if read_only:
            require(run.goal, 'missing goal')
            if covering:
                print(json.dumps(dict(path=args[1], rules=run.cover(args[1]))))
                return
            if args == ['report']:
                print('Operator notes only; not independent proof.')
                for row in rows:
                    print(' | '.join(row))
        else:
            if len(args) == 4 and args[0] == 'verify' and args[2] == 'fail' and run.index > STAGES.index('must-not-break'):
                args = ['regression', args[1], args[3]]
            run.apply(args)
            record = (json.dumps(args, ensure_ascii=False) + '\n').encode('utf-8')
            require(len(data) + len(record) <= LIMIT, 'journal full')
            require(stream.write(record) == len(record), 'incomplete journal write')
            os.fsync(fd)
        print(json.dumps(run.status(), ensure_ascii=False))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, RecursionError) as error:
        sys.exit(f'Error: {error}')
