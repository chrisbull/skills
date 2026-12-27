"""Assemble synthetic, silent slide fixtures. Never use a voice provider or browser."""
from pathlib import Path
import json
import importlib.util
import shutil
import struct
import subprocess
import sys
import tempfile
import unittest
import wave
import zlib


ROOT = Path(__file__).resolve().parents[1]
MOVIE = ROOT / 'toolkit/visual/movie.py'


def prepare(folder, scenes):
    spec = importlib.util.spec_from_file_location('visual_movie', MOVIE)
    movie = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(movie)
    from unittest.mock import patch
    # Resolve valid fixture files inside the test folder without changing process cwd.
    with patch.object(movie, 'Path', lambda n: folder / n):
        return movie.prepare(folder, scenes)


def png(red):
    def chunk(name, data):
        return struct.pack('>I', len(data)) + name + data + struct.pack('>I', zlib.crc32(name + data))
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', 160, 90, 8, 2, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress((b'\0' + bytes((red, 0, 128)) * 160) * 90)) + chunk(b'IEND', b''))


class Movie(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory(dir=ROOT.parents[1])
        self.addCleanup(temp.cleanup)
        self.folder = Path(temp.name)
        (self.folder / 'one.png').write_bytes(png(190))
        (self.folder / 'two.png').write_bytes(png(10))
        with wave.open(str(self.folder / 'clip.wav'), 'wb') as wav:
            wav.setparams((1, 2, 8000, 0, 'NONE', ''))
            wav.writeframes(b'\0' * 8000)
        self.out = self.folder / 'story.mp4'

    def check(self, scenes, ok=False):
        r = subprocess.run([sys.executable, '-IB', MOVIE, self.out.name], input=json.dumps(scenes),
                           text=True, cwd=self.folder, capture_output=True, timeout=30)
        self.assertEqual(r.returncode, 0 if ok else 1, r.stderr)
        return r

    def test_reject_unsafe_inputs_before_encoding(self):
        (self.folder / 'link.png').symlink_to('one.png')
        for scene in (['../one.png', 30], ['link.png', 30], ['https://example.invalid/i.png', 30],
                      ['one.png', 0], ['one.png', True], ['one.png', 1, 'clip.wav'], ['one.png', 1000000]):
            with self.assertRaisesRegex(ValueError, 'Invalid scene|Invalid input|local filenames|longer than'):
                prepare(self.folder, [scene])
            self.check([scene])
            self.assertFalse(self.out.exists())

    def test_reject_transparency_in_rgb_palette(self):
        raw = png(190)
        transparency = b'tRNS' + struct.pack('>HHH', 190, 0, 128)
        block = struct.pack('>I', 6) + transparency + struct.pack('>I', zlib.crc32(transparency))
        (self.folder / 'alpha.png').write_bytes(raw[:33] + block + raw[33:])
        with self.assertRaisesRegex(ValueError, 'Flatten transparency'):
            prepare(self.folder, [['alpha.png', 15]])
        self.check([['alpha.png', 15]])
        self.assertFalse(self.out.exists())

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'local ffmpeg suite needed')
    def test_many_short_cuts_use_one_frame_clock(self):
        self.check([['one.png', 1], ['two.png', 1]] * 9, True)
        stamp = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-select_streams', 'v',
                                                   '-show_entries', 'frame=pts_time:stream=duration', '-of', 'json', self.out]))
        self.assertAlmostEqual(float(stamp['streams'][0]['duration']), 0.6, places=5)
        self.assertEqual(len(stamp['frames']), 18)
        for i, row in enumerate(stamp['frames']):
            self.assertAlmostEqual(float(row['pts_time']), i / 30, places=5)

    @unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'local ffmpeg suite needed')
    def test_voice_optional_exact_frame_budget_and_no_overwrite(self):
        for voiced in (False, True):
            data = [['one.png', 18], ['two.png', 15] + (['clip.wav'] if voiced else [])]
            result = json.loads(self.check(data, True).stdout)
            self.assertEqual(result, {'output': 'story.mp4', 'frames': 33, 'fps': 30, 'audio': voiced})
            streams = json.loads(subprocess.check_output(['ffprobe', '-v', 'error', '-show_streams', '-of', 'json', self.out]))['streams']
            self.assertEqual([s['codec_type'] for s in streams], ['video'] + (['audio'] if voiced else []))
            self.assertEqual(int(streams[0]['nb_frames']), 33)
            self.assertAlmostEqual(float(streams[0]['duration']), 1.1, places=5)
            if voiced:
                self.assertAlmostEqual(float(streams[1]['duration']), 1.1, delta=1 / 30)
            payload = self.out.read_bytes()
            self.check(data)
            self.assertEqual(self.out.read_bytes(), payload)
            self.out.unlink()
