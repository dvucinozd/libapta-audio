# SPDX-License-Identifier: Apache-2.0
import unittest

import numpy as np

from apta_s460_local import diagnose
from apta_s462_capture import windows


class LocalWindowsTest(unittest.TestCase):
    def test_s460_parity(self):
        frames = 24*48000
        bins = np.zeros((frames//512+1, 2))
        bins[4::45] = 1
        rows = windows(bins, frames)
        self.assertEqual(len(rows), 5)
        for actual, old in zip(rows, diagnose(bins, frames, 125), strict=True):
            self.assertIsNotNone(actual['local'])
            self.assertEqual(actual, {k: old[k] for k in actual})

    def test_empty_signal(self):
        rows = windows(np.zeros((1126, 2)), 12*48000)
        self.assertEqual(rows, [dict(path=None, peaks=[], local=None)])
