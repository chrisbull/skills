"""Initialize a new planning workspace under the working directory, never an existing one."""
import json
import sys
from datetime import date
from pathlib import Path


def field(data, key, limit):
    value = data.get(key) if isinstance(data, dict) else None
    if not isinstance(value, str) or not value.strip() or len(value) > limit or not value.isprintable():
        raise ValueError(key)
    return value.strip()


def initialize(data):
    name = field(data, 'name', 120)
    seed = field(data, 'description', 4096)
    today = date.today().isoformat()
    content = {
        'core.md': (f'---\nversion: 1\nname: {json.dumps(name, ensure_ascii=False)}\n---\n\n'
                    f'# {name}\n\n## Seed Description\n\n{seed}\n\n## Core\n'),
        'plan.md': (f'---\nversion: 1\nlast_assessed: {today}\n---\n\n# Plan\n\n'
                    '## Current Focus\n\nDefine the audience and the problem.\n\n'
                    '## Steps\n\n- [ ] Identify the audience and their current workaround.\n\n'
                    f'## Log\n\n### {today}\n\nProject initialized.\n')
    }
    # Exclusive creation rejects existing directories, files and dangling symlinks.
    root = Path('startup')
    root.mkdir(mode=0o700)
    for subdir in ('hypotheses', 'competitors', 'research', 'interviews', 'interview-scripts'):
        (root / subdir).mkdir(mode=0o700)
    for filename, text in content.items():
        with (root / filename).open('x', encoding='utf-8') as out:
            out.write(text)


if __name__ == '__main__':
    try:
        raw = sys.stdin.buffer.read(65537)
        if len(raw) > 65536:
            raise ValueError('size')
        initialize(json.loads(raw.decode('utf-8')))
    except (ValueError, RecursionError):
        sys.exit('Provide a JSON object with one-line name and description fields.')
    except FileExistsError:
        sys.exit('Workspace path already exists. Inspect it and resume manually; do not overwrite it.')
    except OSError:
        sys.exit('Could not complete initialization. Inspect any partial workspace before continuing.')
    print('Created startup/core.md and startup/plan.md.')
