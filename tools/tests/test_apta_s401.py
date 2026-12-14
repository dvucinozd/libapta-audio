# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s401_local import contrary, flagged, inspect, local_peaks
from apta_s401_score import timing


class LocalChange(unittest.TestCase):
    def test_octaves_and_run(self):
        for v in (6180, 11640, 24000):
            self.assertFalse(contrary([15000, v], 12000))
        off = [15000]
        self.assertEqual(flagged([off]*4+[[]]+[off]*6, 12000), list(range(5, 11)))
        self.assertFalse(flagged([off]*5, 0))

    def test_geometry_and_pulses(self):
        for seconds in (4, 6, 12):
            empty = inspect(np.zeros((1126, 2)), 12*48000, 12000, seconds)
            self.assertEqual(empty, dict(peaks=[[]]*(13-seconds), flagged=[]))
            x = np.zeros((int(93.75*seconds), 2))
            x[::45] = 1
            self.assertIn(12500, local_peaks(x))

    def test_half_open_and_unknown_prefix(self):
        spans = [(2500, 4000, 15000), (4000, 10000, 12000)]
        r = timing(spans, 4, [[15000]]*4, [1, 2])
        self.assertEqual(r, dict(uncovered=1, changed=1, hit=1, overlap=1, elsewhere=1))
