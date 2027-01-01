"""Print one numbered Markdown task from a supplied plan, without running it."""
import re
import sys


ID = r'[a-zA-Z0-9]+(?:\.[a-zA-Z0-9]+)*'
TASK = re.compile(r'Task[ \t]+(' + ID + r')(?=[:.) \t]|$)')
HEADING = re.compile(r' {0,3}(#{1,6})[ \t]+(.*)')
FENCE = re.compile(r' {0,3}(`{3,}|~{3,})')


def headings(lines):
    closing = None
    for index, line in enumerate(lines):
        if closing:
            if closing.fullmatch(line.rstrip('\r\n')):
                closing = None
            continue
        marker = FENCE.match(line)
        if marker:
            run = marker[1]
            closing = re.compile(r' {0,3}' + run[0] + '{' + str(len(run)) + r',}[ \t]*')
            continue
        heading = HEADING.fullmatch(line.rstrip('\r\n'))
        if heading:
            task = TASK.match(heading[2])
            number = task[1] if task and re.search('[0-9]', task[1]) else None
            yield index, len(heading[1]), number
    if closing:
        raise ValueError('unclosed code fence')


def select(plan, requested):
    if not re.fullmatch(ID, requested) or not re.search('[0-9]', requested):
        raise ValueError('expected a task ID such as 2, 2b or 2.1')
    lines = plan.splitlines(keepends=True)
    start = end = None
    for index, depth, number in headings(lines):
        if number == requested:
            if start is not None:
                raise ValueError('duplicate task ID')
            start, level = index, depth
        elif start is not None and end is None:
            # A deeper heading can still start the next task. Only a letter
            # or dotted suffix denotes a child: Task 10 is not part of Task 1.
            child = number and number.startswith(requested) and re.match(r'[.A-Za-z]', number[len(requested):])
            if depth <= level or (number and not child):
                end = index
    if start is None or not ''.join(lines[start + 1:end]).strip():
        raise ValueError('missing or empty task')
    card = ''.join(lines[start:end])
    if re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f\x7f-\x9f]|\r(?!\n)', card):
        raise ValueError('unsafe control character in task')
    return card


def main():
    try:
        if len(sys.argv) != 2:
            raise ValueError('usage: task_brief.py TASK_ID < plan.md')
        data = sys.stdin.buffer.read(2 * 1024 * 1024 + 1)
        if len(data) > 2 * 1024 * 1024:
            raise ValueError('plan exceeds 2 MiB')
        result = select(data.decode('utf-8-sig'), sys.argv[1])
    except (UnicodeError, OSError):
        print('task-brief: cannot read UTF-8 plan', file=sys.stderr)
        return 2
    except ValueError as error:
        print(f'task-brief: {error}', file=sys.stderr)
        return 2
    sys.stdout.buffer.write(result.encode('utf-8'))
    return 0


if __name__ == '__main__':
    sys.exit(main())
