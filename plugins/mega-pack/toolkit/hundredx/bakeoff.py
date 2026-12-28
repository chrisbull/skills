"""Private offline comparison controller. No launcher, model calls, or verdicts."""
from contextlib import contextmanager, ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import stat
import subprocess
import sys


MIB = 1024 * 1024
SLUG = r'[a-z0-9][a-z0-9-]{0,47}'
ID = r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}'
IDENTITY = ('host', 'model', 'effort', 'context', 'max_mode')
LEAK = re.compile(r'\b(?:skill|guidance|treatment)[\W_]*(?:on|off|enabled|disabled)\b|'
                  r'\b(?:with(?:out)? (?:the )?(?:skill|guidance)|(?:control|treatment) arm)\b', re.I)


class Invalid(Exception):
    pass


def require(ok, message='invalid bake-off record'):
    if not ok:
        raise Invalid(message)


def fields(obj, names):
    require(type(obj) is dict and obj.keys() == set(names.split()), 'missing or unexpected fields')


def matches(pattern, value):
    return isinstance(value, str) and re.fullmatch(pattern, value)


def integer(value, upper):
    return type(value) is int and 0 <= value <= upper


def text(value, size=4096):
    require(isinstance(value, str) and value.strip() and '\0' not in value and len(value.encode()) <= size,
            'expected bounded non-empty text')


def unique(items):
    obj = dict(items)
    require(len(obj) == len(items), 'duplicate JSON key')
    return obj


def read(stream, limit):
    raw = stream.read(limit + 1)
    require(len(raw) <= limit, 'input exceeds limit')
    return raw


def decode(raw):
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)


def encode(obj):
    return (json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False, separators=(',', ':')) + '\n').encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


@contextmanager
def private(name, parent=None, *, append=False):
    flags = os.O_NOFOLLOW | os.O_NONBLOCK | (os.O_RDWR | os.O_APPEND if append else os.O_RDONLY)
    fd = os.open(name, flags | (os.O_DIRECTORY if parent is None else 0), dir_fd=parent)
    try:
        info = os.fstat(fd)
        require(info.st_uid == os.getuid() and not info.st_mode & 0o077 and
                (parent is None or (stat.S_ISREG(info.st_mode) and info.st_nlink == 1)),
                'expected private owned directory or single-link regular file')
        yield fd
    finally:
        os.close(fd)


def load(root, name):
    with private(name, root) as fd, os.fdopen(fd, 'rb', closefd=False) as stream:
        return read(stream, MIB)


def create(root, name, raw):
    fd = os.open(name, os.O_CREAT | os.O_WRONLY | os.O_EXCL, 0o600, dir_fd=root)
    with os.fdopen(fd, 'wb') as out:
        out.write(raw)
        out.flush()
        os.fsync(fd)


def directory_or_absent(path, *, fresh=False):
    try:
        mode = os.lstat(path).st_mode
    except FileNotFoundError:
        return
    require(not fresh, 'replacement workspace already exists; reconcile with the host')
    require(stat.S_ISDIR(mode), 'expected a real worktree directory')


def check_pin(directory, revision):
    # No checkout, config mutation, status (clean filters), PATH lookup or supplied Git argument.
    def git(*args):
        env = dict(PATH='/usr/bin:/bin', GIT_CONFIG_NOSYSTEM='1', GIT_CONFIG_GLOBAL='/dev/null',
                   GIT_OPTIONAL_LOCKS='0', GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1',
                   GIT_ALLOW_PROTOCOL='', GIT_TERMINAL_PROMPT='0')
        return subprocess.run(['/usr/bin/git', '-c', 'core.fsmonitor=false', *args], env=env,
                              stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                              check=True, timeout=5).stdout

    directory_or_absent('.worktrees')
    actual = git('rev-parse', '--is-inside-work-tree', '--show-prefix', '--verify', 'HEAD^{commit}')
    require(actual == f'true\n\n{revision}\n'.encode(), 'run from the reviewed Git root at the pinned HEAD')
    for folder in (directory, '.worktrees'):
        git('check-ignore', '-q', '--no-index', '--', folder + '/')


def check_plan(plan, count):
    fields(plan, 'reviewed revision seed host environment tools guidance builder judge briefs controls usd_cents allow_rejudge')
    require(plan['reviewed'] is True and type(plan['allow_rejudge']) is bool, 'review the plan first')
    require(matches(r'[a-f0-9]{40}(?:[a-f0-9]{24})?', plan['revision']) and integer(plan['seed'], 2**32 - 1))
    require(matches(ID, plan['host']) and matches(ID, plan['environment']))
    tools = plan['tools']
    require(type(tools) is list and len(tools) <= 32 and all(matches(ID, t) for t in tools) and len(set(tools)) == len(tools))
    text(plan['guidance'], 16384)
    for target in (plan['builder'], plan['judge']):
        fields(target, 'model effort context max_mode')
        model = target['model']
        require(matches(r'[A-Za-z0-9][A-Za-z0-9_./:-]{0,127}', model) and
                not re.search(r'(?:^|[._/:-])(?:1m|1000k|1000000|max)(?:$|[._/:-])', model, re.I) and
                model.lower() not in ('auto', 'default', 'unknown', 'latest') and
                target['effort'] in ('low', 'medium', 'high', 'xhigh', 'max') and
                target['context'] == '300k' and target['max_mode'] is False,
                'require exact non-MAX model, effort and 300k context')
    briefs, controls = plan['briefs'], plan['controls']
    require(type(briefs) is list and count <= len(briefs) <= 20 and type(controls) is list and len(controls) == 2,
            'expected ordered eligible briefs and two known controls')
    for item in briefs:
        fields(item, 'id brief checks')
        require(matches(SLUG, item['id']))
    require(len({b['id'] for b in briefs}) == len(briefs), 'duplicate brief ID')
    for item in controls:
        fields(item, 'brief checks A B expected')
        require(all(matches('[a-f0-9]{64}', item[k]) for k in 'AB') and item['A'] != item['B'] and item['expected'] in ('A', 'B'))
    require({controls[0]['A'], controls[0]['B']} != {controls[1]['A'], controls[1]['B']}, 'repeated control')
    for item in briefs + controls:
        text(item['brief'], 16384)
        require(type(item['checks']) is list and 1 <= len(item['checks']) <= 16)
        for check in item['checks']:
            text(check, 1024)
    require(len({' '.join(b['brief'].split()) for b in briefs}) == len(briefs), 'duplicate brief text')
    rate = plan['usd_cents']
    fields(rate, 'arm judge total')
    arms, judges = 2 * count, 2 * count + 2
    require(all(integer(v, 10**9) for v in rate.values()) and
            rate['total'] == arms * rate['arm'] + judges * rate['judge'], 'check the quote in whole USD cents')
    return dict(arms=arms, judges=judges, usd_cents=rate['total'], serial_minutes=arms * 20 + judges * 30)


def freeze(directory, count):
    plan = decode(read(sys.stdin.buffer, MIB))
    check_plan(plan, count)
    check_pin(directory, plan['revision'])
    plan['briefs'] = plan['briefs'][:count]
    # The random names also randomize serial order. Neither condition nor expected control is in the job ID.
    keys = [dict(on=secrets.token_hex(12), off=secrets.token_hex(12), first_on=bool(secrets.randbits(1)),
                 judges=sorted([secrets.token_hex(12), secrets.token_hex(12)])) for _ in range(count)]
    frozen = dict(version=1, root=sha(os.getcwdb()), directory=directory, plan=plan, keys=keys,
                  controls=[secrets.token_hex(12), secrets.token_hex(12)])
    raw = encode(frozen)
    require(len(raw) <= MIB, 'frozen inputs exceed limit')
    run = Run(frozen, sha(raw), directory)
    os.mkdir(directory, 0o700)
    with private(directory) as root:
        for job, task in run.tasks.items():
            create(root, job + '.json', task)
        create(root, 'receipts.jsonl', b'')
        create(root, 'frozen.json', raw)
        os.fsync(root)
    return run.status()


class Run:
    def __init__(self, frozen, seal, directory):
        fields(frozen, 'version root directory plan keys controls')
        require(frozen['version'] == 1 and frozen['root'] == sha(os.getcwdb()) and directory == frozen['directory'])
        self.directory, self.seal, self.plan = directory, seal, frozen['plan']
        self.keys, self.controls = frozen['keys'], frozen['controls']
        count = len(self.keys)
        require(count in (3, 20) and len(self.controls) == 2)
        self.estimate = check_plan(self.plan, count)
        self.arms, self.judges, self.tasks = {}, {}, {}
        for key, brief in zip(self.keys, self.plan['briefs'], strict=True):
            fields(key, 'on off first_on judges')
            require(type(key['first_on']) is bool and len(key['judges']) == 2 and key['judges'] == sorted(key['judges']))
            self.arms[key['on']] = self.arms[key['off']] = brief
            self.tasks[key['on']] = self.task(brief, guidance=self.plan['guidance'])
            self.tasks[key['off']] = self.task(brief)
            order = [key['on'], key['off']] if key['first_on'] else [key['off'], key['on']]
            for job in key['judges']:
                self.judges[job] = dict(zip('AB', order))
                self.tasks[job] = self.task(brief, compare=['A', 'B'])
                order.reverse()
        for job, control in zip(self.controls, self.plan['controls']):
            self.judges[job] = {k: control[k] for k in 'AB'}
            self.tasks[job] = self.task(control, compare=['A', 'B'])
        self.jobs = sorted(self.arms) + sorted(self.judges)
        require(len(self.tasks) == 4 * count + 2 and all(matches('[a-f0-9]{24}', job) for job in self.jobs))
        self.results, self.sessions, self.receipts = {}, set(), set()
        self.accepted_judges = {}  # Current vote -> stop receipt, never a failed or superseded result.
        self.failed = self.quarantined = self.last_stop = 0
        self.rejudge = None
        self.outstanding = None
        self.halt = None

    @staticmethod
    def task(brief, **extra):
        return encode(dict(brief=brief['brief'], checks=brief['checks'], **extra))

    def next_job(self):
        if self.halt:
            return None
        if self.rejudge:
            return self.rejudge
        for job in self.jobs:
            if job in self.results:
                continue
            if job in self.judges and job not in self.controls:
                if any(self.results[arm] is None for arm in self.judges[job].values()):
                    continue  # A reported arm failure makes both comparisons impossible.
            return job
        return None

    def status(self):
        job = self.next_job()
        state = self.halt or ('complete' if not job else 'needs-rejudge' if self.rejudge else 'pending')
        return dict(directory=self.directory, seal=self.seal, revision=self.plan['revision'], launched=False,
                    briefs=[b['id'] for b in self.plan['briefs']], estimate=self.estimate, next=job, state=state,
                    decisive_pairs=dict(minimum=0, maximum=len(self.keys), minimum_for_ahead=6, required_briefs=20),
                    outstanding=self.outstanding, failed=self.failed, quarantined=self.quarantined)

    def request(self, job, approved):
        require(job and job == self.next_job(), 'expected the next pending job')
        require(approved is (self.rejudge == job), 'replacement judge requires separate approval')
        arm = job in self.arms
        inputs = self.judges.get(job, {})
        if not arm and job not in self.controls:
            inputs = {side: self.results[ref] for side, ref in inputs.items()}
        req = {k: self.plan[k] for k in ('host', 'environment', 'tools', 'seed', 'revision')}
        req.update(self.plan['builder' if arm else 'judge'])
        cwd = f'.worktrees/{self.directory}-{job}' + ('-replacement' if approved else '')
        req.update(job=job, role='arm' if arm else 'judge', cwd=cwd,
                   timeout_seconds=1200 if arm else 1800, inputs=inputs, task_file=f'{self.directory}/{job}.json',
                   task_sha256=sha(self.tasks[job]))
        mission = sha(encode(dict(seal=self.seal, request=req, replacement=approved)))
        return dict(launched=False, mission=mission, request=req)

    def quarantine(self, job):
        # A later discovery voids only the accepted vote, never the evidence, IDs or elapsed time.
        self.results.pop(job, None)
        self.accepted_judges.pop(job, None)
        self.quarantined += 1
        if self.halt:
            return  # Withdraw the vote without changing the terminal reason or scheduling work.
        if self.quarantined > 1 or not self.plan['allow_rejudge']:
            self.halt = 'broken-blind'
        else:
            self.rejudge = job

    def apply(self, event):
        if type(event) is dict and event.get('op') == 'request':
            fields(event, 'op job approved_rejudge mission')
            packet = self.request(event['job'], event['approved_rejudge'])
            require(self.outstanding is None and event['mission'] == packet['mission'], 'invalid issued mission')
            self.outstanding = dict(job=event['job'], mission=packet['mission'])
            return
        if type(event) is dict and event.get('op') == 'invalidate':
            fields(event, 'op job receipt reason')
            require(self.outstanding is None, 'reconcile the issued mission with its actual stop receipt before invalidating')
            text(event['reason'], 2048)
            job = event['job']
            require(job in self.accepted_judges and self.accepted_judges[job] == event['receipt'],
                    'expected a currently accepted judge job and its exact stop receipt')
            self.quarantine(job)
            return
        fields(event, 'job approved_rejudge envelope')
        job, row = event['job'], event['envelope']
        expected = self.request(job, event['approved_rejudge'])
        fields(row, 'mission actual session receipt started stopped result submission')
        require(row['mission'] == expected['mission'] and self.outstanding == dict(job=job, mission=row['mission']),
                'expected the exact issued mission')
        self.accept_receipt(job, row, expected['request'])
        self.outstanding = None

    def accept_receipt(self, job, row, req):
        actual = row['actual']
        require(matches(ID, row['session']) and row['session'] not in self.sessions and
                matches(ID, row['receipt']) and row['receipt'] not in self.receipts, 'expected fresh session and receipt')
        start, stop = row['started'], row['stopped']
        require(integer(start, 253402300799) and integer(stop, 253402300799) and self.last_stop <= start < stop,
                'expected serial start and stop times')
        if type(actual) is not dict or any(k not in actual or encode(actual[k]) != encode(req[k]) for k in IDENTITY):
            self.halt = 'identity-mismatch'
            return
        require(encode(actual) == encode(req), 'actual host mission differs from request')
        outcome, submission = row['result'], row['submission']
        require(outcome in ('ok', 'failed', 'timeout', 'missing-output'))
        require(stop - start <= req['timeout_seconds'] or outcome == 'timeout', 'job exceeded deadline')
        self.sessions.add(row['session'])
        self.receipts.add(row['receipt'])
        self.last_stop = stop
        if outcome != 'ok':
            require(submission is None, 'failure must not supply an output')
            self.failed += 1
            self.results[job] = None if job in self.arms else 'failed'
        elif job in self.arms:
            fields(submission, 'sha256')
            require(matches('[a-f0-9]{64}', submission['sha256']), 'expected reviewed artifact digest')
            self.results[job] = submission['sha256']
        else:
            fields(submission, 'vote why blind')
            text(submission['why'])
            require(submission['vote'] in ('A', 'B', 'tie') and type(submission['blind']) is bool)
            if not submission['blind'] or LEAK.search(submission['why']):
                self.quarantine(job)
                return
            self.results[job] = submission['vote']
            self.accepted_judges[job] = row['receipt']
        self.rejudge = None

    def ballots(self):
        require(self.status()['state'] == 'complete', 'cannot export incomplete or compromised evidence')
        controls = [self.results[job] == c['expected'] for job, c in zip(self.controls, self.plan['controls'])]
        pairs = []
        for key, brief in zip(self.keys, self.plan['briefs']):
            failed = self.results[key['on']] is None or self.results[key['off']] is None
            votes = ['failed', 'failed'] if failed else [self.results[j] for j in key['judges']]
            pairs.append(dict(brief=brief['id'], first_on=key['first_on'], votes=votes))
        return dict(model=self.plan['builder']['model'], controls=controls, pairs=pairs)


def start_approved(directory, seal, job, *, approved_mission, approved_usd_cents, start,
                   approved_rejudge=False):
    """Host API only. Issue exactly one reviewed job to the operator's trusted start function.

    The host supplies approval independently of the request and enforces isolation,
    price and mission idempotency. No command strings or adapter discovery. Even if
    start raises, never try again: recover the issued mission from the actual host.
    """
    require(callable(start), 'supply the approved host function')
    require(matches('[a-f0-9]{64}', approved_mission) and type(approved_usd_cents) is int,
            'supply explicit mission and price')
    require(matches('[a-f0-9]{24}', job) and type(approved_rejudge) is bool)
    # Reject an incompatible call shape before journaling; never retry a failed start.
    import inspect
    try:
        # Both the entry point and its advertised interface must accept the call.
        for follow in (False, True):
            signature = inspect.signature(start, follow_wrapped=follow)
            signature.bind(approved_mission, {}, b'', usd_cents=approved_usd_cents)
    except (TypeError, ValueError):
        raise Invalid('expected start(mission, request, task_bytes, *, usd_cents)') from None
    require(not any(check(fn) for fn in (start, start.__call__) for check in
                    (inspect.iscoroutinefunction, inspect.isgeneratorfunction, inspect.isasyncgenfunction)),
            'expected synchronous host acknowledgement')
    packet, task = operate('issue', directory, seal, job, approved_rejudge,
                           authorization=(approved_mission, approved_usd_cents))
    # No host code runs under the journal lock. Only the reviewed task leaves the controller.
    return start(packet['mission'], packet['request'], task, usd_cents=approved_usd_cents)


def operate(action, directory, seal, job=None, approved=False, receipt=None, *, authorization=None):
    require(matches(SLUG, directory), 'expected a simple local directory name')
    require(matches('[a-f0-9]{64}', seal), 'supply the original seal')
    event = None
    if action == 'submit':
        event = dict(job=job, approved_rejudge=approved, envelope=decode(read(sys.stdin.buffer, 16384)))
    elif action == 'invalidate':
        reason = decode(read(sys.stdin.buffer, 4096))
        fields(reason, 'reason')
        event = dict(op='invalidate', job=job, receipt=receipt, reason=reason['reason'])
    with private(directory) as root, private('receipts.jsonl', root, append=True) as fd, ExitStack() as stack:
        fcntl.flock(fd, fcntl.LOCK_EX)
        raw = load(root, 'frozen.json')
        require(sha(raw) == seal, 'changed freeze or wrong seal')
        run = Run(decode(raw), seal, directory)
        for name, task in run.tasks.items():
            require(load(root, name + '.json') == task, 'changed mission file')
        with os.fdopen(fd, 'rb', closefd=False) as stream:
            history = read(stream, 4 * MIB)
        require(not history or history.endswith(b'\n'), 'interrupted receipt; reconcile with the host')
        for line in history.splitlines():
            run.apply(decode(line))
        if action in ('request', 'preview', 'issue'):
            check_pin(directory, run.plan['revision'])
            packet = run.request(job, approved)
            directory_or_absent(packet['request']['cwd'], fresh=approved and run.outstanding is None)
            if action != 'request':
                require(run.outstanding is None, 'mission already issued; reconcile with host')
                price = run.plan['usd_cents'][packet['request']['role']]
                if action == 'preview':
                    return dict(packet, usd_cents=price, issued=False)
                require((packet['mission'], price) == authorization, 'mission or cost not approved')
            # Issue once under the receipt lock. A reread is not a new reservation or permission to launch.
            if run.outstanding is None:
                path = Path(__file__).resolve().with_name('run.py')
                require(path.is_file() and not path.is_symlink(), 'missing local run helper')
                journal = runpy.run_path(str(path))
                stack.enter_context(journal['directory_lock']())  # Through fsync, never the host callback.
                require(not journal['solo_mode'](), 'no comparison dispatch in solo mode')
                event = dict(op='request', job=job, approved_rejudge=approved, mission=packet['mission'])
        if action == 'ballots':
            return run.ballots()
        if event:
            run.apply(event)
            line = encode(event)
            require(len(history) + len(line) <= 4 * MIB and os.write(fd, line) == len(line), 'cannot append receipt')
            os.fsync(fd)
            if action == 'submit' and run.halt == 'identity-mismatch':
                print('bakeoff: actual host/model/effort/window missing or substituted; stopped', file=sys.stderr)
                sys.exit(3)
        if action == 'issue':
            return packet, run.tasks[job]
        return packet if action == 'request' else run.status()


def main(args):
    if args[:2] == ['init', '--first']:
        args.insert(1, 'bakeoff')
    require(len(args) >= 2 and matches(SLUG, args[1]), 'expected a simple local directory name')
    match args:
        case ['init', directory, '--first', '3' | '20' as count, '--pin']:
            return freeze(directory, int(count))
        case ['status' | 'ballots' as action, directory, seal]:
            return operate(action, directory, seal)
        case ['invalidate', directory, seal, job, '--receipt', receipt]:
            return operate('invalidate', directory, seal, job, receipt=receipt)
        case ['preview' | 'request' | 'submit' as action, directory, seal, job, *flags] if flags in ([], ['--approved-rejudge']):
            return operate(action, directory, seal, job, bool(flags))
        case _:
            raise Invalid('unsupported form; see COMPAT.md')


if __name__ == '__main__':
    try:
        print(json.dumps(main(sys.argv[1:])))
    except Invalid as exc:
        print(f'bakeoff: {exc}', file=sys.stderr)
        sys.exit(2)
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, RecursionError):
        print('bakeoff: check input, Git root, ignored folders and private records before retrying', file=sys.stderr)
        sys.exit(2)
