"""Export passive slides as editable PPTX. Use --figures for native flows and bars (see DECK.md)."""
import argparse
from io import BytesIO
import os
from pathlib import Path
import re
import sys
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


SCHEMA = 'http://schemas.openxmlformats.org/'
REL = SCHEMA + 'officeDocument/2006/relationships'
NS = (f'xmlns:p="{SCHEMA}presentationml/2006/main" xmlns:r="{REL}" '
      f'xmlns:a="{SCHEMA}drawingml/2006/main"')
GROUP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
         '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
         '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')


def canvas(white=False):
    # An unspecified background can inherit a reader's gray workspace instead of paper.
    bg = '<p:bg><p:bgPr><a:solidFill><a:srgbClr val="FFFFFF"/></a:solidFill></p:bgPr></p:bg>' if white else ''
    return f'<p:cSld>{bg}<p:spTree>{GROUP}</p:spTree></p:cSld>'


EXCLUDED = {'figure', 'figcaption', 'svg', 'style', 'script', 'nav', 've-flow', 've-ask', 've-bars', 've-waffle'}


def visible_text(node):
    if node.tag in EXCLUDED:
        return
    yield node.text or ''
    for child in node:
        yield from visible_text(child)
        yield child.tail or ''


def paragraphs(node):
    if node.tag in EXCLUDED:
        return
    if node.tag == 'tr':
        yield ' | '.join(' '.join(''.join(visible_text(cell)).split()) for cell in node)
    elif node.tag in ('h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li', 'pre', 'blockquote'):
        text = ''.join(visible_text(node)).strip()
        if text:
            yield ('• ' if node.tag == 'li' else '') + (text if node.tag == 'pre' else ' '.join(text.split()))
    else:
        for child in node:
            yield from paragraphs(child)


def xml_text(text, number):
    if any(not (ch in '\t\n\r' or ' ' <= ch <= '\ud7ff' or '\ue000' <= ch <= '\ufffd' or ch >= '\U00010000') for ch in text):
        raise ValueError(f'slide {number}: invalid XML character')
    return escape(text)


def drawing(section, number, render):
    """Layout in points on the existing 960 × 540 slide. All geometry is native DrawingML."""
    def check(ok, message):
        render.require(ok, f'slide {number}: {message}')

    def short(text, limit, field):
        text = ' '.join(text.split())
        check(0 < len(text) <= limit, f'{field} needs 1–{limit} characters')
        return text

    shapes = []

    def shape(name, x, y, w, h, lines=(), *, geometry='rect', fill=None, align='ctr', ink='192C36'):
        # Shape names and style attributes are internal constants; source text only goes in a:t.
        ident = len(shapes) + 3
        color = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else '<a:noFill/>'
        text = ''
        if lines:
            runs = ''.join(
                f'<a:p><a:pPr algn="{align}"/><a:r><a:rPr lang="en-US" sz="{size * 100}" b="{int(bold)}">'
                f'<a:solidFill><a:srgbClr val="{ink}"/></a:solidFill><a:latin typeface="Arial"/></a:rPr>'
                f'<a:t>{xml_text(line, number)}</a:t></a:r></a:p>' for line, size, bold in lines)
            text = ('<p:txBody><a:bodyPr anchor="ctr" lIns="0" rIns="0" tIns="0" bIns="0">'
                    f'<a:normAutofit/></a:bodyPr><a:lstStyle/>{runs}</p:txBody>')
        shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{ident}" name="{name}"/><p:cNvSpPr txBox="{int(not fill)}"/>'
            f'<p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{round(x*12700)}" y="{round(y*12700)}"/>'
            f'<a:ext cx="{max(1, round(w*12700))}" cy="{round(h*12700)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geometry}"><a:avLst/></a:prstGeom>{color}<a:ln><a:noFill/></a:ln></p:spPr>'
            f'{text}</p:sp>')

    check(not any(n.tag in ('svg', 've-waffle', 've-ask', 'meter', 'progress') for n in section.iter()),
          'unsupported visual; use ve-flow or ve-bars')
    charts = [n for n in section.iter() if n.tag in ('ve-flow', 've-bars')]
    figures = list(section.iter('figure'))
    if not charts and not figures:
        return ''
    check(len(charts) == 1 and len(figures) <= 1, 'expected one ve-flow or ve-bars per visual slide')
    chart = charts[0]
    if figures:
        fig = figures[0]
        check(len(fig) == 2 and chart in fig and fig.find('figcaption') is not None,
              'use one chart and one caption directly inside the figure')
        caption = short(render.label(fig.find('figcaption')), 100, 'caption')
        shape('Caption', 54, 456, 852, 40, [(caption, 14, False)], align='l')

    if chart.tag == 've-flow':
        nodes = sorted(chart.findall('ve-node'), key=lambda n: float(n.get('at').split()[0]))
        edges = chart.findall('ve-edge')
        check(2 <= len(nodes) <= 4 and len({float(n.get('at').split()[1]) for n in nodes}) == 1,
              'use 2–4 nodes in one row')
        check(len(edges) == len(nodes) - 1 and 'start' not in chart.attrib,
              'use a static chain with one edge per adjacent pair')
        label = short(chart.get('label'), 70, 'flow label')
        shape('Flow', 54, 176, 852, 40, [(label, 18, True)], align='l')
        gap = 100
        width = (852 - gap * len(edges)) / len(nodes)
        for i, node in enumerate(nodes):
            x = 54 + i * (width + gap)
            key = 'key' in node.attrib
            lines = [(short(render.label(node), 18, 'node label'), 16, True)]
            if node.get('sub'):
                lines.append((short(node.get('sub'), 20, 'subtitle'), 13, False))
            shape(f'Node {i+1}', x, 270, width, 96, lines, geometry='roundRect',
                  fill='145973' if key else 'DDEEF2', ink='FFFFFF' if key else '192C36')
            if not i:
                continue
            left, right = nodes[i-1].get('id'), node.get('id')
            edge = next((e for e in edges if {e.get('from'), e.get('to')} == {left, right}), None)
            check(edge is not None and 'async' not in edge.attrib, 'use ordinary edges between adjacent nodes')
            arrow = 'rightArrow' if edge.get('from') == left else 'leftArrow'
            shape(f'Edge {i}', x-gap+14, 306, gap-28, 24, geometry=arrow,
                  fill='8A341E' if 'hot' in edge.attrib else '145973')
            if edge.get('label'):
                label = short(edge.get('label'), 12, 'edge label')
                shape(f'Action {i}', x-gap+2, 254, gap-4, 48, [(label, 13, False)])
    else:
        check(1 <= len(chart) <= 5, 'use one to five bars')
        unit = chart.get('unit', '')
        maximum = short(chart.get('max') + unit, 16, 'maximum with unit')
        shape('Scale', 54, 176, 852, 40, [(f'Scale: 0 to {maximum}', 16, True)], align='l')
        for i, bar in enumerate(chart, 1):
            label = short(bar.get('label') or render.label(bar) or bar.get('note', ''), 22, 'bar label')
            value = short(bar.get('value') + unit, 16, 'value with unit')
            ratio = float(bar.get('value')) / float(chart.get('max'))
            y = 330 + (i - (len(chart)+1)/2) * 44
            shape(f'Category {i}', 54, y-21, 186, 42, [(label, 15, False)], align='l')
            if ratio:
                shape(f'Bar {i}', 256, y-11, 500*ratio, 22, fill='145973')
            shape(f'Value {i}', 768, y-21, 138, 42, [(value, 15, True)], align='r')
    return ''.join(shapes)


def slide(node, number, figure=''):
    lines = [line for p in paragraphs(node) for line in p.splitlines()]
    if not lines:
        raise ValueError(f'slide {number}: include the claim outside figures as a heading or paragraph')
    if len(lines) > 30 or sum(map(len, lines)) > 3000:
        raise ValueError(f'slide {number}: split long text before export')
    if figure and (len(lines) > 3 or len(lines[0]) > 50 or any(len(s) > 80 for s in lines[1:])):
        raise ValueError(f'slide {number}: use a short title and at most two short lines above the figure')
    height = 1700000 if figure else 5938000
    runs = []
    for i, line in enumerate(lines):
        size = 3200 if i == 0 else 1900
        color = '145973' if i == 0 else '192C36'
        runs.append(f'<a:p><a:pPr><a:spcAft><a:spcPts val="1000"/></a:spcAft></a:pPr>'
                    f'<a:r><a:rPr lang="en-US" sz="{size}" b="{int(i == 0)}">'
                    f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Arial"/>'
                    f'</a:rPr><a:t>{xml_text(line, number)}</a:t></a:r></a:p>')
    return (f'<p:sld {NS}><p:cSld><p:spTree>{GROUP}<p:sp>'
            '<p:nvSpPr><p:cNvPr id="2" name="Slide text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="600000" y="460000"/><a:ext cx="10992000" cy="{height}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            '<p:txBody><a:bodyPr wrap="square"><a:normAutofit/></a:bodyPr><a:lstStyle/>'
            + ''.join(runs) + '</p:txBody></p:sp>' + figure + '</p:spTree></p:cSld></p:sld>')


def relationships(*targets):
    items = ''.join(f'<Relationship Id="rId{i}" Type="{REL}/{kind}" Target="{target}"/>'
                    for i, (kind, target) in enumerate(targets, 1))
    return f'<Relationships xmlns="{SCHEMA}package/2006/relationships">{items}</Relationships>'


def theme():
    names = 'dk1 lt1 dk2 lt2 accent1 accent2 accent3 accent4 accent5 accent6 hlink folHlink'.split()
    colors = '192C36 FFFFFF 112941 F5F7F8 145973 8A341E 306C4F D09536 703F6E 3F7198 145973 703F6E'.split()
    palette = ''.join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' for k, v in zip(names, colors))
    fonts = ''.join(f'<a:{k}Font><a:latin typeface="Arial"/><a:ea typeface=""/><a:cs typeface=""/></a:{k}Font>'
                    for k in ('major', 'minor'))
    fill = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>'
    line = f'<a:ln w="12700">{fill}<a:prstDash val="solid"/></a:ln>'
    effect = '<a:effectStyle><a:effectLst/></a:effectStyle>'
    return (f'<a:theme {NS} name="Paper"><a:themeElements><a:clrScheme name="Paper">{palette}</a:clrScheme>'
            f'<a:fontScheme name="Plain">{fonts}</a:fontScheme><a:fmtScheme name="Plain">'
            f'<a:fillStyleLst>{fill * 3}</a:fillStyleLst><a:lnStyleLst>{line * 3}</a:lnStyleLst>'
            f'<a:effectStyleLst>{effect * 3}</a:effectStyleLst><a:bgFillStyleLst>{fill * 3}</a:bgFillStyleLst>'
            '</a:fmtScheme></a:themeElements></a:theme>')


def sections(node, inside_slide=False):
    if node.tag in EXCLUDED:
        return
    if node.tag == 'section' and 'slide' in node.get('class', '').split():
        if inside_slide:
            raise ValueError('nested slides are not supported')
        yield node
        inside_slide = True
    for child in node:
        yield from sections(child, inside_slide)


def export(root, *, renderer=None):
    slides = list(sections(root))
    if not 1 <= len(slides) <= 200:
        raise ValueError('expected 1–200 section.slide elements')
    parts = {'presentation.xml': 'presentation.main', 'slideMasters/slideMaster1.xml': 'slideMaster',
             'slideLayouts/slideLayout1.xml': 'slideLayout'}
    buffer = BytesIO()
    with ZipFile(buffer, 'w', ZIP_DEFLATED) as z:
        write = z.writestr
        write('_rels/.rels', relationships(('officeDocument', 'ppt/presentation.xml')))
        targets = [('slideMaster', 'slideMasters/slideMaster1.xml')]
        ids = []
        for i, section in enumerate(slides, 1):
            name = f'slides/slide{i}.xml'
            parts[name] = 'slide'
            targets.append(('slide', name))
            ids.append(f'<p:sldId id="{255+i}" r:id="rId{i+1}"/>')
            figure = drawing(section, i, renderer) if renderer is not None else ''
            write('ppt/' + name, slide(section, i, figure))
            write(f'ppt/slides/_rels/slide{i}.xml.rels', relationships(('slideLayout', '../slideLayouts/slideLayout1.xml')))
        write('ppt/presentation.xml', f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/>'
              '</p:sldMasterIdLst><p:sldIdLst>' + ''.join(ids) + '</p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/>'
              '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
        write('ppt/_rels/presentation.xml.rels', relationships(*targets))
        write('ppt/slideMasters/slideMaster1.xml', f'<p:sldMaster {NS}>{canvas(white=renderer is not None)}'
              '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
              'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
              '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>')
        write('ppt/slideMasters/_rels/slideMaster1.xml.rels', relationships(('slideLayout', '../slideLayouts/slideLayout1.xml'),
                                                                        ('theme', '../theme/theme1.xml')))
        write('ppt/theme/theme1.xml', theme())
        write('ppt/slideLayouts/slideLayout1.xml', f'<p:sldLayout {NS} type="blank" preserve="1">{canvas()}</p:sldLayout>')
        write('ppt/slideLayouts/_rels/slideLayout1.xml.rels', relationships(('slideMaster', '../slideMasters/slideMaster1.xml')))
        prefix = 'application/vnd.openxmlformats-officedocument.'
        overrides = ''.join(f'<Override PartName="/ppt/{name}" ContentType="{prefix}presentationml.{kind}+xml"/>'
                            for name, kind in parts.items())
        write('[Content_Types].xml', f'<Types xmlns="{SCHEMA}package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              f'<Override PartName="/ppt/theme/theme1.xml" ContentType="{prefix}theme+xml"/>{overrides}</Types>')
    return buffer.getvalue()


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--figures', required=True, metavar='OUTPUT.pptx', help='new local filename')
    dest = parser.parse_args().figures
    if not re.fullmatch(r'[\w][\w. -]*\.pptx', dest):
        raise ValueError('expected a local .pptx filename')
    # Only load the trusted sibling. Use the same passive-source policy as HTML export.
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import render
    data = sys.stdin.buffer.read(1024 ** 2 + 1)
    render.require(len(data) <= 1024 ** 2, 'source exceeds 1 MiB')
    source = render.Source()
    root = source.parse(data.decode('utf-8'))
    # page() fills references and validates diagrams in place, replacing them with HTML.
    # Keep the original chart models, not the generated SVG and compact fallback lists.
    models = [(parent, i, child) for section in sections(root) for parent in section.iter()
              for i, child in enumerate(parent) if child.tag in ('ve-flow', 've-bars', 've-waffle', 've-ask')]
    render.page(root, source.lines)
    for parent, i, child in models:
        parent[i] = child
    output = export(root, renderer=render)
    with os.fdopen(os.open(dest, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), 'wb') as stream:
        stream.write(output)
    print(f'Created {dest}; inspect the shapes and text in your presentation reader.')


if __name__ == '__main__':
    try:
        main()
    except (OSError, ValueError) as error:
        sys.exit(f'Error: {error}')
