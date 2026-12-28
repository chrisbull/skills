"""Local build journal. Evidence is reported by the operator, not executed or certified here."""
from contextlib import contextmanager, ExitStack
import fcntl
from functools import cache
import json
import os
from pathlib import Path
import re
import runpy
import stat
import sys
import time


JOURNAL = '.megapack-100x.jsonl'
LIMIT = 1024 * 1024
STAGES = ('core', 'build', 'depth', 'polish', 'must-not-break', 'review', 'ship', 'finish')
USAGE = '''run.py init GOAL [--solo] | status | report | recover | log NOTE | handoff NEXT
       run.py solo ROUND start|probe|freeze|decide|recheck ... (see COMPAT.md)
       run.py ask ID REQUEST | resolve ID done|dropped EVIDENCE | resume ID COMMIT NOTE
       run.py review-start ROUND HOST COMMIT START_UNIX END_UNIX
       run.py review-end ROUND HOST complete|partial|unreviewed NOTE
       run.py review-timeout ROUND HOST --cancelled
       run.py rule ID KIND PROPERTY LEVEL CHECK PATH... | cover PATH | changed PATH
       run.py verify RULE fail|pass EVIDENCE [PASSED TOTAL] | verify RULE skipped REASON
       run.py sync RULE REVIEW | amend RULE NEW_ID PROPERTY EVIDENCE --approved
       run.py waive NEW_ID PROPOSED_PROPERTY REASON --approved
       run.py stage STAGE EVIDENCE [NEXT RISKS [--resolve ID done|dropped EVIDENCE]...] | finish SUMMARY'''
ID = re.compile(r'[\w.-]{1,64}')


def require(ok, message):
    if not ok:
        raise ValueError(message)


@cache
def review_checks():
    path = Path(__file__).resolve().with_name('check.py')
    require(not path.is_symlink() and path.is_file(), 'missing local evidence helper')
    checks = runpy.run_path(str(path))
    return checks['proof_ref'], checks['explain']


def revision(value):
    require(re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', value) and value.strip('0'),
            'expected a full lowercase revision')
    return value


def settled(review):
    return ('verdict' in review and review['findings'].keys() == review['decisions'].keys()
            and all(d['action'] != 'accept' or (review['rechecks'].get(key)
                    and review['rechecks'][key][-1]['result'] == 'pass')
                    for key, d in review['decisions'].items()))


def self_review(rounds, number, action, *args):
    """Append evidence in order. This never supplies an independent review or a rule result."""
    proof, explain = review_checks()
    if action == 'start' and len(args) >= 2:
        commit, seat, *concerns = args
        require(number == str(len(rounds) + 1) and (not rounds or settled(rounds[-1])),
                'finish the current round before starting the next')
        require(8 <= len(concerns) <= 64 and len({' '.join(c.casefold().split()) for c in concerns}) == len(concerns),
                'supply 8–64 distinct suspicions before probing')
        rounds.append(dict(round=number, revision=revision(commit), seat=seat, independent=False,
                           suspicions=concerns, probes={}, findings={}, decisions={}, rechecks={}))
        return
    require(rounds and number == str(len(rounds)), 'expected the current self-review round')
    entry = rounds[-1]
    probes, findings, decisions = entry['probes'], entry['findings'], entry['decisions']
    if action == 'probe' and len(args) in (4, 5):
        index, result, pointer, observed, *severity = args
        require('verdict' not in entry, 'findings already frozen')
        require(index in map(str, range(1, len(entry['suspicions']) + 1)) and index not in probes,
                'expected one probe per suspicion')
        require((result == 'holds' and not severity) or (result == 'broken' and severity
                and severity[0] in ('blocker', 'major', 'minor')), 'a broken probe needs severity')
        probes[index] = dict(result=result, proof=proof(pointer), observation=explain(observed))
        if severity:
            findings['F' + index] = severity[0]
    elif action == 'freeze' and args:
        require('verdict' not in entry and len(probes) == len(entry['suspicions']), 'already frozen or missing probe')
        if not findings:
            require(len(args) == 4 and args[1].casefold().split() != entry['seat'].casefold().split(),
                    'clean round requires a second seat, proof and observation')
            entry['second_seat'] = dict(seat=args[1], proof=proof(args[2]), observation=explain(args[3]))
        else:
            require(len(args) == 1, USAGE)
        entry['verdict'] = explain(args[0])
    elif action == 'decide' and len(args) in (4, 5):
        key, choice, reason, pointer, *cost = args
        require('verdict' in entry, 'freeze all probes before triage')
        require(key in findings and key not in decisions, 'expected an undecided finding')
        require((choice in ('accept', 'reject') and not cost) or (choice == 'defer' and cost
                and findings[key] != 'blocker'), 'defer only a non-blocker with cost')
        decisions[key] = dict(action=choice, reason=explain(reason), proof=proof(pointer))
        if cost:
            decisions[key]['cost'] = explain(cost[0])
    elif action == 'recheck' and len(args) == 5:
        key, commit, result, pointer, observed = args
        require(findings.keys() == decisions.keys() and decisions.get(key, {}).get('action') == 'accept',
                'finish triage before rechecking accepted fixes')
        checks = entry['rechecks'].setdefault(key, [])
        require(result in ('fail', 'pass') and (not checks or checks[-1]['result'] == 'fail')
                and commit != entry['revision'] and all(c['revision'] != commit for c in checks),
                'expected a distinct repair revision for a pending fix')
        checks.append(dict(revision=revision(commit), result=result, proof=proof(pointer), observation=explain(observed)))
    else:
        raise ValueError(USAGE)


class Run:
    def __init__(self):
        self.goal = self.handoff = ''
        self.index = 0
        self.checks = {}
        self.legacy = self.solo = False
        self.self_reviews = []
        self.rules = {}
        self.uncovered = set()
        self.evidence = {}
        self.observations = {}
        self.reviews = {}
        self.superseded = {}
        self.waivers = {}
        self.asks = {}
        self.resumes = {}
        self.review_jobs = {}
        self.host_ids = set()
        self.pending_reviews = set()
        self.boundary = self.finish_summary = None

    def rewind(self):
        if self.self_reviews:
            self.self_reviews[-1]['stale'] = True
        if self.index > STAGES.index('must-not-break'):
            self.index = STAGES.index('must-not-break')
            self.boundary = None
        self.handoff = ''

    def new_id(self, key):
        require(ID.fullmatch(key) and key not in self.checks and key not in self.superseded
                and key not in self.waivers, 'duplicate or invalid rule')

    def verify(self, row, replay):
        _, rule, result, note, *counts = row
        require(ID.fullmatch(rule) and result in ('fail', 'pass', 'skipped'), USAGE)
        require(rule in self.rules or (replay and self.legacy and not self.rules),
                f'{rule}: define a rule before verifying it')
        require(result != 'pass' or self.checks.get(rule) in ('fail', 'pass', 'stale'),
                f'{rule}: record a failing check before a pass')
        record = dict(result=result, note=note)
        if counts:
            require(result != 'skipped' and all(re.fullmatch(r'0|[1-9][0-9]{0,8}', n) for n in counts),
                    'expected passed and total counts for a run check')
            passed, total = map(int, counts)
            require(0 < total and passed <= total and (result == 'pass') == (passed == total),
                    'counts conflict with reported result')
            record.update(passed=passed, total=total)
        # Old journals can contain a late plain fail followed by a recheck and finish.
        # New late failures are explicitly journaled as regressions for faithful replay.
        self.checks[rule] = result
        self.evidence[rule] = record
        self.observations.setdefault(rule, []).append(record.copy())
        if result == 'skipped':
            self.rewind()

    @staticmethod
    def valid_path(path):
        require(path and path.isprintable() and not any(x in path for x in (':', '\\', '*', '?')) and
                all(part not in ('', '.', '..') for part in path.split('/')), 'expected an exact relative path')

    def cover(self, path, *, required=True):
        self.valid_path(path)
        keys = [name for name, rule in self.rules.items() if path in rule['paths']]
        require(keys or not required, 'NO RULE: define an observable property before editing this path')
        return keys

    def resolve(self, groups):
        # Validate the entire set against the same open asks before changing any of them.
        updates = {}
        for key, outcome, note in groups:
            require(key in self.asks and self.asks[key]['status'] == 'open' and key not in updates
                    and outcome in ('done', 'dropped'), 'expected an open ask, outcome and evidence')
            updates[key] = dict(self.asks[key], status=outcome, evidence=note)
        self.asks.update(updates)

    def apply(self, row, *, replay=False):
        require(isinstance(row, list) and row and all(isinstance(x, str) and x.strip() and
                x.isprintable() and len(x) <= 2048 for x in row), 'invalid journal row or empty note')
        op = row[0]
        require(self.index < len(STAGES), 'run already finished')
        require(bool(self.goal) == (op != 'init'), 'expected a single initial goal')
        if op == 'init':
            require(len(row) >= 2 and row[2:] in ([], ['v2'], ['v2', '--solo']), USAGE)
            self.legacy = len(row) == 2
            self.solo = len(row) == 4
            self.goal = row[1]
        elif op == 'solo' and len(row) >= 3:
            require(self.solo and STAGES[self.index] == 'review', 'self-review requires a solo run at review')
            self_review(self.self_reviews, *row[1:])
        elif op in ('handoff', 'log') and len(row) == 2:
            if op == 'handoff':
                self.handoff = row[1]
        elif op == 'ask' and len(row) == 3:
            _, key, request = row
            require(ID.fullmatch(key) and key not in self.asks, 'duplicate or invalid ask')
            self.asks[key] = dict(request=request, status='open')
        elif op == 'resolve' and len(row) == 4:
            self.resolve([row[1:]])
        elif op == 'resume' and len(row) == 4:
            _, key, commit, note = row
            require(ID.fullmatch(key) and re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', commit)
                    and commit.strip('0'), 'expected an interruption ID and full lowercase commit')
            entry = dict(commit=commit, note=note)
            if key in self.resumes:
                require(not replay and self.resumes[key] == entry, 'conflicting or duplicate resume record')
                return False  # The identical retry is a read, not another recovery.
            self.resumes[key] = entry
        elif op == 'review-start' and len(row) == 6:
            require(not self.solo, 'external review prohibited in solo mode')
            _, key, host, commit, start, end = row
            require(ID.fullmatch(key) and key not in self.review_jobs and host not in self.host_ids
                    and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9._:-]{0,127}', host), 'expected fresh round and host IDs')
            require(re.fullmatch(r'[0-9a-f]{40}(?:[0-9a-f]{24})?', commit) and commit.strip('0')
                    and all(re.fullmatch('[0-9]{1,12}', v) for v in (start, end))
                    and int(start) < int(end) < 253402300800, 'expected full commit and ordered Unix seconds')
            self.review_jobs[key] = dict(host=host, commit=commit, start=int(start), deadline=int(end))
            self.host_ids.add(host)
            self.pending_reviews.add(key)
        elif op == 'review-end' and len(row) == 5:
            _, key, host, outcome, note = row
            require(key in self.pending_reviews and self.review_jobs[key]['host'] == host
                    and outcome in ('complete', 'partial', 'unreviewed'), 'expected matching open review and outcome')
            self.review_jobs[key].update(outcome=outcome, note=note)
            self.pending_reviews.remove(key)
        elif op == 'sync' and len(row) == 3:
            _, key, note = row
            require(key in self.rules and self.checks[key] == 'stale', 'review only a stale property')
            self.reviews[key] = note  # Review alone never refreshes a result.
        elif op == 'amend' and len(row) == 6 and row[-1] == '--approved':
            _, key, replacement, prop, note, _ = row
            self.new_id(replacement)
            require(key in self.reviews and self.checks[key] == 'stale', 'review the stale property first')
            old = self.rules[key]
            require(prop.strip() != old['property'].strip(), 'expected a changed property')
            self.superseded[key] = dict(rule=self.rules.pop(key), replacement=replacement, evidence=note,
                                        review=self.reviews.pop(key), previous=self.evidence.pop(key))
            del self.checks[key]
            self.rules[replacement] = dict(old, property=prop)
            self.checks[replacement] = 'untested'
        elif op == 'waive' and len(row) == 5 and row[-1] == '--approved':
            _, key, prop, reason, _ = row
            self.new_id(key)
            require(self.index <= STAGES.index('must-not-break'), 'record proposed gaps before closing verification')
            self.waivers[key] = dict(property=prop, reason=reason)
        elif op == 'rule' and 7 <= len(row) <= 70:
            _, key, kind, prop, level, check, *paths = row
            # Rebind pre-0.20 check IDs without trusting their earlier evidence.
            if key in self.checks and key not in self.rules:
                self.rewind()
                self.evidence.pop(key, None)
            else:
                self.new_id(key)
            require(self.index <= STAGES.index('must-not-break'), 'define properties before closing verification')
            require(len(set(paths)) == len(paths), 'duplicate covered path')
            for path in paths:
                self.valid_path(path)
            self.rules[key] = dict(kind=kind, property=prop, level=level, check=check, paths=paths)
            self.checks[key] = 'untested'
            self.uncovered.difference_update(paths)
        elif op == 'changed' and len(row) == 2:
            self.rewind()
            keys = self.cover(row[1], required=False)
            if not keys:
                self.uncovered.add(row[1])
            for key in keys:
                self.reviews.pop(key, None)
                if self.checks[key] == 'pass':
                    self.checks[key] = 'stale'
                    self.evidence[key]['result'] = 'stale'
        elif op == 'verify' and len(row) in (4, 6):
            self.verify(row, replay)
        elif op == 'regression' and len(row) in (3, 5):
            self.verify(['verify', row[1], 'fail', *row[2:]], False)
            self.rewind()
        elif op == 'stage' or (op == 'finish' and len(row) == 2):
            if op == 'stage':
                require(len(row) == 3 or (len(row) >= 5 and (len(row) - 5) % 4 == 0
                        and all(flag == '--resolve' for flag in row[5::4])), USAGE)
            require(not self.pending_reviews, 'reconcile pending reviews before advancing')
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
            if self.solo and expected == 'review':
                require(self.self_reviews and not self.self_reviews[-1].get('stale') and settled(self.self_reviews[-1]),
                        'finish a current self-review before leaving review')
            if op == 'finish':
                require(not self.open_asks(), 'resolve open asks with evidence or an explicit drop reason')
                self.finish_summary = row[1]
            else:
                self.resolve(row[i+1:i+4] for i in range(5, len(row), 4))
                self.boundary = dict(stage=row[1], next=row[3], risks=row[4]) if len(row) >= 5 else None
            self.index += 1
            self.handoff = ''
        else:
            raise ValueError(USAGE)

    def open_asks(self):
        return [key for key, ask in self.asks.items() if ask['status'] == 'open']

    def recover(self):
        return dict(self.status(), **({'self_reviews': self.self_reviews} if self.solo else {}),
                    notice='Operator records only; no commands run or host state verified.',
                    boundary=self.boundary, asks=self.asks, resumes=self.resumes, finish_summary=self.finish_summary,
                    review_jobs=self.review_jobs, observations=self.observations,
                    evidence=self.evidence, reviews=self.reviews, superseded=self.superseded, waivers=self.waivers)

    def status(self):
        next_stage = STAGES[self.index] if self.index < len(STAGES) else 'finished'
        detail = {}
        if self.solo:
            last = self.self_reviews[-1] if self.self_reviews else None
            detail = dict(mode='solo', self_review_rounds=len(self.self_reviews),
                          pending_self_review=last['round'] if last and not settled(last) else None)
        return dict(**detail, goal=self.goal, next=next_stage, handoff=self.handoff, reported_checks=self.checks,
                    rules=self.rules, uncovered=sorted(self.uncovered), open_asks=self.open_asks(),
                    waived_proposals=sorted(self.waivers), pending_reviews=sorted(self.pending_reviews),
                    unbound_checks=sorted(self.checks.keys() - self.rules.keys()))


@contextmanager
def directory_lock(*, exclusive=False):
    """Init owns the stable directory inode exclusively; dispatch holds it through reservation."""
    folder = os.open('.', os.O_RDONLY | os.O_DIRECTORY)
    try:
        fcntl.flock(folder, (fcntl.LOCK_EX if exclusive else fcntl.LOCK_SH) | fcntl.LOCK_NB)
        yield folder
    finally:
        os.close(folder)


@contextmanager
def finish_guard(closing):
    """Keep a local control transition from racing the one journal close, never replay."""
    if not closing:
        yield
        return
    with directory_lock() as folder:
        try:
            os.lstat('.megapack-100x-control.json', dir_fd=folder)
        except FileNotFoundError:
            pass  # A standalone journal does not need a clock or a controller.
        else:
            path = Path(__file__).resolve().with_name('control.py')
            require(not path.is_symlink() and path.is_file(), 'missing local control helper')
            runpy.run_path(str(path))['check_finish']()
        yield


def replay(stream, run, *, read_only):
    fd = stream.fileno()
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
    return data, rows


def solo_mode():
    """Read the immutable init choice in this run directory, never from a log note or env var."""
    try:
        os.lstat(JOURNAL)
    except FileNotFoundError:
        return False
    run = Run()
    with os.fdopen(os.open(JOURNAL, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), 'rb', buffering=0) as stream:
        replay(stream, run, read_only=True)
        require(run.goal, 'missing initial goal')
        return run.solo


def main(args):
    if not args or args[0] in ('--help', '-h'):
        print(USAGE)
        return
    run = Run()
    covering = len(args) == 2 and args[0] == 'cover'
    read_only = covering or args in (['status'], ['report'], ['recover'])
    flags = os.O_RDONLY if read_only else os.O_RDWR | os.O_APPEND
    with ExitStack() as stack:
        if args[0] == 'init':
            require(len(args) >= 2 and not args[1].startswith('-') and args[2:] in ([], ['--solo']), USAGE)
            args = [*args[:2], 'v2', *args[2:]]
            Run().apply(args)  # Invalid input must not leave an empty journal.
            stack.enter_context(directory_lock(exclusive=True))
            flags |= os.O_CREAT | os.O_EXCL
        fd = os.open(JOURNAL, flags | os.O_NOFOLLOW | os.O_NONBLOCK, 0o600)
        stream = stack.enter_context(os.fdopen(fd, 'rb' if read_only else 'r+b', buffering=0))
        data, rows = replay(stream, run, read_only=read_only)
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
            if args[0] == 'review-timeout':
                # Confirm only the operator's report. No process control or reading findings.
                require(len(args) == 4 and args[3] == '--cancelled', 'review-timeout ROUND HOST --cancelled')
                key, host = args[1:3]
                require(key in run.pending_reviews and run.review_jobs[key]['host'] == host,
                        'expected matching open review')
                now = int(time.time())
                require(now >= run.review_jobs[key]['deadline'], 'review deadline has not elapsed')
                args = ['review-end', key, host, 'unreviewed',
                        f'Deadline elapsed; operator reported cancellation at {now}. Findings not accepted.']
            if len(args) in (4, 6) and args[0] == 'verify' and args[2] == 'fail' and run.index > STAGES.index('must-not-break'):
                args = ['regression', args[1], *args[3:]]
            if run.apply(args) is not False:
                record = (json.dumps(args, ensure_ascii=False) + '\n').encode('utf-8')
                require(len(data) + len(record) <= LIMIT, 'journal full')
                with finish_guard(args[0] == 'finish'):
                    require(stream.write(record) == len(record), 'incomplete journal write')
                    os.fsync(fd)
        print(json.dumps(run.recover() if args == ['recover'] else run.status(), ensure_ascii=False))


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, RecursionError) as error:
        sys.exit(f'Error: {error}')
