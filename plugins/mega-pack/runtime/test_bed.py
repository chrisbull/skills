"""An original local backing track, never an external generation request."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
import wave

import pack


class Bed(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def invoke(self, *options, ok=True):
        result = subprocess.run([sys.executable, '-IB', pack.BASE / 'runtime/media/soundtrack/scripts/bed.py',
                                 *options], cwd=self.root, text=True, capture_output=True, timeout=15)
        if ok:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertNotEqual(result.returncode, 0)
        self.assertNotIn('Traceback', result.stderr)
        self.assertEqual(result.stdout, '')

    def test_plan_exact_beats_without_writing_audio(self):
        data = self.invoke('--seconds', '12.5', '--bpm', '121')
        self.assertEqual(data['frames'], 600000)
        self.assertEqual(data['beatFrames'], [round(i*60*48000/121) for i in range(26)])
        self.assertEqual(list(self.root.iterdir()), [])
        self.assertIn('runtime/media/soundtrack/scripts/bed.py',
                      pack.playbook('craft:soundtrack', show=True)['local_tools']['scripts'])

    def test_local_files_have_the_requested_length_headroom_and_repeatable_sound(self):
        for name, seed in [('a.wav', '4'), ('b.wav', '4'), ('c.wav', '5')]:
            self.invoke('--seconds', '2.25', '--bpm', '110', '--seed', seed, '--output', name)
        a = (self.root / 'a.wav').read_bytes()
        self.assertEqual(a, (self.root / 'b.wav').read_bytes())
        self.assertNotEqual(a, (self.root / 'c.wav').read_bytes())
        with wave.open(str(self.root / 'a.wav'), 'rb') as w:
            self.assertEqual(w.getparams()[:4], (1, 2, 48000, 108000))
            pcm = struct.unpack('<108000h', w.readframes(108000))
            self.assertEqual((pcm[0], pcm[-1]), (0, 0))
            self.assertLess(max(map(abs, pcm)), 24000)
            for n in range(0, len(pcm), 12000):
                self.assertGreater(max(map(abs, pcm[n:n+12000])), 500)

    def test_never_overwrite_or_follow_output_paths(self):
        (self.root / 'old.wav').write_bytes(b'keep')
        (self.root / 'link.wav').symlink_to('old.wav')
        for name in ['old.wav', 'link.wav', '../escape.wav', 'fake.mp3', '.private.wav']:
            self.invoke('--seconds','1','--bpm','90','--output', name, ok=False)
        for seconds, bpm in [('nan','120'), ('0','120'), ('1','0'), ('1','99999'), ('1000','120')]:
            self.invoke('--seconds', seconds, '--bpm', bpm, '--output', 'bad.wav', ok=False)
        self.assertEqual((self.root / 'old.wav').read_bytes(), b'keep')
        self.assertFalse((self.root / 'bad.wav').exists())
