"""Rehearse timecoded voice gaps on the real offline composer, without samples or a provider."""
from array import array
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
import wave


BED = Path(__file__).resolve().parent / 'media/soundtrack/scripts/bed.py'


class ScoreDelivery(unittest.TestCase):
    def bed(self, root, *args, ok=True):
        result = subprocess.run([sys.executable, '-IB', BED, '--seconds', '2', '--bpm', '80', *args],
                                cwd=root, capture_output=True, text=True, timeout=10)
        self.assertEqual(result.returncode, 0 if ok else 2, result.stderr)
        if ok:
            return json.loads(result.stdout)
        self.assertIn('voice interval', result.stderr)

    def test_voice_windows_are_sample_accurate_without_retiming_the_score(self):
        with tempfile.TemporaryDirectory() as root:
            windows = ['--voice', '0.25:0.75', '--voice', '0.8:1.2']
            plan = self.bed(root, *windows)
            self.assertEqual(plan['voiceFrames'], [[12000, 36000], [38400, 57600]])
            self.assertFalse(list(Path(root).iterdir()))
            raw = self.bed(root, '--output', 'raw.wav')
            mix = self.bed(root, '--output', 'mix.wav', *windows)
            self.assertEqual(raw['beatFrames'], mix['beatFrames'])
            self.assertEqual(plan, mix | dict(output=None))
            def pcm(filename):
                with wave.open(str(Path(root) / filename)) as audio:
                    self.assertEqual((audio.getframerate(), audio.getnframes()), (48000, 96000))
                    samples = array('h', audio.readframes(96000))
                    if sys.byteorder != 'little':
                        samples.byteswap()
                    return samples
            dry, wet = pcm('raw.wav'), pcm('mix.wav')
            self.assertEqual(dry[:7200], wet[:7200])
            self.assertEqual(dry[72000:], wet[72000:])
            self.assertGreater(max(wet[12000:36000]), 300)
            for i in range(len(wet)):
                distance = min(max(a-i, 0, i-b+1) for a,b in plan['voiceFrames'])
                if not distance:
                    self.assertLessEqual(abs(wet[i]*4-dry[i]), 3)
                if 36000 <= i < 38400:
                    self.assertLessEqual(abs(wet[i]), abs(dry[i])*.4+1)
            for i, gain in [(9600,.625), (63600,.625)]:
                self.assertGreater(abs(dry[i]), 20)
                self.assertAlmostEqual(wet[i], dry[i]*gain, delta=2)

    def test_invalid_voice_windows_publish_nothing(self):
        with tempfile.TemporaryDirectory() as root:
            for bad in ['0:2.1','1:0','1:1','0:0.000001','-1:1','1:nan','1:', '0:1:2']:
                self.bed(root, '--output', 'test.wav', '--voice=' + bad, ok=False)
            # Some Python versions treat a separate negative token as an option instead.
            error = subprocess.run([sys.executable, '-IB', BED, '--seconds', '2', '--bpm', '80',
                                    '--voice', '-1:1', '--output', 'test.wav'],
                                   cwd=root, capture_output=True, text=True, timeout=10)
            self.assertEqual(error.returncode, 2)
            self.assertRegex(error.stderr, 'voice interval|argument --voice: expected one argument')
            self.bed(root, '--output', 'test.wav', '--voice', '0:1', '--voice', '0.9:2', ok=False)
            self.assertFalse(list(Path(root).iterdir()))
