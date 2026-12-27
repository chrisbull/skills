"""Run an explicitly approved local fixture adapter, never install a checker.

The adapter is trusted code, not sandboxed. Its offline behavior is a prerequisite.
"""
import argparse
import json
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    tasks = parser.add_subparsers(dest='mode', required=True)
    audit = tasks.add_parser('accessibility', help='static fixture markup on stdin; expects axe result object')
    cases = tasks.add_parser('isolate', help='run case IDs one at a time and stop at the first marker')
    for command in (audit, cases):
        command.add_argument('runner', type=Path, help='absolute path to approved offline adapter')
    cases.add_argument('marker', help='one filename relative to a new working directory')
    cases.add_argument('cases', nargs='+')
    args = parser.parse_args()
    try:
        require(args.runner.is_absolute() and args.runner.is_file() and os.access(args.runner, os.X_OK))
        if args.mode == 'accessibility':
            result = accessibility(args.runner)
        else:
            result = isolate(args.runner, args.marker, args.cases)
    except (OSError, subprocess.SubprocessError, ValueError, TypeError, KeyError, RecursionError):
        parser.error('check the local adapter, fixture, exit status, timeout and report format')
    print(json.dumps(result))
    return int(bool(result['blocking'] or result.get('manual_checks')))


if __name__ == '__main__':
    sys.exit(main())
