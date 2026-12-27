#!/usr/bin/env python3
"""Prepare reviewed, static local artwork. No browser, network or third-party parser."""
import argparse
import base64
from contextlib import contextmanager
import json
import math
import os
from pathlib import Path
import re
import stat
import struct
import xml.etree.ElementTree as ET


SVG = 'http://www.w3.org/2000/svg'
SHAPES = {'path', 'rect', 'circle', 'ellipse', 'line', 'polyline', 'polygon'}
ATTRS = set('''id viewBox width height version preserveAspectRatio d points x y x1 x2 y1 y2 cx cy r rx ry
               fill stroke stroke-width fill-opacity stroke-opacity opacity stroke-linecap stroke-linejoin
               stroke-miterlimit stroke-dasharray stroke-dashoffset fill-rule clip-rule transform'''.split())
ET.register_namespace('', SVG)


MAX_SPRITE = 4 * 1024 * 1024


@contextmanager
def parent_of(path):
    # Resolve one component at a time beneath the selected working directory. Never
    # reopen a checked path by name: a parent could be exchanged for a link.
    name = os.fspath(path)
    parts = name.split('/')
    if (not name.isprintable() or len(os.fsencode(name)) > 1024 or len(parts) > 16 or
            ':' in name or '\\' in name or any(not p or p.startswith('.') for p in parts)):
        raise ValueError('Use nonhidden relative paths inside the working directory, without traversal.')
    if not hasattr(os, 'O_NOFOLLOW') or os.open not in os.supports_dir_fd:
        raise ValueError('This command requires descriptor-relative, no-follow local file access.')
    flags = os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW
    parent = os.open('.', flags)
    try:
        for component in parts[:-1]:
            child = os.open(component, flags, dir_fd=parent)
            os.close(parent)
            parent = child
        yield parent, parts[-1]
    finally:
        os.close(parent)


def local(path):
    if Path(path).suffix.lower() not in {'.svg', '.png'}:
        raise ValueError('Expected a local .svg or .png sprite.')
    with parent_of(path) as (parent, leaf):
        before = os.stat(leaf, dir_fd=parent, follow_symlinks=False)
        if not stat.S_ISREG(before.st_mode) or before.st_nlink != 1 or not 0 < before.st_size <= MAX_SPRITE:
            raise ValueError('Use a nonempty regular sprite of at most 4 MiB, without links.')
        flags = os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK
        with os.fdopen(os.open(leaf, flags, dir_fd=parent), 'rb') as stream:
            opened = os.fstat(stream.fileno())
            if not os.path.samestat(before, opened) or opened.st_nlink != 1 or not stat.S_ISREG(opened.st_mode):
                raise ValueError('Sprite changed while opening.')
            data = stream.read(MAX_SPRITE + 1)
            if len(data) != before.st_size or os.fstat(stream.fileno()).st_nlink != 1:
                raise ValueError('Sprite size or links changed while reading.')
    return data


def save(path, suffix, data):
    limit = {'.svg': MAX_SPRITE, '.html': 48 * 1024 * 1024}.get(suffix, 0)
    if Path(path).suffix.lower() != suffix or not 0 < len(data) <= limit:
        raise ValueError(f'Use a fresh {suffix} output within the size limit.')
    with parent_of(path) as (parent, leaf):
        flags = os.O_WRONLY | os.O_CREAT | os.O_EXCL | os.O_NOFOLLOW
        with os.fdopen(os.open(leaf, flags, 0o600, dir_fd=parent), 'wb') as stream:
            os.fchmod(stream.fileno(), 0o600)
            stream.write(data)


def light(paint):
    if len(paint) > 96:
        return False
    value = paint.lower().strip()
    if value == 'white':
        return True
    if re.fullmatch(r'#[a-f0-9]{3}(?:[a-f0-9]{3})?', value):
        digits = value[1:]
        return all(channel >= 242 for channel in bytes.fromhex(''.join(c * 2 for c in digits) if len(digits) == 3 else digits))
    if not value.startswith('rgb(') or not value.endswith(')'):
        return False
    body = value[4:-1]
    channels = [part.strip() for part in body.split(',')] if ',' in body else body.split()
    return len(channels) == 3 and all(re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]+)?', c) and
                                      242 <= float(c) <= 255 for c in channels)


def vector(path):
    # Narrow drawing subset: reject rather than silently rewriting unsupported paint or active content.
    text = local(path).decode('utf-8-sig')
    if '<!' in text or '<?' in text.lstrip().removeprefix('<?xml '):
        raise ValueError('Flatten declarations, comments and processing instructions first.')
    root = ET.fromstring(text)
    prefix = '{' + SVG + '}' if root.tag == '{' + SVG + '}svg' else ''
    if root.tag != prefix + 'svg':
        raise ValueError('Expected an SVG root.')
    bounds = [float(x) for x in re.split(r'[,\s]+', root.get('viewBox', '').strip())]
    if len(bounds) != 4 or not all(map(math.isfinite, bounds)) or min(bounds[2:]) <= 0:
        raise ValueError('Use a finite positive SVG viewBox.')
    shapes = []
    stack = [(None, root, 0)]
    while stack:
        parent, item, depth = stack.pop()
        name = item.tag.removeprefix(prefix)
        if depth > 40 or item.tag != prefix + name or (parent is not None and name not in SHAPES | {'g'}):
            raise ValueError('Use only static SVG geometry and groups.')
        if (item.text or '').strip() or (item.tail or '').strip():
            raise ValueError('Add text separately in the drawing code.')
        for attr, value in item.attrib.items():
            if attr not in ATTRS or not re.fullmatch(r'[\w\s.,%#+()\-]*', value) or 'url' in value.lower():
                raise ValueError('Unsupported attribute or paint; export plain paths with literal fills.')
        if name in SHAPES:
            if len(item):
                raise ValueError('Shapes cannot contain elements.')
            shapes.append((parent, item))
        stack.extend((item, child, depth + 1) for child in reversed(item))
    if not shapes:
        raise ValueError('No drawable geometry found.')
    if not prefix:
        root.set('xmlns', SVG)
    return root, shapes


def uri(path):
    if path.suffix.lower() == '.svg':
        root, _ = vector(path)
        data, mime = ET.tostring(root, encoding='utf-8'), 'svg+xml'
    elif path.suffix.lower() == '.png':
        data, mime = local(path), 'png'
        if (not data.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR') or len(data) < 33 or b'acTL' in data or
                not all(0 < dim <= 4096 for dim in struct.unpack('>II', data[16:24]))):
            raise ValueError('Use a static PNG, at most 4096 pixels per side.')
    else:
        raise ValueError('Use reviewed static .svg or .png sprites.')
    return f'data:image/{mime};base64,' + base64.b64encode(data).decode('ascii')


# Only validated integers and base64 enter this editable page. No paths or metadata in markup.
PAGE = '''<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Registration study</title>
<style>body{margin:0;background:#f6efdb}canvas{display:block;width:100vw;height:100vh;object-fit:contain}</style>
<canvas width="@W" height="@H" aria-label="A line of illustrated cutouts settling onto a shared baseline"></canvas>
<script>
const canvas = document.querySelector('canvas'), pen = canvas.getContext('2d', {willReadFrequently:true});
const {width:w, height:h} = canvas;
window.FRAMES = @N; window.FPS = 30; window.__T = window.FRAMES / window.FPS;
const parts = @ASSETS.map(src => {const image = new Image(); image.src = src; return image;});
// Normalized pivot: [0,0] is top left, [.5,1] is bottom centre. Change per part.
const pivots = parts.map(() => [.5, 1]);
function place(image, i, x, y, angle, scale) {
  const [u,v] = pivots[i], iw = image.naturalWidth, ih = image.naturalHeight;
  pen.save(); pen.translate(x,y); pen.rotate(angle); pen.scale(scale,scale);
  pen.drawImage(image,-u*iw,-v*ih,iw,ih);
  pen.restore();
}
function compose(seconds) {
  if (!Number.isFinite(seconds)) throw Error('Expected seconds.');
  const phase = Math.min(1, Math.max(0, seconds / window.__T));
  const slot = w / parts.length, floor = .76*h;
  pen.fillStyle = '#f6efdb'; pen.fillRect(0,0,w,h);
  pen.fillStyle = '#9a5a39'; pen.fillRect(.04*w,floor,.92*w,Math.max(1,h/300));
  parts.forEach((image,i) => {
    const progress = Math.max(0,Math.min(1,(phase - .32*i/parts.length)/.48));
    const remaining = (1-progress)**3;
    const scale = Math.min(.75*slot/image.naturalWidth,.52*h/image.naturalHeight);
    place(image,i,slot*(i+.5),floor-.15*h*remaining,(i%2?1:-1)*.16*remaining,scale);
  });
}
window.__ready = false;
window.ready = Promise.all([document.fonts.ready, ...parts.map(image => image.decode())]).then(() => {
  if (parts.some(p => !p.naturalWidth || !p.naturalHeight)) throw Error('No sprite dimensions.');
  window.draw = frame => compose(frame / window.FPS);
  window.seek = window.__seek = compose;
  compose(Number(new URLSearchParams(location.search).get('t') || 0));
  window.__ready = true;
});
</script>
'''


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    commands.add_parser('inspect').add_argument('input', type=Path)
    strip = commands.add_parser('strip')
    strip.add_argument('input', type=Path)
    strip.add_argument('output', type=Path)
    strip.add_argument('--remove', type=int, required=True, action='append')
    scene = commands.add_parser('scene')
    scene.add_argument('output', type=Path)
    scene.add_argument('parts', type=Path, nargs='+')
    scene.add_argument('--size', default='1080x1350')
    scene.add_argument('--frames', type=int, default=90)
    args = parser.parse_args()
    if args.action == 'scene':
        width, height = map(int, args.size.split('x'))
        if not all(16 <= n <= 1920 and n % 2 == 0 for n in (width, height)) or not 2 <= args.frames <= 3600:
            parser.error('Use even dimensions 16–1920 and 2–3600 frames.')
        if len(args.parts) > 8:
            parser.error('Use at most eight independent sprites per study.')
        html = PAGE.replace('@W', str(width)).replace('@H', str(height)).replace('@N', str(args.frames))
        save(args.output, '.html', html.replace('@ASSETS', json.dumps([uri(p) for p in args.parts])).encode())
        return
    root, shapes = vector(args.input)
    candidates = {i: item.get('fill') for i, (_, item) in enumerate(shapes) if light(item.get('fill', ''))}
    if args.action == 'inspect':
        print(json.dumps([{'index': i, 'fill': fill} for i, fill in candidates.items()]))
        return
    indices = set(args.remove)
    if not indices <= candidates.keys() or len(indices) >= len(shapes):
        parser.error('Select only reviewed near-white indices and retain some geometry.')
    for i in indices:
        parent, shape = shapes[i]
        parent.remove(shape)
    save(args.output, '.svg', ET.tostring(root, encoding='utf-8'))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, ET.ParseError) as error:
        raise SystemExit(str(error)) from None
