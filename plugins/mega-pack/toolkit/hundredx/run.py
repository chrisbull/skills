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
       run.py stage STAGE EVIDENCE | verify RULE fail|pass EVIDENCE | finish SUMMARY'''


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Run:
    def __init__(self):
        self.goal = self.handoff = ''
        self.index = 0
        self.checks = {}

    def apply(self, row):
        require(isinstance(row, list) and row and all(isinstance(x, str) and x.strip() and
                x.isprintable() and len(x) <= 2048 for x in row), 'invalid journal row or empty note')
        op = row[0]
        require(self.index < len(STAGES), 'run already finished')
        require(bool(self.goal) == (op != 'init'), 'expected a single initial goal')
        if op in ('init', 'handoff', 'log') and len(row) == 2:
            if op == 'init':
                self.goal = row[1]
            elif op == 'handoff':
                self.handoff = row[1]
        elif op == 'verify' and len(row) == 4:
            _, rule, result, note = row
            require(re.fullmatch(r'[\w.-]{1,64}', rule) and result in ('fail', 'pass'), USAGE)
            require(result == 'fail' or rule in self.checks, f'{rule}: record a failing check before a pass')
            self.checks[rule] = result
        elif (op == 'stage' and len(row) == 3) or (op == 'finish' and len(row) == 2):
            expected = STAGES[self.index]
            require((op == 'finish' and expected == 'finish') or
                    (op == 'stage' and row[1] == expected != 'finish'), f'expected {expected}')
            if self.index >= STAGES.index('must-not-break'):
                require(self.checks, 'record red then green evidence before advancing')
                failed = [rule for rule, result in self.checks.items() if result == 'fail']
                require(not failed, 'still failing: ' + ', '.join(failed))
            self.index += 1
            self.handoff = ''
        else:
            raise ValueError(USAGE)

    def status(self):
        next_stage = STAGES[self.index] if self.index < len(STAGES) else 'finished'
        return dict(goal=self.goal, next=next_stage, handoff=self.handoff, reported_checks=self.checks)


def main(args):
    if not args or args[0] in ('--help', '-h'):
        print(USAGE)
        return
    run = Run()
    read_only = args in (['status'], ['report'])
    flags = os.O_RDONLY if read_only else os.O_RDWR | os.O_APPEND
    if args[0] == 'init':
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
            run.apply(row)
            rows.append(row)
        if read_only:
            require(run.goal, 'missing goal')
            if args == ['report']:
                print('Operator notes only; not independent proof.')
                for row in rows:
                    print(' | '.join(row))
        else:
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
