"""Render a bounded, passive visual source from stdin. No browser, fetches or source execution."""
import argparse
import json
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path


MAX_METERS = 256
TOKEN = re.compile(r'[a-zA-Z0-9][a-zA-Z0-9_.-]{0,39}')
TAGS = set('''html head title meta link body header main nav section footer aside article
    h1 h2 h3 h4 h5 h6 p span div ul ol li dl dt dd strong em b i s u small code pre blockquote
    q cite mark time kbd samp br hr a table thead tbody tfoot tr td th caption colgroup col
    details summary figure figcaption meter progress sub sup abbr address ins del
    svg title desc defs marker g path line polyline polygon rect circle ellipse text tspan use
    ve-flow ve-node ve-edge ve-bars ve-bar ve-waffle ve-files ve-why ve-quote ve-claim ve-revision ve-calls
    ve-ask ve-opt'''.split())
VOID = {'meta', 'link', 'br', 'hr', 'col'}
SVG_CASE = {k.lower(): k for k in ('viewBox', 'refX', 'refY', 'markerWidth', 'markerHeight', 'markerUnits', 'preserveAspectRatio')}
REGISTERS = {'paper', 'editorial', 'instrument', 'blueprint'}
CSS = '''
:root{--accent:#145973;--ink:#192c36;--paper:#fbfcfd;--s-4:1rem}
[data-register=blueprint]{--accent:#86ddff;--ink:#edf4ff;--paper:#112941}
[data-register=paper],[data-register=editorial]{--paper:#fffcf5;--accent:#8a341e;--face:Georgia,serif}
body{color:var(--ink);background:var(--paper);font:1.125rem/1.55 var(--face,system-ui,sans-serif);margin:0 auto;max-width:64rem;padding:clamp(1rem,5vw,4rem);overflow-wrap:anywhere}
h1,h2,h3{line-height:1.2;font-family:inherit;text-wrap:balance}p,li{max-width:65ch}a,.fig-n,.eyebrow{color:var(--accent)}
figure{margin:2rem 0}figcaption{padding:.5rem 0}pre,.frame,.ve-table{overflow:auto}table{border-collapse:collapse}td,th{border-bottom:1px solid;padding:.4rem .7rem}
.frame{container-type:inline-size}.flow-compact{display:none;margin:0;padding:0;list-style:none}
.flow-compact li{border-left:3px solid var(--accent);padding:.45rem .75rem;margin:.5rem 0;background:var(--paper)}
@container (width < 200px){.frame>.ve-svg{display:none}.frame>.flow-compact{display:block}}
@container (width < 470px){.flow-2>.ve-svg{display:none}.flow-2>.flow-compact{display:block}}
@container (width < 740px){.flow-3>.ve-svg{display:none}.flow-3>.flow-compact{display:block}}
@container (width < 1010px){.flow-4>.ve-svg{display:none}.flow-4>.flow-compact{display:block}}
.flow-wide>.ve-svg{display:none}.flow-wide>.flow-compact{display:block}
.ve-svg{width:100%;display:block;margin-inline:auto}svg text{fill:var(--ink);font:16px system-ui;text-anchor:middle}.ve-el,text.sub{font-size:13px}
.sh{stroke:var(--ink);fill:var(--paper);stroke-width:1.5}.ve-e{fill:none;stroke:var(--ink);stroke-width:2}.is-key .sh,.is-hot{stroke:var(--accent);stroke-width:3}.is-async{stroke-dasharray:6 5}
.bar{display:grid;gap:.75rem;grid-template-columns:1fr 2fr 1fr;align-items:center}.bar meter{width:100%}.slide{min-height:calc(100dvh - 2px);scroll-margin-top:1px;break-after:page}.slide:last-child{break-after:auto}
.walk,fieldset{margin:1rem 0;border:1px solid var(--accent);border-radius:.4rem;padding:1rem;min-width:0}
.walk a{display:inline-block;padding:.55rem .75rem}.walk article:target{outline:2px solid var(--accent);outline-offset:4px}
@supports selector(:has(*)){@media screen{.walk article:not(:first-child):not(:target),.walk:has(:target) article:first-child:not(:target){display:none}}}
fieldset label{display:grid;grid-template-columns:1.2rem minmax(0,1fr);align-items:start;column-gap:.65rem;padding:.65rem;cursor:pointer}fieldset code{grid-column:2;justify-self:start;max-width:100%;user-select:all;color:var(--accent)}
fieldset input{width:1.2rem;height:1.2rem;font:inherit;margin:calc((1lh - 1.2rem)/2) 0 0;accent-color:var(--accent)}:focus-visible{outline:3px solid var(--accent);outline-offset:3px}
body>svg[width="0"][height="0"]{position:absolute}
@media screen and (max-height:480px) and (orientation:landscape){body{padding-block:.5rem}.slide h1{margin-block:.3em;font-size:1.6rem}.slide p,.slide figure{margin-block:.65rem}}
.visual-pair{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));column-gap:2rem}
.visual-pair h2{margin-bottom:.5rem}.visual-pair figure{margin:0 0 1.5rem}.visual-pair+.ve-table table{width:100%;table-layout:fixed}
.visual-pair+.ve-table td{vertical-align:top}.chip{display:inline-block;border:1px solid currentColor;padding:.05rem .5rem;font-weight:bold;color:var(--accent)}
.chip.warn{border-style:dashed}.chip.risk{border:3px double currentColor}.chip.ok{border-radius:1rem}
article[rev]>aside{border-inline-start:3px solid var(--accent);padding-inline-start:1rem}
.slide.statement{display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}.statement h1,.statement h2{max-width:24ch;margin:0}
@media (min-width:64rem){.slide.split{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.25fr);column-gap:2rem;align-content:center}.slide.split figure{grid-area:1/2/3/3;align-self:center;margin:0}}
@media print{.slide{min-height:auto}figure,pre{break-inside:avoid}}
'''


def require(ok, message):
    if not ok:
        raise ValueError(message)


class Source(HTMLParser):
    def __init__(self):
        super().__init__()
        self.root = ET.Element('document')
        self.stack = [self.root]
        self.lines = {}
        self.ids = set()

    def handle_decl(self, decl):
        require(decl.lower() == 'doctype html', 'only HTML doctype supported')

    def handle_starttag(self, tag, attrs):
        require(tag in TAGS, f'unsupported element <{tag}>')
        require(len(self.stack) < 64 and len(self.lines) < 10000, 'source too deep or large')
        clean = {}
        for key, value in attrs:
            value = value or ''
            require(re.fullmatch('[a-z][a-z0-9-]*', key) and not key.startswith('on') and
                    key not in ('style', 'src', 'srcset', 'action', 'formaction', 'ping', 'http-equiv', 'data-if', 'model'),
                    f'unsupported attribute {key}')
            if key == 'href' and tag != 'link':
                require(value.startswith('#'), 'only fragment links allowed')
            if key in ('fill', 'stroke', 'filter', 'clip-path', 'mask', 'cursor') or key.startswith('marker'):
                require(('\\' not in value and '/*' not in value and 'url' not in value.lower()) or
                        re.fullmatch(r'url\(#[\w.-]+\)', value),
                        'external CSS references are not supported')
            if key == 'id':
                require(value and value not in self.ids and value != 've-ah' and not value.startswith('mp-state-'),
                        'missing, duplicate or reserved id')
                self.ids.add(value)
            key = SVG_CASE.get(key, key)
            require(key not in clean, 'duplicate attribute')
            clean[key] = value
        if tag == 'link':
            require('data-ve-kit' in clean and clean.get('href') == 'kit.css', 'only the kit placeholder link is allowed')
            return
        if tag == 'meta':
            return  # Generated head owns the charset, viewport and CSP.
        node = ET.SubElement(self.stack[-1], tag, clean)
        self.lines[node] = self.getpos()[0]
        if tag not in VOID:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        require(len(self.stack) > 1 and self.stack[-1].tag == tag, f'unexpected </{tag}>')
        self.stack.pop()

    def handle_data(self, data):
        node = self.stack[-1]
        if len(node):
            node[-1].tail = (node[-1].tail or '') + data
        else:
            node.text = (node.text or '') + data

    def parse(self, text):
        try:
            require(not re.search(r'[\x00-\x08\x0b\x0c\x0e-\x1f]', text), 'control character')
            self.feed(text)
            self.close()
            require(len(self.stack) == 1, f'unclosed <{self.stack[-1].tag}>')
        except (ValueError, AssertionError) as exc:
            raise ValueError(f'line {self.getpos()[0]}: {exc}') from exc
        return self.root


def label(node):
    return ' '.join(''.join(node.itertext()).split())


def number(val):
    n = float(val)
    require(math.isfinite(n) and n >= 0, 'expected a finite nonnegative number')
    return n


def walk(node):
    """Native fragment links walk a finite transition table, never user code."""
    start = node.get('start')
    states = {box.get('id'): box for box in node.findall('ve-node')}
    require(start in states and all(TOKEN.fullmatch(key) for key in states), 'unknown start or invalid state id')
    transitions = {key: {} for key in states}
    for edge in node.findall('ve-edge'):
        event = ' '.join(edge.get('label', '').split())
        choices = transitions[edge.get('from')]
        require(event and event not in choices, 'missing or duplicate state event')
        choices[event] = edge.get('to')
    order = [start]
    for key in order:
        for target in transitions[key].values():
            if target not in order:
                order.append(target)
    require(len(order) == len(states), 'unreachable state')
    nav = ET.Element('div', {'class': 'walk'})
    for key in order:
        choices = transitions[key]
        terminal = 'terminal' in states[key].attrib
        require(terminal != bool(choices), 'mark a state terminal exactly when it has no events')
        panel = ET.SubElement(nav, 'article', {'id': 'mp-state-' + key, 'tabindex': '-1'})
        ET.SubElement(panel, 'strong').text = label(states[key]) + (' · End' if terminal else '')
        for event, target in choices.items():
            ET.SubElement(panel, 'a', {'href': '#mp-state-' + target}).text = event + ' → ' + label(states[target])
        if key != start:
            ET.SubElement(panel, 'a', {'href': '#mp-state-' + start}).text = 'Reset'
    return nav


def flow(node):
    positions = {}
    for box in node.findall('ve-node'):
        col, row = map(number, box.get('at', '').split())
        require(max(col, row) <= 16 and box.get('id') and not len(box) and 0 < len(label(box)) <= 80
                and len(box.get('sub', '')) <= 80, 'invalid node id, label or coordinates')
        positions[box.get('id')] = (100 + col * 270, 55 + row * 125)
    require(1 <= len(positions) <= 64 and len(set(positions.values())) == len(positions), 'empty or overlapping flow')
    require(node.get('label') and len(node.findall('ve-edge')) <= 128 and
            all(child.tag in ('ve-node', 've-edge') and not len(child) and len(child.get('label', '')) <= 80
                for child in node), 'expected labelled flow with at most 128 edges and short labels')
    width = max(x for x, y in positions.values()) + 100
    height = max(y for x, y in positions.values()) + 55
    # Use a readable text view rather than shrinking labels or cropping the far node.
    tier = next((str(i) for i, limit in enumerate((200, 470, 740, 1010), 1) if width <= limit), 'wide')
    frame = ET.Element('div', {'class': 'frame flow-' + tier})
    svg = ET.SubElement(frame, 'svg', {'class': 've-svg', 'role': 'img', 'aria-label': node.get('label'),
                                      'viewBox': f'0 0 {width:g} {height:g}', 'style': f'min-width:{width:g}px;max-width:{width * 1.4:g}px'})
    for edge in node.findall('ve-edge'):
        a, b = edge.get('from'), edge.get('to')
        require(a in positions and b in positions and a != b, 'invalid edge endpoints')
        x, y = positions[a]
        u, v = positions[b]
        lx, ly = ((x + u) / 2, y - 8) if x != u else (x + 40, (y + v) / 2)
        if y == v:
            u -= math.copysign(88, u - x)
        else:
            v -= math.copysign(36, v - y)
        flags = ' '.join('is-' + key for key in ('hot', 'async') if key in edge.attrib)
        ET.SubElement(svg, 'path', {'class': f've-e {flags}', 'd': f'M{x} {y} H{u} V{v}', 'marker-end': 'url(#ve-ah)'})
        if edge.get('label'):
            ET.SubElement(svg, 'text', {'class': 've-el', 'x': str(lx), 'y': str(ly)}).text = edge.get('label')
    for box in node.findall('ve-node'):
        x, y = positions[box.get('id')]
        group = ET.SubElement(svg, 'g', {'id': box.get('id'), 'class': 've-n is-key' if 'key' in box.attrib else 've-n'})
        ET.SubElement(group, 'rect', {'class': 'sh', 'x': str(x - 86), 'y': str(y - 34), 'width': '172', 'height': '68', 'rx': '6'})
        ET.SubElement(group, 'text', {'x': str(x), 'y': str(y - 1 if box.get('sub') else y + 5)}).text = label(box)
        if box.get('sub'):
            ET.SubElement(group, 'text', {'class': 'sub', 'x': str(x), 'y': str(y + 19)}).text = box.get('sub')
    compact = ET.SubElement(frame, 'ul', {'class': 'flow-compact', 'aria-label': node.get('label')})
    labels = {box.get('id'): label(box) + (' (' + box.get('sub') + ')' if box.get('sub') else '')
              for box in node.findall('ve-node')}
    connected = set()
    for edge in node.findall('ve-edge'):
        a, b = edge.get('from'), edge.get('to')
        connected.update((a, b))
        caption = ': ' + edge.get('label') if edge.get('label') else ''
        ET.SubElement(compact, 'li').text = f'{labels[a]} → {labels[b]}{caption}'
    for box in node.findall('ve-node'):
        if box.get('id') not in connected:
            ET.SubElement(compact, 'li').text = ': '.join(filter(None, (label(box), box.get('sub'))))
    if 'start' in node.attrib:
        container = ET.Element('div')
        container.extend([frame, walk(node)])
        return container
    return frame


def question(node, questions):
    key, prompt = node.get('id', ''), node.get('q', '').strip()
    multiple = 'multi' in node.attrib
    # A lone suggested next step must be clearable, but its receipt is still scalar.
    optional_step = (key == 'next' and not multiple and len(node) == 1 and node[0].tag == 've-opt'
                     and 'default' in node[0].attrib and 'multi' not in node[0].attrib)
    require(TOKEN.fullmatch(key) and 0 < len(prompt) <= 200 and (optional_step or 2 <= len(node) <= 12),
            'invalid question')
    options = set()
    group = ET.Element('fieldset', {'id': key})
    ET.SubElement(group, 'legend').text = prompt
    ET.SubElement(group, 'small').text = 'Select locally. Copy only chosen codes into your reply.'
    for opt in node:
        value = opt.get('value', '')
        require(opt.tag == 've-opt' and not len(opt) and 0 < len(label(opt)) <= 120 and
                TOKEN.fullmatch(value) and value not in options, 'invalid or duplicate option')
        options.add(value)
        item = ET.SubElement(group, 'label')
        ET.SubElement(item, 'input', {'type': 'checkbox' if multiple or optional_step else 'radio', 'name': key,
                                     'value': value, 'autocomplete': 'off'})
        ET.SubElement(item, 'span').text = label(opt) + (' · Suggested' if 'default' in opt.attrib else '')
        ET.SubElement(item, 'code').text = key + '=' + value
    require(multiple or sum('default' in opt.attrib for opt in node) <= 1,
            'multiple suggestions for a single-choice question')
    questions[key] = (multiple, options)
    return group


def reply(questions, selections):
    require(questions, 'no questions in source')
    answers = {key: [] if multi else None for key, (multi, _) in questions.items()}
    for selection in selections:
        key, _, value = selection.partition('=')
        require(key in questions and value in questions[key][1], 'unknown answer')
        if questions[key][0]:
            require(value not in answers[key], 'duplicate answer')
            answers[key].append(value)
        else:
            require(answers[key] is None, 'multiple answers to a single-choice question')
            answers[key] = value
    return answers


def bars(node):
    waffle = node.tag == 've-waffle'
    maximum = 100 if waffle else number(node.get('max', ''))
    require(maximum > 0 and (waffle or len(node)), 'missing bars or invalid maximum')
    unit = '%' if waffle else node.get('unit', '')
    require(len(unit) <= 16, 'meter unit exceeds 16 characters')
    result = ET.Element('div')
    for bar in [node] if waffle else node:
        require(not len(bar) and (waffle or bar.tag == 've-bar'), 'expected plain ve-bar')
        value = number(bar.get('value', ''))
        require(value <= maximum, 'bar exceeds maximum')
        name = bar.get('label') or label(bar) or bar.get('note', '')
        require(len(name) <= 80, 'meter label exceeds 80 characters')
        row = ET.SubElement(result, 'label', {'class': 'bar'})
        row.text = name
        meter = ET.SubElement(row, 'meter', {'max': f'{maximum:g}', 'value': f'{value:g}'})
        meter.tail = f'{value:g}' + unit
    return result


def page(root, lines, questions=None):
    questions = {} if questions is None else questions
    require(len(root) == 1 and root[0].tag == 'html', 'expected an HTML document')
    doc = root[0]
    require([part.tag for part in doc] == ['head', 'body'], 'expected one head before one body')
    original_head, body = doc
    require(len(original_head) == 1 and original_head[0].tag == 'title' and not len(original_head[0]) and
            label(original_head[0]), 'head requires one plain title')
    require(not any((text or '').strip() for item in (root, doc, original_head)
                    for text in [item.text, *(child.tail for child in item)]), 'unexpected document text')
    require(not any(item.tag in ('html', 'head', 'body') for item in list(body.iter())[1:]), 'nested document')
    register = doc.get('data-register', 'instrument')
    require(register in REGISTERS, 'unknown register')
    # Bound generated rows before allocating the first one, including across charts.
    require(sum(n.tag in ('ve-bar', 've-waffle') for n in body.iter()) <= MAX_METERS, 'meter budget exceeded')
    require(sum(n.tag == 've-ask' for n in body.iter()) <= 32, 'question budget exceeded')
    require(sum(n.tag == 've-flow' and 'start' in n.attrib for n in body.iter()) <= 1, 'one state walk per page')
    # No source node, attribute or text is serialized before the policy.
    html = ET.Element('html')
    head = ET.SubElement(html, 'head')
    ET.SubElement(head, 'meta', {'charset': 'utf-8'})
    ET.SubElement(head, 'meta', {'http-equiv': 'Content-Security-Policy', 'content': "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"})
    ET.SubElement(head, 'meta', {'name': 'viewport', 'content': 'width=device-width,initial-scale=1'})
    ET.SubElement(head, 'title').text = original_head[0].text
    ET.SubElement(head, 'style').text = CSS
    body.set('lang', doc.get('lang', 'en'))
    body.set('data-register', register)
    html.append(body)
    body.insert(0, ET.fromstring('<svg width="0" height="0" aria-hidden="true"><defs><marker id="ve-ah" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="5" markerHeight="5" orient="auto"><path d="M0 0 L10 5 L0 10Z" fill="currentColor"/></marker></defs></svg>'))
    refs = {}
    for i, fig in enumerate(body.iter('figure'), 1):
        caption = fig.find('figcaption')
        require(caption is not None and label(caption), f'line {lines[fig]}: missing figure caption')
        if fig.get('id'):
            refs['#' + fig.get('id')] = f'Fig. {i}'
        for item in caption.iter():
            if 'fig-n' in item.get('class', '').split() and not label(item):
                item.text = f'Fig. {i}'
    for link in body.iter('a'):
        if link.get('href') in refs and not label(link):
            link.text = refs[link.get('href')]
    static = {'ve-claim': 'article', 've-files': 'pre', 've-why': 'aside', 've-quote': 'blockquote', 've-revision': 'aside', 've-calls': 'pre'}
    for parent in list(html.iter()):
        for index, node in enumerate(parent):
            if node.tag in static:
                node.tag = static[node.tag]
            elif node.tag in ('ve-flow', 've-bars', 've-waffle', 've-ask'):
                try:
                    if node.tag == 've-ask':
                        replacement = question(node, questions)
                    elif node.tag == 've-flow':
                        replacement = flow(node)
                    else:
                        replacement = bars(node)
                except ValueError as exc:
                    raise ValueError(f'line {lines[node]}: {exc}') from exc
                replacement.tail = node.tail
                parent[index] = replacement
    require(not any(n.tag.startswith('ve-') for n in html.iter()), 'misplaced visual element')
    return b'<!DOCTYPE html>\n' + ET.tostring(html, encoding='utf-8', method='html')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', help='new local .html or .pptx filename, - for HTML on stdout, or reply to validate selections')
    parser.add_argument('selections', nargs='*', help='question=value (only for reply)')
    args = parser.parse_args()
    dest = args.output
    if dest != 'reply':
        require(not args.selections and (dest == '-' or re.fullmatch(r'[\w][\w. -]*\.(?:html|pptx)', dest)),
                'expected a local .html or .pptx filename or - for HTML')
    data = sys.stdin.buffer.read(1024 ** 2 + 1)
    require(len(data) <= 1024 ** 2, 'source exceeds 1 MiB')
    source = Source()
    root = source.parse(data.decode('utf-8'))
    if dest == 'reply':
        questions = {}
        page(root, source.lines, questions)
        print(json.dumps(reply(questions, args.selections)))
        return
    if dest.endswith('.pptx'):
        # Isolated Python omits the script directory. Trust only the adjacent bundled exporter.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from deck import export
        output = export(root)
    else:
        output = page(root, source.lines)
    if dest == '-':
        sys.stdout.buffer.write(output)
        return
    with os.fdopen(os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as stream:
        stream.write(output)
    print(f'Created {dest}; layout not browser-checked.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'Error: {error}')
