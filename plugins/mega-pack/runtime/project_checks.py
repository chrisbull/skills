"""Initialize a project's idea folder or inspect an explicitly supplied text diff."""
import argparse
import json
import os
import re
import sys


HUNK = re.compile(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@(?: .*)?')
SKIP = re.compile(r'\b(?:[xf](?:it|describe)|(?:test|it|describe)\.(?:skip|only|todo)|pytest\.mark\.skip|unittest\.skip)\b')
SUPPRESS = re.compile(r'\b(?:eslint-disable|ts-ignore|ts-nocheck|noqa|istanbul ignore|c8 ignore|type:\s*ignore)\b')
COVERAGE = re.compile(r'''["']?\b(coverage|lines|branches|functions|statements|fail[-_]under)\b["']?\s*[:=]\s*(\d+(?:\.\d+)?)''', re.I)
TEST = re.compile(r'(?:^|/)(?:tests?/|test_[^/]+$)|\.(?:test|spec)\.')


def ideas():
    # Pin each directory while creating its child; never resolve docs twice.
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent = os.open('.', flags)
    try:
        for name in ('docs', 'ideas'):
            try:
                os.mkdir(name, dir_fd=parent)
            except FileExistsError:
                pass
            child = os.open(name, flags, dir_fd=parent)
            os.close(parent)
            parent = child
    finally:
        os.close(parent)
    return {'directory': 'docs/ideas', 'ready': True}


def record_thresholds(line, side, stack, thresholds):
    # Indentation identifies ancestry, not scope identity. A context line
    # may be unchanged but now belong to a different parent.
    scope, offset = '', 0
    for match in COVERAGE.finditer(line):
        prefix = line[offset:match.start()]
        if offset == 0 or '{' in prefix:
            scope = ''.join(prefix.rsplit(',', 1)[-1].split())
        offset = match.end()
        key = ((tuple(name for _, name in stack), scope), match[1].lower())
        before, after = thresholds.setdefault(key, ([], []))
        (after if side == '+' else before).append(float(match[2]))


def floor(lines):
    findings = []
    index = hunks = 0
    path = None
    pending = None
    while index < len(lines):
        line = lines[index]
        index += 1
        if line.startswith('diff --git '):
            if pending:
                raise ValueError
            pending = 'paths'
            path = None
            continue
        if line.startswith(('index ', 'new file mode ', 'deleted file mode ', 'old mode ', 'new mode ',
                            'similarity index ', 'rename from ', 'rename to ', '\\ No newline at end of file')):
            continue
        if line.startswith('--- ') and index < len(lines) and lines[index].startswith('+++ '):
            old, new = line[4:], lines[index][4:]
            if pending == 'hunk' or not old or not new:
                raise ValueError
            pending = 'hunk'
            index += 1
            path = old if new == '/dev/null' else new
            if new == '/dev/null' and (TEST.search(old) or old.endswith('CONSTRAINTS.md')):
                findings.append(dict(rule='deleted test or constraints', path=old))
            continue
        header = HUNK.fullmatch(line)
        if not header or not path:
            raise ValueError
        hunks += 1
        old_count, new_count = int(header[2] or 1), int(header[4] or 1)
        number = int(header[3])
        if old_count == new_count == 0:
            raise ValueError
        pending = None
        thresholds = {}
        scopes = {'-': [], '+': []}
        assertions = 0
        while old_count or new_count:
            if index >= len(lines):
                raise ValueError
            change = lines[index]
            index += 1
            if change.startswith('\\ No newline at end of file'):
                continue
            if not change or change[0] not in ' +-':
                raise ValueError
            added, removed = change[0] == '+', change[0] == '-'
            old_count -= not added
            new_count -= not removed
            if min(old_count, new_count) < 0:
                raise ValueError
            if added:
                for name, pattern in [('skip or focus', SKIP), ('suppression', SUPPRESS)]:
                    if pattern.search(change):
                        findings.append(dict(rule=name, path=path, line=number))
            # A unified diff is two input streams. Context advances both, even
            # when a reordered block has a different parent on each side.
            text = change[1:].strip()
            if (added or removed) and re.match(r'^[-+]\s*(?:assert\b|expect\s*\(|self\.assert\w+\()', change):
                assertions += 1 if added else -1
            if text and not text.startswith('#'):
                indent = len(change[1:]) - len(change[1:].lstrip())
                for side in ('-+' if change[0] == ' ' else change[0]):
                    stack = scopes[side]
                    while stack and stack[-1][0] >= indent:
                        stack.pop()
                    if re.fullmatch(r'[^:#]+:\s*(?:\{\s*)?(?:#.*)?', text):
                        stack.append((indent, text.partition(':')[0].strip()))
                    record_thresholds(change[1:], side, stack, thresholds)
            number += not removed
        if assertions < 0:
            findings.append(dict(rule='fewer assertions', path=path, hunk=int(header[3])))
        for (_, metric), (before, after) in thresholds.items():
            if len(before) > len(after) or any(b > a for b, a in zip(before, after)):
                findings.append(dict(rule='coverage threshold removed or lowered', metric=metric,
                                     path=path, hunk=int(header[3])))
    if not hunks or pending:
        raise ValueError
    return dict(hunks=hunks, findings=findings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operation', choices=('floor', 'ideas'))
    args = parser.parse_args()
    try:
        if args.operation == 'ideas':
            result = ideas()
        else:
            raw = sys.stdin.buffer.read(4194305)
            if len(raw) > 4194304 or b'\0' in raw:
                raise ValueError
            result = floor(raw.decode().splitlines())
    except (ValueError, OSError):
        parser.error('expected writable, unlinked docs directories or a complete UTF-8 unified text diff (4 MiB max)')
    print(json.dumps(result))
    return int(bool(result.get('findings')))


if __name__ == '__main__':
    sys.exit(main())
