"""Turn reviewed JSON on stdin into passive visual source on stdout. See START.md."""
import argparse
from datetime import date
from decimal import Decimal
import json
import os
from pathlib import Path
import re
import sys
from xml.etree import ElementTree as ET

# Under -I load only the trusted sibling tools, never modules in the output folder.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import deck
import render
from render import require

LIMIT = 1024 ** 2


def unique(pairs):
    obj = dict(pairs)
    require(len(obj) == len(pairs), 'duplicate JSON field')
    return obj


def fields(obj, required, optional=''):
    require(isinstance(obj, dict), 'expected an object')
    missing = set(required.split()) - obj.keys()
    require(not missing, 'missing field: ' + ', '.join(sorted(missing)))
    require(not obj.keys() - set((required + ' ' + optional).split()), 'unexpected field')


def items(obj, key, low, high):
    values = obj[key]
    require(isinstance(values, list) and low <= len(values) <= high, f'{key}: expected {low}–{high} entries')
    return values


def text(value, field):
    require(isinstance(value, str) and value.strip(), f'{field}: expected nonempty text')
    return value


def ident(obj):
    key = text(obj['id'], 'id')
    require(render.TOKEN.fullmatch(key), 'invalid id')
    return key


def add(parent, tag, content=None, **attrs):
    node = ET.SubElement(parent, tag, attrs)
    node.text = content
    return node


def numeric(value):
    # HTML meters use :g; don't silently round the supplied observations or scale.
    require(type(value) in (int, Decimal) and 0 <= value < float('inf') and
            Decimal(f'{float(value):g}') == value, 'expected a nonnegative number with up to six significant digits')
    return str(value)


def figure(parent, spec):
    frame = add(parent, 'figure')
    if isinstance(spec, dict) and 'bars' in spec:
        fields(spec, 'caption max bars', 'unit')
        chart = add(frame, 've-bars', max=numeric(spec['max']))
        if 'unit' in spec:
            chart.set('unit', text(spec['unit'], 'unit'))
        for bar in items(spec, 'bars', 1, 5):
            fields(bar, 'label value')
            add(chart, 've-bar', text(bar['label'], 'label'), value=numeric(bar['value']))
    else:
        fields(spec, 'caption label nodes edges')
        chart = add(frame, 've-flow', label=text(spec['label'], 'label'))
        nodes = items(spec, 'nodes', 2, 4)
        edges = items(spec, 'edges', len(nodes)-1, len(nodes)-1)
        for i, node in enumerate(nodes):
            fields(node, 'id label')
            add(chart, 've-node', text(node['label'], 'label'), id=ident(node), at=f'{i} 0')
            if i:
                add(chart, 've-edge', label=text(edges[i-1], 'edge'), to=node['id'], **{'from': nodes[i-1]['id']})
    add(frame, 'figcaption', text(spec['caption'], 'caption'))


def choices(spec, low=2, high=12):
    result = {}
    for option in items(spec, 'options', low, high):
        fields(option, 'id label')
        key, label = ident(option), ' '.join(text(option['label'], 'label').split())
        require(key not in result and label not in result.values(), 'duplicate option id or label')
        result[key] = label
    return result


def decision(parent, spec, options=None, answer=None):
    if options is None:
        fields(spec, 'id question options', 'multi suggested')
        options = choices(spec)
    else:
        fields(spec, 'id question', 'suggested')
    ask = add(parent, 've-ask', id=ident(spec), q=text(spec['question'], 'question'))
    require(isinstance(spec.get('multi', False), bool), 'multi must be boolean')
    if spec.get('multi'):
        ask.set('multi', '')
    suggested = spec.get('suggested')
    if 'suggested' in spec:
        require(not spec.get('multi') and isinstance(suggested, str) and suggested in options,
                'suggested must be an existing option ID on a single-choice decision')
    if answer is not None:
        require(not spec.get('multi') and answer in options, 'answer must identify a single-choice option')
        suggested = answer
    for key, label in options.items():
        option = add(ask, 've-opt', label, value=key)
        if key == suggested:
            option.set('default', '')


def evidence(parent, spec, comparison=False):
    if isinstance(spec, dict) and 'unknown' in spec:
        fields(spec, 'unknown')
        add(parent, 'p', 'Unknown: ' + text(spec['unknown'], 'unknown'), **{'class': 'eyebrow'})
        return False
    fields(spec, 'fact source date' + (' impact' if comparison else ''), 'status' if comparison else '')
    if 'status' in spec:
        status = spec['status']
        require(status in ('ok', 'warn', 'risk'), 'status must be ok, warn or risk')
        add(parent, 'span', 'OK' if status == 'ok' else status.title(), **{'class': 'chip ' + status})
    when = text(spec['date'], 'date')
    require(date.fromisoformat(when).isoformat() == when, 'expected date YYYY-MM-DD')
    add(parent, 'p', 'Observed: ' + text(spec['fact'], 'fact'))
    add(add(parent, 'p'), 'small', text(spec['source'], 'source') + ' · ' + when)
    if comparison:
        add(parent, 'p', 'Impact: ' + text(spec['impact'], 'impact'))
    return True


def compare(main, spec):
    options = choices(spec, 2, 2)
    if 'figures' in spec:
        charts = spec['figures']
        require(isinstance(charts, dict) and charts.keys() == options.keys(), 'figures must match both option IDs')
        pair = add(main, 'div', **{'class': 'visual-pair'})
        for key, label in options.items():
            option = add(pair, 'section')
            add(option, 'h2', label)
            figure(option, charts[key])
    table = add(add(main, 'div', **{'class': 've-table'}), 'table')
    header = add(add(table, 'thead'), 'tr')
    for label in options.values():
        add(header, 'th', label, scope='col')
    verified = False
    for row in items(spec, 'rows', 1, 32):
        fields(row, 'criterion cells')
        cells = row['cells']
        require(isinstance(cells, dict) and cells.keys() == options.keys(), 'cells must match the option IDs')
        group = add(table, 'tbody')
        add(add(group, 'tr'), 'th', text(row['criterion'], 'criterion'), scope='rowgroup', colspan='2')
        tr = add(group, 'tr')
        checked = [evidence(add(tr, 'td'), cells[key], True) for key in options]
        verified |= all(checked)
    require(verified, 'supply verified evidence for both options on at least one criterion')
    if 'recommendation' in spec:
        rec, ask = spec['recommendation'], spec.get('decision')
        fields(rec, 'reason reverse')
        key = ask.get('suggested') if isinstance(ask, dict) else None
        require(isinstance(key, str) and key in options, 'a recommendation needs a valid decision.suggested ID')
        add(main, 'h2', 'Recommend: ' + options[key])
        add(main, 'p', text(rec['reason'], 'reason'))
        add(main, 'p', 'Reconsider if ' + text(rec['reverse'], 'reverse'))
    if 'decision' in spec:
        decision(main, spec['decision'], options)


def revision(item, claim):
    # A reviewed, structured edit, never a parser for pasted instructions or defaults.
    change = claim['revision']
    fields(change, 'number previous reason', 'answer')
    number = change['number']
    require(type(number) is int and number >= 2, 'revision number must be an integer starting at 2')
    before = text(change['previous'], 'previous').strip()
    after = text(claim['proposal'], 'proposal').strip()
    require(before != after and not re.fullmatch(r'(?:✎\s*)?\(?was:.*|\((?:not opened; default kept|kept as proposed)\)',
                                                 after, re.I | re.S), 'revision needs a new proposal, not a reply marker')
    item.set('rev', str(number))
    note = add(item, 've-revision', v=str(number))
    add(note, 'p', f'Revision {number}: {before} → {after}')
    add(note, 'p', 'Reason: ' + text(change['reason'], 'reason'))
    if 'answer' in change:
        require('decision' in claim, 'answer needs a single-choice decision')
        key = text(change['answer'], 'answer')
        add(note, 'p', f'Prior answer: {key}. Not approval to implement.')
        return key


def slide_layout(slide):
    layout = slide.get('layout', 'standard')
    require(layout in ('standard', 'statement', 'split'), 'unknown slide layout')
    require(layout != 'split' or 'figure' in slide, 'split layout requires a figure')
    require(layout != 'statement' or 'figure' not in slide, 'statement layout takes no figure')
    return layout


def storyboard(spec):
    """Join reviewed source rows to ordered slides before constructing any markup."""
    inventory, notes = {}, {}
    for row in items(spec, 'inventory', 1, 1600):
        fields(row, 'id source decision reason')
        key = ident(row)
        require(key not in inventory, f'duplicate inventory ID: {key}')
        inventory[key] = {**row, 'slides': []}
        note = ' '.join(text(row[k], k).strip() for k in ('decision', 'reason', 'source'))
        # Bound reuse before expanding the same row on many slides.
        require(len(note) <= 512, f'{key}: shorten the decision, reason and source to 512 characters')
        notes[key] = note

    headings, slides = set(), []
    for number, slide in enumerate(items(spec, 'slides', 1, 200), 1):
        fields(slide, 'title items', 'text figure layout')
        title = text(slide['title'], 'title')
        heading = ' '.join(title.casefold().split())
        require(heading not in headings and not heading.endswith(('?', '？')),
                f'slide {number}: give each slide a distinct takeaway heading, not a question')
        headings.add(heading)
        keys = items(slide, 'items', 1, 8)
        for key in keys:
            require(isinstance(key, str) and key in inventory, f'slide {number}: unknown inventory item')
            destinations = inventory[key]['slides']
            require(number not in destinations, f'slide {number}: duplicate item {key}')
            destinations.append(number)
        entry = dict(number=number, title=title, layout=slide_layout(slide), items=keys)
        if 'text' in slide:
            entry['text'] = text(slide['text'], 'text')
        if 'figure' in slide:
            chart = slide['figure']
            require(isinstance(chart, dict), f'slide {number}: expected a figure')
            entry['caption'] = text(chart.get('caption'), 'caption')
        slides.append(entry)
    missing = [key for key, row in inventory.items() if not row['slides']]
    require(not missing, 'unmapped inventory items: ' + ', '.join(missing))
    return dict(title=spec['title'], inventory=list(inventory.values()), slides=slides), notes


def build(mode, spec, *, plan_only=False):
    required = {'page': 'figure', 'compare': 'options rows', 'plan': 'claims', 'deck': 'slides'}
    optional = {'page': 'text', 'compare': 'decision figures recommendation', 'plan': 'figure', 'deck': 'inventory'}
    fields(spec, 'title ' + required[mode], 'register ' + optional[mode])
    title = text(spec['title'], 'title')
    require(not plan_only or 'inventory' in spec, '--storyboard requires a deck with an inventory')
    notes = {}
    if 'inventory' in spec:
        plan, notes = storyboard(spec)
        if plan_only:
            return (json.dumps(plan, ensure_ascii=False, indent=2) + '\n').encode('utf-8')
    root = ET.Element('html', {'lang': 'en', 'data-register': text(spec.get('register', 'instrument'), 'register')})
    add(add(root, 'head'), 'title', title)
    main = add(add(root, 'body'), 'main')
    if mode != 'deck':
        add(main, 'h1', title)
    if 'figure' in spec:
        figure(main, spec['figure'])
    if mode == 'page' and 'text' in spec:
        add(main, 'p', text(spec['text'], 'text'))
    elif mode == 'compare':
        compare(main, spec)
    elif mode == 'plan':
        for claim in items(spec, 'claims', 1, 32):
            fields(claim, 'id proposal check evidence', 'decision revision')
            item = add(main, 've-claim', id=ident(claim))
            add(item, 'h2', 'Proposed: ' + text(claim['proposal'], 'proposal'))
            evidence(item, claim['evidence'])
            add(item, 'p', 'Check: ' + text(claim['check'], 'check'))
            answer = revision(item, claim) if 'revision' in claim else None
            if 'decision' in claim:
                decision(item, claim['decision'], answer=answer)
    elif mode == 'deck':
        for i, slide in enumerate(items(spec, 'slides', 1, 200), 1):
            if not notes:
                fields(slide, 'title', 'text figure layout')
            layout = slide_layout(slide)
            section = add(main, 'section', **{'class': 'slide' if layout == 'standard' else 'slide ' + layout})
            add(section, 'h1' if i == 1 else 'h2', text(slide['title'], 'title'))
            # Keep all evidence in the text column, outside figures lost by text-only exports.
            body = add(section, 'div') if notes else section
            if 'text' in slide:
                add(body, 'p', text(slide['text'], 'text'))
            for key in slide.get('items', []):
                add(body, 'p', notes[key])
            if 'figure' in slide:
                figure(section, slide['figure'])
    ET.indent(root)
    source = '<!DOCTYPE html>\n' + ET.tostring(root, encoding='unicode', short_empty_elements=False) + '\n'
    data = source.encode('utf-8')
    require(len(data) <= LIMIT, 'source exceeds 1 MiB')
    parser = render.Source()
    render.page(parser.parse(source), parser.lines)
    if mode == 'deck':
        # Validate native layout against the original figures, not page()'s generated HTML.
        for i, section in enumerate(deck.sections(root), 1):
            deck.slide(section, i, deck.drawing(section, i, render))
    return data


if __name__ == '__main__':
    cli = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    cli.add_argument('mode', choices=['page', 'compare', 'plan', 'deck'])
    output = cli.add_mutually_exclusive_group()
    output.add_argument('--source', help='write a new local .src.html filename instead of stdout')
    output.add_argument('--storyboard', action='store_true', help='deck only: check inventory and print the JSON plan, not HTML')
    args = cli.parse_args()
    try:
        data = sys.stdin.buffer.read(LIMIT + 1)
        require(len(data) <= LIMIT, 'JSON exceeds 1 MiB')
        spec = json.loads(data.decode('utf-8'), object_pairs_hook=unique, parse_float=Decimal)
        source = build(args.mode, spec, plan_only=args.storyboard)
        if args.source is None:
            sys.stdout.buffer.write(source)
        else:
            require(re.fullmatch(r'[\w][\w. -]*\.src\.html', args.source), 'expected a local .src.html filename')
            with os.fdopen(os.open(args.source, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as stream:
                stream.write(source)
    except (OSError, ValueError, ArithmeticError, RecursionError) as error:
        sys.exit(f'Error: {error}')
