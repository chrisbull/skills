"""Encode reviewed PNG slide captures and optional mono PCM WAV clips. No network or speech service."""
import json
import os
from pathlib import Path
import re
import struct
import subprocess
import sys
import tempfile
import wave


def require(condition, message='Invalid scene list.'):
    if not condition:
        raise ValueError(message)


def snapshot(name, suffix, maximum):
    require(isinstance(name, str) and re.fullmatch(r'[\w][\w .-]*\.' + suffix, name), 'Use local filenames.')
    file = Path(name)
    require(not file.is_symlink() and file.is_file() and file.stat().st_size <= maximum, 'Invalid input file.')
    with file.open('rb') as stream:
        data = stream.read(maximum + 1)
    require(0 < len(data) <= maximum)
    return data


def prepare(work, scenes):
    require(isinstance(scenes, list) and 1 <= len(scenes) <= 60)
    size = rate = None
    frames = 0
    audio = {}
    volume = 0
    for i, row in enumerate(scenes):
        require(isinstance(row, list) and len(row) in (2, 3))
        name, count = row[:2]
        require(type(count) is int and 0 < count <= 1800)
        frames += count
        require(frames <= 9000, 'Maximum running time is five minutes.')
        data = snapshot(name, 'png', 16 << 20)
        volume += len(data)
        require(volume <= 256 << 20, 'Image budget exceeded.')
        require(len(data) >= 33 and data[:16] == b'\x89PNG\r\n\x1a\n\0\0\0\rIHDR', 'Expected PNG.')
        dims = struct.unpack('>II', data[16:24])
        require(all(2 <= n <= 3840 and n % 2 == 0 for n in dims) and dims == (size or dims),
                'Use one even frame size for the entire deck.')
        require(data[24:26] == bytes([8, 2]), 'Use a flattened 8-bit RGB PNG.')
        pos = 33
        while pos < len(data):
            require(pos + 12 <= len(data))
            length, tag = struct.unpack('>I4s', data[pos:pos + 8])
            require(tag not in (b'tRNS', b'acTL', b'IHDR'), 'Flatten transparency or animation first.')
            pos += length + 12
        require(pos == len(data) and data[-8:-4] == b'IEND')
        size = dims
        (work / f'{i}.png').write_bytes(data)
        if len(row) == 3:
            path = work / f'{i}.wav'
            path.write_bytes(snapshot(row[2], 'wav', 6 << 20))
            with wave.open(str(path), 'rb') as src:
                rate = rate or src.getframerate()
                require(rate in (8000, 16000, 24000, 44100, 48000) and rate == src.getframerate()
                        and src.getnchannels() == 1 and src.getsampwidth() == 2, 'Use one mono PCM16 sample rate.')
                n = src.getnframes()
                require(0 < n * 30 <= count * rate, 'Clip missing or longer than the scene.')
                audio[i] = src.readframes(n)
                require(len(audio[i]) == n * 2, 'Truncated clip.')
    if rate:
        with wave.open(str(work / 'voice.wav'), 'wb') as out:
            out.setparams((1, 2, rate, 0, 'NONE', ''))
            offset = 0
            for i, row in enumerate(scenes):
                n = (offset + row[1]) * rate // 30 - offset * rate // 30
                out.writeframesraw(audio.get(i, b'').ljust(2 * n, b'\0'))
                offset += row[1]
    return frames, bool(rate)


def encode(work, scenes, audio):
    def run(*args):
        subprocess.run(['ffmpeg', '-v', 'error', '-nostdin', '-n', '-protocol_whitelist', 'file', *args],
                       cwd=work, stdin=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True, timeout=180)

    # The image sequence and the narration share one frame index; never concatenate
    # independently rounded movie segments. Links stay in this private job folder.
    index = 0
    for i, row in enumerate(scenes):
        for _ in range(row[1]):
            os.link(work / f'{i}.png', work / f'frame{index:05}.png')
            index += 1
    voice = ['-protocol_whitelist', 'file', '-f', 'wav', '-i', 'voice.wav', '-c:a', 'aac'] if audio else ['-an']
    run('-f', 'image2', '-framerate', '30', '-i', 'frame%05d.png', *voice, '-pix_fmt', 'yuv420p',
        '-c:v', 'libx264', '-threads', '2', '-preset', 'veryfast', '-movflags', '+faststart', 'out.mp4')
    return json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-protocol_whitelist', 'file',
                                               '-show_entries', 'stream=codec_type,nb_frames,r_frame_rate,duration:packet=stream_index,pts_time',
                                               '-of', 'json', 'out.mp4'], cwd=work,
                                              stderr=subprocess.DEVNULL, timeout=30))


def main():
    require(len(sys.argv) == 2 and re.fullmatch(r'[\w][\w .-]*\.mp4', sys.argv[1]), 'Supply one new local .mp4 name.')
    dest = Path(sys.argv[1])
    require(not os.path.lexists(dest), 'Output already exists.')
    raw = sys.stdin.buffer.read(65537)
    require(len(raw) <= 65536)
    scenes = json.loads(raw)
    with tempfile.TemporaryDirectory(dir='.') as folder:
        work = Path(folder).resolve()
        count, audio = prepare(work, scenes)
        probe = encode(work, scenes, audio)
        streams = probe['streams']
        times = sorted(float(q['pts_time']) for q in probe['packets'] if q['stream_index'] == 0)
        require(len(times) == count and all(abs(t - i / 30) < 1e-5 for i, t in enumerate(times)))
        require(abs(float(streams[0]['duration']) - count / 30) < 1e-5)
        require([s['codec_type'] for s in streams] == (['video', 'audio'] if audio else ['video'])
                and int(streams[0]['nb_frames']) == count and streams[0]['r_frame_rate'] == '30/1', 'Unexpected encode.')
        (work / 'out.mp4').chmod(0o600)
        os.link(work / 'out.mp4', dest)
    print(json.dumps(dict(output=dest.name, frames=count, fps=30, audio=audio)))


if __name__ == '__main__':
    try:
        main()
    except (OSError, subprocess.SubprocessError, EOFError, wave.Error, ValueError, RecursionError, KeyError, IndexError, TypeError, struct.error):
        sys.exit('No export. Check local inputs, output name, frame limits and ffmpeg/ffprobe with H.264 support.')
