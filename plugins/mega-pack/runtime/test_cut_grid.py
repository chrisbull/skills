import json
from pathlib import Path
import subprocess
import sys
import unittest

import pack


class CutGrid(unittest.TestCase):
    def grid(self, body, valid=True):
        tool = Path(pack.BASE) / 'runtime/media/beat-sync-editing/grid.py'
        result = subprocess.run([sys.executable, '-IB', tool], input=json.dumps(body), text=True,
                                capture_output=True, timeout=4)
        if valid:
            self.assertEqual(result.returncode, 0, result.stderr)
            return json.loads(result.stdout)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(result.stdout, '')
        self.assertIn('grid:', result.stderr)

    def test_offset_onsets_and_elapsed_intervals_are_not_interchangeable(self):
        row = self.grid(dict(fps=30, bpm=128, offset='1/60', intervals=[0, 31, 32, 64]))
        self.assertEqual([c['frame'] for c in row['markers']], [1,436,451,901])
        self.assertEqual([c['onset'] for c in row['markers']], [1,32,33,65])
        self.assertEqual(row['markers'][0]['errorFrames'], '1/2')
        self.assertEqual([c['durationInFrames'] for c in row['cuts']], [435,15,450])

    def test_fractional_fps_long_cut_and_clean_uncertainty(self):
        from fractions import Fraction
        data = self.grid(dict(fps='30000/1001', bpm='121.5', offset='0.012', intervals=list(range(0,20001,7))))
        for marker in data['markers']:
            ideal = (Fraction('0.012') + marker['interval'] * 60 / Fraction('121.5')) * Fraction(30000,1001)
            self.assertEqual(Fraction(marker['errorFrames']), marker['frame'] - ideal)
            self.assertLessEqual(abs(marker['frame'] - ideal), Fraction(1,2))

    def test_variable_tempo_uses_reviewed_absolute_cues(self):
        row = self.grid(dict(fps='24', seconds=['0.1','0.9','1.02','3.752']))
        self.assertEqual(row['cuts'], [{'from':2,'durationInFrames':20}, {'from':22,'durationInFrames':2},
                                      {'from':24,'durationInFrames':66}])
        self.assertNotIn('onset', row['markers'][0])

    def test_rejects_bad_units_duplicate_frames_and_unbounded_inputs(self):
        for body in [dict(fps=True, seconds=[0,1]), dict(fps=30, seconds=[0, '0.0001']),
                     dict(fps=30, seconds=['1e8000000', '2']), dict(fps=30, seconds=[-1,1]),
                     dict(fps=0, seconds=[0,1]), dict(fps=30, seconds=[0]),
                     dict(fps=30, seconds=[0,1], intervals=[0,1]), dict(fps=30, bpm=120, intervals=[2,1]),
                     dict(fps=30, seconds=[0,1], offset=1),dict(fps=30, bpm=120, intervals=[False,1]),
                     dict(fps=30, bpm=120, intervals=[0,1.5]),dict(fps='1/0', seconds=[0,1]),
                     dict(fps=30, bpm=120, intervals=list(range(10002)))]:
            with self.subTest(fields=list(body)):
                self.grid(body, False)
