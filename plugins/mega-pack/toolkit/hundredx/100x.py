"""Local 100x compatibility commands. Run with python3 -IB from the approved project.

init GOAL [--solo] | solo ROUND ... | status | report | recover | stage [--resolve ...] | state
finish [--show] | log | proof | verify
shots | triage | review-call --plan | night | clock | watchdog | prompt | config | handoff
eval bakeoff init [DIR] --first 3|20 --pin | status | request | submit | invalidate | ballots | score | gallery DATE

See COMPAT.md beside this file for the exact forms. Local records are not host
verification. This tool never runs a supplied command or schedules a job.
"""
import argparse
import json
import os
from pathlib import Path
import re
import subprocess
import sys


HX = Path(__file__).resolve().parent


def refuse(message='unsupported form or incomplete arguments'):
    print(f'100x: {message}; see COMPAT.md', file=sys.stderr)
    raise SystemExit(2)


def helper(name):
    # All callers name a bundled helper literally, never from a flag or a journal.
    path = HX / name
    if path.is_symlink() or not path.is_file():
        refuse('missing bundled helper')
    return path


def native(name, *args, data=None, read=False):
    result = subprocess.run([sys.executable, '-IB', helper(name), *args], input=data,
                            stdout=subprocess.PIPE if read else None)
    if not read or result.returncode:
        raise SystemExit(result.returncode if result.returncode >= 0 else 1)
    return json.loads(result.stdout)


class Options(argparse.ArgumentParser):
    def __init__(self, command):
        super().__init__(prog='100x ' + command, allow_abbrev=False, add_help=False)

    def error(self, message):
        self.print_usage(sys.stderr)
        refuse('invalid arguments')  # Don't echo potentially private field values.

    def parse(self, args, *, repeated=None):
        flags = [a.split('=', 1)[0] for a in args if a.startswith('--') and a != repeated]
        if len(set(flags)) != len(flags):
            refuse('duplicate option')
        return self.parse_args(args)


def decision(args):
    if args[:2] == ['done', '--mockup']:
        parser = Options('log done --mockup')
        parser.add_argument('verdict', choices=['ship', 'fine', 'dud'])
        parser.add_argument('--why', required=True)
        parser.add_argument('--inspected', action='store_true', required=True)
        a = parser.parse(args[2:])
        # A prototype outcome is not a closing event in the production ledger.
        run_shots('--mockup-verdict', a.verdict, a.why, '--inspected')
    if args in (['status'], ['report']):
        native('receipts.py', *args)
    parser = Options('log')
    for key in ('phase', 'decision', 'why', 'evidence', 'result'):
        parser.add_argument(key)
    parser.add_argument('--alternate', required=True)
    parser.add_argument('--change', required=True)
    parser.add_argument('--screens', nargs=5)
    a = parser.parse(args)
    counts = ['--screens', *a.screens] if a.screens else []
    native('receipts.py', 'decision', a.phase, a.decision, a.alternate, a.why, a.change, a.evidence, a.result, *counts)


def proof(args):
    if args in (['status'], ['report']):
        native('receipts.py', *args)
    match args:
        case ['try', '--before' | '--after' as step, target, revision, observed, '--expect', expected]:
            if any(field.startswith('--') for field in (target, revision, observed, expected)):
                refuse('expected literal proof fields, not flags')
            native('receipts.py', 'proof', step[2:], target, revision, observed, '--expect', expected)
        case ['try', '--before' | '--after' as step, *observation]:
            args = [step[2:], *observation]
        case ['done', '--review', review, '--not-checked', gaps]:
            args = ['done', review, gaps]
        case ['start' | 'before' | 'after' | 'drop' | 'pair', *_]:
            pass
        case _:
            refuse('use recorded before/after observations or proof pair, never --run')
    if any(field.startswith('--') for field in args):
        refuse('unexpected proof flag; no scripts or automatic shots')
    native('receipts.py', 'proof', *args)


def verify(args):
    match args:
        case ['status']:
            native('run.py', 'recover')
        case ['cover' | 'changed', path] if not path.startswith('--'):
            native('run.py', *args)
        case ['mutate', *_]:
            refuse('use the separate local_checks.py mutate with an approved offline adapter and explicit fixtures')
        case [action, key, *flags] if action in ('add', 'run', 'sync', 'amend', 'waive'):
            if key.startswith('--'):
                refuse('supply the rule ID before its flags')
        case _:
            refuse('verify needs a rule and explicit evidence; no command execution')
    parser = Options(f'verify {action} ID')
    if action == 'add':
        for flag in ('--kind', '--property', '--level', '--command'):
            parser.add_argument(flag, required=True)
        parser.add_argument('--covers', nargs='+', required=True)
        a = parser.parse(flags)
        native('run.py', 'rule', key, a.kind, a.property, a.level, a.command, *a.covers)
    if action == 'run':
        parser.add_argument('--reported', required=True, choices=('fail', 'pass', 'skipped'))
        parser.add_argument('--evidence', required=True)
        parser.add_argument('--counts', nargs=2, default=[])
        a = parser.parse(flags)
        native('run.py', 'verify', key, a.reported, a.evidence, *a.counts)
    if action == 'sync':
        parser.add_argument('--note', required=True)
        native('run.py', 'sync', key, parser.parse(flags).note)
    parser.add_argument('--property', required=True)
    parser.add_argument('--approved', required=True, action='store_const', const='--approved')
    if action == 'amend':
        parser.add_argument('--new-id', required=True)
        parser.add_argument('--evidence', required=True)
        a = parser.parse(flags)
        native('run.py', 'amend', key, a.new_id, a.property, a.evidence, a.approved)
    parser.add_argument('--reason', required=True)
    a = parser.parse(flags)
    native('run.py', 'waive', key, a.property, a.reason, a.approved)


NODE_PATHS = tuple(map(Path, ('/opt/homebrew/bin/node', '/usr/local/bin/node', '/usr/bin/node')))
BREW_NODE = re.compile(r'/(?:opt/homebrew|usr/local)/Cellar/node(?:@[0-9]+)?/[0-9][A-Za-z0-9._+-]*/bin/node')


def resolve_node(candidate):
    # A standard bin entry may itself link into the workspace. Execute only the
    # checked target, including the versioned Cellar binary behind Homebrew links.
    try:
        target = candidate.resolve(strict=True)
    except (OSError, RuntimeError):
        return None
    if target not in NODE_PATHS and not BREW_NODE.fullmatch(str(target)):
        return None
    if target.is_file() and os.access(target, os.X_OK):
        return target
    return None


def shots(args):
    parser = Options('shots')
    parser.add_argument('page', nargs='?')
    parser.add_argument('--plan', action='store_true')
    parser.add_argument('--matrix', default='standard')
    parser.add_argument('--label')
    parser.add_argument('--resize-test', action='store_true')
    parser.add_argument('--steps')
    parser.add_argument('--seed')
    parser.add_argument('--slides')
    parser.add_argument('--playwright')
    a = parser.parse(args)
    if a.plan == bool(a.page) or (a.page and a.page.startswith('-')):
        refuse('choose --plan or one reviewed local page')
    if a.resize_test and a.matrix != 'all-rotate':
        refuse('--resize-test requires --matrix all-rotate for the no-reload rotation')
    flags = []
    for name in ('label', 'steps', 'seed', 'slides', 'playwright'):
        if (value := getattr(a, name)) is not None:
            flags.extend(['--' + name, value])
    run_shots(a.page or '--plan', a.matrix, *flags)


def run_shots(*args):
    # Never use PATH: package runners can prepend absolute project-local bins.
    node = next(filter(None, map(resolve_node, NODE_PATHS)), None)
    if not node:
        refuse('shots requires a trusted system or Homebrew Node installation')
    env = {k: v for k, v in os.environ.items() if k not in ('NODE_OPTIONS', 'NODE_PATH')}
    os.execve(node, [node, helper('shots.mjs'), *args], env)


def night(args):
    if args[:1] != ['start']:
        if not args or args[0] not in ('next', 'status', 'report', 'end', 'history', 'release', 'claim', 'started', 'receipt'):
            refuse('use night start with reviewed briefs or a native queue action; no launch or forced retry')
        native('night.py', *args)
    parser = Options('night start')
    parser.add_argument('--reviewed', action='store_const', const='--reviewed', required=True)
    parser.add_argument('--until', required=True)
    parser.add_argument('--parallel')
    parser.add_argument('--brief', action='append', nargs=2, metavar=('SLUG', 'TEXT'))
    a = parser.parse(args[1:], repeated='--brief')
    # Without inline briefs the bounded native reader consumes stdin directly.
    data = None
    if a.brief:
        data = json.dumps([dict(slug=s, brief=b) for s, b in a.brief], ensure_ascii=False).encode('utf-8')
    parallel = [] if a.parallel is None else ['--parallel', a.parallel]
    native('night.py', 'init', a.reviewed, '--until', a.until, *parallel, data=data)


def gallery(day):
    from datetime import date
    from tempfile import NamedTemporaryFile
    try:
        if date.fromisoformat(day).isoformat() != day:
            raise ValueError
    except ValueError:
        refuse('use a calendar date YYYY-MM-DD')
    body = native('check.py', 'gallery', read=True)
    target = f'bakeoff-{day}.md'
    # Publish only the finished private file, without replacing even a dangling link.
    with NamedTemporaryFile(dir='.', mode='w', encoding='utf-8') as tmp:
        tmp.write(f'# Bake-off {day}\n\n' + body)
        tmp.flush()
        os.fsync(tmp.fileno())
        try:
            os.link(tmp.name, target)
        except FileExistsError:
            refuse('gallery file already exists')
    print(json.dumps(dict(file=target, committed=False, published=False)))


def state_lines(run):
    if not run['boundary']:
        refuse('no detailed stage boundary; inspect recover before continuing')
    return 'Stage: {stage}\nNext: {next}\nOpen risks: {risks}'.format(**run['boundary'])


def journal_snapshot():
    # Missing sidecars are valid only for a standalone controller. Do not treat
    # dangling links or permission errors as absence. Native readers validate files.
    snapshot = []
    for name in ('.megapack-100x.jsonl', '.megapack-100x-receipts.jsonl'):
        try:
            info = os.lstat(name)
        except FileNotFoundError:
            snapshot.append(None)
        else:
            snapshot.append((info.st_dev, info.st_ino, info.st_size, info.st_mtime_ns, info.st_ctime_ns))
    return snapshot


def check_journals(snapshot, doc, pending):
    if not snapshot[0]:
        refuse('expected the run journal in this directory')
    run = native('run.py', 'recover', read=True)
    if run['pending_reviews']:
        refuse('reconcile pending reviews before handoff')
    if run.get('mode') == 'solo':
        if run['pending_self_review'] is not None:
            refuse('settle the pending self-review before handoff')
        if run['self_reviews']:
            last = run['self_reviews'][-1]
            repairs = {checks[-1]['revision'] for checks in last['rechecks'].values()}
            reviewed = repairs or {last['revision']}
            if last.get('stale') or reviewed != {pending['commit']}:
                refuse('self-review revision differs from departure; review the final commit')
    if run['next'] == 'finished':
        refuse('cannot hand off a finished run')
    state = state_lines(run)
    if run['handoff'] and run['handoff'] != run['boundary']['next']:
        refuse('handoff next action differs from the current journal boundary')
    if doc.get('state') not in (state, state + '\n') or run['boundary']['stage'] != pending['stage']:
        refuse('Invalid input: state differs from the current journal boundary')
    if native('receipts.py', 'status', read=True)['decision_rows'] != pending['rows']:
        refuse('decision count differs from the pending handoff')


def main(args):
    if args[:1] == ['triage'] or args == ['review-call', '--plan', '--grind']:
        import runpy
        if runpy.run_path(str(helper('run.py')))['solo_mode']():
            refuse('independent triage and grind are unavailable in solo mode')
    match args:
        case [] | ['--help' | '-h']:
            print(__doc__)
        case ['finish', '--show']:
            result = native('run.py', 'recover', read=True)
            if result['next'] != 'finished' or not result.get('finish_summary'):
                refuse('no saved finish summary; this does not close a run')
            print(result['finish_summary'])
        case ['init', goal, '--solo'] if not goal.startswith('-'):
            native('run.py', *args)
        case ['solo', _, 'start' | 'probe' | 'freeze' | 'decide' | 'recheck', *_]:
            native('run.py', *args)
        case ['state']:
            print(state_lines(native('run.py', 'recover', read=True)))
        case ['init' | 'status' | 'report' | 'recover' | 'stage' | 'finish', *values]:
            if any(v.startswith('-') and not (args[0] == 'stage' and i >= 4 and i % 4 == 0 and v == '--resolve')
                   for i, v in enumerate(values)):
                refuse('unknown journal option')
            native('run.py', *args)
        case ['config', 'print' | 'validate'] | ['config', 'get', _]:
            native('control.py', *args)
        case ['config', 'set', key, *values, '--local'] if values and not any(
                v.startswith('-') for v in values):
            native('control.py', 'config', 'set', key, *values)
        case ['config', 'unset', key, '--local']:
            native('control.py', 'config', 'unset', key)
        case ['handoff', 'done'] | ['handoff', 'done', '--journal']:
            # Validate the original bytes (including duplicate keys) with the existing Git gate.
            raw = sys.stdin.buffer.read(4194305)
            if len(raw) > 4194304:
                refuse('handoff packet too large')
            try:
                doc = json.loads(raw.decode('utf-8'))
            except (ValueError, RecursionError):
                refuse('invalid handoff packet')
            pending = native('control.py', 'handoff', 'status', read=True)['pending']
            if not pending or not isinstance(doc, dict) or doc.get('pending') != pending:
                refuse('expected the current pending handoff')
            snapshot = journal_snapshot()
            if any(snapshot) or args[-1] == '--journal':
                check_journals(snapshot, doc, pending)
            result = native('../../runtime/release_check.py', 'handoff', pending['commit'], data=raw, read=True)
            if (native('control.py', 'handoff', 'status', read=True)['pending'] != pending
                    or journal_snapshot() != snapshot):
                refuse('handoff changed during verification')
            print(json.dumps(result))
        case ['handoff', 'status' | 'request' | 'clear' | 'check' | 'resume', *rest]:
            native('control.py', *args)
        case ['review-call', '--plan', '--loop', name, *history]:
            if not re.fullmatch(r'[a-zA-Z0-9][a-zA-Z0-9_-]{0,63}', name):
                refuse('expected a simple loop name')
            if any(item not in ('clean', 'findings') for item in history):
                refuse('expected previous review outcomes')
            plan = native('control.py', 'review', *history, read=True)
            print(json.dumps(dict(plan, ask=f'.100x/loops/{name}/ask.md', launched=False)))
        case ['review-call', '--plan', '--grind']:
            replay = native('check.py', 'grind', read=True)
            if replay['result'] != 'continue':
                plan = dict(decision=replay['result'])
            elif not replay['ship_tested']:
                plan = dict(decision='ordinary-review')
            else:
                plan = native('control.py', 'ship-budget', read=True)
            print(json.dumps(dict(plan, history=replay, launched=False)))
        case ['review-timeout', *rest]:
            native('run.py', 'review-timeout', *rest)
        case ['triage', '--grind']:
            native('check.py', 'grind')
        case ['triage']:
            native('check.py', 'review')
        case ['eval', 'bakeoff', 'score']:
            native('check.py', 'paired')
        case ['eval', 'bakeoff', 'gallery', day]:
            gallery(day)
        case ['eval', 'bakeoff', 'init' | 'status' | 'preview' | 'request' | 'submit' | 'invalidate' | 'ballots', *_]:
            native('bakeoff.py', *args[2:])
        case ['log', *values]:
            decision(values)
        case ['proof', *values]:
            proof(values)
        case ['verify', *values]:
            verify(values)
        case ['shots', *values]:
            shots(values)
        case ['night', *values]:
            night(values)
        case ['clock', 'set', instant, *mode] if mode in ([], ['--fill']):
            native('control.py', 'clock', 'set', 'fill' if mode else 'normal', instant)
        case ['clock'] | ['clock', 'stop', _] | ['watchdog', *_]:
            native('control.py', *args)
        case ['prompt', 'check']:
            native('check.py', 'prompt')
        case ['prompt', *flags] if '--reviewed' in flags and '--print' not in flags:
            if '--quote-only' in flags:
                native('check.py', 'prompt', *flags)
            else:
                native('check.py', 'prompt', '--print', *flags)
        case ['prompt', *_]:
            refuse('use prompt check first, then prompt --reviewed for export; read Markdown on stdin')
        case _:
            refuse()


if __name__ == '__main__':
    try:
        main(sys.argv[1:])
    except (OSError, ValueError, RecursionError):
        refuse('cannot start local helper or read its response; inspect state before retrying')
