# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s419_timing import inspect, peak, repeat, window
from apta_s419_score import separation, support


class Timing(unittest.TestCase):
    def test_offsets(self):
        bands = np.zeros((1200, 2))
        bands[20::40, 0] = 4
        bands[22::40, 1] = 3
        bands[20::80] *= 2
        pairs = window(bands, 40)
        self.assertGreater(len(pairs), 10)
        self.assertEqual(support([pairs]), 1)
        for a, b in pairs:
            self.assertAlmostEqual(a[1]-a[0], 2)
            self.assertAlmostEqual(b[1]-b[0], 2)
        bands[62::80, 1] = 0
        bands[66::80, 1] = 3
        self.assertEqual(support([window(bands, 40)]), 0)

    def test_missing_and_ties(self):
        self.assertEqual(peak([0, 2, 0, 2, 0], 2, 1), -1)
        self.assertFalse(repeat([[0, 1], [None, 1]]))
        self.assertEqual(inspect(np.zeros((2251, 2)), 1152000, 9000), [[], []])

    def test_separation(self):
        high = [[[[0, 1], [0, 3]]]]
        low = [[[[0, 1], [0, 4]]]]
        self.assertEqual(support(high+[[]]), .5)
        self.assertEqual(separation([high]*4, [low]), 'separated')
        self.assertEqual(separation([high]*4, [high]), 'reject')
        self.assertEqual(separation([high]*4, [[]]), 'inconclusive')
