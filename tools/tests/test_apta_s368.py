# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s368_bars import Delivery, candidate, decide
from apta_s368_score import changed


class BarTests(unittest.TestCase):
    def test_delivery_boundary(self):
        baseline = Delivery(12000, 4, ((100, 0, 12000),))
        frames = 48000*60
        self.assertTrue(changed(baseline, Delivery(12000, 0, ((100, 65535, 12000),)), frames))
        for out in (Delivery(12000, 0, ()), Delivery(12000, 0, ((101, 65535, 12000),)),
                    Delivery(12001, 0, ((100, 65535, 12000),)),
                    Delivery(12000, 0, ((100, 65535, 12001),)),
                    Delivery(12000, 0, ((100, 0, 12000),))):
            with self.assertRaises(ValueError):
                changed(baseline, out, frames)

    def test_vote(self):
        def run(peaks, count=6):
            return decide((q, p, .4 if p in peak else .1)
                          for q, peak in enumerate(peaks)
                          for p in range(4) for _ in range(count))[0]
        self.assertTrue(run([[2], [2], [2], [0]]))
        self.assertFalse(run([[2], [2], [1], [1]]))
        self.assertFalse(run([[2], [2], [2, 1], [0]]))
        self.assertFalse(run([[2]]*4, 5))
        self.assertFalse(run([[0]]*4))

    def test_pipeline(self):
        frames = 48000*64
        beats = tuple((500*i, i%4, 12000) for i in range(128))
        d = Delivery(12000, 4, beats)
        self.assertIs(candidate(d, frames, lambda: bytes(frames*4))[0], d)
        x = np.zeros(frames, dtype='<i2')
        for i in range(128):
            if (i-1)%8 < 4:
                x[i*24000:(i+1)*24000] = 9000*np.sin(np.arange(24000)*np.pi/240)
        pcm = x.repeat(2).tobytes()
        out, votes = candidate(d, frames, lambda: pcm)
        self.assertEqual(votes, [1]*4)
        self.assertEqual(out, Delivery(12000, 0, tuple((t, 65535, b) for t, _, b in beats)))

    def test_passthrough(self):
        for meter, seconds in [(0, 60), (3, 60), (4, 59), (4, 601)]:
            d = Delivery(12000, meter, ((0, 0, 12000),))
            self.assertIs(candidate(d, seconds*48000, self.fail)[0], d)
