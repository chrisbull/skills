"""Inspect replacement expectations; --run executes the trusted package's named tests locally."""
import argparse
from functools import wraps
import importlib
import inspect
import json
import os
from pathlib import Path
import subprocess
import sys
import unittest

if __name__ == '__main__':
    # -B disables writes, not reads. Point import caches under a regular file,
    # where no bytecode can exist, before importing any bundled code or fixtures.
    sys.dont_write_bytecode = True
    sys.pycache_prefix = str(Path(__file__).resolve())

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'runtime'))
import pack


def inventory(selection):
    records = pack.decode(pack.read(ROOT, 'benchmarks/workflows.json'))
    expected = {f'{family}-{i}': (family, row[0]) for family, results in records.items()
                for i, row in enumerate(results) if 'F' in row[1]}
    if {family for family, _ in expected.values()} != pack.ACCEPTANCE_PINS.keys():
        raise ValueError('changed check population')
    requested = set(selection or expected)
    if not requested or not requested <= expected.keys():
        raise ValueError('unknown case')
    rows = {}
    for family, alias in sorted({expected[key] for key in requested}):
        key = f'{family}:{alias}'
        guide = pack.playbook(key, show=True)
        if guide.get('verification', {}).get('status') != 'not-run':
            raise ValueError('disabled, missing or stale workflow')
        for entry in pack.acceptance_cases(family, alias, guide['content']):
            case = entry.pop('case')
            if case in requested:
                rows[case] = dict(entry, workflow=key)
    if rows.keys() != requested:
        raise ValueError('unresolved case')
    return rows


def skip_reason(message):
    text = str(message).lower()
    for reason, terms in (('browser-required', ('playwright', 'chrome', 'chromium')),
                          ('media-tools-required', ('ffmpeg', 'ffprobe', 'codec', 'x264')),
                          ('voice-required', ('macos say', 'offline samantha voice')),
                          ('history-required', ('git history', 'megapack_test_history', '579790a'))):
        if any(term in text for term in terms):
            return reason
    return 'skipped'


def python_check(test, reasons=None):
    # Only synchronous unittest methods are mapped. unittest alone may merely warn
    # when a decorator returns an unexecuted coroutine or generator.
    name = test._testMethodName
    method = getattr(test, name)
    if inspect.isgeneratorfunction(method) or inspect.isasyncgenfunction(method) or inspect.iscoroutinefunction(method):
        return False
    completed = 0

    @wraps(method)
    def checked():
        nonlocal completed
        value = method()
        if value is not None:
            if inspect.iscoroutine(value) or inspect.isgenerator(value):
                value.close()
            raise AssertionError('workflow test must return None')
        completed += 1

    result = unittest.TestResult()
    previous = vars(test).get(name)
    setattr(test, name, checked)
    try:
        unittest.TestSuite([test]).run(result)
    finally:
        if previous is None:
            delattr(test, name)
        else:
            setattr(test, name, previous)
    if reasons is not None:
        if result.errors:
            reasons.append('test-error')
        elif result.failures:
            reasons.append('assertion-failed')
        elif result.skipped:
            reasons.append(skip_reason(result.skipped[0][1]))
    return (completed == result.testsRun == 1 and result.wasSuccessful() and not result.skipped
            and not result.expectedFailures and not result.unexpectedSuccesses)


def node_checks(path, names, reasons=None):
    env = {k: v for k, v in os.environ.items() if k not in ('NODE_OPTIONS', 'NODE_PATH')}
    proc = subprocess.run(['node', ROOT / 'benchmarks/workflow-node.cjs', path, *names],
                          cwd=ROOT, env=env, capture_output=True, timeout=180)
    try:
        report = json.loads(proc.stdout)
    except (ValueError, RecursionError):
        return False
    if proc.returncode or not names or len(set(names)) != len(names):
        if reasons is not None and isinstance(report, dict) and report.get('reason') in (
                'test-failed', 'skipped', 'browser-required', 'missing-or-invalid-test'):
            reasons.append(report['reason'])
        return False
    return report == names


def execute(probe, reasons=None):
    # These are tests in this release, never commands or paths from the CLI.
    rel = pack.probe_path(probe)
    pack.read(ROOT, rel)
    if probe.startswith('js:'):
        return node_checks(ROOT / rel, [probe.split('#', 1)[1]], reasons)
    module, cls, method = probe.split('.')
    test_module = importlib.import_module(module)
    if Path(test_module.__file__).resolve() != ROOT / rel:
        return False
    suite = getattr(test_module, cls)
    fn = vars(suite).get(method)
    if (not issubclass(suite, unittest.TestCase) or suite.__module__ != module or
            not inspect.isfunction(fn) or fn.__module__ != module or fn.__qualname__ != f'{cls}.{method}'):
        return False
    return python_check(suite(method), reasons)


def describe(rows, results=None):
    # Passing checks for an alternative or a handoff never confirm the legacy claim.
    def status(tests):
        if results is None:
            return 'not-run'
        return 'passed' if all(results.get(t) is True for t in tests) else 'failed'
    checks = sorted({probe for row in rows.values() for probe in row['tests']})
    return dict(local=status(checks), checks={probe: status([probe]) for probe in checks},
                cases={key: dict(row, local=status(row['tests'])) for key, row in rows.items()})


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--case', action='append', help='historical case, e.g. visual-25 (repeatable)')
    parser.add_argument('--run', action='store_true', help='execute local checks; by default only inspect')
    args = parser.parse_args()
    try:
        rows = inventory(args.case)
    except (ValueError, OSError, KeyError, IndexError, AttributeError, TypeError, RecursionError):
        parser.error('Unknown, disabled or stale workflow. Check the case ID and the installed release.')
    report = describe(rows)
    if args.run:
        try:
            pack.verify_probe_sources()
        except (ValueError, OSError, KeyError, IndexError, AttributeError, TypeError, RecursionError):
            parser.error('Missing or changed workflow tests. Restore the reviewed plugin before running checks.')
        results, failures = {}, {}
        for probe in report['checks']:
            reasons = []
            try:
                results[probe] = execute(probe, reasons)
            except (Exception, SystemExit) as exc:
                # Never forward raw output, error messages or local paths into the report.
                results[probe] = False
                if isinstance(exc, subprocess.TimeoutExpired):
                    reasons.append('timeout')
                elif isinstance(exc, (FileNotFoundError, ModuleNotFoundError)):
                    reasons.append('missing-dependency')
                else:
                    reasons.append('test-error')
            if not results[probe]:
                failures[probe] = reasons[0] if reasons else 'missing-or-invalid-test'
                print('Not verified:', probe, file=sys.stderr)
        report = describe(rows, results)
        if failures:
            report['failures'] = failures
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return int(report['local'] == 'failed')


if __name__ == '__main__':
    raise SystemExit(main())
