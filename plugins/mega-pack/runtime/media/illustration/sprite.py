#!/usr/bin/env python3
"""Prepare reviewed, static local artwork. No browser, network or third-party parser."""
import argparse
import base64
from contextlib import contextmanager
from copy import deepcopy
import hashlib
import json
import math
import os
from pathlib import Path
import random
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


def generate(motif, seed):
    """Draw an editable, isolated part. Only a local PRNG varies the ink and silhouette."""
    rng = random.Random(seed)
    root = ET.Element('svg', xmlns=SVG, width='512', height='512', viewBox='0 0 512 512')
    ink, dark, jade, gold, cream = '#182d39', '#11504f', '#37877b', '#f6ac42', '#ffe5a6'

    def shape(group, d, fill, **attrs):
        return ET.SubElement(group, 'path', d=d, fill=fill, **attrs)

    def stroke(group, d, paint, width):
        shape(group, d, 'none', stroke=paint, **{'stroke-width': str(width), 'stroke-linecap': 'round'})

    def dot(group, x, y, radius, paint):
        ET.SubElement(group, 'circle', cx=str(round(x, 2)), cy=str(round(y, 2)), r=str(radius), fill=paint)

    if motif == 'poppy':
        bend = rng.randint(150, 206)
        stroke(root, f'M249 483 C317 355 {bend} 268 258 148', dark, 8)
        shape(root, 'M264 403 Q176 408 111 315 L143 324 134 298 179 320 175 296 Q239 326 264 403Z', jade)
        stroke(root, 'M264 403 Q216 347 164 329', dark, 3)
        shape(root, 'M240 327 Q252 257 350 246 L330 266 368 257 Q334 304 240 327Z', dark)
        stroke(root, 'M242 325 Q283 286 324 268', jade, 3)
        flower = ET.SubElement(root, 'g', transform=f'translate(258 143) rotate({rng.randint(-13, 13)})')
        # Overlapping ruffled lobes, with a separate vein fan for each petal.
        for angle, tone in zip((-64, 54, -14, 104, -121, 167),
                               ('#c93536', '#de452d', '#fa6744', '#f05832', '#eb432c', '#ff7c45')):
            length = rng.randint(84, 104)
            petal = ET.SubElement(flower, 'g', transform=f'rotate({angle + rng.randint(-6, 6)})')
            shape(petal, f'M0 19 C-30 -1 -125 -66 -72 -92 Q-50 -115 -19 -{length} '
                          f'Q9 -119 39 -{length} C107 -106 83 -17 0 19Z', tone)
            for x in (-44, -19, 6, 31, 52):
                stroke(petal, f'M0 3 Q{x//3} -17 {x} -{rng.randint(43, 72)}', '#cf3927', 1.3)
        dot(flower, 0, 0, 27, ink)
        for i in range(22):
            a = i * math.tau / 22
            r = rng.randint(25, 37)
            x, y = r * math.cos(a), r * math.sin(a)
            stroke(flower, f'M0 0 L{x:.2f} {y:.2f}', ink, 2)
            dot(flower, x, y, rng.choice((2, 3, 4)), gold)
        dot(flower, 0, 0, 12, jade)
        dot(flower, -2, -2, 7, cream)
    elif motif == 'moth':
        # Draw once and reflect the exact markings; no independent random left/right drift.
        wing = ET.SubElement(root, 'g')
        tip = rng.randint(72, 105)
        shape(wing, 'M258 257 C98 199 62 376 144 392 Q215 425 258 291Z', dark)
        shape(wing, 'M240 271 Q105 275 122 351 C162 404 222 376 240 271Z', gold)
        shape(wing, f'M253 214 Q159 91 46 {tip} C13 135 57 290 147 302 Q198 314 258 261Z', ink)
        shape(wing, f'M235 222 Q153 113 58 {tip+22} C74 209 139 275 235 259Z', jade)
        shape(wing, 'M239 252 Q126 222 65 144 Q101 257 185 268Z', '#e8673d')
        stroke(wing, 'M251 234 Q177 153 96 135', dark, 3)
        for x, y, size in [(132, 189, rng.randint(25, 30)), (173, 331, 23)]:
            for radius, paint in [(size, cream), (size-5, ink), (size-12, jade)]:
                dot(wing, x, y, radius, paint)
            dot(wing, x-5, y-5, 4, cream)
        for i in range(12):
            dot(wing, 66 + i * 10, 208 + 83 * math.sin(i * .145), rng.randint(1, 4), gold)
        stroke(wing, 'M255 218 Q245 167 189 139', ink, 4)
        dot(wing, 189, 139, 5, ink)
        mirror = ET.SubElement(root, 'g', transform='translate(512 0) scale(-1 1)')
        mirror.extend(wing)
        shape(root, 'M256 178 C217 214 241 322 256 366 C271 322 295 214 256 178Z', ink)
        for y in range(243, 330, 15):
            span = (375-y)//7
            stroke(root, f'M{256-span} {y} q{span} 9 {2*span} 0', gold, 4)
        dot(root, 256, 202, 13, gold)
    else:
        # Overlapping thin pigment layers keep the paper outside the wash transparent.
        wash = ET.SubElement(root, 'g', transform='rotate(-14 256 256)')
        for layer in range(32):
            cx, cy = rng.randint(226, 286), rng.randint(220, 292)
            points = []
            for i in range(48):
                angle = math.tau * i / 48
                radius = 1 + .11 * math.sin(3*angle + layer/8) + rng.uniform(-.1, .1)
                points.append(f'{cx+165*radius*math.cos(angle):.1f},{cy+98*radius*math.sin(angle):.1f}')
            shape(wash, 'M' + ' L'.join(points) + 'Z', rng.choice((jade, '#52adc0', '#218c9e')), opacity='.08')
        for _ in range(620):
            dot(wash, rng.randint(55, 457), rng.randint(125, 387), rng.choice((.5, .75, 1)), rng.choice((jade, cream)))
    return ET.tostring(root, encoding='utf-8')


def uri(path, *, cutout=False):
    if cutout and path.suffix.lower() != '.svg':
        raise ValueError('Use a reviewed SVG cutout for the bird.')
    if path.suffix.lower() == '.svg':
        root, _ = vector(path)
        if cutout:
            # Keep the normalized foot in the reviewed viewBox, not an arbitrary outer viewport.
            _, _, width, height = map(float, re.split(r'[,\s]+', root.get('viewBox').strip()))
            if not .25 <= width / height <= 4:
                raise ValueError('Crop the isolated sprite to its subject before measuring its pivot.')
            for attr, side in [('width', width), ('height', height)]:
                root.set(attr, str(round(1024 * (side / max(width, height)))))
        data, mime = ET.tostring(root, encoding='utf-8'), 'svg+xml'
    elif path.suffix.lower() == '.png':
        data, mime = local(path), 'png'
        if (not data.startswith(b'\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR') or len(data) < 33 or b'acTL' in data or
                not all(0 < dim <= 4096 for dim in struct.unpack('>II', data[16:24]))):
            raise ValueError('Use a static PNG, at most 4096 pixels per side.')
    else:
        raise ValueError('Use reviewed static .svg or .png sprites.')
    return f'data:image/{mime};base64,' + base64.b64encode(data).decode('ascii')


# Only fixed templates, validated numbers and base64 enter the editable page.
PAGE = '''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>@TITLE</title>
<style>body{margin:0;background:#f6efdb}canvas{display:block;width:100vw;height:100vh;object-fit:contain}</style>
<canvas width="@W" height="@H" aria-label="@LABEL"></canvas>
<script>
const canvas = document.querySelector('canvas'), pen = canvas.getContext('2d', {willReadFrequently:true});
const {width:w, height:h} = canvas;
window.FRAMES = @N; window.FPS = 30; window.__T = window.FRAMES / window.FPS;
const parts = @ASSETS.map(src => {const image = new Image(); image.src = src; return image;});
// Normalized pivot: [0,0] is top left, [.5,1] is bottom centre. Change per part.
const pivots = @PIVOTS;
function place(image, i, x, y, angle, scale) {
  const [u,v] = pivots[i], iw = image.naturalWidth, ih = image.naturalHeight;
  pen.save(); pen.translate(x,y); pen.rotate(angle); pen.scale(scale,scale);
  pen.drawImage(image,-u*iw,-v*ih,iw,ih);
  pen.restore();
}
@MOTION
window.__ready = false;
window.ready = Promise.all([document.fonts.ready, ...parts.map(image => image.decode())]).then(() => {
  if (parts.some(p => !p.naturalWidth || !p.naturalHeight)) throw Error('No sprite dimensions.');
  if (typeof checkCutout === 'function') checkCutout();
  window.draw = frame => compose(frame / window.FPS);
  window.seek = window.__seek = compose;
  compose(Number(new URLSearchParams(location.search).get('t') || 0));
  window.__ready = true;
});
</script>
</html>
'''


STUDY = '''function compose(seconds) {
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
'''


PORTRAIT = '''const paper = '#f6efdb', ink = '#152f37', rust = '#b63b24';
const clamp = t => Math.max(0, Math.min(1, t));
const smooth = t => t*t*(3-2*t);
function type(text, x, y, font, color=ink) {
  pen.font = font; pen.fillStyle = color;
  pen.fillText(text, x, y);
}
function closeLine(frame, text) {
  if (frame <= 300) return;
  pen.save(); pen.globalAlpha = smooth(clamp((frame-300)/24));
  type(text, 80, 1250, 'italic 66px Georgia, serif', rust);
  pen.restore();
}

// Transport is opt-in. The image depends only on the requested frame, never on the timer.
let current = 0, timer;
function paint(frame) {
  current = Math.max(0, Math.min(window.FRAMES-1, Math.floor(frame + 1e-7)));
  pen.fillStyle = paper; pen.fillRect(0,0,w,h);
  drawStory(current);
  canvas.setAttribute('aria-valuenow', current);
}
function compose(seconds) {
  if (!Number.isFinite(seconds)) throw Error('Expected seconds.');
  clearTimeout(timer); timer = undefined;
  paint(seconds * window.FPS);
}
function toggle() {
  if (!window.__ready) return;
  if (timer !== undefined) { compose(current/window.FPS); return; }
  const start = performance.now(), from = current === window.FRAMES-1 ? 0 : current;
  function tick() {
    paint(from + (performance.now()-start)*window.FPS/1000);
    timer = current === window.FRAMES-1 ? undefined : setTimeout(tick, 1000/window.FPS);
  }
  tick();
}
canvas.tabIndex = 0;
canvas.setAttribute('role','slider');
canvas.setAttribute('aria-valuemin',0); canvas.setAttribute('aria-valuemax',window.FRAMES-1);
canvas.title = 'Click or Space to play or pause. Arrows step frames. Home restarts.';
canvas.onclick = toggle;
canvas.onkeydown = e => {
  if (!window.__ready) return;
  const step = e.shiftKey ? window.FPS : 1;
  const moves = {ArrowLeft:-step, ArrowRight:step, ArrowDown:-step, ArrowUp:step, Home:-current, End:window.FRAMES};
  if (e.key === ' ') { if (!e.repeat) toggle(); }
  else if (Object.hasOwn(moves,e.key)) window.draw(current + moves[e.key]);
  else return;
  e.preventDefault();
};
'''


COMPOUNDING = '''// Each split bisects the parent's cell. Positions are exact, not accumulated velocities.
const splits = [30,72,109,141,169,193,214,232,247,260];
const fields = [[[540,714]]];
for (let k=0; k<splits.length; k++) {
  const stride = (k%2 ? 880 : 960) / 2**(2+Math.floor(k/2));
  const dx = k%2 ? 0 : stride, dy = k%2 ? stride : 0;
  fields.push(fields[k].flatMap(([x,y]) => [[x-dx,y-dy],[x+dx,y+dy]]));
}
window.CUES = [...splits, 300].map(f => f/window.FPS);
function drawStory(f) {
  const k = splits.filter(frame => frame<=f).length;
  const start = splits[k-1] ?? 0, end = splits[k] ?? 270;
  const u = k ? clamp((f-start)/Math.floor((end-start)*.82)) : 1;
  const ease = u*u, dots = fields[k];
  const radius = 51 * .858**(k ? k-1+ease : 0);
  dots.forEach(([x,y], i) => {
    const [px,py] = k ? fields[k-1][i>>1] : [x,y];
    pen.beginPath(); pen.arc(px+(x-px)*ease,py+(y-py)*ease,radius,0,Math.PI*2);
    pen.fillStyle = i===dots.length-1 ? rust : ink; pen.fill();
  });
  type(dots.length.toLocaleString('en-US'), 66, 206, 'bold 190px Georgia, serif');
  type('DOUBLINGS', 790, 118, 'bold 32px monospace', rust);
  type(String(k).padStart(2,'0') + ' / 10', 790, 188, '44px monospace');
  pen.fillStyle = ink; pen.fillRect(80,252,920,3);
  closeLine(f, 'It began with one.');
}
'''


BLANK_PAGE = '''function checkCutout() {
  // Reject the wrong asset rather than guessing which pixels should be erased.
  const proof = document.createElement('canvas'); proof.width = proof.height = 128;
  const g = proof.getContext('2d'); g.drawImage(parts[0],0,0,128,128);
  const pixels = g.getImageData(0,0,128,128).data;
  let clear = 0, solid = 0;
  for (let i=3; i<pixels.length; i+=4) {
    if (pixels[i]===0) clear++;
    if (pixels[i]>32) solid++;
  }
  if (clear<128 || solid<128) throw Error('Expected visible artwork and a transparent surround.');
}
const rows = [
  'A mark pulls a thread.', 'The thread becomes a line.',
  'The line slips under the door', 'and winds around the table.',
  'Another finds the window.', 'Now a hundred loose ends',
  'are lifting in the draft.', 'I put my pencil down.',
  'All the little strokes of ink', 'have learned to beat their wings.'
];
const arrivals = [90,114,136,156,174,190,204,216,226,234];
window.CUES = [60,90,138,270,300].map(f => f/window.FPS);
function drawStory(f) {
  const x = 80, y = 376, word = 'Begin';
  pen.font = '224px Georgia, serif';
  const advance = pen.measureText(word).width * smooth(clamp((f-60)/26));
  if (f>=60) {
    pen.save(); pen.beginPath(); pen.rect(x-4,0,advance+8,y+64); pen.clip();
    pen.fillStyle=ink; pen.fillText(word,x,y); pen.restore();
  }
  if (f<87) {
    pen.fillStyle=rust; pen.fillRect(x+advance, y-155, 8, 170);
    return;
  }
  const last = pen.measureText('n');
  const anchor = x+pen.measureText('Begi').width + .58*last.width;
  const perch = y-last.actualBoundingBoxAscent;
  if (f>=90) {
    const flight = smooth(clamp((f-138)/124));
    const angle = .075*Math.sin((Math.min(f,262)-90)/10)*(1-flight) - .12*flight;
    const image = parts[0], scale = 162/Math.max(image.naturalWidth,image.naturalHeight);
    pen.save(); pen.globalAlpha = smooth(clamp((f-90)/16));
    place(image,0,anchor+(826-anchor)*flight,perch+(210-perch)*flight-20*Math.sin(Math.PI*flight),angle,scale);
    pen.restore();
  }
  // The pen moves down from the original cursor, opening one line after another.
  rows.forEach((line,i) => {
    const u = clamp((f-arrivals[i])/36);
    if (!u) return;
    const baseline = 494+i*70;
    pen.save(); pen.beginPath(); pen.rect(x-4,baseline-52,922*smooth(u),68); pen.clip();
    type(line,x,baseline,'52px Georgia, serif'); pen.restore();
  });
  closeLine(f, 'The page has found its sky.');
}
'''


def page(output, title, label, motion, assets, pivots, width=1080, height=1350, frames=375):
    markup = PAGE.replace('@W', str(width)).replace('@H', str(height)).replace('@N', str(frames))
    markup = markup.replace('@TITLE', title).replace('@LABEL', label).replace('@MOTION', motion)
    markup = markup.replace('@PIVOTS', json.dumps(pivots)).replace('@ASSETS', json.dumps(assets))
    save(output, '.html', markup.encode())


def review_sheet(root, shapes, selected):
    """Show what remains AND what would disappear. Keep all group transforms and paint."""
    # Fit the *viewport* to the tile, not the viewBox. Let the source SVG apply its
    # own alignment, stretching or cropping inside that viewport, just as strip does.
    dimensions = [root.get(axis) for axis in ('width', 'height')]
    if dimensions == [None, None]:
        width, height = map(float, re.split(r'[,\s]+', root.get('viewBox').strip())[2:])
    else:
        sizes = [re.fullmatch(r'([0-9]+(?:\.[0-9]+)?|\.[0-9]+)(?:px)?', (s or '').strip()) for s in dimensions]
        if not all(m and math.isfinite(float(m[1])) and float(m[1]) > 0 for m in sizes):
            raise ValueError('Review requires positive width and height in pixels, or omit both to use the viewBox.')
        width, height = (float(m[1]) for m in sizes)
    proof = ET.Element('{' + SVG + '}svg', viewBox='0 0 1160 376', width='1160', height='376')
    ET.SubElement(proof, 'title').text = 'Backdrop review: original, proposed cutout, removal only'
    ET.SubElement(proof, 'rect', width='1160', height='376', fill='#f3f2ed')
    for col, label in enumerate(('Original', 'Proposed cutout', 'Removal only')):
        x = str(20 + 380 * col)
        ET.SubElement(proof, 'text', {'x': x, 'y': '37', 'fill': '#14212a', 'font-size': '22',
                                      'font-family': 'system-ui', 'font-weight': '600'}).text = label
        # Clip each comparison separately, even if the original SVG transforms its root.
        tile = ET.SubElement(proof, 'svg', x=x, y='56', width='360', height='300', overflow='hidden')
        ET.SubElement(tile, 'rect', width='360', height='300', fill='#6a7d87')
        panel, parts = deepcopy((root, shapes))
        for i, (parent, shape) in enumerate(parts):
            if (col == 1 and i in selected) or (col == 2 and i not in selected):
                parent.remove(shape)
        for item in panel.iter():
            item.attrib.pop('id', None)  # No cross-panel collisions. The actual cutout retains its IDs.
        frame = ET.SubElement(tile, 'svg', width='360', height='300', viewBox=f'0 0 {width} {height}')
        panel.attrib.update(x='0', y='0', overflow='hidden')
        panel.attrib.setdefault('width', str(width))
        panel.attrib.setdefault('height', str(height))
        frame.append(panel)
    return ET.tostring(proof, encoding='utf-8')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest='action', required=True)
    art = commands.add_parser('generate', help='Draw a transparent editable SVG, offline.')
    art.add_argument('motif', choices=('poppy', 'moth', 'wash'))
    art.add_argument('output', type=Path)
    art.add_argument('--seed', type=int, default=0)
    commands.add_parser('inspect').add_argument('input', type=Path)
    review = commands.add_parser('review', allow_abbrev=False, help='Preview a proposed removal on a dark ground.')
    review.add_argument('--authorized', action='store_true', required=True, help='Confirm approval to embed the artwork.')
    strip = commands.add_parser('strip', allow_abbrev=False)
    strip.add_argument('--review', help='Check the drawing and selection against the reviewed sheet fingerprint.')
    for action in (review, strip):
        action.add_argument('input', type=Path)
        action.add_argument('output', type=Path)
        action.add_argument('--remove', type=int, required=True, action='append')
    scene = commands.add_parser('scene')
    scene.add_argument('output', type=Path)
    scene.add_argument('parts', type=Path, nargs='+')
    scene.add_argument('--size', default='1080x1350')
    scene.add_argument('--frames', type=int, default=90)
    dots = commands.add_parser('compounding', help='Build a seekable 12.5 s dot-doubling portrait.')
    dots.add_argument('output', type=Path)
    poem = commands.add_parser('blank-page', allow_abbrev=False,
                               help='Build a seekable 12.5 s poem from a cleared SVG cutout.')
    poem.add_argument('output', type=Path)
    poem.add_argument('bird', type=Path)
    poem.add_argument('--authorized', action='store_true', required=True, help='Confirm approval to embed this bird.')
    poem.add_argument('--pivot', type=float, nargs=2, metavar=('U', 'V'), required=True)
    args = parser.parse_args()
    if args.action == 'compounding':
        page(args.output, 'It began with one', 'One dot splits ten times into 1,024, with a live total.',
             PORTRAIT + COMPOUNDING, [], [])
        return
    if args.action == 'blank-page':
        if not all(0 <= coord <= 1 for coord in args.pivot):
            parser.error('Use a normalized pivot between 0 and 1 on both axes.')
        page(args.output, 'The page has found its sky', 'A cursor writes Begin. A bird lifts as the page fills with words.',
             PORTRAIT + BLANK_PAGE, [uri(args.bird, cutout=True)], [args.pivot])
        return
    if args.action == 'generate':
        if not 0 <= args.seed < 2**32:
            parser.error('Use an unsigned 32-bit seed.')
        save(args.output, '.svg', generate(args.motif, args.seed))
        return
    if args.action == 'scene':
        width, height = map(int, args.size.split('x'))
        if not all(16 <= n <= 1920 and n % 2 == 0 for n in (width, height)) or not 2 <= args.frames <= 3600:
            parser.error('Use even dimensions 16–1920 and 2–3600 frames.')
        if len(args.parts) > 8:
            parser.error('Use at most eight independent sprites per study.')
        page(args.output, 'Registration study', 'A line of illustrated cutouts settling onto a shared baseline',
             STUDY, [uri(p) for p in args.parts], [[.5, 1] for _ in args.parts], width, height, args.frames)
        return
    root, shapes = vector(args.input)
    candidates = {i: item.get('fill') for i, (_, item) in enumerate(shapes) if light(item.get('fill', ''))}
    if args.action == 'inspect':
        print(json.dumps([{'index': i, 'fill': fill} for i, fill in candidates.items()]))
        return
    indices = set(args.remove)
    if not indices <= candidates.keys() or len(indices) >= len(shapes):
        parser.error('Select only reviewed near-white indices and retain some geometry.')
    if args.action == 'review' or args.review is not None:
        # Fingerprint the same validated tree we will transform, not a second read of its path.
        selection = sorted(indices)
        fingerprint = hashlib.sha256(ET.tostring(root, encoding='utf-8') + b'\0' + json.dumps(selection).encode()).hexdigest()
        if args.action == 'review':
            save(args.output, '.svg', review_sheet(root, shapes, indices))
            print(json.dumps({'remove': selection, 'review': fingerprint}))
            return
        if args.review != fingerprint:
            parser.error('The drawing or removal selection does not match this review. Inspect a fresh sheet.')
    for i in indices:
        parent, shape = shapes[i]
        parent.remove(shape)
    save(args.output, '.svg', ET.tostring(root, encoding='utf-8'))


if __name__ == '__main__':
    try:
        main()
    except (ValueError, OSError, ET.ParseError) as error:
        raise SystemExit(str(error)) from None
