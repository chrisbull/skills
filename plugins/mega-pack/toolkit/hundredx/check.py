"""Validate local JSON evidence on stdin; never import or evaluate the submitted model."""
import argparse
import json
import math
import re
import sys
from bisect import bisect_left
from collections import deque
from datetime import datetime, timezone


def require(ok, message):
    if not ok:
        raise ValueError(message)


def snapshot_path(data, path):
    for part in path.split('.'):
        require(part, 'invalid path: use nonempty dotted object keys')
        require(isinstance(data, dict) and part in data, 'missing path in response')
        data = data[part]
    return data


def snapshot(raw, args):
    # The transfer metadata must come from the approved caller, not a field in the response.
    if args.curl_status:
        raw, _, status = raw.rpartition(b'\n')
        require(re.fullmatch(rb'2[0-9]{2} 0', status), 'failed or missing transfer status')
    require(len(raw) <= 1024 ** 2, 'input exceeds 1 MiB')

    def number(text):
        value = float(text)
        require(math.isfinite(value), 'invalid JSON number')
        return value

    try:
        data = json.loads(raw.decode('utf-8'), object_pairs_hook=unique_keys, parse_float=number, parse_constant=number)
    except (UnicodeError, json.JSONDecodeError):
        raise ValueError('expected UTF-8 JSON') from None
    require(isinstance(data, dict), 'expected a JSON object')
    if args.array is not None:
        items = snapshot_path(data, args.array)
        require(isinstance(items, list) and items, 'expected a nonempty array')
    stamp = snapshot_path(data, args.field)
    fresh([{args.field: stamp}], args)


def fresh(rows, args):
    require(math.isfinite(args.max_age_hours) and args.max_age_hours > 0, 'expected positive hour limit')
    require(isinstance(rows, list) and rows, 'empty or missing records')
    now = datetime.now(timezone.utc)
    for n, row in enumerate(rows, 1):
        field = f'row {n}: {args.field}'
        value = row.get(args.field) if isinstance(row, dict) else None
        require(isinstance(value, str), f'{field} must be an ISO timestamp')
        try:
            timestamp = datetime.fromisoformat(value.removesuffix('Z') + ('+00:00' if value.endswith('Z') else ''))
        except ValueError:
            raise ValueError(f'{field}: invalid timestamp') from None
        require(timestamp.tzinfo is not None, f'{field}: missing timezone')
        hours = (now - timestamp).total_seconds() / 3600
        require(0 <= hours <= args.max_age_hours, f'{field} age {hours:.3f} hours outside 0–{args.max_age_hours}')
    print(f'pass: {len(rows)} timestamps')


def progress(states, rule):
    """All paths from the trigger must hit a goal, with no implicit fairness."""
    require(isinstance(rule, dict) and set(rule) == {'from', 'reach'}, 'invalid progress rule')
    source, goals = rule['from'], rule['reach']
    require(isinstance(source, str) and source in states and isinstance(goals, list) and goals and
            all(isinstance(g, str) and g in states for g in goals) and len(set(goals)) == len(goals),
            'expected a known trigger and distinct goal states')
    # Stop traversing a branch at its first goal. Iterative DFS keeps long chains bounded.
    safe = set(goals)
    if source in safe:
        return
    path = [source]
    active = {source: iter(states[source]['next'])}
    while path:
        key = path[-1]
        if states[key].get('terminal'):
            raise ValueError(' -> '.join(path) + ': terminal before goal')
        dest = next(active[key], None)
        if dest is None:
            safe.add(key)
            del active[key]
            path.pop()
        elif dest in active:
            raise ValueError(' -> '.join([*path, dest]) + ': cycle can avoid the goal')
        elif dest not in safe:
            path.append(dest)
            active[dest] = iter(states[dest]['next'])


def model(data):
    require(set(data) <= {'states', 'start', 'progress'}, 'unknown model field')
    rules = data.get('progress', [])
    if 'progress' in data:
        require(isinstance(rules, list) and 1 <= len(rules) <= 32, 'expected 1–32 progress rules')
    states, start = data.get('states'), data.get('start')
    require(isinstance(states, dict) and 1 <= len(states) <= 2000, 'expected 1–2000 states')
    require(isinstance(start, str) and start in states, 'missing start state')
    for key, state in states.items():
        require(re.fullmatch('[a-zA-Z0-9_.-]{1,64}', key) and isinstance(state, dict) and
                set(state) <= {'next', 'terminal', 'failure'}, 'invalid state')
        edges = state.get('next')
        require(isinstance(edges, list) and all(isinstance(e, str) and e in states for e in edges),
                f'{key}: expected a list of known successors')
        require(isinstance(state.get('terminal', False), bool) and not (edges and state.get('terminal')),
                f'{key}: invalid terminal')
        if 'failure' in state:
            reason = state['failure']
            require(isinstance(reason, str) and reason.strip() and reason.isprintable(), 'invalid failure reason')
    queue = deque([start])
    parent = {start: None}
    while queue:
        key = queue.popleft()
        state = states[key]
        if state.get('failure') or not (state['next'] or state.get('terminal')):
            path = [key]
            while parent[path[-1]] is not None:
                path.append(parent[path[-1]])
            raise ValueError(' -> '.join(reversed(path)) + ': ' + state.get('failure', 'deadlock'))
        for dest in state['next']:
            if dest not in parent:
                parent[dest] = key
                queue.append(dest)
    require(len(parent) == len(states), f'{len(states)-len(parent)} unreachable states')
    for rule in rules:
        progress(states, rule)
    print(f'pass: {len(parent)} reachable states, no marked failures or deadlocks, {len(rules)} progress rules')


def proof_ref(value):
    require(re.fullmatch(r'[0-9a-fA-F]{7,64}|`[^`\s][^`]*`|[\w./-]+\.[A-Za-z0-9_-]+(?::[1-9]\d*)?|'
                         r'-?\d+(?:\.\d+)?\s*(?:px|ms|s|%|fps|MB)', value),
            'expected proof: commit, command in backticks, file or measurement')
    return value


def explain(reason):
    require(' '.join(reason.casefold().rstrip('.!?').split()) not in
            ('', 'ok', 'blah', 'looks fine', 'looks fine to me', 'i disagree', 'unknown', 'none', 'n/a'),
            'explain the decision using the supplied proof')
    return reason


def review(data):
    """Check the structure of a reported round, never infer that a review took place."""
    def text(row, key):
        value = row.get(key)
        require(isinstance(value, str) and 0 < len(value) <= 1024 and value.isprintable()
                and value.strip().casefold() not in ('', 'ok', 'blah', 'unknown', 'none', 'n/a'),
                f'missing or invalid {key}')
        return value.strip()

    def indexed(key):
        rows = data.get(key)
        require(isinstance(rows, list) and len(rows) <= 500, f'invalid {key}')
        items = {}
        for row in rows:
            require(isinstance(row, dict), f'invalid {key} entry')
            name = text(row, 'id')
            require(re.fullmatch(r'F[1-9][0-9]{0,5}', name) and name not in items,
                    f'invalid or duplicate {key} ID')
            items[name] = row
        return items

    require(data.get('status') == 'complete', 'partial or unreviewed round')
    require(text(data, 'builder').casefold() != text(data, 'reviewer').casefold(),
            'self-review does not count as independent review')
    findings, decisions = indexed('findings'), indexed('decisions')
    require(data.get('no_findings', False) is (not findings),
            'unreviewed or contradictory report: require explicit no_findings for an empty round')
    require(findings.keys() == decisions.keys(), 'need exactly one decision per finding')
    deferred = 0
    for name, finding in findings.items():
        severity = finding.get('severity', 'blocker')
        require(severity in ('blocker', 'major', 'minor'), f'{name}: invalid severity')
        row = decisions[name]
        action = row.get('action')
        require(action in ('accept', 'reject', 'defer'), f'{name}: invalid action')
        try:
            explain(text(row, 'reason'))
            proof_ref(text(row, 'proof'))
        except ValueError as error:
            raise ValueError(f'{name}: {error}') from None
        if action == 'accept':
            require(row.get('passed') is True, f'{name}: fix has not passed a recheck')
            text(row, 'recheck')
        elif action == 'defer':
            require(severity != 'blocker', f'{name}: cannot defer a blocker')
            text(row, 'cost')
            deferred += 1
    return len(findings), deferred


def grind(data):
    """Derive a stop decision from supplied, reviewed rounds. Never start a reviewer."""
    rounds = data.get('rounds')
    require(isinstance(rounds, list) and 1 <= len(rounds) <= 15, 'expected 1 to 15 reviewed rounds')
    seen, best, stalls = set(), None, 0
    result = 'continue'
    builder = None
    for index, item in enumerate(rounds, 1):
        require(result == 'continue', 'rounds after a terminal decision')
        require(isinstance(item, dict) and type(item.get('round')) is int and item['round'] == index,
                'expected consecutive round numbers starting at 1')
        require(item.get('lens') in ('code', 'ui', 'ship') and type(item.get('ready')) is bool,
                'each round requires a lens and explicit boolean readiness')
        count, _ = review(item)
        writer = item['builder'].strip().casefold()
        reviewer = item['reviewer'].strip().casefold()
        if builder is None:
            builder = writer
        require(writer == builder and reviewer not in seen, 'expected one builder and fresh reviewer session IDs')
        seen.add(reviewer)
        if item['lens'] == 'ship':
            # Rejected and fixed findings count until a fresh judge drops them.
            serious = sum(f.get('severity', 'blocker') != 'minor' for f in item['findings'])
            score = (serious, count)
            if best is None or score < best:
                best, stalls = score, 0
            else:
                stalls += 1
            # A rechecked fix changed the product after this review, even for a minor issue.
            changed = any(d['action'] == 'accept' for d in item['decisions'])
            if item['ready'] and not serious and not changed:
                result = 'green'
            elif stalls >= 3:
                result = 'stalled'
        if index == 15 and result == 'continue':
            result = 'limit'
    print(json.dumps(dict(result=result, rounds=len(rounds), stalled_tests=stalls, ship_tested=best is not None,
                          notice='Reported evidence only. Verify the original reviews; not permission to ship.')))


def tally(data, *, planned=None):
    """Validate complete pairs. A partial tally can never be scored as a full run."""
    require(isinstance(data, dict) and data.keys() == {'model', 'controls', 'pairs'},
            'expected model, controls and pairs')
    model, controls, pairs = data['model'], data['controls'], data['pairs']
    require(isinstance(model, str) and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_./:-]{0,127}', model),
            'expected one model ID')
    require(isinstance(controls, list) and len(controls) == 2 and all(type(c) is bool for c in controls),
            'expected two boolean control outcomes')
    if planned is None:
        require(isinstance(pairs, list) and len(pairs) in (3, 20), 'expected three pilot or twenty full pairs')
    else:
        require(type(planned) is int and planned in (3, 20) and isinstance(pairs, list) and 0 < len(pairs) < planned,
                'expected fewer observed pairs than planned')
    counts = dict(on=0, off=0, ties=0, flips=0, failed=0)
    seen = set()
    for row in pairs:
        require(isinstance(row, dict) and row.keys() == {'brief', 'first_on', 'votes'}, 'invalid pair')
        name, first, votes = row['brief'], row['first_on'], row['votes']
        require(isinstance(name, str) and re.fullmatch(r'[a-z0-9][a-z0-9-]{0,63}', name) and name not in seen,
                'expected distinct brief IDs')
        seen.add(name)
        require(type(first) is bool and isinstance(votes, list) and len(votes) == 2 and
                all(vote in ('A', 'B', 'tie', 'failed') for vote in votes), 'invalid votes or ordering')
        if 'failed' in votes:
            bucket = 'failed'
        elif 'tie' in votes:
            bucket = 'ties'
        elif votes[0] == votes[1]:
            bucket = 'flips'  # Same position picked after swapping A and B.
        else:
            bucket = 'on' if (votes[0] == 'A') == first else 'off'
        counts[bucket] += 1
    return counts


def limits(size, controls, on, off):
    n = on + off
    tail = sum(math.comb(n, i) for i in range(min(on, off) + 1))
    p = min(1, 2 * tail / 2**n)
    reasons = [reason for blocked, reason in (
        (size != 20, 'pilot'), (not all(controls), 'control failed'),
        (n < 6, 'fewer than six decisive pairs'), (on <= off, 'no positive lead'),
        (p >= 0.05, 'two-sided p >= 0.05')) if blocked]
    return p, reasons


def paired(data):
    counts = tally(data)
    p, reasons = limits(len(data['pairs']), data['controls'], counts['on'], counts['off'])
    return dict(model=data['model'], counts=counts, decisive=counts['on'] + counts['off'], two_sided_p=p,
                reasons=reasons, verdict='not shown' if reasons else 'ahead', basis='supplied ballots only')


def gallery(data):
    """Render supplied evidence only; never infer a stop or score incomplete pairs."""
    require(data.keys() in ({'ballots', 'score'}, {'ballots', 'stop'}), 'gallery needs ballots and either score or stop')
    ballots = data['ballots']
    if 'score' in data:
        score = paired(ballots)
        require(json.dumps(data['score'], sort_keys=True) == json.dumps(score, sort_keys=True),
                'score does not match the supplied ballots')
        counts = score['counts']
        lines = ['Verdict: ' + score['verdict'], 'Stop: not recorded']
    else:
        stop = data['stop']
        require(isinstance(stop, dict) and stop.keys() == {'receipt', 'reason', 'planned'}
                and type(stop['planned']) is int and isinstance(stop['receipt'], str)
                and re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_.:-]{0,95}', stop['receipt'])
                and stop['reason'] in ('ahead-unreachable', 'owner-stop', 'blocked', 'budget', 'safety'),
                'expected an explicit stop receipt, planned size and reason')
        planned = stop['planned']
        counts = tally(ballots, planned=planned)
        size = len(ballots['pairs'])
        if stop['reason'] == 'ahead-unreachable':
            # Even winning every remaining pair must fail the full-run criteria.
            _, reasons = limits(planned, ballots['controls'], counts['on'] + planned - size, counts['off'])
            require(planned == 20 and reasons, 'remaining pairs could still change the verdict or pilot was ineligible')
        lines = [f'Incomplete: {size} of {planned} pairs; no score.', 'Stop: {reason} ({receipt})'.format(**stop)]
    lines += [f"Decisive pairs: {counts['on'] + counts['off']} (six required, not sufficient).", '',
              'Supplied observations only. Host identity, independence and stop receipts are not authenticated.',
              '', '```json', json.dumps(data, indent=2), '```', '']
    return '\n'.join(lines)


PROMPT = ('brief', 'read first', 'goal', 'rules', 'riskiest unknown', 'asks', 'scope', 'test material',
          'do not', 'assumptions', 'properties', 'must not break', 'moment', 'judge focus')
OPTIONAL = {'read first', 'test material', 'do not', 'assumptions', 'properties'}
MODIFIER = re.compile(r'\b(?:overnight|cook|grind|mock[- ]?up|solo|wrap[- ]?up|no +verification|'
                      r'[0-9]+ +(?:versions?|rounds?|hours?|subagents?))\b', re.I)


def modifier_hits(lines, first_line):
    # Fold a single soft break, even in fences. Keep blank paragraph boundaries
    # and replace one character with one so offsets still map to source lines.
    text = '\n'.join(line.strip() for line in lines)
    breaks = [m.start() for m in re.finditer('\n', text)]
    folded = re.sub(r'(?<=\S)\n(?=\S)', ' ', text)
    for match in MODIFIER.finditer(folded):
        start = first_line + bisect_left(breaks, match.start())
        end = first_line + bisect_left(breaks, match.end() - 1)
        yield start, end, match[0].casefold()


def line_span(start, end):
    return str(start) if start == end else f'{start}-{end}'


def quote_only(raw, selected, sections, first_lines, where):
    """Emit data only, never Markdown. Each original line gets one physical JSON output line."""
    source = raw.decode('utf-8-sig').splitlines(keepends=True)
    quoted = []
    print('Inert JSON attachment only; never paste as live directions or send to a host.', file=sys.stderr)
    for key in selected:
        first = first_lines[key]
        offset = len(quoted) + 2 - first  # One header line, then one JSON string per line.
        for start, end, word in modifier_hits(sections[key], first):
            print(f'warning: source line {line_span(start, end)} '
                  f'(output line {line_span(start + offset, end + offset)}): {word}', file=sys.stderr)
        quoted.extend(source[first - 1:first - 1 + len(sections[key])])
    # Encode all untrusted strings, including labels and original line endings, as JSON values.
    print('{"kind":"quote-only","executable":false,"where":' + json.dumps(where) + ',"lines":[')
    print(',\n'.join(map(json.dumps, quoted)))
    print(']}')


def prompt(raw, args):
    """Inspect a reviewed Markdown brief on stdin. No file reads or destination writes."""
    transfer = args.export or args.quote_only
    require(not transfer or args.reviewed, 'printing requires --reviewed')
    require(not args.quote_only or args.with_brief, 'quoting owner words requires --with-brief')
    require(transfer or not (args.where is not None or args.with_brief), 'destination options require a transfer mode')
    if args.where is not None:
        require(re.fullmatch(r'(?:~/)?[A-Za-z0-9_./ -]{1,256}', args.where) and args.where.strip()
                and '..' not in args.where and '.env' not in args.where.lower(), 'invalid destination label')
    sections, counted, first_lines = {}, {}, {}
    current = fence = None
    for n, line in enumerate(raw.decode('utf-8-sig').splitlines(), 1):
        require(len(line) <= 4096 and (not line or line.isprintable()), 'expected printable lines up to 4096 characters')
        body = line.strip()
        heading = None if fence else re.fullmatch(r'## +(.+)', body)
        if heading:
            current = heading[1].strip().casefold()
            require(current in (*PROMPT, 'stack and run', 'modifiers', 'pre-flight') and current not in sections,
                    f'unknown or duplicate heading at line {n}')
            sections[current], counted[current], first_lines[current] = [line], [], n
            continue
        if current is None:
            require(not body or body.startswith('# '), f'expected a section at line {n}')
            continue
        sections[current].append(line)
        if fence:
            if len(body) >= len(fence) and not body.strip(fence[0]):
                fence = None
        elif marker := re.match(r'(`{3,}|~{3,})', body):
            fence = marker[1]
        elif body and not body.startswith('#'):
            require('<!--' not in body and '-->' not in body, f'remove HTML comments at line {n}')
            content = re.sub(r'^(?:[-*+]|[0-9]+[.)])(?: +|$)', '', body).strip()
            if content and not (current == 'asks' and re.match(r'(?:\(dropped\)|dropped:|\[dropped\])', content, re.I)):
                counted[current].append(content)
    require(not fence, 'unclosed code fence')
    omitted = set()
    for key in PROMPT:
        lines = counted.get(key, [])
        require(lines, 'missing or empty section: ' + key)
        if any(re.match(r'^none\b', line, re.I) for line in lines):
            reason = re.fullmatch(r'none: +(.+)', lines[0], re.I)
            require(key in OPTIONAL and len(lines) == 1 and reason and reason[1].casefold() not in ('n/a', 'none'),
                    'expected an applicable section or a specific reason: ' + key)
            omitted.add(key)
        else:
            minimum = {'rules': 3, 'asks': 3, 'properties': 3, 'judge focus': 2}.get(key, 1)
            require(len(lines) >= minimum, f'{key}: need at least {minimum} content lines')
    require(any('?' in line for line in counted['riskiest unknown']), 'riskiest unknown needs a question')
    if not transfer:
        flagged = {n for key, lines in sections.items()
                   for start, end, _ in modifier_hits(lines, first_lines[key]) for n in range(start, end + 1)}
        print(json.dumps(dict(counts={k: len(counted[k]) for k in PROMPT if k not in omitted},
                              modifier_lines=sorted(flagged), omitted=sorted(omitted))))
        return
    if not args.with_brief:
        omitted.add('brief')
    selected = [key for key in sections if key in PROMPT and key not in omitted]
    problems = []
    if args.where and (words := sorted({word.casefold() for word in MODIFIER.findall(args.where)})):
        problems.append('--where (output line 1): ' + ', '.join(words))
    if args.quote_only:
        require(not problems, 'resolve mode words in destination label:\n' + '\n'.join(problems))
        return quote_only(raw, selected, sections, first_lines, args.where)
    for key in selected:
        for start, end, word in modifier_hits(sections[key], first_lines[key]):
            problems.append(f'source line {line_span(start, end)}: {word}')
    if problems:
        raise ValueError('resolve mode words before export:\n' + '\n'.join(problems))
    output = '\n\n'.join('\n'.join(sections[key]).rstrip() for key in selected)
    if args.where:
        output = 'Working folder: ' + args.where + '\n\n' + output
    print(output)


def unique_keys(pairs):
    obj = {}
    for key, value in pairs:
        require(key not in obj, 'duplicate key in evidence')
        obj[key] = value
    return obj


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    commands = cli.add_subparsers(dest='command', required=True)
    age = commands.add_parser('fresh', help='check timestamps on each row, using literal keys')
    envelope = commands.add_parser('snapshot', allow_abbrev=False, help='check one response timestamp and optional array, using dotted keys')
    envelope.add_argument('--curl-status', action='store_true', help=r'require a final curl -w "\n%%{response_code} %%{exitcode}" trailer')
    for parser in (age, envelope):
        parser.add_argument('--array')
        parser.add_argument('--field', default='updated_at')
        parser.add_argument('--max-age-hours', type=float, default=24)
    commands.add_parser('model')
    commands.add_parser('review')
    commands.add_parser('grind')
    commands.add_parser('paired')
    commands.add_parser('gallery')
    brief = commands.add_parser('prompt', allow_abbrev=False, help='check reviewed Markdown from stdin')
    mode = brief.add_mutually_exclusive_group()
    mode.add_argument('--print', dest='export', action='store_true')
    mode.add_argument('--quote-only', action='store_true', help='inert reviewed JSON attachment, not a prompt')
    brief.add_argument('--reviewed', action='store_true')
    brief.add_argument('--with-brief', action='store_true')
    brief.add_argument('--where')
    args = cli.parse_args()
    if args.command == 'snapshot':
        # Allow six trailer bytes and still detect an overlong input.
        return snapshot(sys.stdin.buffer.read(1024 ** 2 + 7), args)
    raw = sys.stdin.buffer.read(1024 ** 2 + 1)
    require(len(raw) <= 1024 ** 2, 'input exceeds 1 MiB')
    if args.command == 'prompt':
        return prompt(raw, args)
    data = json.loads(raw, object_pairs_hook=unique_keys)
    require(isinstance(data, dict), 'expected a JSON object')
    if args.command == 'fresh':
        fresh(data.get(args.array) if args.array else [data], args)
    elif args.command == 'review':
        count, deferred = review(data)
        print(f'complete record: {count} findings, {deferred} deferred; verify the supplied evidence separately')
    elif args.command == 'grind':
        grind(data)
    elif args.command == 'paired':
        print(json.dumps(paired(data)))
    elif args.command == 'gallery':
        print(json.dumps(gallery(data)))
    else:
        model(data)


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OverflowError, RecursionError) as error:
        sys.exit(f'FAIL: {error}')
