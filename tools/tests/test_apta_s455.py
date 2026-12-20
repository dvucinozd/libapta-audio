# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s455_capture import vectors
from apta_s455_score import classify, lobe


class PulseLocationTest(unittest.TestCase):
    def test_trace(self):
        lines = [f'{key} {k} {int(k == peak)}' for key, peak in [('raw', 100), ('strength', 45)]
                 for k in range(19, 141)] + ['lag 45 1']
        trace = lines[122:]
        self.assertEqual(vectors(lines, trace, [45, 100])['raw']['peaks'], [100])
        for bad, old in [(lines[1:], trace), (lines, trace[:-1])]:
            with self.assertRaises(ValueError):
                vectors(bad, old, [45, 100])

    def test_plateau_and_trough(self):
        self.assertEqual(list(lobe([3, 0, 1, 2, 2, 1, 0, 1], 22)), [21, 22, 23, 24])
        self.assertEqual(list(lobe([2, 1, 0], 19)), [19, 20, 21])

    def test_states(self):
        raw = dict(peaks=[22, 26], values=[1, 0, 2, 4, 3, 2, 0, 3])
        bpm = 5625/22
        self.assertEqual(classify(raw, [22], bpm), 'both')
        self.assertEqual(classify(raw, [23], bpm), 'displaced')
        self.assertEqual(classify(raw, [26], bpm), 'suppressed')
        self.assertEqual(classify(raw, [23], 5625/23), 'weighted_only')
        self.assertEqual(classify(raw, [23], 5625/24), 'neither')
