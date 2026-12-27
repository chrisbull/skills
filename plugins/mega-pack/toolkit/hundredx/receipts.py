"""Private, append-only decision and proof receipts. Never execute a recorded check."""
import fcntl
import json
import os
import re
import stat
import sys
import time


FILE = '.megapack-100x-receipts.jsonl'
LIMIT = 1 << 20
NOTICE = 'Operator-supplied evidence; not authenticated, independently checked or a release verdict.'
USAGE = '''receipts.py decision STAGE CHOICE ALTERNATE RATIONALE CHANGE EVIDENCE RESULT
                      [--screens PASS BROKEN_BEFORE WEAK_BEFORE BROKEN_AFTER WEAK_AFTER]
receipts.py proof start fix|feature TARGET GOAL EXPECTED
receipts.py proof before TARGET fail REVISION OBSERVED
receipts.py proof after TARGET fail|pass REVISION OBSERVED
receipts.py proof pair < local-checks-proof.json
receipts.py proof before|after TARGET REVISION OBSERVED --expect EXPECTED
receipts.py proof done REVIEW NOT_CHECKED | proof drop REASON
receipts.py status | report'''
STAGES = 'start frame core pivot build depth polish round must-not-break review ship ops resume cut done'.split()
FIELDS = {
    'decision': 'stage choice alternate rationale change evidence result',
    'start': 'mode target goal expected',
    'before': 'target outcome revision observed',
    'after': 'target outcome revision observed',
    'pair': 'report',
    'done': 'review not_checked',
    'drop': 'reason',
}
SCREENS = 'pass broken_before weak_before broken_after weak_after'.split()
ID = re.compile(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}')
# A backstop, not a substitute for reviewing every field before recording it.
SENSITIVE = re.compile(r'\.env\b|://[^/\s]*@|\bBearer\s+|BEGIN [A-Z ]*PRIVATE KEY|'
                       r'(?:password|passwd|secret|token|api[_-]?key|authorization|cookie)[\"\']?\s*[:=]|'
                       r'(?:gh[pousr]_|github_pat_|sk-|AKIA|xox[baprs]-)[A-Za-z0-9_\-]{12,}', re.I)


class Invalid(Exception):
    pass


def require(ok, message='invalid receipt; check the fields and order'):
    if not ok:
        raise Invalid(message)


def unique(pairs):
    require(len(pairs) == len(dict(pairs)), 'duplicate JSON field')
    return dict(pairs)


def command(args):
    screens = {}
    match args:
        case ['decision', *values]:
            op = 'decision'
            count = len(FIELDS[op].split())
            if len(values) > count:
                require(values[count] == '--screens' and len(values) == count + 1 + len(SCREENS), USAGE)
                counts = values[count + 1:]
                require(all(re.fullmatch(r'0|[1-9][0-9]{0,5}', v) for v in counts), 'invalid screen counts')
                screens = {'screens': dict(zip(SCREENS, map(int, counts)))}
                values = values[:count]
        case ['proof', 'before' | 'after' as op, target, revision, observed, '--expect', expected]:
            return dict(at=int(time.time()), op=op, target=target, revision=revision,
                        observed=observed, expected=expected, outcome='pass' if observed == expected else 'fail')
        case ['proof', 'pair']:
            op = 'pair'
            raw = sys.stdin.buffer.read(65537)
            require(len(raw) <= 65536, 'pair exceeds 64 KiB')
            values = [json.loads(raw.decode('utf-8'), object_pairs_hook=unique)]
        case ['proof', op, *values] if op in FIELDS and op not in ('decision', 'pair'):
            pass
        case _:
            raise Invalid(USAGE)
    keys = FIELDS[op].split()
    require(len(keys) == len(values), USAGE)
    return dict(at=int(time.time()), op=op, **dict(zip(keys, values)), **screens)


def check_pair(report, target):
    """Validate only what the supplied local_checks.py proof output can express."""
    require(isinstance(report, dict) and report.keys() == {
        'target', 'tests', 'blocking', 'before_failed', 'after_failed', 'before_sha256', 'after_sha256'
    }, 'expected a local_checks.py proof report')
    tests, failed = report['tests'], report['after_failed']
    require(type(tests) is int and 2 <= tests <= 256 and report['target'] == target, 'wrong target or test count')
    require(report['before_failed'] == [target], 'before must fail only the named target; no attempt recorded')
    require(isinstance(failed, list) and len(failed) <= tests
            and all(isinstance(x, str) and ID.fullmatch(x) and not SENSITIVE.search(x) for x in failed)
            and failed == sorted(set(failed)) and len(set(failed) | {target}) <= tests
            and report['blocking'] is bool(failed), 'inconsistent failure list or blocking flag')
    for name in ('before_sha256', 'after_sha256'):
        require(isinstance(report[name], str) and re.fullmatch(r'[0-9a-f]{64}', report[name]), 'invalid fixture digest')
    require(report['before_sha256'] != report['after_sha256'], 'identical fixtures')


class Receipts:
    def __init__(self):
        self.decisions = set()
        self.polish = self.passes = self.open_rows = 0
        self.closed = False
        self.proof = dict(status='not-started', failed_attempts=0)
        self.revisions = set()
        self.failed_observations = set()
        self.baseline = None
        self.expected = None
        self.exact = False

    def apply(self, row):
        require(isinstance(row, dict) and type(row.get('at')) is int and 0 < row['at'] < 2**63)
        op = row.get('op')
        require(isinstance(op, str) and op in FIELDS)
        keys = FIELDS[op].split()
        if op in ('before', 'after') and 'expected' in row:
            keys.append('expected')
        require(row.keys() == {'op', 'at', *keys} | ({'screens'} if op == 'decision' and 'screens' in row else set()))
        if op != 'pair':
            for key in keys:
                text = row[key]
                if key == 'observed' and 'expected' in row:
                    require(isinstance(text, str) and len(text) <= 512 and text.isprintable()
                            and not SENSITIVE.search(text), 'expected one reviewed, non-sensitive literal line')
                    continue
                require(isinstance(text, str) and 0 < len(text) <= 512 and text == text.strip()
                        and text.isprintable() and not SENSITIVE.search(text),
                        'use reviewed, non-sensitive, printable fields of 1–512 characters without padding')
        if op == 'decision':
            self.decision(row)
        else:
            self.observe(row)

    def decision(self, row):
        stage, result = row['stage'], row['result']
        require(not self.closed and stage in STAGES, 'unknown stage or decision log closed')
        require(row['choice'].casefold() != row['alternate'].casefold(), 'provide a different alternative')
        require(re.fullmatch(r'(measured|inferred|guess)\. \S.*', row['evidence']),
                'start evidence with measured., inferred. or guess. and give the basis')
        require(re.fullmatch(r'keep|revert|open|done|-?[0-9]{1,12}(?:\.[0-9]{1,12})?', result), 'invalid result')
        require(stage != 'done' or result == 'done', 'a closing row requires result done')
        signature = tuple(row[key].casefold() for key in FIELDS['decision'].split())
        if 'screens' in row:
            s = row['screens']
            require(stage == 'polish' and row['evidence'].startswith('measured. ')
                    and isinstance(s, dict) and s.keys() == set(SCREENS)
                    and all(type(v) is int and 0 <= v <= 999999 for v in s.values())
                    and s['pass'] == self.passes + 1, 'use measured counts for the next screen pass')
            signature += tuple(s[k] for k in SCREENS)
            if s['broken_after'] == 0 and result in ('keep', 'done'):
                self.passes += 1
        require(signature not in self.decisions, 'duplicate decision')
        self.decisions.add(signature)
        self.polish += stage == 'polish'
        self.open_rows += result == 'open'
        self.closed = stage == 'done'

    def observe(self, row):
        op, proof = row['op'], self.proof
        status = proof['status']
        if op == 'start':
            require(status == 'not-started', 'one proof per directory; cannot replace a proof')
            require(row['mode'] in ('fix', 'feature') and ID.fullmatch(row['target']), 'invalid mode or target')
            self.expected = row['expected']
            proof.update(status='need-before', mode=row['mode'], target=row['target'])
            return
        require(status not in ('not-started', 'dropped', 'reported-done'), 'proof not started or already closed')
        if op == 'drop':
            proof['status'] = 'dropped'
            return
        require(status != 'stop-and-drop', 'three failed attempts: stop, reconsider the cause and drop with a reason')
        if op == 'done':
            require(status == 'reported-pass', 'need a passing after observation, review and unchecked areas')
            proof['status'] = 'reported-done'
            return
        if op == 'pair':
            report = row['report']
            check_pair(report, proof['target'])
            baseline = (report['before_sha256'], report['tests'])
            require(status == 'need-before' or self.baseline == baseline, 'cannot switch baselines, tests or input modes')
            self.baseline = baseline
            revision, failed = report['after_sha256'], report['blocking']
        else:
            require(self.baseline is None and row['target'] == proof['target'], 'use the same input mode and target')
            revision, outcome = row['revision'], row['outcome']
            require(ID.fullmatch(revision) and outcome in ('fail', 'pass'), 'invalid revision or outcome')
            if op == 'before':
                self.exact = 'expected' in row
            require(self.exact == ('expected' in row), 'cannot switch output checks')
            if self.exact:
                require(row['expected'] == self.expected, 'expected output differs from the proof start')
                require((outcome == 'pass') == (row['observed'] == self.expected), 'incorrect output comparison')
            if outcome == 'fail':
                self.failed_observations.add(row['observed'])
            else:
                require(row['observed'] not in self.failed_observations, 'a failure observation is not passing evidence')
            if op == 'before':
                require(status == 'need-before' and outcome == 'fail', 'record the actual target failure first, once')
                self.revisions.add(revision)
                proof['status'] = 'need-after'
                return
            require(status != 'need-before', 'record the original failure first')
            failed = outcome == 'fail'
        require(revision not in self.revisions, 'use a distinct revision or fixture for each attempt')
        self.revisions.add(revision)
        proof['failed_attempts'] += failed
        proof['status'] = 'failed' if failed else 'reported-pass'
        if proof['failed_attempts'] == 3:
            proof['status'] = 'stop-and-drop'

    def status(self):
        return dict(notice=NOTICE, decision_rows=len(self.decisions), polish_rows=self.polish,
                    reported_screen_passes=self.passes, open_rows=self.open_rows,
                    decisions_closed=self.closed, proof=self.proof)


def check_file(info):
    require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and info.st_uid == os.getuid()
            and stat.S_IMODE(info.st_mode) == 0o600, 'expected an owned private regular file without links')


def journal(write, create=False):
    flags = os.O_RDWR | os.O_APPEND if write else os.O_RDONLY
    if create:
        flags |= os.O_CREAT | os.O_EXCL
    else:
        check_file(os.lstat(FILE))  # Reject devices before opening; also check the actual descriptor.
    fd = os.open(FILE, flags | os.O_NONBLOCK | os.O_NOFOLLOW, 0o600)
    try:
        check_file(os.fstat(fd))
        fcntl.flock(fd, (fcntl.LOCK_EX if write else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        return os.fdopen(fd, 'r+b' if write else 'rb', buffering=0)
    except BaseException:
        os.close(fd)
        raise


def main(args):
    if not args or args in (['-h'], ['--help']):
        print(USAGE)
        return 0
    row = None if args in (['status'], ['report']) else command(args)
    state, events, raw = Receipts(), [], b''
    try:
        stream = journal(row is not None)
    except FileNotFoundError:
        stream = None
    try:
        if stream is not None:
            raw = stream.read(LIMIT + 1)
            require(len(raw) <= LIMIT and raw.endswith(b'\n'), 'empty, incomplete or oversized receipt file')
            for line in raw[:-1].split(b'\n'):
                saved = json.loads(line.decode('utf-8'), object_pairs_hook=unique)
                state.apply(saved)
                events.append(saved)
        if row is not None:
            state.apply(row)
            data = (json.dumps(row, ensure_ascii=False) + '\n').encode('utf-8')
            require(len(raw) + len(data) <= LIMIT, 'receipt file full')
            if stream is None:  # Invalid first commands never create a file; races cannot overwrite one.
                stream = journal(True, create=True)
            info = os.fstat(stream.fileno())
            check_file(info)
            require(info.st_size == len(raw) and os.path.samestat(info, os.lstat(FILE)), 'receipt file changed')
            require(stream.write(data) == len(data), 'incomplete write; inspect the private file before retrying')
            os.fsync(stream.fileno())
    finally:
        if stream is not None:
            stream.close()
    response = state.status()
    if args == ['report']:
        response['events'] = events
    print(json.dumps(response))
    return int(row is not None and row['op'] in ('after', 'pair') and state.proof['status'] != 'reported-pass')


if __name__ == '__main__':
    try:
        sys.exit(main(sys.argv[1:]))
    except Invalid as error:
        print(f'receipts: {error}', file=sys.stderr)
        sys.exit(2)
    except (OSError, ValueError, RecursionError):
        print('receipts: check private file, lock, JSON and input format; inspect status before retrying', file=sys.stderr)
        sys.exit(2)
