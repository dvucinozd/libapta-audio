# SPDX-License-Identifier: Apache-2.0
import unittest

from apta_s398_capture import rank
from apta_s398_score import assess


class BroadRates(unittest.TestCase):
    def test_support_ties_and_bounds(self):
        self.assertEqual(rank([[0]*4]), [])
        self.assertEqual(rank([[0, 30000, 4000, 8000]]), [30000, 4000, 8000])
        self.assertEqual(rank([[8000, 10000, 0, 0], [4000, 0, 0, 0]]),
                         [4000, 8000, 10000])
        for bad in (3975, 8001, 30025):
            with self.assertRaises(ValueError):
                rank([[bad, 0, 0, 0]])

    def test_refine_and_separate(self):
        self.assertEqual(rank([[12000, 12000, 12400, 13000],
                               [12025, 12025, 12400, 13000]]), [12013, 13000])
        self.assertEqual(rank([[0, 8000, 8400, 16000]]), [8000, 8400, 16000])

    def test_missing_is_not_unknown(self):
        windows = [[8000, 16000, 12000, 6000]]
        p = dict(windows=windows, rates=rank(windows), raw='abstained')
        for target, hit in [(8000, '1'), (16000, '2'), (12000, '3'),
                            (6000, 'unranked'), (9000, 'unseen')]:
            row = assess(p, 'inside', lambda v: 'correct' if v == target else 'wrong')
            self.assertEqual(row['hit'], hit)
        self.assertEqual(assess(p, 'unknown', lambda v: 'unknown')['hit'], 'unknown')
