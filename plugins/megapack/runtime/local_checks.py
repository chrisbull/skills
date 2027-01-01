"""Run an explicitly approved local fixture adapter, never install a checker.

The adapter is trusted code, not sandboxed. Its offline behavior is a prerequisite.
"""
import argparse
from hashlib import sha256
import json
import stat
import os
from pathlib import Path
import re
import runpy
import selectors
import subprocess
import sys
import tempfile
import time


reports = runpy.run_path(str(Path(__file__).with_name('review_evidence.py')))
require = reports['require']


def trial(executable, case=None, markup=b'', marker=None):
    # An empty working directory per invocation keeps previous cases out of the result.
    with tempfile.TemporaryDirectory(dir=Path.cwd()) as folder:
        work = Path(folder)
        env = {'HOME': folder, 'TMPDIR': folder, 'PATH': os.defpath, 'LC_ALL': 'C'}
        cmd = [str(executable)] + ([case] if case else [])
        if marker is not None:
            subprocess.run(cmd, cwd=work, input=b'', env=env, timeout=60, check=True,
                           stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            return os.path.lexists(work / marker)
        # Only the bounded input touches disk. Drain stdout while the adapter is
        # alive, so neither a blocked pipe nor a runaway report can fill a disk.
        with tempfile.TemporaryFile(dir=folder) as source, selectors.DefaultSelector() as selector:
            source.write(markup)
            source.seek(0)
            with subprocess.Popen(cmd, cwd=work, env=env, stdin=source, stdout=subprocess.PIPE,
                                  stderr=subprocess.DEVNULL) as process:
                try:
                    deadline = time.monotonic() + 60
                    limit = 16 * 1024 * 1024
                    raw = bytearray()
                    selector.register(process.stdout, selectors.EVENT_READ)
                    while True:
                        remaining = deadline - time.monotonic()
                        require(remaining > 0 and selector.select(remaining))
                        chunk = os.read(process.stdout.fileno(), min(65536, limit + 1 - len(raw)))
                        if not chunk:
                            break
                        raw.extend(chunk)
                        require(len(raw) <= limit)
                    require(process.wait(timeout=deadline - time.monotonic()) == 0)
                finally:
                    if process.poll() is None:
                        process.kill()
            return json.loads(raw.decode('utf-8-sig'), object_pairs_hook=reports['unique_fields'])


def accessibility(executable):
    markup = sys.stdin.buffer.read(2097153)
    require(len(markup) <= 2097152 and markup.lstrip().startswith(b'<'))
    result = trial(executable, markup=markup)
    require(isinstance(result, dict) and not result.get('error') and result.get('errors', []) == [])
    require(isinstance(result['violations'], list) and isinstance(result.get('incomplete', []), list))
    counts = reports['count_levels']((item['impact'] for item in result['violations']),
                                     {'minor', 'moderate', 'serious', 'critical'}, {'serious', 'critical'})
    counts['manual_checks'] = len(result.get('incomplete', []))
    return counts


def isolate(executable, marker, cases):
    require(len(cases) <= 100 and len(set(cases)) == len(cases))
    require(all(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,127}', name) for name in [marker, *cases]))
    for index, case in enumerate(cases, 1):
        if trial(executable, case=case, marker=marker):
            return dict(blocking=1, polluter=case, checked=index)
    return dict(blocking=0, polluter=None, checked=len(cases))


MAX_SOURCE = 1 << 20


def snapshot(name):
    # Non-secret text fixtures explicitly supplied by the operator, never a path from a report.
    require(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,199}', name) and '.env' not in name.lower())
    fd = os.open(name, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, 'rb') as stream:
        info = os.fstat(fd)
        require(stat.S_ISREG(info.st_mode) and info.st_nlink == 1 and 0 < info.st_size <= MAX_SOURCE)
        raw = stream.read(MAX_SOURCE + 1)
        require(len(raw) == info.st_size and b'\0' not in raw and raw.decode().strip())
        return raw


def probe(runner, source, tests=None):
    result = trial(runner, markup=source)
    require(isinstance(result, dict) and 2 <= len(result) <= 256)
    require(all(re.fullmatch(r'[A-Za-z0-9_][A-Za-z0-9_.-]{0,63}', key) and type(ok) is bool
                for key, ok in result.items()))
    require(tests is None or result.keys() == tests)
    return result.keys(), sorted(key for key, passed in result.items() if not passed)


def proof(args):
    before, after = snapshot(args.before), snapshot(args.after)
    require(before != after)
    tests, red = probe(args.runner, before)
    require(args.target in tests)
    _, green = probe(args.runner, after, tests)
    return dict(blocking=red != [args.target] or bool(green), target=args.target, tests=len(tests),
                before_sha256=sha256(before).hexdigest(), after_sha256=sha256(after).hexdigest(),
                before_failed=red, after_failed=green)


def mutate(args):
    # Every mutant starts from the original bytes. No shell, ledger command or in-place change.
    require(1 <= len(args.replace) <= 16)
    original = snapshot(args.source)
    variants = {}
    for match, replacement in args.replace:
        require(0 < len(match) <= 1024 and len(replacement) <= 1024)
        token = match.encode()
        require(original.find(token) >= 0 and original.find(token) == original.rfind(token))
        variant = original.replace(token, replacement.encode(), 1)
        require(variant.decode().strip() and variant != original and len(variant) <= MAX_SOURCE)
        digest = sha256(variant).hexdigest()
        require(digest not in variants)
        variants[digest] = variant
    tests, baseline = probe(args.runner, original)
    outcomes = []
    if not baseline:
        for number, (digest, variant) in enumerate(variants.items(), 1):
            _, failures = probe(args.runner, variant, tests)
            outcomes.append(dict(index=number, sha256=digest, failed=failures))
    killed = sum(bool(item['failed']) for item in outcomes)
    return dict(blocking=bool(baseline) or killed != len(variants), baseline_failed=baseline,
                source_sha256=sha256(original).hexdigest(), tests=len(tests), mutations=outcomes,
                killed=killed, survived=len(outcomes) - killed, untested=len(variants) - len(outcomes))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest='mode', required=True)
    audit = tasks.add_parser('accessibility', help='static fixture markup on stdin; expects axe result object')
    cases = tasks.add_parser('isolate', help='run case IDs one at a time and stop at the first marker')
    pair = tasks.add_parser('proof', allow_abbrev=False, help='run the same offline checks against before and after text fixtures')
    seed = tasks.add_parser('mutate', allow_abbrev=False, help='verify single changes against a passing text fixture in memory')
    for command in (audit, cases, pair, seed):
        command.add_argument('runner', type=Path, help='absolute path to approved offline adapter')
    for command in (pair, seed):
        command.add_argument('--approved', action='store_true', required=True,
                             help='confirm the executable, all inputs and all generated variants were reviewed')
    pair.add_argument('target', help='the one check expected to fail on the original')
    pair.add_argument('before')
    pair.add_argument('after')
    seed.add_argument('source')
    seed.add_argument('--replace', action='append', nargs=2, required=True, metavar=('MATCH', 'REPLACEMENT'))
    cases.add_argument('marker', help='one filename relative to a new working directory')
    cases.add_argument('cases', nargs='+')
    args = parser.parse_args()
    try:
        require(args.runner.is_absolute() and args.runner.is_file() and os.access(args.runner, os.X_OK))
        if args.mode == 'accessibility':
            result = accessibility(args.runner)
        elif args.mode == 'isolate':
            result = isolate(args.runner, args.marker, args.cases)
        else:
            require(not args.runner.is_symlink())
            result = proof(args) if args.mode == 'proof' else mutate(args)
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, RecursionError):
        parser.error('check the local adapter, fixture, exit status, timeout and report format')
    print(json.dumps(result))
    return int(bool(result['blocking'] or result.get('manual_checks')))


if __name__ == '__main__':
    sys.exit(main())
