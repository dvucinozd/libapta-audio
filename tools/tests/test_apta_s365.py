# SPDX-License-Identifier: Apache-2.0
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s365_pairs import grid_delta


class PairTests(unittest.TestCase):
    def test_leading_beat_and_sign(self):
        a = list(range(500, 20500, 500))
        b = [26] + [n+26 for n in a]
        self.assertEqual(grid_delta(a, b), [26]*4)
        self.assertEqual(grid_delta(b, a), [-26]*4)

    def test_drift(self):
        a = list(range(0, 20000, 500))
        b = [t+i for i, t in enumerate(a)]
        self.assertEqual(grid_delta(a, b), [4.5, 14.5, 24.5, 34.5])

    def test_short(self):
        with self.assertRaises(ValueError):
            grid_delta([], list(range(20)))
