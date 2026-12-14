# SPDX-License-Identifier: Apache-2.0
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from apta_s366_score import evidence, classify


class VoteTests(unittest.TestCase):
    def setUp(self):
        self.beats = list(range(0, 80000, 500))
        self.grid = [(t, i%4, 12000) for i, t in enumerate(self.beats)]

    def vote(self, bars, beats=None):
        return evidence(self.grid, self.beats if beats is None else beats, bars, 80000)['vote']

    def test_four_rotations(self):
        for p in range(4):
            self.assertEqual(self.vote([t+70 for t in self.beats[p::4]]), p)
            self.assertIsNone(self.vote([t+71 for t in self.beats[p::4]]))

    def test_missing_and_inconsistent(self):
        bars = self.beats[::4]
        self.assertIsNone(self.vote([]))
        self.assertIsNone(self.vote(bars, self.beats[::2]))
        self.assertIsNone(self.vote(bars[:20]+[t+500 for t in bars[20:]]))
        self.assertEqual(self.vote(bars[:30]), 0)  # second half F1 = 2/3
        self.assertIsNone(self.vote(bars[:28]))  # second half F1 = 4/7
        self.assertIsNone(self.vote(self.beats[::2]))
        with self.assertRaises(ValueError):
            self.vote(bars[::-1])

    def test_agreement(self):
        self.assertEqual(classify(0, 0, 0), 'both')
        self.assertEqual(classify(3, 0, 0), 'S341')
        self.assertEqual(classify(3, 3, 3), 'Rekordbox')
        self.assertEqual(classify(3, 1, 1), 'neither')
        self.assertEqual(classify(0, 1, 1), 'neither')
        for x, y in ((None, None), (0, None), (1, 0)):
            self.assertEqual(classify(1, x, y), 'unresolved')
