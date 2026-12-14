# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s380_capture import estimate
from apta_s380_score import summarize


class NativeTempoTests(unittest.TestCase):
    def test_paired_losses_are_not_hidden_by_gains(self):
        a = dict(path=dict(passed=True, counts=dict(ok=20)))
        b = dict(path=dict(passed=False, counts=dict(ok=5)))
        rows = [dict(original=a, native=b), dict(original=b, native=a)]
        result = summarize(rows, 'path')
        self.assertEqual(result['passes'], [1, 1])
        self.assertEqual(result['lost'], 1)
        self.assertEqual(result['gained'], 1)

    def test_native_clock(self):
        frames = 60*48000
        bins = np.zeros((frames//512+1, 2))
        self.assertTrue(all(w['path'] is None for w in estimate(bins, frames)))
        bins[np.rint(np.arange(120)*93.75/2).astype(int)] = 1
        windows = estimate(bins, frames)
        self.assertEqual(len(windows), 17)
        self.assertTrue(all(abs(w['path']-120) < 1 for w in windows))

    def test_invalid_bins(self):
        with self.assertRaises(ValueError):
            estimate(np.zeros((500, 2)), 60*48000)
