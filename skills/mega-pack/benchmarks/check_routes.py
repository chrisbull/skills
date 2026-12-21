"""Run labeled CLI routing probes; no model calls, installers or source scripts."""
import json
from pathlib import Path
import subprocess
import sys


def main():
    base = Path(__file__).resolve().parent
    planner = base.parent / 'runtime/pack.py'
    cases = json.loads((base / 'holdout.json').read_text(encoding='utf-8'))
    if not cases:
        raise ValueError('No regression cases')
    failures = 0
    for i, case in enumerate(cases, 1):
        run = subprocess.run([sys.executable, '-IB', str(planner), 'route', '--', case['query']],
                             check=True, capture_output=True, text=True, timeout=10)
        result = json.loads(run.stdout)
        actual = result['domains']
        if (result.get('status') in ('invalid_policy', 'disabled', 'blocked', 'too_long')
                or sorted(actual) != sorted(case['expected'])):
            failures += 1
            print(f"Case {i}: expected {case['expected']}, received {actual} ({result['status']})")
    print(f'{len(cases) - failures}/{len(cases)} exact domain sets')
    return int(bool(failures))


if __name__ == '__main__':
    raise SystemExit(main())
