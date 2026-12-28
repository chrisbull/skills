"""Local overnight queue. Only the host can dispatch work and attest to outcomes."""
import argparse
from contextlib import contextmanager, ExitStack
from datetime import datetime, timezone
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import runpy
import secrets
import stat
import sys
import time


ROOT = '.megapack-night'
STATE = 'state.json'
MAX_BRIEF, MAX_NOTE, MAX_STATE = 16384, 2048, 16 * 1024 * 1024
REASONS = {'tests-failed', 'timeout', 'incomplete', 'child-lost', 'needs-owner', 'refused'}


class Invalid(Exception):
    pass


def require(ok, message='invalid local record'):
    if not ok:
        raise Invalid(message)


def unique(pairs):
    result = dict(pairs)
    require(len(result) == len(pairs), 'duplicate JSON key')
    return result


def read(stream, limit):
    data = stream.read(limit + 1)
    require(len(data) <= limit, 'input or state exceeds limit')
    return data.decode('utf-8')


def text(value, limit):
    require(isinstance(value, str) and value.strip() and '\0' not in value
            and len(value.encode('utf-8')) <= limit, 'expected bounded non-empty text')


@contextmanager
def private(path, parent=None, directory=False):
    flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
    fd = os.open(path, flags | (os.O_DIRECTORY if directory else 0), dir_fd=parent)
    try:
        info = os.fstat(fd)
        require(info.st_uid == os.getuid() and not info.st_mode & 0o077 and
                (directory or (stat.S_ISREG(info.st_mode) and info.st_nlink == 1)),
                'expected private owned directory or unlinked regular file')
        yield fd
    finally:
        os.close(fd)


def load(parent, name, limit):
    with private(name, parent) as fd, os.fdopen(fd, 'rb', closefd=False) as stream:
        return read(stream, limit)


def create(parent, name, data, replace=None):
    fd = os.open(name, os.O_WRONLY | os.O_EXCL | os.O_CREAT, 0o600, dir_fd=parent)
    try:
        with os.fdopen(fd, 'wb') as stream:
            stream.write(data)
            stream.flush()
            os.fsync(fd)
        if replace:
            os.replace(name, replace, src_dir_fd=parent, dst_dir_fd=parent)
    except BaseException:
        os.unlink(name, dir_fd=parent)
        raise
    os.fsync(parent)


def save(root, events):
    data = json.dumps(events, ensure_ascii=False).encode('utf-8')
    require(len(data) <= MAX_STATE, 'local record full')
    create(root, '.pending-' + secrets.token_hex(16), data, replace=STATE)


def digest(value):
    return hashlib.sha256(value.encode('utf-8')).hexdigest()


def timestamp(value):
    # Finite Unix seconds through year 9999. JSON booleans are not timestamps.
    require(type(value) in (int, float) and 0 <= value < 253402300800, 'invalid timestamp')
    return value


@contextmanager
def child_dispatch():
    path = Path(__file__).resolve().with_name('run.py')
    require(path.is_file() and not path.is_symlink(), 'missing local run helper')
    run = runpy.run_path(str(path))
    with run['directory_lock']():
        require(not run['solo_mode'](), 'no child dispatch in solo mode')
        yield


def initial(args):
    deadline = datetime.fromisoformat(args.until.replace('Z', '+00:00'))
    require(deadline.tzinfo, 'expected deadline with UTC offset')
    rows = json.loads(read(sys.stdin.buffer, 256 * 1024), object_pairs_hook=unique)
    require(isinstance(rows, list) and 1 <= len(rows) <= 32, 'expected 1 to 32 reviewed briefs')
    briefs = {}
    for row in rows:
        require(isinstance(row, dict) and row.keys() == {'slug', 'brief'}, 'expected slug and brief only')
        text(row['brief'], MAX_BRIEF)
        require(row['slug'] not in briefs, 'duplicate slug')
        briefs[row['slug']] = row['brief']
    header = dict(at=time.time(), until=deadline.timestamp(), parallel=args.parallel,
                  briefs={slug: digest(brief) for slug, brief in briefs.items()})
    queue = Queue(header)
    with child_dispatch():  # Read operator input before taking the run lock.
        os.mkdir(ROOT, 0o700)  # Exclusive: never adopt or reset an existing run.
        with private(ROOT, directory=True) as root:
            for slug, brief in briefs.items():
                os.mkdir(slug, 0o700, dir_fd=root)
                with private(slug, root, directory=True) as folder:
                    create(folder, 'brief.txt', brief.encode('utf-8'))
            save(root, [header])
    return queue.report(queue.at)


class Queue:
    def __init__(self, header):
        self.at, self.until = timestamp(header['at']), timestamp(header['until'])
        require(self.at < self.until, 'expected deadline after initialisation')
        self.parallel, self.briefs = header['parallel'], header['briefs']
        require(type(self.parallel) is int and 1 <= self.parallel <= 32, 'parallel must be 1 to 32')
        require(isinstance(self.briefs, dict) and 1 <= len(self.briefs) <= 32)
        self.deadline = datetime.fromtimestamp(self.until, timezone.utc).isoformat()
        self.ended = None
        self.works, self.children = set(), set()
        self.reservations = {}  # Pre-reservation state, reconstructed on replay.
        self.jobs = {}
        for slug in self.briefs:
            require(re.fullmatch('[a-z0-9][a-z0-9-]{0,47}', slug), 'invalid brief slug')
            self.jobs[slug] = dict(slug=slug, folder=f'{ROOT}/{slug}', state='waiting', attempt=0)

    def closed(self, now):
        if self.ended is not None:
            return 'ended' if self.ended < self.until else 'deadline'
        return 'deadline' if now >= self.until else None

    def expired(self, job, now):
        return job['state'] == 'reserved' and job['mode'] == 'start' and now >= self.until - 3600

    def pick(self, now):
        jobs = self.jobs.values()
        active = sum(j['state'] in ('running', 'reserved') and not self.expired(j, now) for j in jobs)
        if active >= self.parallel:
            return None, 'capacity'
        for state in ('resume', 'retry', 'waiting'):
            for job in jobs:
                if job['state'] == state:
                    if state == 'waiting' and now >= self.until - 3600:
                        return None, 'final_hour'
                    return job, None
        return None, 'no_pending_work'

    def apply(self, event, index):
        # Replay and live commands follow exactly the same transition checks.
        op, now = event['op'], timestamp(event['at'])
        require(self.ended is None and now >= self.at, 'closed night or out-of-order event')
        entering_final_hour = self.at < self.until - 3600 <= now < self.until
        require((op == 'cutoff') == entering_final_hour, 'missing or misplaced final-hour marker')
        self.at = now
        if op == 'cutoff':
            return
        if op == 'end':
            self.ended = now
            return self.report(now)
        require(now < self.until, 'night closed')
        if op == 'next':
            job, reason = self.pick(now)
            if job is None:
                return dict(work=None, reason=reason)
            work = event['work']
            require(re.fullmatch('[0-9a-f]{32}', work) and work not in self.works)
            require(len(self.works) < 1024, 'reservation limit reached')
            self.works.add(work)
            self.reservations[work] = job.copy()
            mode = 'start' if job['state'] == 'waiting' else job['state']
            job.update(state='reserved', work=work, mode=mode, child=None, started_at=None,
                       claimed_at=None, start_reported_at=None, attempt=job['attempt'] + (mode != 'resume'))
            return dict(job, until=self.deadline)
        job = next((j for j in self.jobs.values() if j.get('work') == event['work']), None)
        require(job is not None, 'unknown or stale work')
        if op == 'release':
            require(job['state'] == 'reserved' and event['unstarted'] is True,
                    'only a confirmed unclaimed reservation may be released')
            previous = self.reservations.pop(event['work'])
            job.clear()
            job.update(previous)
            return dict(job)
        child = event['child']
        if op == 'claim':
            require(job['state'] == 'reserved' and not self.expired(job, now), 'no eligible reservation')
            require(re.fullmatch('[A-Za-z0-9][A-Za-z0-9._:-]{0,95}', child)
                    and child not in self.children, 'expected a fresh child ID')
            self.children.add(child)
            del self.reservations[event['work']]
            # Keep started_at for older readers: it has always been the claim time.
            job.update(state='running', child=child, started_at=now, claimed_at=now)
        else:
            require(op in ('started', 'receipt') and job['state'] == 'running' and child == job['child'],
                    'expected matching running work and child')
            if op == 'started':
                require(job['start_reported_at'] is None, 'start already reported')
                job['start_reported_at'] = now
                return dict(job)
            outcome, note = event['outcome'], event['note']
            text(note, MAX_NOTE)
            require(outcome in ('done', 'handoff', 'failed'))
            job['last_receipt'] = index  # Private note stays in the local event list.
            job.pop('reason', None)
            if outcome == 'failed':
                reason = note.splitlines()[0]
                job['reason'] = reason if reason in REASONS else 'other'
                job['state'] = 'retry' if job['attempt'] == 1 else 'blocked'
            else:
                job['state'] = 'resume' if outcome == 'handoff' else 'done'
        return dict(job)

    def report(self, now):
        closed = self.closed(now)
        jobs = []
        for job in self.jobs.values():
            row = job.copy()
            if self.expired(job, now) or (closed and job['state'] not in ('done', 'blocked')):
                fresh = job['state'] == 'waiting' or (job['state'] == 'reserved' and job['mode'] == 'start')
                row.update(last_state=job['state'], state='not_started' if fresh else 'unfinished')
                if job['state'] == 'reserved' and job['mode'] != 'resume':
                    row['attempt'] -= 1  # A reservation alone is not an attempt.
            jobs.append(row)
        return dict(until=self.deadline, parallel=self.parallel, closed=closed, jobs=jobs,
                    all_done=all(j['state'] == 'done' for j in jobs))


def dispatch(args):
    if args.op == 'init':
        return initial(args)
    event = vars(args).copy()
    if args.op == 'receipt':
        event['note'] = read(sys.stdin.buffer, MAX_NOTE)
    if args.op == 'next':
        event['work'] = secrets.token_hex(16)
    with private(ROOT, directory=True) as root, ExitStack() as stack:
        # The directory, unlike state.json, is stable across atomic replacements.
        # A reminder must not hang behind another operator. Normal queue calls serialize.
        fcntl.flock(root, fcntl.LOCK_EX | (fcntl.LOCK_NB if args.op == '_window' else 0))
        if args.op in ('next', 'claim'):
            stack.enter_context(child_dispatch())
        events = json.loads(load(root, STATE, MAX_STATE), object_pairs_hook=unique)
        require(isinstance(events, list) and events)
        queue = Queue(events[0])
        for index, past in enumerate(events[1:], 1):
            applied = queue.apply(past, index)
            if past['op'] not in ('cutoff', 'end'):
                require(applied['slug'] == past['slug'], 'inconsistent brief assignment')
        now = max(queue.at, timestamp(time.time()))
        # Observe each boundary once, even on status, no work or a refused claim.
        # Otherwise a clock rollback can resurrect an expired slot after restart.
        if queue.ended is None and (now >= queue.until or queue.at < queue.until - 3600 <= now):
            marker = dict(op='end' if now >= queue.until else 'cutoff', at=now)
            queue.apply(marker, len(events))
            events.append(marker)
            save(root, events)
        if args.op == '_window':
            require(not queue.closed(now) and time.time() >= queue.at, 'night closed or clock moved back')
            return dict(identity=digest(json.dumps(events[0], sort_keys=True)), until=queue.until)
        if args.op == 'history':
            require(args.slug in queue.jobs, 'unknown brief')
            history = []
            for index, item in enumerate(events[1:], 1):
                if item['op'] in ('cutoff', 'end') or item['slug'] != args.slug:
                    continue
                entry = dict(index=index, op=item['op'], at=item['at'], work=item['work'])
                if item['op'] in ('claim', 'started', 'receipt'):
                    entry['child'] = item['child']
                if item['op'] == 'receipt':
                    entry['outcome'] = item['outcome']
                history.append(entry)
            return dict(slug=args.slug, history=history)
        if args.op in ('status', 'report') or (args.op == 'end' and queue.ended is not None):
            return queue.report(now)
        if args.op == 'next' and queue.ended is not None:
            return dict(work=None, reason=queue.closed(now))
        event['at'] = now
        result = queue.apply(event, len(events))
        if args.op == 'next' and not result['work']:
            return result
        if args.op != 'end':
            event['slug'] = result['slug']
        if args.op in ('next', 'claim'):
            with private(event['slug'], root, directory=True) as folder:
                require(digest(load(folder, 'brief.txt', MAX_BRIEF)) == queue.briefs[event['slug']],
                        'reviewed brief changed')
        save(root, events + [event])
        return result


def reminder_window():
    """Share the actual queue identity and end with the adjacent controller only."""
    try:
        return dispatch(argparse.Namespace(op='_window'))
    except (Invalid, OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        raise ValueError('unavailable night window') from None


class Parser(argparse.ArgumentParser):
    def error(self, message):
        raise Invalid('invalid arguments; see --help')  # Never reflect caller data.


def main():
    parser = Parser(description=__doc__)
    commands = parser.add_subparsers(dest='op', required=True)
    init = commands.add_parser('init', allow_abbrev=False, help='read reviewed JSON briefs on stdin')
    init.add_argument('--reviewed', required=True, action='store_true')
    init.add_argument('--until', required=True, help='ISO 8601 time with explicit UTC offset')
    init.add_argument('--parallel', type=int, default=2)
    for op in ('next', 'status', 'report', 'end'):
        commands.add_parser(op)
    commands.add_parser('history').add_argument('slug')
    release = commands.add_parser('release', allow_abbrev=False)
    release.add_argument('work')
    release.add_argument('--unstarted', action='store_true', required=True)
    for op in ('claim', 'started', 'receipt'):
        child = commands.add_parser(op)
        child.add_argument('work')
        child.add_argument('child')
        if op == 'receipt':
            child.add_argument('outcome', choices=('done', 'handoff', 'failed'), help='note on stdin')
    print(json.dumps(dispatch(parser.parse_args())))


if __name__ == '__main__':
    try:
        main()
    except Invalid as error:
        print(f'night: {error}', file=sys.stderr)
        sys.exit(2)
    except (OSError, ValueError, TypeError, KeyError, OverflowError, RecursionError):
        print('night: invalid input or inaccessible local state; check status before retrying', file=sys.stderr)
        sys.exit(2)
