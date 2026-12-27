"""Plan or synthesize an original ambient bed locally. No samples, input music or network."""
import argparse
from array import array
from fractions import Fraction
import json
from math import exp, sin, tau
import os
import random
import re
import sys
import tempfile
import wave


RATE = 48000


def intervals(values, seconds):
    result = []
    previous = 0
    for value in values:
        if not re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{1,6})?:[0-9]{1,3}(?:\.[0-9]{1,6})?', value):
            raise ValueError
        start, end = map(Fraction, value.split(':'))
        a, b = round(start * RATE), round(end * RATE)
        if not previous <= start < end <= seconds or a >= b:
            raise ValueError
        result.append((a, b))
        previous = end
    return result


def render(stream, frames, beats, seed, voice=()):
    # A soft tonic drone with two moving upper voices and sparse felt-like plucks.
    # Change voicings on a bar line, not at the rounded end of each preceding bar.
    rng = random.Random(seed)
    root = rng.choice((43, 46, 48, 50, 53))
    def angular(step):
        return tau * 440 * 2 ** ((root + step - 69) / 12)

    # Adjacent windows share the quieter of the release and the next lead-in.
    index = 0
    lead, release = RATE // 10, RATE // 4
    drone = angular(0)
    with wave.open(stream, 'wb') as wav:
        wav.setparams((1, 2, RATE, frames, 'NONE', 'not compressed'))
        for i, start in enumerate(beats):
            if i % 4 == 0:
                low, high = map(angular, rng.choice(((7, 16), (9, 14), (4, 19), (7, 21))))
            pluck = rng.choice((high, low * 2, drone * 4))
            strength = rng.uniform(.035, .09) if i % 4 != 2 else 0
            end = beats[i + 1] if i + 1 < len(beats) else frames
            pcm = array('h')
            for j in range(start, end):
                t = j / RATE
                age = (j - start) / RATE
                phase = ((i % 4) + (j - start) / (end - start)) / 4
                swell = sin(phase * tau / 2) ** 2
                pad = .095 * sin(drone * t) + .09 * swell * (sin(low * t) + .72 * sin(high * t))
                attack = min(1, age * 120, (end - 1 - j) / (.02 * RATE))
                note = strength * attack * exp(-5 * age) * sin(pluck * age)
                fade = min(1, t / .18, (frames - 1 - j) / (.45 * RATE))
                if voice:
                    if index < len(voice) and j >= voice[index][1]:
                        index += 1
                    into = max(0, voice[index][0] - j) / lead if index < len(voice) else 1
                    out = (j - voice[index-1][1]) / release if index else 1
                    fade *= .25 + .75 * min(1, into, out)
                pcm.append(round(32767 * fade * (pad + note)))
            if sys.byteorder != 'little':
                pcm.byteswap()
            wav.writeframesraw(pcm.tobytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument('--seconds', required=True, help='0.5 to 180 seconds; up to six fractional digits')
    parser.add_argument('--bpm', type=int, required=True, help='integer, 40 to 200')
    parser.add_argument('--seed', type=int, default=11)
    parser.add_argument('--output', help='new simple WAV filename in the current private directory; omit for JSON plan')
    parser.add_argument('--voice', action='append', default=[], metavar='START:END',
                        help='repeat for ordered narration intervals in seconds; dip the bed by 12 dB')
    args = parser.parse_args()
    if not re.fullmatch(r'[0-9]{1,3}(?:\.[0-9]{1,6})?', args.seconds):
        parser.error('invalid decimal duration')
    seconds = Fraction(args.seconds)
    if not Fraction(1, 2) <= seconds <= 180 or not 40 <= args.bpm <= 200 or not 0 <= args.seed < 2**32:
        parser.error('expected 0.5–180 seconds, 40–200 bpm and unsigned 32-bit seed')
    try:
        voice = intervals(args.voice, seconds)
    except ValueError:
        parser.error('expected each voice interval as START:END, ordered, non-overlapping and inside the bed')
    frames = round(seconds * RATE)
    beats = [round(Fraction(t, args.bpm)) for t in range(0, frames * args.bpm, 60 * RATE)]
    if beats[-1] == frames:
        beats.pop()
    if args.output:
        if not re.fullmatch(r'[A-Za-z0-9][A-Za-z0-9_-]{0,75}\.wav', args.output):
            parser.error('expected a simple name such as bed.wav')
        try:
            if os.path.lexists(args.output):
                parser.error('output already exists')
            with tempfile.NamedTemporaryFile(dir='.', suffix='.wav') as work:
                render(work, frames, beats, args.seed, voice)
                work.flush()
                os.link(work.name, args.output)  # Atomic publication, never replace a destination.
        except OSError as error:
            parser.error(f'cannot publish audio: {error.strerror}')
    print(json.dumps(dict(rate=RATE, frames=frames, beatFrames=beats, bpm=args.bpm,
                          seed=args.seed, output=args.output, **({'voiceFrames': voice} if voice else {}))))


if __name__ == '__main__':
    main()
