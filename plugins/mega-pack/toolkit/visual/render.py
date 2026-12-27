"""Render a bounded, passive visual source from stdin. No browser, fetches or source execution."""
import argparse
import math
import os
import re
import sys
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path


TAGS = set('''html head title meta link style body header main nav section footer aside article
    h1 h2 h3 h4 h5 h6 p span div ul ol li dl dt dd strong em b i s u small code pre blockquote
    q cite mark time kbd samp br hr a table thead tbody tfoot tr td th caption colgroup col
    details summary figure figcaption meter progress sub sup abbr address ins del
    svg title desc defs marker g path line polyline polygon rect circle ellipse text tspan use
    ve-flow ve-node ve-edge ve-bars ve-bar ve-waffle ve-files ve-why ve-quote ve-claim ve-revision ve-calls'''.split())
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
.ve-svg{width:100%;display:block}svg text{fill:var(--ink);font:16px system-ui;text-anchor:middle}.ve-el,text.sub{font-size:13px}
.sh{stroke:var(--ink);fill:var(--paper);stroke-width:1.5}.ve-e{fill:none;stroke:var(--ink);stroke-width:2}.is-key .sh,.is-hot{stroke:var(--accent);stroke-width:3}.is-async{stroke-dasharray:6 5}
.bar{display:grid;gap:.75rem;grid-template-columns:1fr 2fr 1fr;align-items:center}.bar meter{width:100%}.slide{min-height:85vh;break-after:page}.slide:last-child{break-after:auto}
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
                    key not in ('src', 'srcset', 'action', 'formaction', 'ping', 'http-equiv', 'data-if', 'model'),
                    f'unsupported attribute {key}')
            if key == 'href' and tag != 'link':
                require(value.startswith('#'), 'only fragment links allowed')
            if key == 'id':
                require(value and value not in self.ids and value != 've-ah', 'missing, duplicate or reserved id')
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


def flow(node):
    positions = {}
    for box in node.findall('ve-node'):
        col, row = map(number, box.get('at', '').split())
        require(max(col, row) <= 16 and box.get('id') and label(box), 'invalid node id, label or coordinates')
        positions[box.get('id')] = (100 + col * 270, 55 + row * 125)
    require(1 <= len(positions) <= 64 and len(set(positions.values())) == len(positions), 'empty or overlapping flow')
    require(node.get('label') and all(child.tag in ('ve-node', 've-edge') for child in node), 'expected labelled flow with nodes and edges')
    width = max(x for x, y in positions.values()) + 100
    height = max(y for x, y in positions.values()) + 55
    frame = ET.Element('div', {'class': 'frame'})
    svg = ET.SubElement(frame, 'svg', {'class': 've-svg', 'role': 'img', 'aria-label': node.get('label'),
                                      'viewBox': f'0 0 {width:g} {height:g}', 'style': f'min-width:{width:g}px'})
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
    return frame


def bars(node):
    waffle = node.tag == 've-waffle'
    maximum = 100 if waffle else number(node.get('max', ''))
    require(maximum > 0 and (waffle or len(node)), 'missing bars or invalid maximum')
    result = ET.Element('div')
    for bar in [node] if waffle else node:
        require(waffle or bar.tag == 've-bar', 'expected ve-bar')
        value = number(bar.get('value', ''))
        require(value <= maximum, 'bar exceeds maximum')
        row = ET.SubElement(result, 'label', {'class': 'bar'})
        row.text = bar.get('label') or label(bar) or bar.get('note')
        meter = ET.SubElement(row, 'meter', {'max': f'{maximum:g}', 'value': f'{value:g}'})
        meter.tail = f'{value:g}' + ('%' if waffle else node.get('unit', ''))
    return result


def page(root, lines):
    require(len(root) == 1 and root[0].tag == 'html', 'expected an HTML document')
    html = root[0]
    head, body = html.find('head'), html.find('body')
    require(head is not None and body is not None and head.findtext('title'), 'head, title and body required')
    require(html.get('data-register', 'instrument') in REGISTERS, 'unknown register')
    html.set('lang', html.get('lang', 'en'))
    head.insert(0, ET.Element('meta', {'charset': 'utf-8'}))
    head.insert(1, ET.Element('meta', {'http-equiv': 'Content-Security-Policy', 'content': "default-src 'none'; style-src 'unsafe-inline'; base-uri 'none'; form-action 'none'"}))
    head.insert(2, ET.Element('meta', {'name': 'viewport', 'content': 'width=device-width,initial-scale=1'}))
    style = ET.Element('style')
    style.text = CSS
    head.insert(3, style)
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
            elif node.tag in ('ve-flow', 've-bars', 've-waffle'):
                try:
                    replacement = flow(node) if node.tag == 've-flow' else bars(node)
                except ValueError as exc:
                    raise ValueError(f'line {lines[node]}: {exc}') from exc
                replacement.tail = node.tail
                parent[index] = replacement
    require(not any(n.tag.startswith('ve-') for n in html.iter()), 'misplaced visual element')
    return b'<!DOCTYPE html>\n' + ET.tostring(html, encoding='utf-8', method='html')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output', help='new local filename ending in .html or .pptx')
    dest = parser.parse_args().output
    require(re.fullmatch(r'[\w][\w. -]*\.(?:html|pptx)', dest), 'expected a local .html or .pptx filename')
    data = sys.stdin.buffer.read(1024 ** 2 + 1)
    require(len(data) <= 1024 ** 2, 'source exceeds 1 MiB')
    source = Source()
    root = source.parse(data.decode('utf-8'))
    if dest.endswith('.pptx'):
        # Isolated Python omits the script directory. Trust only the adjacent bundled exporter.
        sys.path.insert(0, str(Path(__file__).resolve().parent))
        from deck import export
        output = export(root)
    else:
        output = page(root, source.lines)
    with os.fdopen(os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as stream:
        stream.write(output)
    print(f'Created {dest}; layout not browser-checked.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'Error: {error}')
