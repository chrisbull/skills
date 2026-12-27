"""Check one supplied JSON report. No scans, file lookups or network requests."""
import argparse
from itertools import product
import json
import re
import sys
from urllib.parse import urlsplit


def require(condition):
    if not condition:
        raise ValueError('invalid evidence')


def unique_fields(items):
    result = dict(items)
    require(len(result) == len(items))
    return result


def text(value):
    return isinstance(value, str) and value.strip() and value.isprintable()


def matrix(data):
    """Check the declared Cartesian product, not the truth of any test claim."""
    require(text(data['machine']))
    kinds, actions, cells = data['kinds'], data['actions'], data['cells']
    for axis in (kinds, actions):
        require(isinstance(axis, list) and axis and len(axis) <= 256)
        require(all(text(name) and name == name.strip() and len(name) <= 128 for name in axis))
        require(len(set(axis)) == len(axis))
    pairs = len(kinds) * len(actions)
    require(isinstance(cells, list) and len(cells) <= pairs <= 4096)
    recorded = {}
    for cell in cells:
        key = cell['kind'], cell['action']
        require(key[0] in kinds and key[1] in actions and key not in recorded)
        require(text(cell['row']))
        ref = cell['test']
        if ref is not None:
            require(text(ref) and re.fullmatch(r'[^:\\]+:[1-9][0-9]*', ref))
            require(not set(ref.rsplit(':', 1)[0].split('/')).intersection(('', '.', '..')))
        recorded[key] = ref
    missing = [key for key in product(kinds, actions) if key not in recorded]
    untested = [key for key, ref in recorded.items() if ref is None]
    return dict(pairs=pairs, blocking=len(missing) + len(untested), missing=missing,
                untested=untested, references_verified=False)


def count_levels(levels, allowed, blockers):
    findings = blocking = 0
    for level in levels:
        require(level in allowed)
        findings += 1
        blocking += level in blockers
    return dict(findings=findings, blocking=blocking)


def axe(pages):
    require(isinstance(pages, list) and pages)
    for page in pages:
        require(text(page['url']) and not any(ch.isspace() for ch in page['url']))
        url = urlsplit(page['url'])
        require(url.scheme in ('http', 'https') and url.hostname and url.port != 0)
        require(not page.get('error') and page.get('errors', []) == [])
        require(isinstance(page['violations'], list) and isinstance(page.get('incomplete', []), list))
    levels = (violation['impact'] for page in pages for violation in page['violations'])
    counts = count_levels(levels, {'minor', 'moderate', 'serious', 'critical'}, {'serious', 'critical'})
    counts['manual_checks'] = sum(len(page.get('incomplete', [])) for page in pages)
    return counts


def semgrep(report):
    scanned = report['paths']['scanned']
    require(isinstance(scanned, list) and scanned and all(map(text, scanned)))
    require(report['paths'].get('skipped', []) == [])
    require(report['errors'] == [] and isinstance(report['results'], list))
    return count_levels((item['extra']['severity'] for item in report['results']),
                        {'INFO', 'WARNING', 'ERROR', 'LOW', 'MEDIUM', 'HIGH', 'CRITICAL'},
                        {'ERROR', 'HIGH', 'CRITICAL'})


def main():
    checks = {'matrix': matrix, 'axe': axe, 'semgrep': semgrep}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('format', choices=checks)
    mode = parser.parse_args().format
    try:
        raw = sys.stdin.buffer.read(16 * 1024 * 1024 + 1)
        require(len(raw) <= 16 * 1024 * 1024)
        data = json.loads(raw.decode('utf-8-sig'), object_pairs_hook=unique_fields)
        result = checks[mode](data)
    except (ValueError, TypeError, KeyError, RecursionError, OSError):
        print(f'{mode}: invalid, incomplete or oversized report', file=sys.stderr)
        return 2
    print(json.dumps(result))
    return 1 if result['blocking'] or result.get('manual_checks') else 0


if __name__ == '__main__':
    sys.exit(main())
