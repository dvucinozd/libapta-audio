# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s404_quiet import HZ, attenuate
from apta_s404_score import compare


class Quiet(unittest.TestCase):
    def test_gain_and_timing(self):
        x = np.tile(np.array([10000, -10000], '<i2'), (20*HZ, 1))
        y = np.frombuffer(attenuate(x.tobytes(), 8), '<i2').reshape(x.shape)
        np.testing.assert_array_equal(y[:8*HZ-240], x[:8*HZ-240])
        np.testing.assert_array_equal(y[12*HZ+240:], x[12*HZ+240:])
        self.assertTrue((y[8*HZ:12*HZ] == [631, -631]).all())
        self.assertTrue((np.diff(y[8*HZ-240:8*HZ+1, 0]) <= 0).all())

    def test_absence_is_not_retention(self):
        a = dict(state='proposal', quiet=False, fixed=[], routed=[], rate=9000)
        b = dict(a, state='absent', quiet=True, routed=None)
        self.assertFalse(compare(a, b)['same'])
        self.assertIsNone(compare(a, b)['routed'])
