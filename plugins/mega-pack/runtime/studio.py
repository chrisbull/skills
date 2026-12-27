"""Standalone, offline studio tools. Project files are data; all output goes to stdout."""
import argparse
import base64
from html import escape
from html.parser import HTMLParser
import json
import math
from pathlib import Path
import random
import re
import sys
from urllib.parse import unquote, urlsplit


KINDS = ('site', 'product', 'place', 'portfolio', 'software', 'dashboard')
CHECKS = ('brand-mark', 'image-direction', 'illustrate', 'mascot', 'data-picture')
IMAGES = ('.png', '.jpg', '.jpeg', '.webp', '.gif')
FONTS = {'.woff2': b'wOF2', '.woff': b'wOFF', '.ttf': b'\0\1\0\0', '.otf': b'OTTO'}


def require(condition, message):
    if not condition:
        raise ValueError(message)


def local(root, name, suffixes):
    """Only plain relative project files, including references found in markup."""
    name = unquote(name)
    parts = Path(name).parts
    require(parts and not re.search(r'[:\\?#\x00-\x1f]', name) and not Path(name).is_absolute()
            and Path(name).suffix.lower() in suffixes, 'expected a local project file')
    for part in parts:
        root = root / part
        require(not part.startswith('.') and not root.is_symlink(), 'unsafe local file')
    require(root.is_file(), 'missing local file: ' + name)
    return root


def read(path, limit):
    with path.open('rb') as f:
        data = f.read(limit + 1)
    require(len(data) <= limit, f'{path.name} exceeds {limit} bytes')
    return data


def asset(root, name, embed=False, *, allow_fonts=False):
    path = local(root, name, (*IMAGES, *FONTS) if allow_fonts else IMAGES)
    suffix = path.suffix.lower()
    item = {'path': name, 'bytes': path.stat().st_size}
    # Inspect the header, not a full decode. Cap scans even for malformed JPEGs.
    with path.open('rb') as f:
        h = f.read(262144)
    if suffix in FONTS:
        require(h.startswith(FONTS[suffix]), 'invalid local font header')
        return dict(item, format=suffix[1:])
    le = lambda start, n: int.from_bytes(h[start:start+n], 'little')
    be = lambda start, n: int.from_bytes(h[start:start+n], 'big')
    w = height = 0
    if suffix == '.png' and h.startswith(b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR') and len(h) >= 24:
        w, height = be(16, 4), be(20, 4)
    elif suffix == '.gif' and h.startswith((b'GIF87a', b'GIF89a')) and len(h) >= 10:
        w, height = le(6, 2), le(8, 2)
    elif suffix == '.webp' and h.startswith(b'RIFF') and h[8:12] == b'WEBP' and len(h) >= 30:
        if h[12:16] == b'VP8X':
            w, height = le(24, 3) + 1, le(27, 3) + 1
        elif h[12:16] == b'VP8L' and h[20] == 47:
            w, height = (le(21, 4) & 16383) + 1, ((le(21, 4) >> 14) & 16383) + 1
        elif h[12:16] == b'VP8 ' and h[23:26] == b'\x9d\x01\x2a':
            w, height = le(26, 2) & 16383, le(28, 2) & 16383
    elif suffix in ('.jpg', '.jpeg') and h.startswith(b'\xff\xd8'):
        i = 2
        while i + 9 <= len(h) and h[i] == 255:
            if h[i+1] in (192, 193, 194, 195, 197, 198, 199, 201, 202, 203, 205, 206, 207):
                w, height = be(i+7, 2), be(i+5, 2)
                break
            i += 2 + be(i+2, 2)
    require(w and height, 'unrecognized local image dimensions')
    if embed:
        mime = 'jpeg' if suffix == '.jpg' else suffix[1:]
        item['src'] = f'data:image/{mime};base64,' + base64.b64encode(read(path, 4 << 20)).decode()
    return dict(item, width=w, height=height)


class Markup(HTMLParser):
    """Collect only static tags, text and ancestry, never execute a page."""
    def __init__(self, text):
        super().__init__()
        self.raw = text
        self.nodes, self.stack, self.ids = [], [], set()
        self.errors = []
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        require(len(self.nodes) < 12000 and len(self.stack) < 100, 'markup too large or deeply nested')
        a = {k: v or '' for k, v in attrs}
        if 'id' in a:
            if a['id'] in self.ids:
                self.errors.append('duplicate ID: ' + a['id'])
            self.ids.add(a['id'])
        item = {'tag': tag, 'attrs': a, 'parents': tuple(n['tag'] for n in self.stack), 'text': [], 'labels': set()}
        if tag == 'a':
            item['regions'] = tuple(id(n) for n in self.stack if n['tag'] in ('nav', 'footer'))
        if tag in ('img', 'use'):
            item['anchor'] = next((n for n in reversed(self.stack) if n['tag'] == 'a'), None)
        self.nodes.append(item)
        if tag not in 'area base br col embed hr img input link meta param source track wbr path use rect circle line polyline polygon ellipse stop image'.split():
            self.stack.append(item)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i]['tag'] == tag:
                del self.stack[i:]
                break

    def handle_data(self, data):
        if not data.strip() or any(n['tag'] in ('style', 'script', 'template') for n in self.stack):
            return
        for n in self.stack:
            if n['tag'] in ('figure', 'svg', 'body'):
                n['text'].append(data)
                n['labels'].add(self.stack[-1]['tag'])

    def find(self, *tags):
        return [n for n in self.nodes if n['tag'] in tags]


def viewbox(node):
    try:
        parts = [float(x) for x in node['attrs'].get('viewbox', '').replace(',', ' ').split()]
        if len(parts) == 4 and all(math.isfinite(x) for x in parts) and min(parts[2:]) > 0:
            return parts
    except ValueError:
        pass
    return []


def named(node, label='title'):
    a = node['attrs']
    return a.get('aria-label', '').strip() or a.get('aria-labelledby', '').strip() or label in node['labels']


def inspect(args):
    mode = getattr(args, 'mode', 'look')
    name = Path(args.path)
    if name.suffix.lower() != '.html':
        name /= 'index.html'
    page = local(Path.cwd(), str(name), ('.html',))
    root = page.parent
    docs, pending, issues = {}, [], []

    def load(path):
        # Callers validate paths with local(). Key by path so a shared part or a
        # reference back to an earlier document can't enqueue a second visit.
        if path not in docs:
            require(len(docs) < 32, 'too many SVG files')
            source = read(path, 60000 if path != page else 1 << 20).decode('utf-8')
            docs[path] = Markup(source)
            pending.append(path)
            issues.extend(path.name + ': ' + e for e in docs[path].errors)
        return docs[path]

    def expect(ok, message):
        if not ok:
            issues.append(message)

    html = load(page)
    pose_ids = set()
    for file in {'brand-mark': ['mark.svg', 'favicon.svg'], 'mascot': ['poses.svg', 'favicon.svg'],
                 'illustrate': ['share.svg']}.get(mode, []):
        svg = load(local(root, file, ('.svg',)))
        roots = svg.find('svg')
        expect(roots and viewbox(roots[0]), file + ': missing positive viewBox')
        if file == 'share.svg':
            expect(roots and viewbox(roots[0]) == [0, 0, 1200, 630], 'share.svg needs 1200 × 630')
            expect(roots and named(roots[0]), 'name the share image')
            expect(not svg.find('image', 'script', 'foreignobject') and not re.search(
                r'''(?:href\s*=\s*["']?|url\(\s*["']?)[^#"'\s]|@import''', svg.raw, re.I), 'share.svg must be self-contained')
        if file in ('mark.svg', 'favicon.svg') and mode == 'brand-mark':
            expect(not svg.find('lineargradient', 'radialgradient', 'image', 'text', 'filter', 'animate', 'script'),
                   file + ': use a static silhouette')
        if file == 'mark.svg':
            inks = {value.lower() for n in svg.nodes for k, value in n['attrs'].items() if k in ('fill', 'stroke')}
            inks.update(re.findall(r'(?:fill|stroke)\s*:\s*([^;}"\']+)', svg.raw.lower()))
            expect(len(inks - {'none', 'transparent'}) <= 1, 'mark.svg needs a single paint')
        if file == 'poses.svg':
            pose_ids = {n['attrs']['id'] for n in svg.find('g', 'symbol')
                        if re.fullmatch(r'pose-\S+', n['attrs'].get('id', ''))}
            expect(3 <= len(pose_ids) <= 5 and svg.find('use'), 'use 3–5 pose-* groups with shared parts')

    if mode in ('mascot', 'brand-mark'):
        expect(any('icon' in n['attrs'].get('rel', '').lower().split() and n['attrs'].get('href') in ('favicon.svg', './favicon.svg')
                   and 'head' in n['parents'] for n in html.find('link')), 'link favicon.svg in the head')
    def instances(file):
        ids = docs[root / file].ids if file == 'mark.svg' else pose_ids
        for node in html.find('img', 'use'):
            parents = node['parents']
            if any(tag in parents for tag in ('defs', 'symbol', 'template')):
                continue
            attrs = node['attrs']
            if node['tag'] == 'img':
                # An image, even with a fragment, does not instantiate a sprite symbol.
                if file == 'poses.svg':
                    continue
                src = attrs.get('src', '')
            elif 'svg' in parents:
                src = attrs.get('href', attrs.get('xlink:href', ''))
            else:
                continue
            target, fragment, ref = src.partition('#')
            if target in (file, './' + file) and (ref in ids or (node['tag'] == 'img' and not fragment)):
                yield node

    def usable_link(anchor):
        if not anchor:
            return False
        href = anchor['attrs'].get('href', '').strip()
        if not href or re.search(r'[\x00-\x20\x7f\\]', href) or href.startswith('//'):
            return False
        if href.startswith('#'):
            return len(href) > 1 and unquote(href[1:]) in html.ids
        try:
            url = urlsplit(href)
            return not url.scheme or (url.scheme in ('http', 'https') and bool(url.hostname))
        except ValueError:
            return False

    if mode == 'brand-mark':
        marked = set()
        for mark in instances('mark.svg'):
            if usable_link(mark['anchor']):
                marked.update(mark['anchor']['regions'])
        for region in ('nav', 'footer'):
            regions = list(html.find(region))
            expect(regions and all(id(n) in marked for n in regions), 'missing linked mark in ' + region)
    if mode == 'mascot':
        expect(any(instances('poses.svg')), 'missing mascot instance: use a named poses.svg#pose-* reference')
    if mode == 'illustrate':
        expect(any('body' in n['parents'] for n in html.find('svg', 'img', 'canvas')), 'show a scene in the body')
    if mode == 'data-picture':
        figures = [n for n in html.find('figure') if 'data-picture' in n['attrs']]
        expect(figures, 'missing figure data-picture')
        for figure in figures:
            expect(named(figure, 'figcaption'), 'name the figure')
            expect(re.search(r'\d', ' '.join(figure['text'])), 'expose a text value')
    if mode == 'image-direction':
        expect(html.find('img'), 'no local photos')
    if mode == 'look':
        expect(html.find('h1'), 'missing h1')
        expect(any(n['attrs'].get('name') == 'viewport' for n in html.find('meta')), 'missing viewport')
        if args.full and args.kind != 'dashboard':
            expect(len(html.find('section')) >= 8, 'expected eight sections including the opening')
        if args.copy:
            expect(not re.search(r'\b(?:lorem ipsum|placeholder|coming soon|click here|TODO)\b',
                                 ' '.join(' '.join(n['text']) for n in html.find('body')), re.I), 'review placeholder or vague copy')
    for node in html.find('img'):
        a = node['attrs']
        expect('alt' in a, 'missing image alt')
        if mode in ('image-direction', 'look'):
            try:
                src = a.get('src', '')
                if mode == 'look' and src.lower().endswith('.svg'):
                    vector = load(local(root, src, ('.svg',)))
                    expect(vector.find('svg'), 'missing SVG root: ' + src)
                else:
                    img = asset(root, src)
                    expect(all(a.get(k) == str(img[k]) for k in ('width', 'height')), 'intrinsic dimensions differ: ' + img['path'])
            except ValueError as e:
                issues.append(str(e))
    for node in html.find('svg'):
        expect(named(node) or node['attrs'].get('aria-hidden') == 'true', 'name inline SVG or hide decorative art')
        if mode == 'data-picture':
            expect(viewbox(node), 'SVG needs a positive viewBox')
    while pending:
        path = pending.pop()
        doc = docs[path]
        for node in doc.nodes:
            a = node['attrs']
            for attr in ('aria-labelledby', 'aria-describedby'):
                for ref in a.get(attr, '').split():
                    expect(ref in doc.ids, 'missing label: ' + ref)
            if a.get('role') == 'img':
                expect(named(node), 'name the graphic')
            if node['tag'] == 'use':
                target, _, ref = a.get('href', a.get('xlink:href', '')).partition('#')
                source = load(local(path.parent, target, ('.svg',))) if target else doc
                expect(ref and ref in source.ids, 'missing local part: ' + ref)
    require(not issues, '\n'.join(dict.fromkeys(issues)))
    return {'check': mode, 'result': 'static checks passed', 'rendered': False, 'gate': 'not run'}


def document(title, content, style='', lang='en'):
    return (f'<!doctype html><html lang="{lang}"><head><meta charset="utf-8">'
            '<meta name="viewport" content="width=device-width,initial-scale=1">'
            f'<title>{escape(title)}</title><style>body{{max-width:78rem;margin:auto;padding:4vw;'
            'font:1rem/1.5 system-ui;color:#16261e;background:white;overflow-wrap:anywhere}'
            'article{margin-block:2rem 5rem}section{padding-block:1.5rem}img,svg{max-width:100%;height:auto}'
            'a{color:inherit}a:focus-visible,summary:focus-visible{outline:3px solid;outline-offset:4px}'
            f'{style}</style></head><body><main>{content}</main></body></html>')


def rates(args):
    if args.example:
        return {'lang': 'en', 'title': 'Sample class', 'source': 'Illustrative counts', 'part': 'Present', 'whole': 'Enrolled',
                'rate': 'Attendance', 'periods': ['March', 'April'], 'group': 'Class', 'rows': [['A', 2, 4, 3, 4], ['B', 3, 6, 2, 5]]}
    data = read(local(Path.cwd(), args.file, ('.json',)), 16384) if args.file else sys.stdin.buffer.read(16385)
    require(len(data) <= 16384, 'counts exceed 16 KiB')
    d = json.loads(data.decode('utf-8'))
    require(isinstance(d, dict) and d.get('lang') in ('en', 'de'), 'expected en or de counts')
    rows, periods = d.get('rows'), d.get('periods')
    require(isinstance(rows, list) and 2 <= len(rows) <= 40 and isinstance(periods, list) and len(periods) == 2,
            'expected two periods and 2–40 groups')
    text = lambda v: isinstance(v, str) and 0 < len(v.strip()) <= 120
    require(all(text(d.get(k)) for k in ('title', 'source', 'part', 'whole', 'group', 'rate')) and all(map(text, periods))
            and periods[0] != periods[1], 'supply short labels and distinct periods')
    labels = set()
    for row in rows:
        require(isinstance(row, list) and len(row) == 5 and text(row[0]) and row[0].strip().casefold() not in labels,
                'each group needs one unique label and four counts')
        labels.add(row[0].strip().casefold())
        require(all(type(n) is int and 0 <= n < 10**9 for n in row[1:]) and row[1] <= row[2] and row[3] <= row[4],
                'expected nonnegative whole counts, part no greater than total')
    total = [sum(row[i] for row in rows) for i in range(1, 5)]
    pct = lambda part, whole: part * 100 / whole if whole else None
    p, q = pct(*total[:2]), pct(*total[2:])
    if args.json:
        return {'total': total, 'percent': [p, q], 'change_pp': None if None in (p, q) else round(q - p, 8)}
    def cells(row):
        result = [f'<th scope="row">{escape(row[0])}</th>']
        for i in (1, 3):
            a, b = row[i:i+2]
            rate = f'{pct(a,b):.1f}%' if b else '—'
            result.append(f'<td>{a} / {b} ({rate})</td>')
        return '<tr>' + ''.join(result) + '</tr>'
    title = escape(d['title'])
    heads = ''.join(f'<th scope="col">{escape(x)}</th>' for x in [d['group'], *periods])
    body = ''.join(map(cells, rows))
    summary = cells(['Gesamt' if d['lang'] == 'de' else 'Total', *total])
    caption = escape(f"{d['part']} / {d['whole']} ({d['rate']})")
    return document(d['title'], f'<h1>{title}</h1><table><caption>{caption}</caption><thead><tr>{heads}</tr></thead>'
                    f'<tbody>{body}</tbody><tfoot>{summary}</tfoot></table><p>{escape(d["source"])}</p>',
                    'table{width:100%;table-layout:fixed;text-align:left}th,td{padding:.5em}td{font-variant-numeric:tabular-nums}'
                    'caption{text-align:left;margin-block:1rem}tfoot{font-weight:bold}', d['lang'])


# Each direction has a distinct subject, relative scale, and narrow-screen order.
DIRECTIONS = {
    'close': ('product photo detail object material produkt', 'Isolate the decisive detail', '3fr 2fr', 'image'),
    'horizon': ('place photo film travel lake landscape ort', 'Keep the setting and horizon intact', '1fr', 'image'),
    'desk': ('dashboard software ui data tool table', 'Put the task and supporting value together', '2fr 3fr', 'title'),
    'folio': ('portfolio work archive project werk', 'Lead with a complete work and its credit', '1fr 2fr', 'image'),
    'poster': ('site type event exhibition festival', 'Set a short name against open space', '1fr', 'title'),
    'spread': ('site software product ui model', 'Compare the claim with one working example', '1fr 1fr', 'title'),
    'stage': ('portfolio film model product photo', 'Give the object room before the detail', '2fr 1fr', 'image'),
    'index': ('dashboard portfolio data archive list', 'Pair the selected item with its index', '1fr 3fr', 'title'),
}
STORY = ('What is it?', 'Who needs it?', 'How does it work?', 'Which detail matters?',
         'What changes?', 'What are the constraints?', 'What must I decide?', 'What happens next?')


def style(args):
    words = {}
    if args.words:
        words = json.loads(read(local(Path.cwd(), args.words, ('.json',)), 16384).decode('utf-8'))
        require(isinstance(words, dict) and all(isinstance(words.get(k, ''), str) for k in ('title', 'brand', 'action', 'context')),
                'expected title, brand, action and context strings')
    title = args.title or words.get('title') or args.brief
    terms = set(re.findall(r'\w+', args.brief.lower())) | {args.kind, args.media}
    ids = list(DIRECTIONS)
    random.Random(args.seed).shuffle(ids)
    ids.sort(key=lambda k: -len(set(DIRECTIONS[k][0].split()) & terms))
    if args.allowed:
        allowed = args.allowed.split(',')
        require(set(allowed) <= set(ids), 'unknown direction ID')
        ids = list(dict.fromkeys(allowed))
    if args.single:
        ids = [k for k in ids if k not in ('index', 'spread')]
    require(ids, 'no compatible directions')
    ids = ids[:args.pool][:args.count or (1 if args.start or args.story else 5)]
    picks = [{'id': k, 'subject': DIRECTIONS[k][1], 'columns': DIRECTIONS[k][2], 'phone_first': DIRECTIONS[k][3]} for k in ids]
    light = args.light or 'ebf0e8,d7e5e3'
    require(re.fullmatch(r'[0-9a-fA-F]{6},[0-9a-fA-F]{6}', light), 'expected two six-digit colors')
    require(not args.light or not (args.image or args.media), 'light and media are alternatives')
    require(not args.embed or args.image, '--embed requires --image')
    if not (args.start or args.story or args.sheet):
        return picks
    art = '<div class="study" aria-hidden="true"></div>'
    if args.image:
        image = asset(Path.cwd(), args.image, args.embed)
        require(args.alt, 'supply --alt for the preview image')
        src = escape(image.get('src', args.image))
        art = f'<img alt="{escape(args.alt)}" src="{src}" width="{image["width"]}" height="{image["height"]}">'
    a, b = light.split(',')
    css = ('.opening{display:grid;align-items:center;gap:3vw}.opening>*{min-width:0}.study{min-height:16rem;'
           f'background:linear-gradient(140deg,#{a},#{b})}}'
           '.opening img{width:100%}h1{line-height:1.08;letter-spacing:-.025em;margin:.2em 0}'
           'summary{cursor:pointer;padding:.75em 0}details a{display:block;padding:.6em 0}'
           '@media(min-width:45rem){.opening{grid-template-columns:var(--cols)}}')
    if args.type:
        css += 'h1{font-size:clamp(2rem,5vw,5rem);text-wrap:balance}'
    lang = words.get('lang', 'en')
    require(lang in ('de', 'en'), 'expected en or de')
    menu = words.get('menu', [])
    require(isinstance(menu, list) and len(menu) <= 7 and all(isinstance(x, str) for x in menu), 'expected up to seven menu labels')
    articles = []
    for p in picks:
        k = p['id']
        nav = ''
        if menu and args.story and args.kind != 'dashboard':
            links = ''.join(f'<a href="#{k}-{i}">{escape(label)}</a>' for i, label in enumerate(menu, 1))
            nav = f'<nav><details><summary>{"Menü" if lang == "de" else "Menu"}</summary>{links}</details></nav>'
        label = escape(words.get('action', ''))
        action = f'<button type="button" disabled>{label}</button>' if label else ''
        text = (f'<div>{escape(words.get("brand", ""))}<h1>{escape(title)}</h1>'
                f'<p>{escape(words.get("context", ""))}</p>{action}</div>')
        opening = art + text if p['phone_first'] == 'image' else text + art
        more = ''
        if args.story and args.kind != 'dashboard':
            more = ''.join(f'<section id="{k}-{i}"><h2>{q}</h2><!-- Replace with verified evidence or remove. --></section>'
                           for i, q in enumerate(STORY[1:], 1))
        articles.append(f'<article id="{k}">{nav}<section class="opening" style="--cols:{p["columns"]}">{opening}</section>'
                        f'<p>Study: {k} · {p["subject"]}</p>{more}</article>')
    return document(title, ''.join(articles), css, lang)


def button(args):
    label = escape(args.label)
    require(label.strip(), 'empty button label')
    css = ('style="display:inline-block;font:inherit;line-height:1.4;padding:.75em 1.25em;'
           'color:white;background:#16261e;border:2px solid currentColor;border-radius:.35em;overflow-wrap:anywhere"')
    if args.href is None:
        return f'<button type="button" {css}>{label}</button>'
    url = args.href
    require(url and not re.search(r'[\x00-\x20\x7f\\]', url) and not url.startswith('//')
            and urlsplit(url).scheme in ('', 'https', 'mailto', 'tel'), 'unsafe link')
    return f'<a href="{escape(url)}" {css}>{label}</a>'


def sign(args):
    name = args.name.strip()
    require(re.fullmatch('[a-z][a-z0-9-]*', args.id), 'expected a lowercase SVG ID')
    require(0 < len(name) <= 24 and len(name.split()) <= 5, 'use a short public name')
    text = escape(name)
    start = '<text fill="currentColor" text-anchor="middle" font-family="system-ui" font-size="80" font-weight="800"'
    if args.cut == 'arch':
        body = (f'<defs><path id="{args.id}" d="M40 190 Q450 -30 860 190"/></defs>{start}>'
                f'<textPath href="#{args.id}" startOffset="50%" textLength="760" lengthAdjust="spacingAndGlyphs">{text}</textPath></text>')
    else:
        body = f'{start} x="450" y="148" textLength="780" lengthAdjust="spacingAndGlyphs">{text}</text>'
    return f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="{text}" viewBox="0 0 900 240">{body}</svg>'


def fixture(args):
    rng = random.Random(args.seed)
    values = [rng.randint(13, 26) + (31 if 4 <= i < 9 else 0) for i in range(12)]
    points = ' '.join(f'{i*30+5},{100-v}' for i, v in enumerate(values))
    body = ('<h1>Illustrative queue</h1><figure data-picture><figcaption>Jobs waiting by hour (sample)</figcaption>'
            '<svg viewBox="0 0 340 110" aria-hidden="true"><polyline fill="none" stroke="currentColor" stroke-width="3" '
            f'points="{points}"/></svg><p>Hours 1–12: {", ".join(map(str, values))}</p></figure>')
    return document('Sample queue', body)


def probe(args):
    # Print a browser expression, not a script tag for the resulting site.
    return '''(async () => {
  if (location.protocol !== 'file:' && !(['http:', 'https:'].includes(location.protocol) &&
      ['127.0.0.1', '[::1]', 'localhost'].includes(location.hostname))) throw Error('local preview only');
  await document.fonts.ready;
  const width = document.documentElement.clientWidth;
  const flags = [];
  const nodes = document.querySelectorAll('main,article,section,h1,h2,p,figure,svg,img,button,a,input,summary,table');
  nodes.forEach((el,index) => {
    const box = el.getBoundingClientRect();
    if (!box.width || !box.height) return;
    const report = issue => flags.push({index, tag:el.localName, issue, width:box.width, height:box.height});
    if (box.left < -1 || box.right > width+1) report('outside viewport');
    if (el.clientWidth && el.scrollWidth > el.clientWidth+1 && getComputedStyle(el).overflowX !== 'visible') report('check clipping');
    if (el.matches('img') && !el.naturalWidth) report('image not loaded');
    if (el.matches('a,button,input,summary') && Math.min(box.width,box.height) < 24) report('small target');
  });
  return {width, overflow:document.documentElement.scrollWidth-width, flags,
    reducedMotion:matchMedia('(prefers-reduced-motion: reduce)').matches,
    running:document.getAnimations().filter(a=>a.playState==='running').length};
})()'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(required=True)
    def command(name, fn):
        p = commands.add_parser(name)
        p.set_defaults(run=fn)
        return p
    command('probe', probe)
    p = command('check', inspect)
    p.add_argument('mode', choices=CHECKS)
    p.add_argument('path')
    p = command('look', inspect)
    p.add_argument('path')
    p.add_argument('--full', action='store_true')
    p.add_argument('--copy', action='store_true')
    p.add_argument('--kind', choices=KINDS, default='site')
    p = command('assets', lambda a: [asset(Path.cwd(), x, allow_fonts=True) for x in a.files])
    p.add_argument('files', nargs='+')
    p = command('rates', rates)
    p.add_argument('file', nargs='?')
    p.add_argument('--example', action='store_true')
    p.add_argument('--json', action='store_true')
    p = command('fixture', fixture)
    p.add_argument('--seed', type=int, default=0)
    p = command('sign', sign)
    p.add_argument('name')
    p.add_argument('--cut', choices=['arch', 'block'], default='block')
    p.add_argument('--id', default='studio-arch')
    p = command('button', button)
    p.add_argument('label')
    p.add_argument('--href')
    p = command('style', style)
    p.add_argument('kind', choices=KINDS)
    p.add_argument('brief')
    p.add_argument('--from', dest='allowed')
    p.add_argument('--count', type=int, choices=range(1, 9))
    p.add_argument('--pool', type=int, default=8, choices=range(2, 101), metavar='N')
    p.add_argument('--seed', type=int, default=0)
    p.add_argument('--media', choices='photo work film ui model data type'.split())
    p.add_argument('--image')
    p.add_argument('--alt')
    p.add_argument('--light')
    labels = p.add_mutually_exclusive_group()
    labels.add_argument('--title')
    labels.add_argument('--words')
    for option in ('embed', 'type', 'single', 'start', 'sheet', 'story'):
        p.add_argument('--' + option, action='store_true')
    args = parser.parse_args()
    try:
        result = args.run(args)
    except (OSError, ValueError, RecursionError) as error:
        parser.error(str(error))
    print(result if isinstance(result, str) else json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    main()
