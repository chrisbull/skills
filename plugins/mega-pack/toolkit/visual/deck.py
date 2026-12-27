"""Minimal text-only PresentationML writer for passive HTML slides."""
from io import BytesIO
from xml.sax.saxutils import escape
from zipfile import ZIP_DEFLATED, ZipFile


SCHEMA = 'http://schemas.openxmlformats.org/'
REL = SCHEMA + 'officeDocument/2006/relationships'
NS = (f'xmlns:p="{SCHEMA}presentationml/2006/main" xmlns:r="{REL}" '
      f'xmlns:a="{SCHEMA}drawingml/2006/main"')
GROUP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
         '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/>'
         '<a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')
EMPTY = f'<p:cSld><p:spTree>{GROUP}</p:spTree></p:cSld>'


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


def slide(node, number):
    lines = [line for p in paragraphs(node) for line in p.splitlines()]
    if not lines:
        raise ValueError(f'slide {number}: include the claim outside figures as a heading or paragraph')
    if len(lines) > 30 or sum(map(len, lines)) > 3000:
        raise ValueError(f'slide {number}: split long text before export')
    runs = []
    for i, line in enumerate(lines):
        if any(not (ch in '\t\n\r' or ' ' <= ch <= '\ud7ff' or '\ue000' <= ch <= '\ufffd' or ch >= '\U00010000') for ch in line):
            raise ValueError(f'slide {number}: invalid XML character')
        size = 3200 if i == 0 else 1900
        color = '145973' if i == 0 else '192C36'
        runs.append(f'<a:p><a:pPr><a:spcAft><a:spcPts val="1000"/></a:spcAft></a:pPr>'
                    f'<a:r><a:rPr lang="en-US" sz="{size}" b="{int(i == 0)}">'
                    f'<a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:latin typeface="Arial"/>'
                    f'</a:rPr><a:t>{escape(line)}</a:t></a:r></a:p>')
    return (f'<p:sld {NS}><p:cSld><p:spTree>{GROUP}<p:sp>'
            '<p:nvSpPr><p:cNvPr id="2" name="Slide text"/><p:cNvSpPr txBox="1"/><p:nvPr/></p:nvSpPr>'
            '<p:spPr><a:xfrm><a:off x="600000" y="460000"/><a:ext cx="10992000" cy="5938000"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom><a:noFill/></p:spPr>'
            '<p:txBody><a:bodyPr wrap="square"><a:normAutofit/></a:bodyPr><a:lstStyle/>'
            + ''.join(runs) + '</p:txBody></p:sp></p:spTree></p:cSld></p:sld>')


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


def export(root):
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
            write('ppt/' + name, slide(section, i))
            write(f'ppt/slides/_rels/slide{i}.xml.rels', relationships(('slideLayout', '../slideLayouts/slideLayout1.xml')))
        write('ppt/presentation.xml', f'<p:presentation {NS}><p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/>'
              '</p:sldMasterIdLst><p:sldIdLst>' + ''.join(ids) + '</p:sldIdLst><p:sldSz cx="12192000" cy="6858000"/>'
              '<p:notesSz cx="6858000" cy="9144000"/></p:presentation>')
        write('ppt/_rels/presentation.xml.rels', relationships(*targets))
        write('ppt/slideMasters/slideMaster1.xml', f'<p:sldMaster {NS}>{EMPTY}'
              '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
              'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
              '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>')
        write('ppt/slideMasters/_rels/slideMaster1.xml.rels', relationships(('slideLayout', '../slideLayouts/slideLayout1.xml'),
                                                                        ('theme', '../theme/theme1.xml')))
        write('ppt/theme/theme1.xml', theme())
        write('ppt/slideLayouts/slideLayout1.xml', f'<p:sldLayout {NS} type="blank" preserve="1">{EMPTY}</p:sldLayout>')
        write('ppt/slideLayouts/_rels/slideLayout1.xml.rels', relationships(('slideMaster', '../slideMasters/slideMaster1.xml')))
        prefix = 'application/vnd.openxmlformats-officedocument.'
        overrides = ''.join(f'<Override PartName="/ppt/{name}" ContentType="{prefix}presentationml.{kind}+xml"/>'
                            for name, kind in parts.items())
        write('[Content_Types].xml', f'<Types xmlns="{SCHEMA}package/2006/content-types">'
              '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
              '<Default Extension="xml" ContentType="application/xml"/>'
              f'<Override PartName="/ppt/theme/theme1.xml" ContentType="{prefix}theme+xml"/>{overrides}</Types>')
    return buffer.getvalue()
