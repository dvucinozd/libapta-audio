# SPDX-License-Identifier: Apache-2.0
import base64
import io
from pathlib import Path
import sys
import unittest
import wave

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s367_listen import combine, excerpt


class ListeningTests(unittest.TestCase):
    def setUp(self):
        rows = [dict(index=i, quarter=q, offset=(i+q)%4)
                for q in (1, 3) for i in range(17)]
        self.key = dict(bundle='fixture', rows=rows)
        self.answers = dict(bundle='fixture', votes=[1+(-r['offset'])%4 for r in rows])

    def test_roundtrip(self):
        self.assertEqual(combine(self.key, self.answers), dict.fromkeys(range(17), 0))
        for vote in (5, 6, 1):
            self.answers['votes'][0] = vote
            self.assertIsNone(combine(self.key, self.answers)[0])

    def test_invalid(self):
        for value in (None, True, 0, 7, '2'):
            self.answers['votes'][0] = value
            with self.assertRaises(ValueError):
                combine(self.key, self.answers)
        with self.assertRaises(ValueError):
            combine(self.key, dict(bundle='wrong', votes=[1]*34))
        with self.assertRaises(ValueError):
            combine(self.key, dict(bundle='fixture', votes=[1]*33))
        self.key['rows'][0] = self.key['rows'][1]
        with self.assertRaises(ValueError):
            combine(self.key, dict(bundle='fixture', votes=[1]*34))

    def test_audio_and_inverse(self):
        grid = [(i*400, i%4, 15000) for i in range(100)]
        pcm = bytes(range(251))*31000
        for origin in range(4):
            p, offset, start = excerpt(pcm, grid, 3, 2, origin)
            self.assertEqual(set(p), {'audio', 'origin', 'times', 'frames'})
            with wave.open(io.BytesIO(base64.b64decode(p['audio']))) as f:
                self.assertEqual(f.getparams()[:4], (2, 2, 48000, p['frames']))
                self.assertEqual(f.readframes(p['frames']), pcm[start*4:(start+p['frames'])*4])
            for j, t in enumerate(p['times']):
                self.assertEqual(t+start, grid[61+j][0]*48)
                self.assertEqual((origin+j+offset)%4, grid[61+j][1])
