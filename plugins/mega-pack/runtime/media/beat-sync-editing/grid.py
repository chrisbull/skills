"""Turn reviewed picture cut cues into non-overlapping half-open frame ranges."""
from fractions import Fraction
import json
import re
import sys


def require(ok, message):
    if not ok:
        raise ValueError(message)


def number(value):
    text = str(value)
    require(re.fullmatch(r'[0-9]{1,10}(?:[./][0-9]{1,10})?', text), 'expected unsigned decimal or fraction')
    return Fraction(text)


def plan(data):
    require(isinstance(data, dict) and 'fps' in data, 'expected one object including fps')
    fps = number(data['fps'])
    require(1 <= fps <= 1000, 'fps out of range')
    fixed = 'intervals' in data
    if fixed:
        require(set(data) - {'offset'} == {'fps', 'bpm', 'intervals'}, 'use bpm, intervals and optional offset')
        bpm, offset = number(data['bpm']), number(data.get('offset', 0))
        require(1 <= bpm <= 1000, 'bpm out of range')
    else:
        require(set(data) == {'fps', 'seconds'}, 'use absolute seconds or a fixed grid, not both')
    values = data['intervals' if fixed else 'seconds']
    require(isinstance(values, list) and 2 <= len(values) <= 10000, 'supply 2 to 10000 cues including the end')
    markers, cuts = [], []
    for value in values:
        marker = {}
        if fixed:
            require(type(value) is int and 0 <= value <= 100000000, 'expected whole elapsed intervals')
            seconds = offset + value * 60 / bpm
            marker.update(interval=value, onset=value + 1)
        else:
            seconds = number(value)
        ideal = seconds * fps
        frame = int(ideal + Fraction(1, 2))
        require(frame < 2**31, 'frame number exceeds timeline limit')
        if markers:
            start = markers[-1]['frame']
            require(start < frame, 'cues must advance by at least one rendered frame')
            cuts.append({'from': start, 'durationInFrames': frame - start})
        markers.append(dict(marker, seconds=str(seconds), frame=frame, errorFrames=str(frame - ideal)))
    return dict(fps=str(fps), markers=markers, cuts=cuts)


def unique(pairs):
    require(len(dict(pairs)) == len(pairs), 'duplicate field')
    return dict(pairs)


if __name__ == '__main__':
    try:
        require(len(sys.argv) == 1, 'supply JSON on stdin; see runtime/media.md')
        raw = sys.stdin.buffer.read(262145)
        require(len(raw) <= 262144, 'input exceeds 256 KiB')
        print(json.dumps(plan(json.loads(raw.decode('utf8'), parse_float=str, object_pairs_hook=unique))))
    except (ValueError, ZeroDivisionError, RecursionError) as exc:
        print('grid:', str(exc) if type(exc) is ValueError and len(str(exc)) < 80 else 'invalid input', file=sys.stderr)
        sys.exit(2)
