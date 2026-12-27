"""Turn reviewed JSON on stdin into passive visual source on stdout. See START.md."""
import argparse
from datetime import date
from decimal import Decimal
import json
from pathlib import Path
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


def decision(parent, spec, options=None):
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
    for key, label in options.items():
        option = add(ask, 've-opt', label, value=key)
        if key == suggested:
            option.set('default', '')


def evidence(parent, spec, comparison=False):
    if isinstance(spec, dict) and 'unknown' in spec:
        fields(spec, 'unknown')
        add(parent, 'p', 'Unknown: ' + text(spec['unknown'], 'unknown'), **{'class': 'eyebrow'})
        return False
    fields(spec, 'fact source date' + (' impact' if comparison else ''))
    when = text(spec['date'], 'date')
    require(date.fromisoformat(when).isoformat() == when, 'expected date YYYY-MM-DD')
    add(parent, 'p', 'Observed: ' + text(spec['fact'], 'fact'))
    add(add(parent, 'p'), 'small', text(spec['source'], 'source') + ' · ' + when)
    if comparison:
        add(parent, 'p', 'Impact: ' + text(spec['impact'], 'impact'))
    return True


def compare(main, spec):
    options = choices(spec, 2, 2)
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
    if 'decision' in spec:
        decision(main, spec['decision'], options)


def build(mode, spec):
    required = {'page': 'figure', 'compare': 'options rows', 'plan': 'claims', 'deck': 'slides'}
    optional = {'page': 'text', 'compare': 'decision', 'plan': 'figure', 'deck': ''}
    fields(spec, 'title ' + required[mode], 'register ' + optional[mode])
    title = text(spec['title'], 'title')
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
            fields(claim, 'id proposal check evidence', 'decision')
            item = add(main, 've-claim', id=ident(claim))
            add(item, 'h2', 'Proposed: ' + text(claim['proposal'], 'proposal'))
            evidence(item, claim['evidence'])
            add(item, 'p', 'Check: ' + text(claim['check'], 'check'))
            if 'decision' in claim:
                decision(item, claim['decision'])
    elif mode == 'deck':
        for i, slide in enumerate(items(spec, 'slides', 1, 200), 1):
            fields(slide, 'title', 'text figure')
            section = add(main, 'section', **{'class': 'slide'})
            add(section, 'h1' if i == 1 else 'h2', text(slide['title'], 'title'))
            if 'text' in slide:
                add(section, 'p', text(slide['text'], 'text'))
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
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('mode', choices=['page', 'compare', 'plan', 'deck'])
    mode = cli.parse_args().mode
    try:
        data = sys.stdin.buffer.read(LIMIT + 1)
        require(len(data) <= LIMIT, 'JSON exceeds 1 MiB')
        spec = json.loads(data.decode('utf-8'), object_pairs_hook=unique, parse_float=Decimal)
        sys.stdout.buffer.write(build(mode, spec))
    except (OSError, ValueError, ArithmeticError, RecursionError) as error:
        sys.exit(f'Error: {error}')
